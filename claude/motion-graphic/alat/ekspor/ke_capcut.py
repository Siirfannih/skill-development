#!/usr/bin/env python3
"""ke_capcut.py: spec netral (edl.json + cues.json + .srt) -> draft CapCut desktop lewat capcut-cli (tidak resmi).

Isi draft (semua trek bisa diedit di CapCut):
  Video     : klip rough cut (posisi + sourceStart dari edl.json), audio bawaan klip dimatikan bila ada VO
  VO        : trek audio VO
  SFX 1..n  : satu segmen per cue di t_mulai (cue tumpang tindih dibagi ke beberapa trek), volume dari gain_db
  Subtitle  : satu segmen teks per baris SRT, gaya dari --gaya (bawaan gaya_subtitle_albertusaxel.json:
              kuning, bold italic, huruf kecil, y 86 %, bayangan lembut)
capcut-cli compile MENYALIN semua media ke <draft>/assets/ (draft mandiri; untuk r7 = +0,75 GB karena video DJI).
Tidak terbawa: marker/event (CapCut-cli tidak punya marker), pitch/varispeed cue, kamera 3D, animasi preset.

Draft TIDAK ditulis ke draft store CapCut pengguna: --out wajib, template `bundled`, dan catatan versi capcut-cli
diarahkan ke --out (CAPCUT_CLI_APP_VERSIONS). Setelah compile: cek baca ulang draft_content.json (posisi per segmen,
toleransi 1 frame: posisi timeline, panjang, dan in-point sumber), `capcut lint`, dan (opsional --pratinjau) `capcut render`
(proxy ffmpeg milik capcut-cli). LULUS hanya bila cek draft bersih DAN lint terbaca (JSON) dengan kode keluar 0/1
(1 = hanya peringatan) tanpa satu pun `error:`, DAN pratinjau (bila diminta) benar-benar terbuat.
capcut-cli: env CAPCUT_CLI, atau bawaan ~/.local/share/capcut-cli/dist/index.js (lihat README.md cara pasang).

Pakai: ke_capcut.py --edl edl.json [--cues cues.json] [--srt sub.srt] --out DIR [--capcut /path/dist/index.js]
Kode keluar: 0 lulus, 1 cek gagal, 2 input rusak atau alat belum terpasang (PASANG DULU), 3 capcut-cli gagal.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_netral import (EksporGagal, PasangDulu, cetak_galat, frame_tersedia, ke_frame, lajur_cue, muat_cues,  # noqa: E402
                         muat_edl, muat_srt)

DIR = Path(__file__).resolve().parent
CAPCUT_BAWAAN = os.environ.get("CAPCUT_CLI", str(Path.home() / ".local/share/capcut-cli/dist/index.js"))
CAPCUT_PASANG = ("git clone https://github.com/renezander030/capcut-cli ~/.local/share/capcut-cli && cd ~/.local/share/capcut-cli "
                 "&& git checkout 250ebb7 && npm install --ignore-scripts && npm run build (v0.39.1 teruji; atau set "
                 "CAPCUT_CLI=/path/dist/index.js)")
US = 1_000_000


def rasio(w: int, h: int) -> str:
    from math import gcd
    g = gcd(w, h)
    return f"{w // g}:{h // g}"


def teks_subtitle(t: str, gaya: dict) -> str:
    if gaya.get("buang_tanda_baca"):
        t = re.sub(r"[^\w\s'%-]", "", t, flags=re.UNICODE)
    t = re.sub(r"\s+", " ", t).strip()
    return t.lower() if gaya.get("huruf_kecil") else t


def bangun_spec(edl, cues, sub, gaya) -> tuple[dict, dict]:
    fps = edl.fps

    def us(f: int) -> int:  # frame -> mikrodetik bulat (CapCut menyimpan us)
        return int(round(f * US / float(fps)))

    def rentang(f0: int, n: int) -> tuple[float, float]:
        """(start, duration) detik dari batas us bulat: start+duration jatuh tepat di us awal segmen berikutnya,
        jadi segmen yang bersentuhan tidak 'tumpang tindih 0 ms' karena pembulatan terpisah."""
        a, b = us(f0), us(f0 + n)
        return a / US, (b - a) / US

    def m(p: Path) -> str:  # capcut compile menyalin media ke <draft>/assets/ sendiri
        return str(p)

    harapan = {"Video": [], "VO": [], "Subtitle": []}
    video = []
    for k in edl.klip:
        f_t, f_in = ke_frame(k.t, fps), ke_frame(k.t_in, fps)
        n = min(ke_frame(k.t_out, fps) - f_in, frame_tersedia(k.sumber, f_in / float(fps), fps))
        st, du = rentang(f_t, n)
        it = {"ref": k.id, "path": m(k.sumber), "start": st, "duration": du, "sourceStart": us(f_in) / US}
        if edl.vo:
            it["volume"] = 0.0
        video.append(it)
        harapan["Video"].append((k.id, f_t, n, us(f_in) / US))
    tracks = [{"type": "video", "name": "Video", "items": video}]
    if edl.vo:
        vo = edl.vo
        n = min(ke_frame(vo["durasi"], fps), frame_tersedia(vo["berkas"], vo["in"], fps))
        st, du = rentang(ke_frame(vo["t"], fps), n)
        tracks.append({"type": "audio", "name": "VO", "items": [{"ref": "vo", "path": m(vo["berkas"]), "start": st,
                                                                 "duration": du, "sourceStart": round(vo["in"], 6),
                                                                 "volume": round(10 ** (vo.get("gain_db", 0) / 20), 4)}]})
        harapan["VO"].append(("vo", ke_frame(vo["t"], fps), n, round(vo["in"], 6)))
    for i, lajur in enumerate(lajur_cue(cues, fps)):
        nama = f"SFX {i + 1}"
        items = []
        harapan[nama] = []
        for c in lajur:
            src = max(c.durasi - c.mulai_dalam_berkas, 1e-3)
            n = min(max(1, ke_frame(src / c.pitch, fps)), frame_tersedia(c.berkas, c.mulai_dalam_berkas, fps))
            f0 = ke_frame(c.t_mulai, fps)
            st, du = rentang(f0, n)
            items.append({"ref": c.id, "path": m(c.berkas), "start": st, "duration": du,
                          "sourceStart": round(c.mulai_dalam_berkas, 6),
                          "volume": round(10 ** ((c.gain_db or 0.0) / 20), 4)})
            harapan[nama].append((c.id, f0, n, round(c.mulai_dalam_berkas, 6)))
        tracks.append({"type": "audio", "name": nama, "items": items})
    ops = []
    if sub:
        ukuran = round(gaya["tinggi_font_frac"] * 640, 2)  # capcut-cli render: px = tinggi/640 * fontSize
        y = round(-(gaya["y_pusat"] - 0.5) * 2, 4)          # CapCut: pusat = 0, +1 = tepi atas
        items = []
        for j, s in enumerate(sub):
            f0, f1 = ke_frame(s["t0"], fps), ke_frame(s["t1"], fps)
            if f1 <= f0:
                continue
            ref = f"s{j + 1:03d}"
            teks = teks_subtitle(s["teks"], gaya)
            if not teks:
                continue
            st, du = rentang(f0, f1 - f0)
            items.append({"ref": ref, "text": teks, "start": st, "duration": du, "fontSize": ukuran,
                          "color": gaya["warna"], "x": 0, "y": y})
            harapan["Subtitle"].append((ref, f0, f1 - f0, None))   # teks tidak punya sumber
            b = gaya.get("bayangan") or {}
            if b:
                ops.append({"op": "text-style", "target": ref, "style": {
                    "shadow": True, "shadowColor": b.get("warna", "#000000"), "shadowAlpha": b.get("opasitas", 0.6),
                    "shadowAngle": b.get("sudut", -45), "shadowDistance": b.get("jarak_px_1080", 2),
                    "shadowSmoothing": round(min(1.0, b.get("blur_px_1080", 6) / 10), 2)}})
            if gaya.get("tebal") or gaya.get("miring"):
                ops.append({"op": "text-ranges", "target": ref, "ranges": [
                    {"start": 0, "end": len(teks), "bold": bool(gaya.get("tebal")), "italic": bool(gaya.get("miring")),
                     "font_color": gaya["warna"]}]})
        tracks.append({"type": "text", "name": "Subtitle", "items": items})
    spec = {"name": edl.nama, "width": edl.lebar, "height": edl.tinggi, "fps": float(fps), "ratio": rasio(edl.lebar, edl.tinggi),
            "tracks": tracks, "operations": ops}
    return spec, harapan


def capcut(args: list[str], cli: str, env: dict) -> subprocess.CompletedProcess:
    return subprocess.run(["node", cli, *args], capture_output=True, text=True, env=env)


def cari_draft_json(draft: Path) -> Path:
    for nama in ("draft_content.json", "draft_info.json"):
        if (draft / nama).is_file():
            return draft / nama
    raise FileNotFoundError(f"tidak ada draft_content.json di {draft}")


def cek_draft(draft: Path, harapan: dict, fps) -> dict:
    d = json.loads(cari_draft_json(draft).read_text(encoding="utf-8"))
    per_trek = {}
    for tr in d.get("tracks", []):
        per_trek.setdefault(tr.get("name") or tr.get("type"), []).extend(tr.get("segments", []))
    galat, dev = [], 0.0
    fr = float(fps)
    for nama, daftar in harapan.items():
        segs = sorted(per_trek.get(nama, []), key=lambda s: s["target_timerange"]["start"])
        if len(segs) != len(daftar):
            galat.append(f"trek {nama}: {len(segs)} segmen, harap {len(daftar)}"); continue
        for (ref, f0, n, src), s in zip(sorted(daftar, key=lambda x: x[1]), segs):
            t0 = s["target_timerange"]["start"] / US * fr
            dur = s["target_timerange"]["duration"] / US * fr
            d0 = max(abs(t0 - f0), abs(dur - n))
            if src is not None:  # in-point sumber (klip video, VO, SFX): salah titik potong sumber = gagal
                st = s.get("source_timerange") or {}
                if "start" not in st:
                    galat.append(f"{nama}/{ref}: source_timerange tidak ada"); continue
                d0 = max(d0, abs(st["start"] / US - src) * fr)
            dev = max(dev, d0)
            if d0 > 1.0:
                galat.append(f"{nama}/{ref}: bergeser {d0:.2f} frame")
    return {"berkas": cari_draft_json(draft).name, "trek": {k: len(v) for k, v in per_trek.items()},
            "deviasi_frame_maks": round(dev, 4), "galat": galat}


def lint_lulus(lint_exit: int, ringkas: dict) -> tuple[bool, str]:
    """capcut lint keluar 0 = bersih, 1 = hanya peringatan, 2 = ada error (capcut-cli src/lint.ts lintExitCode); kode lain
    = lint tidak jalan. Keluaran yang tidak terbaca atau kode di luar {0, 1} tidak pernah dianggap lulus."""
    if "tidak_terbaca" in ringkas:
        return False, "keluaran capcut lint bukan JSON: " + str(ringkas["tidak_terbaca"])[:120]
    if lint_exit not in (0, 1):
        return False, f"capcut lint keluar {lint_exit}"
    err = sorted(k for k in ringkas if k.startswith("error:"))
    if err:
        return False, "capcut lint error: " + ", ".join(err)
    if lint_exit == 1 and not ringkas:
        return False, "capcut lint keluar 1 tanpa temuan terbaca"
    return True, ""


def ringkas_lint(stdout: str) -> dict:
    """Hitung temuan capcut lint per (tingkat, kode). Error = cacat struktur draft; warning = saran isi."""
    try:
        iss = json.loads(stdout).get("issues", [])
    except (json.JSONDecodeError, AttributeError):
        return {"tidak_terbaca": stdout[:200]}
    out: dict = {}
    for i in iss:
        k = f"{i.get('severity')}:{i.get('code')}"
        out[k] = out.get(k, 0) + 1
    return out


def ekspor(edl_p, cues_p, srt_p, out, gaya_p=None, cli=CAPCUT_BAWAAN, pratinjau=False) -> dict:
    edl = muat_edl(Path(edl_p))
    cues = muat_cues(Path(cues_p)) if cues_p else []
    sub = muat_srt(Path(srt_p)) if srt_p else None
    gaya = json.loads(Path(gaya_p or DIR / "gaya_subtitle_albertusaxel.json").read_text(encoding="utf-8"))
    for k in ("warna", "y_pusat", "tinggi_font_frac"):
        if k not in gaya:
            raise EksporGagal(f"gaya subtitle: kunci '{k}' wajib")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", gaya["warna"]):
        raise EksporGagal(f"gaya subtitle: warna harus #RRGGBB, didapat {gaya['warna']!r}")
    if not Path(cli).is_file():
        raise PasangDulu("capcut-cli", f"{CAPCUT_PASANG}; dicari di {cli}")
    if not shutil.which("node"):
        raise PasangDulu("node", "pasang Node >= 18 (capcut-cli berjalan di node)")
    out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    draft = out / edl.nama
    if draft.exists():
        shutil.rmtree(draft)
    spec, harapan = bangun_spec(edl, cues, sub, gaya)
    p_spec = out / "capcut_spec.json"
    p_spec.write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    env = dict(os.environ, CAPCUT_CLI_APP_VERSIONS=str(out / "capcut-app-versions.json"))
    log = {}
    r = capcut(["compile", str(p_spec), "--out", str(draft), "--template", "bundled"], cli, env)
    log["compile"] = {"exit": r.returncode, "stdout": r.stdout[-3000:], "stderr": r.stderr[-3000:]}
    if r.returncode != 0:
        (out / "capcut_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
        raise RuntimeError("capcut compile gagal: " + (r.stderr or r.stdout)[-600:])
    # compile menamai folder sesuai spec.name; pastikan path draft
    try:
        hasil = json.loads(r.stdout)
        draft = Path(hasil.get("draft_path") or draft)
    except json.JSONDecodeError:
        pass
    for nama, args in (("info", ["info", str(draft)]), ("lint", ["lint", str(draft)]), ("version", ["version", str(draft)])):
        rr = capcut(args, cli, env)
        log[nama] = {"exit": rr.returncode, "stdout": rr.stdout[-4000:], "stderr": rr.stderr[-1500:], "stdout_penuh": rr.stdout}
    cek = cek_draft(draft, harapan, edl.fps)
    m = {"alat": "alat/ekspor/ke_capcut.py", "capcut_cli": cli, "draft": str(draft), "spec_capcut": str(p_spec),
         "fps": str(edl.fps), "klip": len(edl.klip), "cue": len(cues), "subtitle": len(harapan["Subtitle"]),
         "trek_sfx": sum(1 for t in spec["tracks"] if t["name"].startswith("SFX")), "operasi": len(spec["operations"]),
         "gaya": gaya.get("nama"), "cek": cek, "lint_exit": log["lint"]["exit"], "lint_ringkas": ringkas_lint(log["lint"]["stdout_penuh"]),
         "tidak_terbawa": ["marker/event", "pitch/varispeed cue", "kamera 3D dan animasi preset (lihat ke_ae_jsx.py)",
                           "filter/carve SFX dari mixer", "font: CapCut memakai font sistem bawaan; pilih grotesk bold italic di app"]}
    if pratinjau:
        p = out / f"{edl.nama}_capcut_proxy.mp4"
        rr = capcut(["render", str(draft), "--out", str(p), "--burn-captions"], cli, env)
        log["render"] = {"exit": rr.returncode, "stdout": rr.stdout[-2000:], "stderr": rr.stderr[-2000:]}
        m["pratinjau"] = str(p) if rr.returncode == 0 else None
    for v in log.values():
        v.pop("stdout_penuh", None)
    (out / "capcut_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
    ok_lint, alasan_lint = lint_lulus(m["lint_exit"], m["lint_ringkas"])
    m["lint_galat"] = alasan_lint
    m["lulus"] = not cek["galat"] and ok_lint and (not pratinjau or bool(m.get("pratinjau")))
    (out / "manifest.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--edl", required=True); ap.add_argument("--cues"); ap.add_argument("--srt")
    ap.add_argument("--out", required=True); ap.add_argument("--gaya"); ap.add_argument("--capcut", default=CAPCUT_BAWAAN)
    ap.add_argument("--pratinjau", action="store_true", help="capcut render (proxy ffmpeg capcut-cli)")
    a = ap.parse_args(argv)
    try:
        m = ekspor(a.edl, a.cues, a.srt, a.out, a.gaya, a.capcut, a.pratinjau)
    except EksporGagal as e:
        cetak_galat(e); return 2
    except RuntimeError as e:
        print(f"GAGAL (capcut-cli): {e}", file=sys.stderr); return 3
    c = m["cek"]
    print(f"draft={m['draft']}\ntrek={c['trek']} deviasi_frame_maks={c['deviasi_frame_maks']} galat={c['galat'][:5]}")
    print(f"klip={m['klip']} cue={m['cue']} trek_sfx={m['trek_sfx']} subtitle={m['subtitle']} operasi={m['operasi']} "
          f"lint={m['lint_ringkas']} pratinjau={m.get('pratinjau')}")
    if m["lulus"]:
        print("LULUS")
    else:
        sebab = c["galat"][:3] + ([m["lint_galat"]] if m["lint_galat"] else []) + \
            (["pratinjau diminta tapi capcut render gagal"] if a.pratinjau and not m.get("pratinjau") else [])
        print("GAGAL: " + "; ".join(sebab))
    return 0 if m["lulus"] else 1


if __name__ == "__main__":
    sys.exit(main())
