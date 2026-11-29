#!/usr/bin/env python3
"""buat_grain.py — satu tile tekstur kertas (seamless, grayscale) untuk Grain.tsx.
Noise berfilter FFT otomatis periodik (tanpa sambungan). Lapisan: belang besar (serat kertas basah),
butir halus, serat memanjang. Nilai putih = tidak mengubah apa pun di blend multiply.
  python3 buat_grain.py <keluar.png> [ukuran=768] [biji=7]
"""
import sys
import numpy as np
from PIL import Image

out = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 768; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
rng = np.random.default_rng(seed)
fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]

def pita(lo, hi, aniso=1.0):
    r = np.sqrt((fx * aniso) ** 2 + fy ** 2)
    m = np.exp(-((r - (lo + hi) / 2) / ((hi - lo) / 2 + 1e-9)) ** 2)
    x = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * m))
    return (x - x.mean()) / (x.std() + 1e-9)

belang = pita(0.002, 0.02)          # mottling lebar
butir = pita(0.25, 0.5)             # butir halus
serat = pita(0.02, 0.12, aniso=6.0) # serat memanjang horizontal
v = 0.45 * belang + 0.35 * butir + 0.30 * serat
v = (v - v.min()) / (v.max() - v.min())
img = 255 - (v ** 1.6) * 120       # 135..255: gelap paling dalam ~47 %, sebagian besar dekat putih
Image.fromarray(img.astype(np.uint8), "L").save(out, optimize=True)
print(out, N, "mean", round(float(img.mean()), 1))
