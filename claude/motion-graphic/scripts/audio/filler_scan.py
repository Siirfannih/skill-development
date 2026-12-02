#!/usr/bin/env python3
"""filler_scan.py: kandidat potong untuk filler yang dibuang Whisper dan diam di tengah kalimat.

Whisper cenderung membuang "eee/emm/hmm" dari transkrip, jadi rough cut tidak melihatnya. Skrip ini membaca energi di sela kata:
  filler_suara : segmen bersuara (RMS > lantai + 12 dB, >= 120 ms) di sela dua kata Whisper
  filler_kata  : kata Whisper yang berupa eee/emm/hmm/ehh/uh/um
  diam         : diam > 0,35 dtk di tengah kalimat (kata sebelumnya tidak berakhir . ? !); `potong` menyisakan 0,20 dtk
Pakai:  python3 filler_scan.py suara.wav words.json [--json out.json]     |     python3 filler_scan.py --selftest
words.json: daftar kata {word|w|text, start|s, end|e} atau segmen ber-`words`. Keluaran: JSON kandidat; yang memotong tetap
editor/agen setelah mendengar potongannya (earshot/telinga), karena tangis, tawa, dan napas bagian kalimat bisa ikut terdeteksi.
"""
import argparse, json, re, sys
import numpy as np

FILLER = re.compile(r"^(e+h*|em+|hm+|eh+|ehm+|uh+|um+|er+m*|mm+)$", re.I)
GUARD, MIN_FILLER, MARGIN_DB, DIAM_MAX, DIAM_SISA, FRAME = 0.04, 0.12, 12.0, 0.35, 0.20, 0.02


def muat_kata(path):
    d = json.load(open(path)); d = d.get("words") or d.get("segments") or d if isinstance(d, dict) else d
    out = []
    for q in d:
        for w in (q["words"] if isinstance(q, dict) and q.get("words") else [q]):
            g = lambda *k: next((w[x] for x in k if x in w), None)
            out.append({"w": str(g("word", "w", "text") or "").strip(), "s": float(g("start", "s")), "e": float(g("end", "e"))})
    return sorted(out, key=lambda x: x["s"])


def energi(x, sr):
    f = int(FRAME * sr); n = len(x) // f
    return 10 * np.log10(np.mean(np.square(x[:n * f].reshape(n, f)), axis=1) + 1e-14)


def runs(mask):
    i = 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]:
                j += 1
            yield i, j
            i = j
        else:
            i += 1


def scan(x, sr, kata):
    db = energi(x, sr)
    hidup = db[db > -90.0]
    lantai = float(np.percentile(hidup, 10)) if len(hidup) else -90.0
    ambang = lantai + MARGIN_DB
    out = []
    for k, w in enumerate(kata):
        if FILLER.match(re.sub(r"[^\w]", "", w["w"])):
            out.append({"jenis": "filler_kata", "mulai": round(w["s"], 3), "akhir": round(w["e"], 3), "kata": w["w"]})
    batas = [(0.0 if not kata else 0.0, kata[0]["s"], None, kata[0])] if kata else []
    for a, b in zip(kata, kata[1:]):
        batas.append((a["e"], b["s"], a, b))
    for s, e, a, b in batas:
        i0, i1 = int((s + GUARD) / FRAME), int((e - GUARD) / FRAME)
        if i1 - i0 < 2:
            continue
        seg = db[i0:i1]; bersuara = seg > ambang
        for r0, r1 in runs(bersuara):
            dur = (r1 - r0) * FRAME
            if dur >= MIN_FILLER:
                out.append({"jenis": "filler_suara", "mulai": round((i0 + r0) * FRAME, 3), "akhir": round((i0 + r1) * FRAME, 3),
                            "level_db": round(float(seg[r0:r1].mean()), 1), "setelah": a["w"] if a else "", "sebelum": b["w"]})
        if a and not re.search(r"[.?!…]$", a["w"]):
            for r0, r1 in runs(~bersuara):
                dur = (r1 - r0) * FRAME
                if dur > DIAM_MAX:
                    m0, m1 = (i0 + r0) * FRAME, (i0 + r1) * FRAME
                    sisa = DIAM_SISA / 2   # sisakan 0,20 dtk: 0,10 di tiap ujung
                    out.append({"jenis": "diam", "mulai": round(m0, 3), "akhir": round(m1, 3), "dur": round(dur, 2),
                                "potong": [round(m0 + sisa, 3), round(m1 - sisa, 3)], "setelah": a["w"], "sebelum": b["w"]})
    out.sort(key=lambda c: c["mulai"])
    return {"lantai_db": round(lantai, 1), "ambang_db": round(ambang, 1), "kandidat": out,
            "ringkas": {j: sum(c["jenis"] == j for c in out) for j in ("filler_kata", "filler_suara", "diam")}}


def selftest():
    sr = 16000; rng = np.random.default_rng(0); x = rng.standard_normal(6 * sr) * 10 ** (-65 / 20)
    def bunyi(t0, t1, f=180, a=0.1):
        t = np.arange(int(t0 * sr), int(t1 * sr)) / sr; x[int(t0 * sr):int(t1 * sr)] += a * np.sin(2 * np.pi * f * t)
    bunyi(0.2, 0.6); bunyi(0.7, 1.0, 220)           # kata "jadi" dan "eee" tak tercatat Whisper (filler 0,7-1,0)
    bunyi(1.2, 1.6, 200)                             # kata "kita"
    bunyi(2.5, 2.9, 190)                             # kata "mulai" setelah diam 0,9 dtk di tengah kalimat
    kata = [{"w": "jadi", "s": 0.2, "e": 0.6}, {"w": "kita", "s": 1.2, "e": 1.6}, {"w": "mulai", "s": 2.5, "e": 2.9}]
    r = scan(x, sr, kata)
    j = [c["jenis"] for c in r["kandidat"]]
    ok = "filler_suara" in j and "diam" in j
    fs = [c for c in r["kandidat"] if c["jenis"] == "filler_suara"]
    ok = ok and len(fs) == 1 and abs(fs[0]["mulai"] - 0.72) < 0.1 and abs(fs[0]["akhir"] - 0.98) < 0.1
    d = [c for c in r["kandidat"] if c["jenis"] == "diam"]
    ok = ok and len(d) >= 1 and d[-1]["potong"][1] - d[-1]["potong"][0] > 0.5
    kk = scan(x, sr, [{"w": "eee", "s": 0.7, "e": 1.0}])["kandidat"]
    ok = ok and any(c["jenis"] == "filler_kata" for c in kk)
    print(json.dumps(r["ringkas"]), "SELFTEST " + ("LULUS" if ok else "GAGAL"))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wav", nargs="?"); ap.add_argument("words", nargs="?"); ap.add_argument("--json"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not (a.wav and a.words):
        sys.exit("FAIL: beri suara.wav words.json atau --selftest")
    import soundfile as sf
    x, sr = sf.read(a.wav); x = x.mean(1) if x.ndim > 1 else x
    hasil = scan(x, sr, muat_kata(a.words))
    txt = json.dumps(hasil, ensure_ascii=False, indent=1)
    (open(a.json, "w").write(txt) if a.json else print(txt))
    print("filler_scan:", json.dumps(hasil["ringkas"]), file=sys.stderr)
