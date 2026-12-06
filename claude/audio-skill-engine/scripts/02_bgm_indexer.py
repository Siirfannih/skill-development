#!/usr/bin/env python3
"""Modul B (1/2): index sekali jalan untuk library BGM -> bgm_index.json (BPM, key, energi, kepadatan 1–4 kHz, titik potong/loop, vektor CLAP).

  python 02_bgm_indexer.py                          index data/bgm_library (inkremental: file yang tidak berubah dilewati)
  python 02_bgm_indexer.py --library ~/musik/epidemic   library di tempat lain (boleh juga symlink ke data/bgm_library)
  python 02_bgm_indexer.py --force                  index ulang semua
  python 02_bgm_indexer.py --prune                  buang entri yang file-nya sudah hilang

Vektor per jendela 10 dtk (hop 5 dtk) disimpan di catalogs/vectors/bgm/<id>.npz supaya matcher bisa memilih segmen terbaik.
"""
import argparse
import datetime as dt
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ase_lib as L  # noqa: E402

SR = 48000


def bars_and_loops(y, sr, beats_s):
    """Bar starts (every 4 beats) and the 3 most self-similar loop spans of 4/8/16 bars."""
    import librosa
    if len(beats_s) < 8:
        return [], []
    bars = beats_s[::4]
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=512)
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    fr = librosa.time_to_frames(bars, sr=sr, hop_length=512)
    feats = []
    for i in range(len(fr)):
        a, b = fr[i], fr[i + 1] if i + 1 < len(fr) else chroma.shape[1]
        if b <= a:
            b = a + 1
        feats.append(np.concatenate([chroma[:, a:b].mean(1), [rms[a:b].mean() * 10]]))
    feats = np.array(feats)
    loops = []
    for span in (4, 8, 16):
        for i in range(len(bars) - span - 1):
            j = i + span
            s = float(L.cosine(feats[i], feats[j])[0, 0])
            loops.append({"start": round(float(bars[i]), 3), "end": round(float(bars[j]), 3), "bars": span,
                          "similarity": round(s, 3)})
    loops.sort(key=lambda d: (-d["similarity"], -d["bars"]))
    picked = []
    for lp in loops:
        if all(abs(lp["start"] - p["start"]) > 2 for p in picked):
            picked.append(lp)
        if len(picked) == 3:
            break
    return [round(float(b), 3) for b in bars[:400]], picked


def index_track(path, lib, emb, vec_dir):
    import librosa
    y48 = L.decode(path, sr=SR, mono=True)[0]
    if len(y48) < SR * 2:
        raise ValueError("terlalu pendek (< 2 dtk)")
    y = librosa.resample(y48, orig_sr=SR, target_sr=22050)
    bpm, beats = L.tempo(y, 22050)
    key, kconf = L.estimate_key(y, 22050)
    cen = L.centroid(y, 22050)
    t, curve = L.rms_curve(y48[None], SR, 1.0)
    bars, loops = bars_and_loops(y, 22050, beats)
    tid = L.file_id(path)
    starts, vecs = emb.embed_windows(y48, SR, win_s=10.0, hop_s=5.0)
    rel = f"vectors/bgm/{tid}.npz"
    np.savez_compressed(vec_dir.parent.parent / rel, mean=vecs.mean(0), windows=vecs, starts=np.array(starts))
    st = path.stat()
    return {
        "id": tid,
        "path": L.rel_or_abs(path, lib),
        "title": path.stem,
        "size": st.st_size,
        "mtime": int(st.st_mtime),
        "duration_s": round(len(y48) / SR, 2),
        "bpm": bpm,
        "key": key,
        "key_confidence": kconf,
        "centroid_hz": cen,
        "mid_density_1k_4k": round(L.band_ratio(y, 22050), 3),
        "lufs": round(L.lufs(y48[None], SR), 1),
        "energy_profile_db": [round(float(v), 1) for v in curve],
        "segments": L.segments_by_energy(t, curve, min_len_s=4.0),
        "bar_starts_s": bars,
        "loops": loops,
        "embedding": {"model": emb.name, "vectors": rel, "windows": len(starts), "hop_s": 5.0, "win_s": 10.0},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--library", default=str(L.DATA / "bgm_library"))
    ap.add_argument("--index", default=str(L.BGM_INDEX))
    ap.add_argument("--embed", choices=["auto", "clap", "feat"], default="auto")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--prune", action="store_true")
    args = ap.parse_args()

    lib = pathlib.Path(args.library).expanduser().resolve()
    files = sorted(f for f in lib.rglob("*") if f.is_file() and f.suffix.lower() in L.AUDIO_EXT)
    idx_path = pathlib.Path(args.index)
    vec_dir = idx_path.parent / "vectors" / "bgm"
    vec_dir.mkdir(parents=True, exist_ok=True)
    idx = L.load_json(idx_path, {"version": 1, "library": str(lib), "tracks": []})
    if idx.get("library") != str(lib) and idx["tracks"]:
        print(f"PERINGATAN: index sebelumnya untuk {idx.get('library')}; path relatif kini terhadap {lib}")
    idx["library"] = str(lib)
    by_path = {t["path"]: t for t in idx["tracks"]}
    emb = L.Embedder(args.embed)
    print(f"embedding: {emb.name} · {len(files)} file di {lib}")

    done = skipped = failed = 0
    for f in files:
        rel = L.rel_or_abs(f, lib)
        old = by_path.get(rel)
        st = f.stat()
        if (old and not args.force and old["size"] == st.st_size and old["mtime"] == int(st.st_mtime)
                and old["embedding"]["model"] == emb.name):
            skipped += 1
            continue
        try:
            by_path[rel] = index_track(f, lib, emb, vec_dir)
            done += 1
            t = by_path[rel]
            print(f"  {t['title'][:50]:50s} {t['bpm']:6.1f} bpm  {t['key']:9s} mid {t['mid_density_1k_4k']:.2f}", flush=True)
        except Exception as e:
            failed += 1
            print(f"  GAGAL {rel}: {e}")
        if done and done % 10 == 0:
            idx["tracks"] = sorted(by_path.values(), key=lambda x: x["path"])
            L.save_json(idx_path, idx)

    if args.prune:
        gone = [p for p in by_path if not (lib / p).exists()]
        for p in gone:
            by_path.pop(p)
        print(f"prune: {len(gone)} entri dibuang")
    idx["tracks"] = sorted(by_path.values(), key=lambda x: x["path"])
    idx["updated"] = dt.datetime.now().isoformat(timespec="seconds")
    L.save_json(idx_path, idx)
    print(json.dumps({"index": str(idx_path), "tracks": len(idx["tracks"]), "new": done, "skipped": skipped,
                      "failed": failed}))


if __name__ == "__main__":
    main()
