#!/usr/bin/env python3
"""Modul B (2/2): cari BGM di bgm_index.json yang paling mirip "rasa" musik referensi (cosine CLAP) + filter BPM ±12 % + penalti 1–4 kHz.

  python 03_bgm_matcher.py --ref <id-katalog>                 top 5 untuk durasi referensi
  python 03_bgm_matcher.py --ref <id> --duration 45 --out kandidat.json
  python 03_bgm_matcher.py --ref-audio musik.mp3 --vo-heavy yes
  python 03_bgm_matcher.py --ref <id> --exclude 'lofi|corporate'   buang path yang cocok regex

Skor = cosine segmen terbaik (sepanjang --duration) − penalti kepadatan 1–4 kHz (hanya bila video penuh VO).
BPM dianggap cocok juga di 2× / 0,5× (half/double time) dan ditandai. Hasil: JSON ke stdout (dan --out).
"""
import argparse
import json
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ase_lib as L  # noqa: E402


def load_ref(args):
    if args.ref:
        cat = L.load_json(args.catalog, {"entries": []})
        e = next((x for x in cat["entries"] if x["id"] == args.ref), None)
        if not e:
            ids = ", ".join(x["id"] for x in cat["entries"][:20])
            raise SystemExit(f"id '{args.ref}' tidak ada di katalog. Ada: {ids}")
        z = np.load(pathlib.Path(args.catalog).parent / e["embedding"]["vectors"])
        return {"id": e["id"], "model": e["embedding"]["model"], "vec": z["mean"], "bpm": e["bgm"]["bpm"],
                "mid": e["bgm"]["mid_density_1k_4k"], "duration": e["duration_s"],
                "vo_heavy": bool(e["vo"]["present"] and e["vo"]["active_share"] >= 0.4)}
    import librosa
    emb = L.Embedder(args.embed)
    y = L.decode(args.ref_audio, sr=48000, mono=True)[0]
    y22 = librosa.resample(y, orig_sr=48000, target_sr=22050)
    _, vecs = emb.embed_windows(y, 48000)
    return {"id": f"audio:{pathlib.Path(args.ref_audio).name}", "model": emb.name, "vec": vecs.mean(0),
            "bpm": L.tempo(y22, 22050)[0], "mid": L.band_ratio(y22, 22050), "duration": len(y) / 48000,
            "vo_heavy": False}


def bpm_fit(ref, cand, tol):
    if not ref or not cand:
        return True, None, "n/a"
    best = min(((abs(cand - ref * m) / (ref * m), lab) for m, lab in ((1, "1x"), (2, "2x"), (0.5, "0.5x"))))
    return best[0] <= tol, round(best[0] * 100, 1), best[1]


def best_span(sims, starts, hop, win, need):
    """Contiguous windows covering `need` seconds with the highest mean similarity."""
    k = max(1, int(np.ceil(max(need - win, 0) / hop)) + 1)
    if len(sims) <= k:
        return float(sims.mean()), 0.0
    c = np.convolve(sims, np.ones(k) / k, mode="valid")
    i = int(np.argmax(c))
    return float(c[i]), float(starts[i])


def snap(t, bars):
    if not bars:
        return round(t, 3)
    return float(min(bars, key=lambda b: abs(b - t)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--ref", help="id di audio_ref_catalog.json")
    g.add_argument("--ref-audio", help="file musik/video sebagai referensi langsung")
    ap.add_argument("--catalog", default=str(L.REF_CATALOG))
    ap.add_argument("--index", default=str(L.BGM_INDEX))
    ap.add_argument("--duration", type=float, help="detik musik yang dibutuhkan (default: durasi referensi)")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--bpm-tol", type=float, default=0.12)
    ap.add_argument("--vo-heavy", choices=["auto", "yes", "no"], default="auto")
    ap.add_argument("--mid-weight", type=float, default=1.0, help="bobot penalti kelebihan kepadatan 1–4 kHz")
    ap.add_argument("--exclude", help="regex path/judul yang dibuang (mis. 'lofi|corporate')")
    ap.add_argument("--relax", action="store_true", help="tampilkan juga yang gagal BPM (ditandai bpm_ok=false)")
    ap.add_argument("--embed", choices=["auto", "clap", "feat"], default="auto", help="hanya untuk --ref-audio")
    ap.add_argument("--out")
    args = ap.parse_args()

    ref = load_ref(args)
    need = args.duration or ref["duration"]
    vo_heavy = ref["vo_heavy"] if args.vo_heavy == "auto" else args.vo_heavy == "yes"
    idx = L.load_json(args.index, None)
    if not idx or not idx["tracks"]:
        raise SystemExit("bgm_index.json kosong; jalankan 02_bgm_indexer.py dulu")
    lib = pathlib.Path(idx["library"])
    pool = [t for t in idx["tracks"] if t["embedding"]["model"] == ref["model"]]
    if not pool:
        raise SystemExit(f"tidak ada track dengan embedding {ref['model']}; index ulang dengan --embed yang sama")
    if args.exclude:
        rx = re.compile(args.exclude, re.I)
        pool = [t for t in pool if not rx.search(t["path"]) and not rx.search(t["title"])]

    mid_limit = max(ref["mid"] or 0, 0.0) + 0.03
    rows = []
    for t in pool:
        z = np.load(pathlib.Path(args.index).parent / t["embedding"]["vectors"])
        sims = L.cosine(z["windows"], ref["vec"])[:, 0]
        whole = float(L.cosine(z["mean"], ref["vec"])[0, 0])
        span_cos, start = best_span(sims, z["starts"], t["embedding"]["hop_s"], t["embedding"]["win_s"], need)
        ok, dpct, rel = bpm_fit(ref["bpm"], t["bpm"], args.bpm_tol)
        excess = max(0.0, t["mid_density_1k_4k"] - mid_limit)
        pen = args.mid_weight * excess if vo_heavy else 0.0
        start = snap(start, t["bar_starts_s"]) if start > 0 else 0.0
        loop_needed = t["duration_s"] - start < need
        rows.append({
            "track_id": t["id"],
            "title": t["title"],
            "path": str((lib / t["path"]).resolve()) if not pathlib.Path(t["path"]).is_absolute() else t["path"],
            "score": round(span_cos - pen, 4),
            "cosine_segment": round(span_cos, 4),
            "cosine_whole": round(whole, 4),
            "bpm": t["bpm"],
            "bpm_ok": ok,
            "bpm_delta_pct": dpct,
            "tempo_relation": rel,
            "key": t["key"],
            "mid_density_1k_4k": t["mid_density_1k_4k"],
            "mid_penalty": round(pen, 4),
            "best_segment": {"start": round(start, 3), "end": round(min(start + need, t["duration_s"]), 3)},
            "loop_needed": loop_needed,
            "loops": t["loops"],
            "duration_s": t["duration_s"],
        })
    passed = [r for r in rows if r["bpm_ok"]]
    pick = rows if args.relax else passed
    pick.sort(key=lambda r: -r["score"])
    out = {"reference": ref["id"], "embedding": ref["model"], "ref_bpm": ref["bpm"], "ref_mid_density": ref["mid"],
           "vo_heavy": vo_heavy, "duration_needed_s": round(need, 2), "pool": len(pool),
           "bpm_passed": len(passed), "candidates": pick[:args.top]}
    if not pick:
        out["message"] = (f"tidak ada track lolos BPM ±{args.bpm_tol:.0%} dari {ref['bpm']}; "
                          "coba --bpm-tol 0.2 atau --relax, atau tambah library")
    for i, r in enumerate(out["candidates"], 1):
        print(f"{i}. {r['score']:.3f}  {r['title'][:44]:44s} {r['bpm']:6.1f} bpm ({r['tempo_relation']}, "
              f"Δ{r['bpm_delta_pct']}%)  mid {r['mid_density_1k_4k']:.2f}  seg {r['best_segment']['start']:.1f}s"
              + ("  LOOP" if r["loop_needed"] else ""), file=sys.stderr)
    txt = json.dumps(out, indent=2, ensure_ascii=False)
    if args.out:
        pathlib.Path(args.out).write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
