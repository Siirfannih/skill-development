#!/usr/bin/env python3
"""Cek teknis komposisi vertikal: pita horizontal terpanjang yang hanya berisi latar polos.
Usage: python3 harness/kosong.py frame.png [--text-zone 380] [--max 0.22]
Baris dianggap kosong bila >= 75 % pikselnya dalam toleransi 22 dari warna modus baris itu (grain ditoleransi).
Pita kosong yang dimulai di y=0 boleh sampai --text-zone px (ruang caption). Gagal bila pita lain > --max x tinggi frame."""
import sys
from PIL import Image

def main():
    a = sys.argv[1:]
    path = a[0]
    tz = int(a[a.index("--text-zone") + 1]) if "--text-zone" in a else 380
    mx = float(a[a.index("--max") + 1]) if "--max" in a else 0.22
    im = Image.open(path).convert("RGB")
    w, h = im.size
    small = im.resize((w // 4, h // 4))
    sw, sh = small.size
    px = small.load()
    empty = []
    for y in range(sh):
        row = [px[x, y] for x in range(sw)]
        mode = max(set(row), key=row.count) if False else sorted(row)[len(row) // 2]
        near = sum(1 for c in row if max(abs(c[i] - mode[i]) for i in range(3)) <= 22)
        empty.append(near / sw >= 0.75)
    runs, start = [], None
    for y, e in enumerate(empty + [False]):
        if e and start is None: start = y
        if not e and start is not None: runs.append((start * 4, y * 4)); start = None
    bad = []
    for s, e in runs:
        allowed = tz if s == 0 else 0
        if (e - s) - allowed > mx * h: bad.append((s, e))
    longest = max(runs, key=lambda r: r[1] - r[0], default=(0, 0))
    print(f"{path}: pita kosong terpanjang y={longest[0]}-{longest[1]} ({(longest[1]-longest[0])/h:.0%} tinggi); zona teks atas {tz}px")
    print("LULUS" if not bad else f"GAGAL: pita kosong {bad}")
    sys.exit(1 if bad else 0)

main()
