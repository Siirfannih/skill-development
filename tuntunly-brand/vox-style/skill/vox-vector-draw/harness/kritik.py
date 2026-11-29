"""kritik.py (r10): the self-critique sheet. Scene (whole) | 2-3 visual anchors | 100 % crops of every hand and prop.
Usage: python3 harness/kritik.py <scene.png> <check.json> <outdir>    (render.mjs --kritik calls it for you)
check.json = the --check report (crops = hand/prop boxes in px). Writes:
  <outdir>/<name>.png        anchors from anchors/own/ (our own drawings: committable)
  <outdir>/local/<name>.png  anchors from anchors/local/ (reference-video frames from harness/anchors.sh: NEVER commit)
Then write the three worst defects (prop, hand, composition) in KRITIK.md, fix, re-render once (SKILL.md §12)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SH = 1400  # sheet height
BG, INK, MUTE = (226, 221, 214), (40, 36, 39), (120, 112, 106)


def font(size, bold=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def anchors(kind):
    d = os.path.join(ROOT, "anchors", kind)
    if not os.path.isdir(d):
        return []
    fs = sorted(f for f in os.listdir(d) if f.lower().endswith((".png", ".jpg")))
    full = [f for f in fs if "hand" not in f and "prop" not in f][:2]
    close = [f for f in fs if "hand" in f or "prop" in f][:1]
    return [os.path.join(d, f) for f in (full + close)][:3]


def build(scene_p, rep, anchor_files, out_p):
    scene = Image.open(scene_p).convert("RGB")
    W, H = scene.size
    s = SH / H
    left = scene.resize((int(W * s), SH))
    # anchors column
    AW = 560
    col = Image.new("RGB", (AW, SH), BG)
    y = 0
    each = (SH - 20 * max(0, len(anchor_files) - 1)) // max(1, len(anchor_files))
    for f in anchor_files:
        im = Image.open(f).convert("RGB")
        im.thumbnail((AW, each))
        col.paste(im, (0, y))
        ImageDraw.Draw(col).text((8, y + 6), "jangkar: " + os.path.basename(f), fill=INK, font=font(16, True))
        y += im.height + 20
    if not anchor_files:
        ImageDraw.Draw(col).text((10, 10), "tidak ada jangkar (jalankan harness/anchors.sh)", fill=INK, font=font(18))
    # crops at 100 %
    CW = 900
    crops = rep.get("crops", [])
    hands = [c for c in crops if c["kind"] == "hand"]
    # props nearest to a hand first (the held ones), at most 2 per prop name (a shelf of identical packs is one question)
    def gap(c):
        cx, cy = (c["box"][0] + c["box"][2]) / 2, (c["box"][1] + c["box"][3]) / 2
        return min([abs(cx - (h["box"][0] + h["box"][2]) / 2) + abs(cy - (h["box"][1] + h["box"][3]) / 2) for h in hands] or [0])
    seen, props = {}, []
    for c in sorted((c for c in crops if c["kind"] == "prop" and c["label"] not in ("Rope", "Stream")), key=gap):
        seen[c["label"]] = seen.get(c["label"], 0) + 1
        if seen[c["label"]] <= 2:
            props.append(c)
    tiles = []
    for c in hands[:6] + props[:6]:
        x0, y0, x1, y1 = c["box"]
        pad = 46 if c["kind"] == "hand" else 20
        box = (max(0, int(x0 - pad)), max(0, int(y0 - pad)), min(W, int(x1 + pad)), min(H, int(y1 + pad)))
        if box[2] - box[0] < 8 or box[3] - box[1] < 8:
            continue
        im = scene.crop(box)
        k = 1.0
        if im.width > 430 or im.height > 330:
            k = min(430 / im.width, 330 / im.height)
            im = im.resize((int(im.width * k), int(im.height * k)))
        tiles.append((c, im, k))
    right = Image.new("RGB", (CW, SH), BG)
    dr = ImageDraw.Draw(right)
    x = y = 0
    rowh = 0
    for c, im, k in tiles:
        if x + im.width > CW:
            x, y = 0, y + rowh + 34
            rowh = 0
        if y + im.height + 30 > SH - 260:
            break
        right.paste(im, (x, y + 24))
        dr.text((x, y + 2), f"{c['label']}  {'100 %' if k == 1 else f'x{k:.2f}'}", fill=INK, font=font(15, True))
        x += im.width + 14
        rowh = max(rowh, im.height + 24)
    # the three questions (answers go in KRITIK.md)
    qy = SH - 240
    dr.rectangle((0, qy, CW, SH), fill=(246, 242, 228))
    lines = [
        "Tulis 3 cacat terparah (KRITIK.md), lalu perbaiki dan render ulang SEKALI:",
        "1 PROP   terbaca dari siluet? ukuran vs tangan (lembar kerja §4.2)? miring sendiri?",
        "2 TANGAN jari menutup gagang/tali/tepi? tangan bebas istirahat di permukaan, bukan lemas?",
        "3 KOMPOSISI satu fokus, wajah+tangan+hero di pita fokus, beda nilai latar vs tokoh?",
        f"cek: {'GAGAL ' + '; '.join(rep.get('fails', [])) if rep.get('fails') else 'LULUS'}",
    ]
    for i, l in enumerate(lines):
        dr.text((14, qy + 14 + i * 42), l, fill=INK if i else (180, 60, 30), font=font(17, i == 0))
    sheet = Image.new("RGB", (left.width + AW + CW + 40, SH), BG)
    sheet.paste(left, (0, 0))
    sheet.paste(col, (left.width + 20, 0))
    sheet.paste(right, (left.width + AW + 40, 0))
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    sheet.save(out_p, optimize=True)
    return out_p


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    scene_p, rep_p, outdir = sys.argv[1:4]
    rep = json.load(open(rep_p))
    name = os.path.splitext(os.path.basename(scene_p))[0]
    print("  kritik:", build(scene_p, rep, anchors("own"), os.path.join(outdir, name + ".png")))
    loc = anchors("local")
    if loc:
        print("  kritik (lokal, jangan commit):", build(scene_p, rep, loc, os.path.join(outdir, "local", name + ".png")))


if __name__ == "__main__":
    main()
