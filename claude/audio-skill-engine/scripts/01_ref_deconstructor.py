#!/usr/bin/env python3
"""Modul A: bedah audio video referensi -> entri audio_ref_catalog.json (BPM, key, terang/gelap, kurva energi, drop, rasio VO/BGM, vektor CLAP).

  python 01_ref_deconstructor.py                       semua video di data/ref_videos (yang sudah ada dilewati)
  python 01_ref_deconstructor.py ref.mp4 --force       bedah ulang satu file
  python 01_ref_deconstructor.py ref.mp4 --stems vocals.wav bgm.wav   pakai stem yang sudah ada (tanpa Demucs)
  python 01_ref_deconstructor.py musik.mp3 --no-vocals  referensi tanpa VO (seluruh audio = BGM)
  python 01_ref_deconstructor.py ref.mp4 --song-finder audd   tebak judul lagu (API berbayar, butuh AUDD_API_TOKEN)

Alur: ffmpeg -> Demucs htdemucs --two-stems vocals (no_vocals = drums+bass+other = bgm) -> librosa -> CLAP.
Hanya kerja pasti dan ukuran; penilaian selera tetap milik model/pemilik.
"""
import argparse
import base64
import datetime as dt
import hashlib
import hmac
import json
import os
import pathlib
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ase_lib as L  # noqa: E402

HOP = 0.5


def separate(src_wav, work, sr):
    """Demucs two-stem split. Returns (vocals_path, bgm_path)."""
    out = work / "demucs"
    stem_dir = out / "htdemucs" / src_wav.stem
    voc, bgm = stem_dir / "vocals.wav", stem_dir / "no_vocals.wav"
    if voc.exists() and bgm.exists():
        return voc, bgm
    cmd = [sys.executable, "-m", "demucs", "-n", "htdemucs", "--two-stems", "vocals", "-d", "cpu",
           "-j", str(max(1, (os.cpu_count() or 2) // 2)), "-o", str(out), str(src_wav)]
    env = dict(os.environ, PYTHONWARNINGS="ignore")
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode != 0 or not bgm.exists():
        raise SystemExit(f"Demucs gagal:\n{r.stderr[-2000:]}")
    return voc, bgm


def brightness(c):
    return "gelap" if c < 1500 else "sedang" if c < 2800 else "terang"


def cleanest_window(bgm_db, voc_db, win_s=12.0):
    k = max(1, int(win_s / HOP))
    if len(bgm_db) <= k:
        return 0.0
    score = [np.mean(bgm_db[i:i + k]) - 1.5 * max(0.0, np.mean(voc_db[i:i + k]) + 50) for i in range(len(bgm_db) - k)]
    return round(float(np.argmax(score)) * HOP, 2)


def song_finder(provider, bgm_path, start, work):
    """Kirim 12 dtk segmen BGM paling bersih ke AudD/ACRCloud. Biaya + kunci = keputusan pemilik."""
    import requests
    clip = work / "song_probe.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", "12", "-i", str(bgm_path),
                    "-ac", "1", "-b:a", "128k", str(clip)], check=True)
    if provider == "audd":
        tok = os.environ.get("AUDD_API_TOKEN")
        if not tok:
            raise SystemExit("AUDD_API_TOKEN belum diset")
        with open(clip, "rb") as f:
            r = requests.post("https://api.audd.io/", data={"api_token": tok, "return": "spotify"},
                              files={"file": f}, timeout=60).json()
        res = r.get("result") or {}
        return {"provider": "audd", "probe_start_s": start, "title": res.get("title"), "artist": res.get("artist"),
                "album": res.get("album"), "raw_status": r.get("status")}
    host, key, sec = (os.environ.get(k) for k in ("ACR_HOST", "ACR_ACCESS_KEY", "ACR_ACCESS_SECRET"))
    if not (host and key and sec):
        raise SystemExit("ACR_HOST / ACR_ACCESS_KEY / ACR_ACCESS_SECRET belum diset")
    ts = str(int(time.time()))
    msg = "\n".join(["POST", "/v1/identify", key, "audio", "1", ts])
    sig = base64.b64encode(hmac.new(sec.encode(), msg.encode(), hashlib.sha1).digest()).decode()
    data = clip.read_bytes()
    r = requests.post(f"https://{host}/v1/identify", files={"sample": ("probe.mp3", data)}, timeout=60,
                      data={"access_key": key, "sample_bytes": str(len(data)), "timestamp": ts,
                            "signature": sig, "data_type": "audio", "signature_version": "1"}).json()
    m = ((r.get("metadata") or {}).get("music") or [{}])[0]
    return {"provider": "acrcloud", "probe_start_s": start, "title": m.get("title"),
            "artist": ", ".join(a.get("name", "") for a in m.get("artists", [])) or None,
            "album": (m.get("album") or {}).get("name"), "raw_status": (r.get("status") or {}).get("msg")}


def notes_id(segments, drops, vo_on_hops):
    out = []
    for s in segments:
        out.append(f"{s['start']:.1f}–{s['end']:.1f}s BGM energi {s['level']} ({s['rel_db']:+.0f} dB vs P90)")
    for d in drops:
        i0, i1 = int(d["t"] / HOP), int(d["end"] / HOP)
        vo = vo_on_hops[i0:i1].mean() > 0.5 if i1 > i0 else False
        kata = {"cut": "hard cut", "drop": f"drop −{d['drop_db']:.0f} dB lalu kembali",
                "step": f"turun lama (>20 dtk) −{d['drop_db']:.0f} dB"}[d["kind"]]
        out.append(f"detik {d['t']:.1f}–{d['end']:.1f} BGM {kata}" + (" saat VO bicara" if vo else " tanpa VO"))
    return out


def analyse(src, args, emb, catalog_dir):
    src = pathlib.Path(src).resolve()
    rid = L.file_id(src)
    work = pathlib.Path(args.work) / rid
    work.mkdir(parents=True, exist_ok=True)
    sr = 44100
    full = work / "audio.wav"
    L.extract_wav(src, full, sr)

    if args.stems:
        voc_p, bgm_p, sep = pathlib.Path(args.stems[0]), pathlib.Path(args.stems[1]), "provided"
    elif args.no_vocals:
        voc_p, bgm_p, sep = None, full, "none"
    else:
        print(f"  demucs htdemucs ({src.name}) …", flush=True)
        voc_p, bgm_p = separate(full, work, sr)
        sep = "htdemucs --two-stems vocals"

    bgm, _ = L.read_wav(bgm_p, sr=sr)
    voc = L.read_wav(voc_p, sr=sr)[0] if voc_p else np.zeros_like(bgm)
    n = min(bgm.shape[1], voc.shape[1])
    bgm, voc = bgm[:, :n], voc[:, :n]
    dur = n / sr

    t, bgm_db = L.rms_curve(bgm, sr, HOP)
    _, voc_db = L.rms_curve(voc, sr, HOP)
    vo_thr = max(-45.0, float(np.percentile(voc_db, 95)) - 25) if voc_p else 0
    vo_on = (voc_db > vo_thr) if voc_p else np.zeros(len(voc_db), bool)
    vo_present = bool(voc_p) and vo_on.mean() > 0.05 and float(np.percentile(voc_db, 95)) > -40

    y = bgm.mean(axis=0)
    y22 = __import__("librosa").resample(y, orig_sr=sr, target_sr=22050)
    bpm, _ = L.tempo(y22, 22050)
    key, kconf = L.estimate_key(y22, 22050)
    cen = L.centroid(y22, 22050)
    mid = L.band_ratio(y22, 22050)

    mix = {"vo_over_bgm_db": None, "bgm_duck_db": None}
    if vo_present:
        both = vo_on & (bgm_db > -70)
        if both.any():
            mix["vo_over_bgm_db"] = round(float(np.median(voc_db[both] - bgm_db[both])), 1)
        gaps = (~vo_on) & (bgm_db > -70)
        if both.sum() > 4 and gaps.sum() > 4:
            mix["bgm_duck_db"] = round(float(np.median(bgm_db[gaps]) - np.median(bgm_db[both])), 1)

    segs = L.segments_by_energy(t, bgm_db)
    drops = L.find_drops(t, bgm_db)

    starts, vecs = emb.embed_windows(y, sr)
    vec_rel = f"vectors/ref_{rid}.npz"
    np.savez_compressed(catalog_dir / vec_rel, mean=vecs.mean(0), windows=vecs, starts=np.array(starts))

    entry = {
        "id": rid,
        "title": src.stem,
        "source": L.rel_or_abs(src, L.ENGINE),
        "duration_s": round(dur, 2),
        "analyzed_at": dt.datetime.now().isoformat(timespec="seconds"),
        "separation": sep,
        "bgm": {"bpm": bpm, "key": key, "key_confidence": kconf, "centroid_hz": cen, "brightness": brightness(cen),
                "mid_density_1k_4k": round(mid, 3), "lufs": round(L.lufs(bgm, sr), 1)},
        "vo": {"present": vo_present, "active_share": round(float(vo_on.mean()), 2),
               "lufs": round(L.lufs(voc, sr), 1) if vo_present else None},
        "mix": mix,
        "dynamics": {"hop_s": HOP, "segments": segs, "drops": drops,
                     "bgm_curve_db": [round(float(v), 1) for v in bgm_db],
                     "vo_curve_db": [round(float(v), 1) for v in voc_db] if vo_present else []},
        "embedding": {"model": emb.name, "vectors": vec_rel, "windows": len(starts)},
        "cleanest_bgm_window_s": cleanest_window(bgm_db, voc_db if voc_p else np.full(len(bgm_db), -120.0)),
        "notes": notes_id(segs, drops, vo_on),
        "song": None,
    }
    if args.song_finder != "none":
        entry["song"] = song_finder(args.song_finder, bgm_p, entry["cleanest_bgm_window_s"], work)
    return entry


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="*", help="video/audio atau folder (default data/ref_videos)")
    ap.add_argument("--catalog", default=str(L.REF_CATALOG))
    ap.add_argument("--work", default=str(L.DATA / "work" / "ref"), help="folder kerja (audio, stem Demucs)")
    ap.add_argument("--embed", choices=["auto", "clap", "feat"], default="auto")
    ap.add_argument("--stems", nargs=2, metavar=("VOCALS", "BGM"), help="stem siap pakai, lewati Demucs (satu input)")
    ap.add_argument("--no-vocals", action="store_true", help="referensi tanpa VO")
    ap.add_argument("--song-finder", choices=["none", "audd", "acrcloud"], default="none")
    ap.add_argument("--force", action="store_true", help="bedah ulang walau id sudah ada")
    args = ap.parse_args()

    files = []
    for i in (args.inputs or [str(L.DATA / "ref_videos")]):
        p = pathlib.Path(i)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.suffix.lower() in L.VIDEO_EXT | L.AUDIO_EXT)
        elif p.exists():
            files.append(p)
        else:
            raise SystemExit(f"tidak ada: {p}")
    if args.stems and len(files) != 1:
        raise SystemExit("--stems hanya untuk satu input")
    if not files:
        raise SystemExit("tidak ada video referensi; taruh file di data/ref_videos/")

    cat_path = pathlib.Path(args.catalog)
    cat_dir = cat_path.parent
    (cat_dir / "vectors").mkdir(parents=True, exist_ok=True)
    cat = L.load_json(cat_path, {"version": 1, "entries": []})
    by_id = {e["id"]: e for e in cat["entries"]}
    emb = L.Embedder(args.embed)
    print(f"embedding: {emb.name}")
    if any(e["embedding"]["model"] != emb.name for e in by_id.values()):
        print("PERINGATAN: katalog berisi vektor model lain; matcher hanya membandingkan model yang sama.")

    for f in files:
        rid = L.file_id(f)
        if rid in by_id and not args.force:
            print(f"lewati {f.name} (sudah ada: {rid})")
            continue
        print(f"bedah {f.name} …", flush=True)
        e = analyse(f, args, emb, cat_dir)
        old = by_id.get(rid, {})
        e["tags"] = old.get("tags", [])
        e["user_notes"] = old.get("user_notes", "")
        by_id[rid] = e
        cat["entries"] = sorted(by_id.values(), key=lambda x: x["id"])
        cat["updated"] = dt.datetime.now().isoformat(timespec="seconds")
        L.save_json(cat_path, cat)
        b, m = e["bgm"], e["mix"]
        print(f"  {rid}: {b['bpm']} bpm, {b['key']}, {b['brightness']}, VO aktif {e['vo']['active_share']:.0%}, "
              f"VO di atas BGM {m['vo_over_bgm_db']} dB, drop {len(e['dynamics']['drops'])}")
    print(json.dumps({"catalog": str(cat_path), "entries": len(by_id)}))


if __name__ == "__main__":
    main()
