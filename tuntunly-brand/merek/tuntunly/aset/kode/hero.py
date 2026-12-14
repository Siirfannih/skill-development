"""Tuntunly v3 hero mascot: a living chunky 'T'. Crossbar = head/arms, stem = body, foot kicks right.
All silhouettes are thick bezier strokes (solid, no thin outlines). Face sits at the crossbar/stem junction."""
OFF = "#F6F1E7"; CHAR = "#17161C"; COBALT = "#2747FF"; ORANGE = "#FF5A1F"; LIME = "#C8F53C"; WHITE = "#FFFFFF"

def tube(pts, w, c):
    (x0, y0), (a, b), (cc, d), (x1, y1) = pts
    return (f'<path d="M{x0} {y0} C{a} {b} {cc} {d} {x1} {y1}" fill="none" stroke="{c}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

def egg(cx, cy, rx, ry, c, rot=0):
    return (f'<path d="M{cx} {cy-ry} C{cx+rx*1.12} {cy-ry} {cx+rx} {cy+ry} {cx} {cy+ry} '
            f'C{cx-rx} {cy+ry} {cx-rx*1.12} {cy-ry} {cx} {cy-ry} Z" fill="{c}" transform="rotate({rot} {cx} {cy})"/>')

RING = {"on": False}
def eye(cx, cy, gx=0.3, gy=-0.3, rx=25, ry=31, pr=13, lid=0.0, rot=0):
    out = egg(cx, cy, rx, ry, WHITE, rot)
    if RING["on"]:
        out = out.replace('fill="#FFFFFF"', 'fill="#FFFFFF" stroke="#17161C" stroke-width="6"', 1)
    px, py = cx + gx * (rx - pr - 3), cy + gy * (ry - pr - 3)
    out += egg(px, py, pr * 0.95, pr, CHAR) + egg(px + pr * 0.38, py - pr * 0.42, pr * 0.3, pr * 0.32, WHITE)
    if lid:  # top lid: body-coloured cap covering part of the eye (squint / smug)
        out += (f'<path d="M{cx-rx-4} {cy-ry-6} H{cx+rx+4} V{cy-ry+lid*2*ry} '
                f'Q{cx} {cy-ry+lid*2*ry+8} {cx-rx-4} {cy-ry+lid*2*ry} Z" fill="{{BODY}}"/>')
    return out

def brow(x0, y0, x1, y1, bend=0, w=11):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - bend
    return (f'<path d="M{x0} {y0} Q{mx} {my} {x1} {y1}" fill="none" stroke="{CHAR}" stroke-width="{w}" '
            f'stroke-linecap="round"/>')

def mouth(kind, x, y, s=1.0):
    if kind == "smirk":
        return (f'<path d="M{x-22*s} {y} C{x-10*s} {y+14*s} {x+12*s} {y+12*s} {x+26*s} {y-10*s}" fill="none" '
                f'stroke="{CHAR}" stroke-width="{10*s}" stroke-linecap="round"/>')
    if kind == "grin":
        return (f'<path d="M{x-30*s} {y-4*s} C{x-26*s} {y+34*s} {x+26*s} {y+34*s} {x+30*s} {y-6*s} '
                f'C{x+10*s} {y+2*s} {x-10*s} {y+2*s} {x-30*s} {y-4*s} Z" fill="{CHAR}"/>'
                f'<path d="M{x-12*s} {y+20*s} C{x-6*s} {y+11*s} {x+10*s} {y+11*s} {x+15*s} {y+19*s} '
                f'C{x+6*s} {y+27*s} {x-6*s} {y+27*s} {x-12*s} {y+20*s} Z" fill="{ORANGE}"/>')
    if kind == "o":
        return egg(x, y + 12 * s, 13 * s, 17 * s, CHAR)
    if kind == "wobble":
        return (f'<path d="M{x-20*s} {y+8*s} q{7*s} {-10*s} {14*s} 0 q{7*s} {10*s} {14*s} 0 q{5*s} {-8*s} {10*s} {-2*s}" '
                f'fill="none" stroke="{CHAR}" stroke-width="{9*s}" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "frown":
        return (f'<path d="M{x-18*s} {y+14*s} C{x-8*s} {y} {x+8*s} {y} {x+18*s} {y+14*s}" fill="none" '
                f'stroke="{CHAR}" stroke-width="{10*s}" stroke-linecap="round"/>')
    if kind == "tongue":
        return (f'<path d="M{x-24*s} {y} C{x-10*s} {y+16*s} {x+12*s} {y+14*s} {x+24*s} {y-4*s}" fill="none" '
                f'stroke="{CHAR}" stroke-width="{10*s}" stroke-linecap="round"/>'
                f'<path d="M{x+2*s} {y+9*s} C{x+4*s} {y+30*s} {x+22*s} {y+28*s} {x+18*s} {y+5*s} Z" fill="{ORANGE}"/>')
    return ""

def blush(x, y):
    return egg(x, y, 13, 7, "#FF8A6B")

def hero(cross, stem, foot=None, face="", body=COBALT, vb="0 0 320 360", w=320, h=360,
         label="", shadow=None, under="", over="", cw=92, sw=96, fw=62, style="", fs=1.0, fc=(160, 120)):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    sh = ""
    if shadow:
        sx, sy, srx = shadow
        sh = f'<path d="M{sx-srx} {sy} C{sx-srx} {sy-12} {sx+srx} {sy-12} {sx+srx} {sy} C{sx+srx} {sy+12} {sx-srx} {sy+12} {sx-srx} {sy} Z" fill="#00000018"/>'
    parts = sh + under + tube(stem, sw, body) + (tube(foot, fw, body) if foot else "") + tube(cross, cw, body)
    return (f'<svg width="{w}" height="{h}" viewBox="{vb}" {aria} style="overflow: visible; {style}">'
            f'{parts}<g transform="translate({fc[0]} {fc[1]}) scale({fs}) translate({-fc[0]} {-fc[1]})">{face.replace("{BODY}", body)}</g>{over}</svg>')

# ---------------- poses ----------------
def pose(name, body=COBALT, w=220, h=None, label=None, **kw):
    h = h or int(w * 360 / 320)
    P = POSES[name]
    return hero(P["cross"], P["stem"], P.get("foot"), P["face"], body, w=w, h=h,
                label=label or f"Maskot T Tuntunly: {name}", shadow=P.get("shadow"), cw=P.get("cw", 108),
                sw=P.get("sw", 104), fw=P.get("fw", 62), over=P.get("over", ""), under=P.get("under", ""),
                fs=P.get("fs", 1.32), fc=P.get("fc", (160, 120)), **kw)

POSES = {
 # default: confident, a little cheeky. crossbar tilted, right end lifted, foot kicks right
 "siap": dict(
   cross=[(62, 118), (110, 92), (200, 72), (262, 62)],
   stem=[(160, 120), (166, 190), (170, 240), (166, 282)], foot=[(166, 300), (190, 306), (218, 304), (236, 296)],
   shadow=(184, 334, 92), fc=(162, 118),
   face=eye(132, 112, 0.45, -0.15) + eye(192, 104, 0.45, -0.15) + brow(110, 70, 150, 72, 6) + brow(172, 60, 214, 54, 12)
        + mouth("smirk", 170, 166)),
 "semangat": dict(  # stretch tall, arms up in a V
   cross=[(56, 40), (96, 92), (220, 92), (264, 36)],
   stem=[(160, 104), (160, 180), (162, 250), (160, 296)], foot=[(160, 310), (182, 318), (210, 316), (226, 306)],
   sw=96, shadow=(176, 344, 80), fc=(160, 110),
   face=eye(128, 100, 0, -0.5, 27, 34) + eye(192, 100, 0, -0.5, 27, 34) + brow(104, 50, 150, 46, 10) + brow(170, 46, 216, 50, 10)
        + mouth("grin", 160, 160)),
 "usil": dict(  # leaning, one arm to chin, smug squint
   cross=[(76, 168), (64, 128), (150, 96), (268, 108)],
   stem=[(176, 118), (168, 190), (150, 250), (132, 290)], foot=[(132, 306), (156, 314), (186, 312), (202, 300)],
   shadow=(160, 336, 88), fc=(180, 124),
   face=eye(150, 120, 0.5, 0.1, lid=0.42) + eye(212, 114, 0.5, 0.1) + brow(124, 86, 170, 90, -2) + brow(190, 70, 236, 62, 14)
        + mouth("tongue", 190, 176) + blush(132, 160)),
 "lesu": dict(  # squash: drooping arms, short wide body, looking down
   cross=[(54, 196), (70, 120), (250, 120), (266, 196)],
   stem=[(160, 140), (160, 210), (160, 250), (160, 284)], foot=[(160, 300), (184, 306), (204, 304), (216, 298)],
   cw=110, sw=136, shadow=(170, 334, 108), fc=(160, 156),
   face=eye(130, 150, 0, 0.7, 24, 26) + eye(190, 150, 0, 0.7, 24, 26) + brow(108, 128, 150, 116, 4) + brow(170, 116, 212, 128, 4)
        + mouth("wobble", 162, 196)),
 "kaget": dict(  # jump: off the ground, arms splayed, tiny pupils
   cross=[(40, 70), (90, 110), (230, 110), (282, 66)],
   stem=[(160, 120), (156, 180), (166, 230), (160, 262)], foot=[(160, 274), (146, 292), (176, 300), (196, 290)],
   shadow=(170, 344, 60), fc=(160, 116),
   face=eye(128, 114, 0, 0, 29, 36, 8) + eye(194, 114, 0, 0, 29, 36, 8) + brow(100, 60, 150, 54, 14) + brow(172, 54, 222, 60, 14)
        + mouth("o", 162, 162),
   over=f'<path d="M262 132 q14 20 0 28 q-14 -8 0 -28 Z" fill="{LIME}"/>'),
 "centil": dict(  # twisted, hip out, wink + tongue, arm behind head
   cross=[(70, 70), (96, 40), (190, 108), (270, 120)],
   stem=[(150, 110), (180, 170), (190, 240), (176, 288)], foot=[(176, 304), (150, 312), (126, 310), (112, 300)],
   shadow=(160, 336, 90), fc=(168, 126),
   face=(brow(104, 88, 140, 82, 8) + f'<path d="M106 128 Q124 108 146 126" fill="none" stroke="{CHAR}" stroke-width="11" stroke-linecap="round"/>'
         + eye(190, 122, -0.4, -0.2) + brow(170, 76, 214, 74, 10) + mouth("tongue", 162, 178) + blush(126, 158) + blush(222, 154))),
}
