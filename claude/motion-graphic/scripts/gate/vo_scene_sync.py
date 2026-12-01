#!/usr/bin/env python3
"""Gerbang sinkronisasi durasi VO terhadap batas adegan & teks layar (anti DULUAN HILANG).

Memeriksa apakah kata VO terakhir di suatu adegan selesai sebelum adegan berakhir (`end_frame`),
dan bila `text_exit_frame` ditentukan, memastikan teks tidak hilang sebelum narator selesai
mengucapkan kata terakhir (`text_exit_frame >= word_end_frame + min_hold_frames`).

Pemakaian:
  python3 vo_scene_sync.py --words <words.json> --scenes <scene_timing.json> [--vo-start-frame 24] [--fps 30] [--hold-sec 0.0]
"""
import argparse, json, sys


def load_words(path):
    raw = json.load(open(path, encoding="utf-8"))
    if isinstance(raw, dict):
        words = raw.get("words") or raw.get("items") or []
        vo_start = raw.get("vo_start_frame")
        fps = raw.get("fps")
        return words, vo_start, fps
    return raw, None, None


def word_text(w):
    return str(w.get("word") if "word" in w else w.get("text", "")).strip()


def word_times(w):
    t0 = float(w.get("start") if "start" in w else w.get("t0", 0.0))
    t1 = float(w.get("end") if "end" in w else w.get("t1", t0))
    return t0, t1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--words", required=True)
    ap.add_argument("--scenes", required=True)
    ap.add_argument("--vo-start-frame", type=int, default=None)
    ap.add_argument("--fps", type=float, default=None)
    ap.add_argument("--hold-sec", type=float, default=0.0)
    a = ap.parse_args()

    words, w_start, w_fps = load_words(a.words)
    sc_raw = json.load(open(a.scenes, encoding="utf-8"))
    if isinstance(sc_raw, dict):
        scenes = sc_raw.get("scenes", [])
        s_start = sc_raw.get("vo_start_frame")
        s_fps = sc_raw.get("fps")
    else:
        scenes = sc_raw
        s_start, s_fps = None, None

    vo_start = a.vo_start_frame if a.vo_start_frame is not None else (s_start if s_start is not None else (w_start if w_start is not None else 0))
    fps = a.fps if a.fps is not None else (s_fps if s_fps is not None else (w_fps if w_fps is not None else 30.0))
    min_hold_f = a.hold_sec * fps

    fails = []
    for sc in scenes:
        sid = sc.get("id", "?")
        sf = float(sc["start_frame"])
        ef = float(sc["end_frame"])
        if "last_word_index" in sc and sc["last_word_index"] is not None:
            idx = int(sc["last_word_index"])
            w = words[idx]
        else:
            target = str(sc.get("last_word", "")).strip().lower()
            cands = []
            for i, w in enumerate(words):
                t0, t1 = word_times(w)
                f0 = vo_start + t0 * fps
                if f0 >= sf - 15 and f0 <= ef + 60:
                    if not target or target in word_text(w).lower():
                        cands.append((i, w))
            if not cands:
                fails.append(f"{sid}: kata target '{target or '?'}' tidak ditemukan di sekitar [{sf:.0f}..{ef:.0f}]")
                continue
            idx, w = cands[-1]
        _, t1 = word_times(w)
        w_end_f = vo_start + t1 * fps
        w_txt = word_text(w)

        if ef + 1e-6 < w_end_f:
            fails.append(f"{sid}: adegan berakhir f{ef:.1f} sebelum kata '{w_txt}' selesai f{w_end_f:.1f} (kurang {w_end_f - ef:.1f} f)")

        if sc.get("text_exit_frame") is not None:
            tx = float(sc["text_exit_frame"])
            need = w_end_f + min_hold_f
            if tx + 1e-6 < need:
                fails.append(
                    f"{sid}: teks '{sc.get('label', sid)}' keluar f{tx:.1f} sebelum kata '{w_txt}' selesai f{w_end_f:.1f}"
                    + (f" + hold {min_hold_f:.1f} f" if min_hold_f > 0 else "")
                    + f" (kurang {need - tx:.1f} f / {(need - tx)/fps:.2f} dtk)"
                )
            else:
                print(f"PASS {sid}: teks keluar f{tx:.1f} >= akhir '{w_txt}' f{w_end_f:.1f} (+{tx - w_end_f:.1f} f)")
        else:
            if ef >= w_end_f:
                print(f"PASS {sid}: adegan f{ef:.1f} >= akhir '{w_txt}' f{w_end_f:.1f}")

    if fails:
        for msg in fails:
            print("FAIL vo_scene_sync:", msg)
        sys.exit(1)
    print(f"GERBANG vo_scene_sync: LULUS ({len(scenes)} adegan)")
    sys.exit(0)


if __name__ == "__main__":
    main()
