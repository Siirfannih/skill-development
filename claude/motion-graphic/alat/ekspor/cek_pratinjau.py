#!/usr/bin/env python3
"""cek_pratinjau.py: bukti posisi timeline ekspor dengan membandingkan pratinjau (dirender dari berkas ekspor yang
dibaca ulang) terhadap render acuan.

Video: untuk tiap klip di edl.json, frame pertama, tengah, dan terakhirnya di pratinjau dicocokkan dengan render
acuan pada geseran -3..+3 frame (selisih abs rata-rata, abu-abu 160x90). Geseran terbaik harus 0 (+-1 ditoleransi).
Titik yang jatuh di luar pratinjau atau acuan (video terpotong / 0 frame) = GAGAL, bukan dilewati.
Audio (opsional): bagian SFX pratinjau (= audio pratinjau - VO) dikorelasikan dengan stem SFX acuan di jendela
0,15 dtk pertama (serangan) tiap cue; lag terbaik dilaporkan.
  - SFX pratinjau sunyi seluruhnya, atau jendela cue sunyi (SFX tidak terbawa ke ekspor) = GAGAL.
  - Cue berkorelasi kuat (>= 0,8) dengan lag > 1 frame = GAGAL. Cue ambigu (serangan landai / cue sekelas berdekatan)
    hanya dimaafkan bila korelasi pada lag dalam 1 frame setara dengan korelasi terbaik (selisih <= 0,05, aturan yang
    sama dengan frame diam di cek video); bila tidak, GAGAL.
  - Cakupan: proporsi cue berkorelasi kuat harus >= --min-kuat (bawaan 1,0 = setiap cue terbukti). Stem acuan yang
    diberi filter/carve atau cue padat bisa membuat banyak cue tidak terukur; menurunkan --min-kuat WAJIB disertai
    --alasan (K#11: angka boleh di luar target bila alasannya tertulis), dan alasan itu dicetak bersama LULUS.
Sample rate analisis dibaca dari stem SFX acuan (ffprobe), tidak di-hardcode.

Pakai: cek_pratinjau.py --edl edl.json --pratinjau P.mp4 --acuan R.mp4 [--audio P.audio.wav --vo vo.wav
       --stem-sfx stem_sfx.wav --cues cues.json [--min-kuat 1.0 --alasan TEKS]] --out laporan.json
Kode keluar 0 = semua syarat terpenuhi, 1 = ada geseran / titik hilang / audio tidak terbukti, 2 = input rusak atau
paket belum terpasang (PASANG DULU).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_netral import EksporGagal, cetak_galat, ffprobe_json, muat_cues, muat_edl  # noqa: E402

try:
    import numpy as np
except ImportError:  # pragma: no cover
    print("PASANG DULU: pip install numpy (numpy tidak terpasang)", file=sys.stderr)
    sys.exit(2)

W, H = 160, 90
KUAT = 0.8  # korelasi selubung minimum agar lag dianggap terukur (stem acuan diberi HPF/LPF/carve, cue padat saling menutup)
SETARA = 0.05  # selisih korelasi (audio) yang dianggap setara dengan terbaik: lag dalam 1 frame dianggap benar
LANDAI = ("whoosh", "riser", "swipe", "udara", "swell", "shimmer")  # kelas SFX berserangan landai
SUNYI = 1e-4  # amplitudo puncak di bawah ini = tidak ada bunyi (float32, ~ -80 dBFS)


def frames(mp4: Path, fps: float) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", f"fps={fps},scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W).astype(np.float32)


def sr_berkas(path: Path) -> int:
    for s in ffprobe_json(path).get("streams", []):
        if s.get("codec_type") == "audio" and s.get("sample_rate"):
            return int(s["sample_rate"])
    raise EksporGagal(f"tidak ada stream audio di {path}")


def audio(path: Path, sr: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def cek_video(edl, prat: np.ndarray, acu: np.ndarray, rentang: int = 3) -> dict:
    fps = float(edl.fps)
    hasil, galat = [], []
    if len(prat) == 0:
        galat.append("pratinjau 0 frame")
    if len(acu) == 0:
        galat.append("acuan 0 frame")
    for k in edl.klip:
        f0 = int(np.floor(k.t * fps + 0.5)); n = int(np.floor(k.t_out * fps + 0.5)) - int(np.floor(k.t_in * fps + 0.5))
        for nama, f in (("awal", f0), ("tengah", f0 + n // 2), ("akhir", f0 + n - 1)):
            if f >= len(prat):
                galat.append(f"{k.id} {nama}: frame {f} di luar pratinjau ({len(prat)} frame; terpotong)")
                continue
            skor = {}
            for d in range(-rentang, rentang + 1):
                if 0 <= f + d < len(acu):
                    skor[d] = float(np.abs(prat[f] - acu[f + d]).mean())
            if 0 not in skor:
                galat.append(f"{k.id} {nama}: frame {f} di luar acuan ({len(acu)} frame)")
                continue
            best = min(skor, key=skor.get)
            # frame identik dengan tetangga (shot diam) = ambigu; lag dianggap 0 bila skor lag 0 setara terbaik
            if skor[0] <= skor[best] + 0.05:
                best = 0
            hasil.append({"klip": k.id, "titik": nama, "frame": f, "lag": best, "mad0": round(skor[0], 3),
                          "mad_terbaik": round(skor[best], 3)})
            if abs(best) > 1:
                galat.append(f"{k.id} {nama} lag {best} frame")
    if not hasil and not galat:
        galat.append("tidak ada titik video yang bisa dibandingkan")
    return {"titik": len(hasil), "titik_harap": 3 * len(edl.klip),
            "lag_maks": max((abs(h["lag"]) for h in hasil), default=0),
            "lag_nol": sum(1 for h in hasil if h["lag"] == 0), "mad0_maks": max((h["mad0"] for h in hasil), default=0),
            "rinci": hasil, "galat": galat}


def cek_audio(cues, sfx_prat: np.ndarray, stem: np.ndarray, fps: float, sr: int, min_kuat: float = 1.0) -> dict:
    hasil, galat, sunyi = [], [], []
    # jendela serangan 0,15 dtk, dimulai 1 frame SEBELUM t_mulai: ekspor membulatkan cue ke frame, jadi bunyi bisa
    # mulai hingga setengah frame lebih awal dari t_mulai (klik 4 ms bisa jatuh di luar jendela yang mulai tepat t_mulai)
    jendela, maks_lag = int(0.15 * sr) + int(round(sr / fps)), int(0.1 * sr)
    hop = max(1, sr // 1000)  # 1 ms
    satu_frame = int(round(sr / fps))
    if not len(sfx_prat) or float(np.abs(sfx_prat).max()) < SUNYI:
        galat.append("SFX pratinjau sunyi seluruhnya (SFX tidak terbawa ke ekspor?)")
    if not len(stem) or float(np.abs(stem).max()) < SUNYI:
        galat.append("stem SFX acuan sunyi seluruhnya")
    if galat:
        return {"cue_diukur": 0, "cue_total": len(cues), "cue_korelasi_kuat": 0, "rinci": [], "galat": galat}
    for c in cues:
        a = max(0, int((c.t_mulai - 1 / fps) * sr))
        x = sfx_prat[a: a + jendela]
        if len(x) < jendela // 2:
            sunyi.append(c.id)
            galat.append(f"{c.id}: jendela cue di luar audio pratinjau (t {c.t_mulai:.3f})")
            continue
        if float(np.abs(x).max()) < SUNYI:
            sunyi.append(c.id)
            galat.append(f"{c.id}: sunyi di pratinjau pada t {c.t_mulai:.3f} (SFX hilang)")
            continue
        ex = np.abs(x)
        kor = {}
        for lag in range(-maks_lag, maks_lag + 1, hop):
            b = a + lag
            if b < 0 or b + len(x) > len(stem):
                continue
            y = np.abs(stem[b: b + len(x)])
            den = np.linalg.norm(ex) * np.linalg.norm(y)
            kor[lag] = float(ex @ y / den) if den > 0 else 0.0
        if not kor:
            galat.append(f"{c.id}: jendela cue di luar stem acuan"); continue
        bl = max(kor, key=kor.get); best = kor[bl]
        dekat = max((v for l, v in kor.items() if abs(l) <= satu_frame), default=0.0)
        # ambigu: selubung landai (lag korelasi tidak tajam) atau cue sekelas berjarak < 0,15 dtk (lag bisa jatuh ke tetangga)
        landai = any(c.kelas.startswith(p) for p in LANDAI)
        kembar = any(d is not c and d.kelas == c.kelas and 0 < abs(d.t_mulai - c.t_mulai) < 0.15 for d in cues)
        hasil.append({"cue": c.id, "kelas": c.kelas, "t": round(c.t_mulai, 3), "lag_ms": round(bl / sr * 1000, 1),
                      "korelasi": round(best, 3), "korelasi_dalam_1_frame": round(dekat, 3),
                      "ambigu": "landai" if landai else ("kembar" if kembar else "")})
    batas_ms = 1000 / fps
    kuat = [h for h in hasil if h["korelasi"] >= KUAT]
    dimaafkan = []
    for h in kuat:
        if abs(h["lag_ms"]) <= batas_ms:
            continue
        if h["ambigu"] and h["korelasi_dalam_1_frame"] >= h["korelasi"] - SETARA:
            dimaafkan.append(f"{h['cue']} {h['kelas']} {h['lag_ms']} ms ({h['ambigu']}; korelasi dalam 1 frame "
                             f"{h['korelasi_dalam_1_frame']} ~ terbaik {h['korelasi']})")
            continue
        galat.append(f"{h['cue']} lag {h['lag_ms']} ms > 1 frame ({batas_ms:.1f} ms)"
                     + (f" [{h['ambigu']}, korelasi dalam 1 frame {h['korelasi_dalam_1_frame']} < {h['korelasi']}]"
                        if h["ambigu"] else ""))
    frak = len(kuat) / len(cues) if cues else 0.0
    if not cues:
        galat.append("tidak ada cue untuk diukur")
    elif frak + 1e-9 < min_kuat:
        galat.append(f"cakupan: hanya {len(kuat)}/{len(cues)} cue berkorelasi kuat ({frak:.2f} < min_kuat {min_kuat}); "
                     "posisi sisanya tidak terbukti")
    return {"cue_total": len(cues), "cue_diukur": len(hasil), "cue_sunyi": sunyi, "cue_korelasi_kuat": len(kuat),
            "fraksi_kuat": round(frak, 3), "min_kuat": min_kuat, "ambigu_dimaafkan": dimaafkan,
            "lag_ms_maks_kuat": max((abs(h["lag_ms"]) for h in kuat), default=0),
            "lag_ms_median_kuat": float(np.median([abs(h["lag_ms"]) for h in kuat])) if kuat else None,
            "kuat_dalam_1_frame": sum(1 for h in kuat if abs(h["lag_ms"]) <= batas_ms),
            "rinci": hasil, "galat": galat}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--edl", required=True); ap.add_argument("--pratinjau", required=True); ap.add_argument("--acuan", required=True)
    ap.add_argument("--audio"); ap.add_argument("--vo"); ap.add_argument("--stem-sfx"); ap.add_argument("--cues")
    ap.add_argument("--min-kuat", type=float, default=1.0, help="proporsi cue yang wajib berkorelasi kuat (bawaan 1,0)")
    ap.add_argument("--alasan", help="wajib bila --min-kuat < 1: kenapa sebagian cue boleh tidak terukur")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        audio_arg = [a.audio, a.vo, a.stem_sfx, a.cues]
        if any(audio_arg) and not all(audio_arg):
            raise EksporGagal("cek audio butuh --audio, --vo, --stem-sfx, dan --cues sekaligus")
        if a.min_kuat < 1.0 and not (a.alasan or "").strip():
            raise EksporGagal("--min-kuat < 1 wajib disertai --alasan tertulis")
        if not 0.0 <= a.min_kuat <= 1.0:
            raise EksporGagal("--min-kuat harus 0..1")
        edl = muat_edl(Path(a.edl))
        fps = float(edl.fps)
        lap = {"video": cek_video(edl, frames(Path(a.pratinjau), fps), frames(Path(a.acuan), fps))}
        if all(audio_arg):
            sr = sr_berkas(Path(a.stem_sfx))
            p, v, s = audio(Path(a.audio), sr), audio(Path(a.vo), sr), audio(Path(a.stem_sfx), sr)
            n = min(len(p), len(v)); sfx = p[:n] - v[:n]
            lap["audio"] = cek_audio(muat_cues(Path(a.cues)), sfx, s, fps, sr, a.min_kuat)
            lap["audio"]["sample_rate"] = sr
            if a.alasan:
                lap["audio"]["alasan_min_kuat"] = a.alasan
    except EksporGagal as e:
        cetak_galat(e)
        return 2
    except subprocess.CalledProcessError as e:
        print(f"GAGAL (input): ffmpeg tidak bisa membaca {e.cmd[3] if len(e.cmd) > 3 else e.cmd}: "
              f"{(e.stderr or b'').decode(errors='replace')[-300:]}", file=sys.stderr)
        return 2
    galat = lap["video"]["galat"] + lap.get("audio", {}).get("galat", [])
    lap["lulus"] = not galat
    Path(a.out).write_text(json.dumps(lap, indent=1))
    v = lap["video"]
    print(f"video: titik={v['titik']}/{v['titik_harap']} lag_nol={v['lag_nol']} lag_maks={v['lag_maks']} "
          f"mad0_maks={v['mad0_maks']}")
    if "audio" in lap:
        au = lap["audio"]
        print(f"audio: sr={au.get('sample_rate')} cue={au['cue_total']} diukur={au['cue_diukur']} "
              f"korelasi_kuat={au['cue_korelasi_kuat']} (min {au.get('min_kuat')}) "
              f"lag_ms_maks_kuat={au.get('lag_ms_maks_kuat')} median={au.get('lag_ms_median_kuat')} "
              f"ambigu_dimaafkan={len(au.get('ambigu_dimaafkan', []))}")
    if lap["lulus"]:
        print("LULUS" + (f" (min_kuat {a.min_kuat}: {a.alasan})" if "audio" in lap and a.min_kuat < 1.0 else ""))
    else:
        print(f"GAGAL: {galat[:8]}")
    return 0 if lap["lulus"] else 1


if __name__ == "__main__":
    sys.exit(main())
