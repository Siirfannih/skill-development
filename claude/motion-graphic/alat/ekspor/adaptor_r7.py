#!/usr/bin/env python3
"""adaptor_r7.py: data proyek Tuntunly r7 (format lama, sebelum spec netral) -> edl.json + cues.json + sub.srt netral.

Hanya MEMBACA folder proyek (mis. ~/work/tuntunly-3-bulan-hf/r7); menulis ke --out.
  edl  : roughcut/edl_r7_resolved.json (segments: src_in_snap/src_out_snap, out_in) + sumber dari edl_r7.json
  vo   : roughcut/vo_r7.wav (pasangan transkrip roughcut/vo_r7_words.json)
  cues : audio/mix/cues.json (keluaran hf/build_mix_v3.py: {t, kind, file, gain_db, visual}); t = sampel mulai.
         gain: build_mix_v3 menormalkan puncak tiap SFX ke -3 dBFS lalu + gain_db (+ boost per jenis, filter, carve);
         di sini gain klip = -3 - puncak_berkas_dBFS + gain_db. Boost/filter/carve TIDAK terbawa (dicatat).
         Durasi asli (mx per jenis) tidak tercatat di cues.json: durasi = panjang berkas, dibatasi --durasi-maks.
  sub  : kata Whisper roughcut/vo_r7_words.json -> blok <= 3 kata (gaya keputusan #4), putus di tanda baca/jeda.
Berkas SFX dicari menurut nama di --akar-sfx (urutan = prioritas bila nama kembar).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_netral import EksporGagal, durasi_media, tulis_srt  # noqa: E402


def indeks_berkas(akar: list[Path]) -> dict[str, Path]:
    idx: dict[str, Path] = {}
    for r in akar:
        if not r.exists():
            continue
        for dp, dn, fn in os.walk(r):
            dn[:] = [d for d in dn if d != ".git"]
            for f in fn:
                if f.lower().endswith((".wav", ".mp3", ".m4a", ".aif", ".aiff")):
                    idx.setdefault(f, Path(dp) / f)
    return idx


def puncak_dbfs(path: Path) -> float:
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", "48000", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    return float(20 * np.log10(max(float(np.abs(x).max()) if x.size else 0.0, 1e-9)))


def subtitle_dari_kata(words: list[dict], maks_kata: int = 3, jeda: float = 0.3) -> list[dict]:
    out, blok = [], []

    def tutup():
        if blok:
            teks = " ".join(w["w"].strip() for w in blok)
            out.append({"t0": blok[0]["s"], "t1": max(blok[-1]["e"], blok[0]["s"] + 0.25), "teks": teks})
            blok.clear()
    for w in words:
        if blok and (w["s"] - blok[-1]["e"] > jeda or len(blok) >= maks_kata):
            tutup()
        blok.append(w)
        if re.search(r"[.,!?;:]$", w["w"].strip()):
            tutup()
    tutup()
    for a, b in zip(out, out[1:]):  # tanpa tumpang tindih
        a["t1"] = min(a["t1"], b["t0"])
    return out


def adaptasi(r7: Path, out: Path, akar_sfx: list[Path], durasi_maks: float = 3.0) -> dict:
    r7 = Path(r7); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    edl_asli = json.loads((r7 / "edl_r7.json").read_text())
    res = json.loads((r7 / "roughcut/edl_r7_resolved.json").read_text())
    fps = edl_asli.get("fps")
    if not fps:
        raise EksporGagal("edl_r7.json tanpa fps")
    sumber = edl_asli["source"]
    klip = [{"id": f"k{i + 1:02d}", "sumber": sumber, "in": s["src_in_snap"], "out": s["src_out_snap"], "t": s["out_in"],
             "catatan": s.get("text", "")[:160]} for i, s in enumerate(res["segments"])]
    edl = {"versi": 1, "nama": "tuntunly_r7", "fps": fps, "klip": klip,
           "vo": {"berkas": str(r7 / "roughcut/vo_r7.wav"), "t": 0.0},
           "_asal": "alat/ekspor/adaptor_r7.py dari edl_r7.json + roughcut/edl_r7_resolved.json"}
    (out / "edl.json").write_text(json.dumps(edl, indent=1, ensure_ascii=False))

    idx = indeks_berkas(akar_sfx)
    lama = json.loads((r7 / "audio/mix/cues.json").read_text())["cues"]
    puncak, dur, cues, hilang = {}, {}, [], []
    for i, c in enumerate(lama):
        p = idx.get(c["file"])
        if p is None:
            hilang.append(c["file"]); continue
        if p not in puncak:
            puncak[p] = puncak_dbfs(p); dur[p] = durasi_media(p)
        t = float(c["t"]); lewati = 0.0
        if t < 0:
            lewati, t = -t, 0.0
        g = round(-3.0 - puncak[p] + float(c.get("gain_db", 0)), 2)
        cues.append({"id": f"c{i + 1:03d}", "event": f"r7:{c.get('visual') or c['kind']}"[:80], "bagian": "utama",
                     "kelas_event": f"lama.{c['kind']}", "kelas_sfx": c["kind"], "berkas": str(p), "t_puncak": t,
                     "t_mulai": t, "mulai_dalam_berkas": lewati, "puncak_ms": 0.0,
                     "level_target_db_vs_vo": float(c.get("gain_db", 0)), "durasi": round(min(dur[p], durasi_maks), 3),
                     "pitch": 1.0, "gain_db": g,
                     "alasan": f"r7 lama: {c.get('alasan', '')}; gain = -3 dBFS puncak + {c.get('gain_db', 0)} dB"})
    if hilang:
        raise EksporGagal(f"{len(hilang)} berkas SFX tidak ditemukan di akar: {sorted(set(hilang))[:5]}")
    cj = {"versi": 1, "sumber": {"events": "(tidak ada: r7 belum punya events.json)", "katalog": "(r7 lama)",
                                  "kelas": "(r7 lama)", "alat": "alat/ekspor/adaptor_r7.py"}, "cues": cues}
    (out / "cues.json").write_text(json.dumps(cj, indent=1, ensure_ascii=False))

    words = json.loads((r7 / "roughcut/vo_r7_words.json").read_text())["words"]
    sub = subtitle_dari_kata(words)
    tulis_srt(sub, out / "sub.srt")
    return {"klip": len(klip), "cues": len(cues), "berkas_sfx_unik": len(puncak), "subtitle": len(sub), "fps": fps}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--r7", default=str(Path.home() / "work/tuntunly-3-bulan-hf/r7"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--akar-sfx", nargs="*", default=None)
    ap.add_argument("--durasi-maks", type=float, default=3.0)
    a = ap.parse_args(argv)
    akar = [Path(p) for p in a.akar_sfx] if a.akar_sfx else [Path(a.r7) / "audio", Path.home() / "sfx",
                                                             Path.home() / "work/skill-development"]
    try:
        print(json.dumps(adaptasi(Path(a.r7), Path(a.out), akar, a.durasi_maks)))
    except EksporGagal as e:
        print(f"GAGAL (input): {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
