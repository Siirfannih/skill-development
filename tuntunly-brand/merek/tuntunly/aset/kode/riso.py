"""Tuntunly carousel concept: two-ink print system with the paper mascot. 1080x1350 slides."""
import math
from hero import egg, brow, mouth, CHAR, WHITE

PAPER = "#E8E3DA"   # warm paper ground
INK1 = "#2747FF"    # cobalt: type + second figure
INK2 = "#FF5A1F"    # orange: mascot ink
GREY = "#B7B1A7"    # neutral for 'many' things
FLAP = "#F6F1E7"   # back of the paper (cream) on the folded corner
LINE = PAPER        # detail lines inside a figure are drawn in paper colour

def tube(d, w, c):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def eyes(cx, cy, s=1.0, gx=0.4, gy=-0.2, gap=86, look="open"):
    out = ""
    for dx in (-gap / 2, gap / 2):
        x = cx + dx
        if look == "happy":
            out += (f'<path d="M{x-30*s} {cy+8*s} Q{x} {cy-30*s} {x+30*s} {cy+8*s}" fill="none" stroke="{CHAR}" '
                    f'stroke-width="{13*s}" stroke-linecap="round"/>')
            continue
        out += egg(x, cy, 30 * s, 38 * s, WHITE)
        px, py = x + gx * 12 * s, cy + gy * 16 * s
        out += egg(px, py, 15 * s, 16 * s, CHAR) + egg(px + 5 * s, py - 6 * s, 4.6 * s, 5 * s, WHITE)
    return out

def sheet_body(x, y, w, h, c, curl=True, cut=False):
    """Soft paper sheet, top-left at (x,y). Optional curled top-right corner, or a torn-out corner (cut)."""
    k = min(w, h) * 0.3   # corner size
    if cut:   # top-right corner torn off along a zigzag
        top = (f"M{x+18} {y+6} C{x+w*0.3} {y} {x+w*0.5} {y-2} {x+w-k} {y-2} "
               f"L{x+w-k*0.8} {y+k*0.22} L{x+w-k*0.55} {y+k*0.12} L{x+w-k*0.4} {y+k*0.42} L{x+w-k*0.18} {y+k*0.34} "
               f"L{x+w-k*0.12} {y+k*0.7} L{x+w+2} {y+k} ")
    elif curl:
        # body edge = the fold line (same curve as the flap's closing edge), so no sliver or seam (vibedesign ILS-04)
        top = f"M{x+18} {y+6} C{x+w*0.3} {y} {x+w*0.5} {y-2} {x+w-k} {y-2} C{x+w-k*0.6} {y+k*0.4} {x+w-k*0.3} {y+k*0.7} {x+w+2} {y+k} "
    else:
        top = f"M{x+18} {y+6} C{x+w*0.35} {y} {x+w*0.7} {y-2} {x+w-14} {y+2} C{x+w-2} {y+6} {x+w+2} {y+14} {x+w+2} {y+30} "
    d = (top + f"C{x+w+6} {y+h*0.45} {x+w+10} {y+h*0.8} {x+w+6} {y+h} L{x-4} {y+h} "
         f"C{x-8} {y+h*0.7} {x-6} {y+h*0.35} {x} {y+24} C{x} {y+12} {x+6} {y+7} {x+18} {y+6} Z")
    out = f'<path d="{d}" fill="{c}"/>'
    if curl and not cut:
        flap = (f"M{x+w-k} {y-2} C{x+w-k*0.82} {y+k*0.55} {x+w-k*0.4} {y+k*0.92} {x+w+2} {y+k} "
                f"C{x+w-k*0.3} {y+k*0.7} {x+w-k*0.6} {y+k*0.4} {x+w-k} {y-2} Z")
        out += f'<path d="{flap}" fill="{FLAP}" stroke="{FLAP}" stroke-width="2"/>'  # back of the paper, folded over the body
        out += f'<path d="M{x+w-k} {y-2} C{x+w-k*0.82} {y+k*0.55} {x+w-k*0.4} {y+k*0.92} {x+w+2} {y+k}" fill="none" stroke="{c}" stroke-width="5"/>'
    return out

def crumple(cx, cy, r, c, creases=PAPER, seed=0, lw=None):
    pts = []
    n = 13
    for i in range(n):
        a = i / n * 2 * math.pi + seed
        rr = r * (0.82 + 0.18 * ((i * 7 + seed * 3) % 5) / 4)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts) + " Z"
    lw = lw or max(2, r * 0.07)
    import random
    rnd = random.Random(int(seed * 1000))
    cr = ""
    for _ in range(3):
        a0 = rnd.uniform(0, 2 * math.pi)
        p = [(cx + r * 0.85 * math.cos(a0), cy + r * 0.85 * math.sin(a0))]
        for _ in range(2):
            p.append((cx + rnd.uniform(-0.45, 0.45) * r, cy + rnd.uniform(-0.45, 0.45) * r))
        cr += tube("M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in p), lw, creases)
    return f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width="{r*0.18:.1f}" stroke-linejoin="round"/>' + cr

def svg(inner, w=1080, h=1350, label=""):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" {aria} style="position: absolute; left: 0; top: 0">{inner}</svg>'
