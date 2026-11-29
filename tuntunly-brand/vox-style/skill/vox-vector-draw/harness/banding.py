"""banding.py: put reference crops and our sheet side by side for critique.
Usage: python harness/banding.py <sheet.png> <out.png> <ref1.png[:x,y,w,h]> [<ref2...>] [--zoom x,y,w,h]
Reference crops are third-party: banding.png stays local (gitignored), never committed."""
import sys
from PIL import Image

def crop(arg):
    if ":" in arg:
        p, box = arg.rsplit(":", 1)
        x, y, w, h = map(int, box.split(","))
        return Image.open(p).convert("RGB").crop((x, y, x + w, y + h))
    return Image.open(arg).convert("RGB")

args = [a for a in sys.argv[1:]]
zoom = None
if "--zoom" in args:
    i = args.index("--zoom"); zoom = tuple(map(int, args[i + 1].split(","))); del args[i:i + 2]
sheet_p, out_p, refs = args[0], args[1], args[2:]
H = 640
row = [c.resize((int(c.width * H / c.height), H)) for c in map(crop, refs)]
sheet = Image.open(sheet_p).convert("RGB")
if zoom:
    x, y, w, h = zoom
    z = sheet.crop((x, y, x + w, y + h))
    row.append(z.resize((int(z.width * H / z.height), H)))
W = max(sum(r.width for r in row) + 16 * (len(row) - 1), 2160)
sh = sheet.resize((W, int(sheet.height * W / sheet.width)))
img = Image.new("RGB", (W, H + 24 + sh.height), (40, 36, 39))
x = 0
for r in row:
    img.paste(r, (x, 0)); x += r.width + 16
img.paste(sh, (0, H + 24))
img.thumbnail((2160, 4000))
img.save(out_p, optimize=True)
print("wrote", out_p, img.size)
