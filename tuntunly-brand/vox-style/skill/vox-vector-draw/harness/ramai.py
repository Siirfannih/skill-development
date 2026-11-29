#!/usr/bin/env python3
"""ramai.py (r9): is the background around the figure busier than the figure? (hierarchy check, SKILL.md §10.2)
Usage: python3 harness/ramai.py frame.png x0,y0,x1,y1 [x0,y0,x1,y1 ...] [--max 0.8]
Boxes = figure bounding boxes (render.mjs --check passes them). Busy = share of edge pixels (|ΔL| > 14 on a 3× downsampled
image, so paper grain does not count). Halo = the union box grown by 25 % of its height, minus the box itself.
BUSY (fail) when halo density > --max × figure density; also warns when the halo is more saturated than the figure."""
import sys, colorsys
from PIL import Image

def main():
    a = sys.argv[1:]
    mx = float(a[a.index("--max") + 1]) if "--max" in a else 0.8
    if "--max" in a: i = a.index("--max"); del a[i:i + 2]
    path, boxes = a[0], [tuple(map(float, b.split(","))) for b in a[1:]]
    if not boxes: print("ramai: tidak ada tokoh"); return 0
    im = Image.open(path).convert("RGB"); W, H = im.size; D = 3
    sm = im.resize((W // D, H // D), Image.BOX); px = sm.load(); w, h = sm.size
    L = [[sum(px[x, y]) / 3 for x in range(w)] for y in range(h)]
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes); x1 = max(b[2] for b in boxes); y1 = max(b[3] for b in boxes)
    g = 0.25 * (y1 - y0)
    X0, Y0, X1, Y1 = max(0, x0 - g), max(0, y0 - g), min(W, x1 + g), min(H, y1 + g)
    inside = lambda x, y: any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes)
    st = {"fig": [0, 0, 0.0], "halo": [0, 0, 0.0]}
    for yy in range(int(Y0 // D), min(h - 1, int(Y1 // D))):
        for xx in range(int(X0 // D), min(w - 1, int(X1 // D))):
            k = "fig" if inside(xx * D, yy * D) else "halo"
            e = max(abs(L[yy][xx + 1] - L[yy][xx]), abs(L[yy + 1][xx] - L[yy][xx])) > 14
            r, gg, b = (c / 255 for c in px[xx, yy])
            s = st[k]; s[0] += 1; s[1] += e; s[2] += colorsys.rgb_to_hls(r, gg, b)[2] if False else (max(r, gg, b) - min(r, gg, b))
    f, hl = st["fig"], st["halo"]
    if not f[0] or not hl[0]: print("ramai: area kosong"); return 0
    df, dh = f[1] / f[0], hl[1] / hl[0]; cf, ch = f[2] / f[0], hl[2] / hl[0]
    ratio = dh / df if df else 9
    print(f"  RAMAI {path.rsplit('/',1)[-1]}: tepi latar {dh:.3f} / tokoh {df:.3f} = {ratio:.2f} (maks {mx}); kroma latar {ch:.2f} / tokoh {cf:.2f}")
    if ch > cf: print("  peringatan: latar di sekitar tokoh lebih jenuh dari tokoh (turunkan saturasi/nilai latar)")
    if ratio > mx: print("  GAGAL: BUSY latar di sekitar tokoh lebih ramai dari tokoh"); return 1
    return 0

sys.exit(main())
