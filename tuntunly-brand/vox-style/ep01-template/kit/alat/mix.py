#!/usr/bin/env python3
"""mix.py (kit Tuntunly Vox) — VO + SFX (dari cue + peta peristiwa) + musik bed -> mix.wav dan stem.

Diturunkan dari alat/mix.py Soalnya Gini ep01 (aturan sama):
- VO tidak diubah sama sekali (tidak dipercepat, tidak diturunkan; NEGATIF 9).
- SFX tanpa fade-in (transien utuh), fade-out kosinus; level relatif median ucapan VO (peta level_db);
  tiap SFX MENGALAH: skala terbesar yang menjaga puncak mix <= -1,8 dBFS di jendelanya (ruang true-peak).
- Musik: potongan tenang diulang dengan crossfade, level relatif median ucapan, fade-in 0,4 dtk dan fade-out 1,5 dtk.
- Mix akhir dipangkas linear hanya bila puncak > -1 dBFS.

  mix.py --peta kit/sfx-peta.json --cue <sfx.json> --waktu <waktu.json> --vo <vo.wav> --keluar <folder>
"""
import argparse, json, os, re, subprocess, io
import numpy as np, soundfile as sf

SR = 48000
ap = argparse.ArgumentParser()
for a in ("--peta", "--cue", "--waktu", "--vo", "--keluar"):
    ap.add_argument(a, required=True)
A = ap.parse_args()
peta = json.load(open(A.peta)); cue = json.load(open(A.cue))["cue"]; W = json.load(open(A.waktu))
akar = os.path.expanduser(peta["akar"])

def muat(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "wav", "-"], capture_output=True, check=True).stdout
    x, _ = sf.read(io.BytesIO(raw), dtype="float32")
    return x

def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x.astype("float64") ** 2)) + 1e-9)

def detik(s):
    if s.startswith("@"):
        m = re.match(r"@(\w+)([+-][\d.]+)?$", s)
        return W["t"][m.group(1)] + (float(m.group(2)) if m.group(2) else 0.0)
    return float(s)

vo = muat(A.vo)
N = int(W["durasi"] * SR)
vo = np.concatenate([vo, np.zeros(max(0, N - len(vo)), "float32")])[:N]
fr = 4800
e = np.array([rms_db(vo[i:i + fr]) for i in range(0, len(vo) - fr, fr)])
vo_med = float(np.median(e[e > -40]))

sfx = np.zeros(N, "float32"); terpasang = []
cache = {}
for t_s, jenis, objek in sorted(cue, key=lambda c: detik(c[0])):
    P = peta["peristiwa"][jenis]
    if P["file"] not in cache:
        cache[P["file"]] = muat(os.path.join(akar, P["file"]))
    x = cache[P["file"]].copy()
    a = np.abs(x); pk = a.max()
    onset = int(np.argmax(a > pk * 0.1)); puncak = int(np.argmax(a))
    jangkar = onset if P["jangkar"] == "onset" else puncak
    x = x[onset:]; jangkar -= onset  # buang sunyi awal
    x = x[: int(P["maks_dtk"] * SR) + jangkar]
    fo = min(len(x) // 2, int(0.2 * SR)); x[-fo:] *= (0.5 * (1 + np.cos(np.linspace(0, np.pi, fo)))).astype("float32")
    body = x[max(0, jangkar - int(0.05 * SR)): jangkar + int(0.3 * SR)]
    g = 10 ** ((vo_med + P["level_db"] - rms_db(body)) / 20)
    x = x * g
    i0 = int(detik(t_s) * SR) - jangkar
    if i0 < 0: x = x[-i0:]; i0 = 0
    seg = vo[i0:i0 + len(x)] + sfx[i0:i0 + len(x)]; xs = x[: len(seg)]
    lo, hi = 0.0, 1.0
    for _ in range(14):
        m = (lo + hi) / 2
        if np.abs(seg + m * xs).max() <= 10 ** (-1.8 / 20): lo = m
        else: hi = m
    sfx[i0:i0 + len(xs)] += lo * xs
    terpasang.append({"t": round(detik(t_s), 3), "jenis": jenis, "objek": objek, "file": P["file"], "skala_mengalah": round(float(lo), 2)})

mus = np.zeros(N, "float32")
M = peta.get("musik")
if M:
    m = muat(os.path.join(akar, M["file"]))[int(M["potong"][0] * SR): int(M["potong"][1] * SR)].copy()
    xf = int(M["xfade_dtk"] * SR); L = len(m)
    fi = np.sin(np.linspace(0, np.pi / 2, xf)).astype("float32"); fo = np.cos(np.linspace(0, np.pi / 2, xf)).astype("float32")
    out = np.zeros(N + L, "float32"); pos = 0
    while pos < N:
        s = m.copy()
        if pos > 0: s[:xf] *= fi
        s[-xf:] *= fo
        out[pos:pos + L] += s; pos += L - xf
    mus = out[:N]; mus *= 10 ** ((vo_med + M["level_db"] - rms_db(mus)) / 20)
    mus[: int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR)).astype("float32")
    mus[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR)).astype("float32")

# musik mengalah per jendela 20 ms: puncak vo+sfx+musik <= -1,2 dBFS tanpa menyentuh VO
w = int(0.02 * SR); lim = 10 ** (-1.8 / 20)
for i in range(0, N, w):
    base = vo[i:i + w] + sfx[i:i + w]; mm = mus[i:i + w]
    if len(mm) and np.abs(base + mm).max() > lim:
        lo, hi = 0.0, 1.0
        for _ in range(10):
            g = (lo + hi) / 2
            if np.abs(base + g * mm).max() <= lim: lo = g
            else: hi = g
        mus[i:i + w] *= lo
mix = vo + sfx + mus
pk = np.abs(mix).max(); k = 1.0
if pk > 10 ** (-1.0 / 20): k = 10 ** (-1.0 / 20) / pk; mix = mix * k
os.makedirs(A.keluar, exist_ok=True)
st = lambda x: np.stack([x, x], 1)
sf.write(os.path.join(A.keluar, "mix.wav"), st(mix), SR, subtype="PCM_24")
sf.write(os.path.join(A.keluar, "stem_vo.wav"), st(vo * k), SR, subtype="PCM_24")
sf.write(os.path.join(A.keluar, "stem_sfx.wav"), st(sfx * k), SR, subtype="PCM_24")
sf.write(os.path.join(A.keluar, "stem_music.wav"), st(mus * k), SR, subtype="PCM_24")
json.dump({"vo_median_db": round(float(vo_med), 2), "pangkas_db": round(float(-20 * np.log10(k)), 2), "cue": terpasang}, open(os.path.join(A.keluar, "cues.json"), "w"), indent=1, ensure_ascii=False)
print(f"mix: {len(terpasang)} cue, vo median {vo_med:.1f} dB, puncak akhir {20*np.log10(np.abs(mix).max()):.2f} dBFS, pangkas {-20*np.log10(k):.2f} dB")
