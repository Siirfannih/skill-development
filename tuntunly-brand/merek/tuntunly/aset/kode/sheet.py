"""Tuntunly v4 hero: a living blank canvas sheet. Behaviour comes from paper: bend, crumple, fold into a plane, roll, curl.
Body = one flat colour + one 'paper back' tone for curls and folds. Limbs = chunky body-colour tubes. No thin outlines."""
from hero import egg, eye, brow, mouth, blush, OFF, CHAR, COBALT, ORANGE, LIME, WHITE, RING

BACK = {COBALT: "#8A9BFF", OFF: "#DDD3C0", CHAR: "#3B3946", ORANGE: "#FFA27A"}

def tube(d, w, c):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

def svg(inner, w, h, label, vb="0 0 320 360"):
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg width="{w}" height="{h}" viewBox="{vb}" {aria} style="overflow: visible">{inner}</svg>'

def shadow(x, y, r):
    return f'<path d="M{x-r} {y} C{x-r} {y-11} {x+r} {y-11} {x+r} {y} C{x+r} {y+11} {x-r} {y+11} {x-r} {y} Z" fill="#00000017"/>'

def scaled(face, cx, cy, s=1.3):
    return f'<g transform="translate({cx} {cy}) scale({s}) translate({-cx} {-cy})">{face}</g>'

# ---------------- poses ----------------
def siap(c=COBALT, face=None):
    b = BACK[c]
    body = ("M80 42 C120 37 150 34 176 33 C206 60 234 92 260 110 C261 160 266 220 262 270 "
            "C261 285 252 292 238 292 C182 297 122 297 82 292 C67 291 60 282 60 269 C57 200 59 120 62 60 C62 48 68 43 80 42 Z")
    flap = "M176 33 C184 84 214 110 260 110 C236 96 216 72 176 33 Z"
    fshadow = "M176 33 C184 84 214 110 260 110 C222 116 192 98 176 33 Z"
    f = face if face is not None else scaled(eye(132, 140, 0.45, -0.2) + eye(192, 134, 0.45, -0.2) + brow(110, 98, 150, 100, 6)
                                             + brow(172, 88, 214, 84, 12) + mouth("smirk", 166, 192), 162, 150)
    return (shadow(162, 340, 110)
            + tube("M132 290 C130 306 128 318 126 330 L104 332", 34, c) + tube("M196 290 C200 306 202 318 204 330 L228 332", 34, c)
            + tube("M64 168 C40 176 28 196 34 222", 34, c) + tube("M258 160 C282 146 292 122 288 96", 34, c)
            + f'<path d="{body}" fill="{c}"/><path d="{fshadow}" fill="#00000022"/><path d="{flap}" fill="{b}"/>' + f)

def semangat(c=COBALT):
    b = BACK[c]
    body = ("M92 30 C130 18 180 16 222 22 C236 24 244 32 244 46 C250 130 250 200 246 262 C245 276 236 284 222 284 "
            "C182 288 136 288 98 284 C84 283 76 274 76 260 C72 190 72 110 76 50 C77 38 82 32 92 30 Z")
    return (shadow(162, 340, 96)
            + tube("M128 282 C126 300 124 314 122 326 L100 328", 34, c) + tube("M194 282 C198 300 200 314 202 326 L224 328", 34, c)
            + tube("M80 120 C50 100 40 70 46 30", 36, c) + tube("M240 120 C270 100 282 70 276 30", 36, c)
            + f'<path d="{body}" fill="{c}"/><path d="M76 92 C94 84 116 64 124 24 C104 26 92 28 84 32 C78 36 76 44 76 92 Z" fill="#00000022"/><path d="M76 92 C80 66 96 42 124 24 C110 52 98 74 76 92 Z" fill="{b}"/>'
            + scaled(eye(132, 120, 0, -0.55, 27, 34) + eye(192, 120, 0, -0.55, 27, 34) + brow(106, 72, 152, 66, 10)
                     + brow(170, 66, 216, 72, 10) + mouth("grin", 162, 178), 162, 132))

def diremas(c=COBALT):
    b = BACK[c]
    ball = ("M110 120 L142 96 L176 108 L204 96 L236 128 L230 156 L258 186 L240 220 L250 252 L214 270 L186 262 L160 284 "
            "L126 266 L96 272 L80 238 L60 214 L78 184 L66 150 L92 140 Z")
    creases = (tube("M110 120 L128 150 L112 176", 7, b) + tube("M236 128 L214 158 L230 186", 7, b)
               + tube("M126 266 L146 240 L176 252", 7, b) + tube("M204 96 L196 124", 7, b))
    return (shadow(160, 336, 92)
            + tube("M136 268 C134 290 132 304 130 316 L110 318", 32, c) + tube("M188 266 C192 290 194 304 196 316 L216 318", 32, c)
            + f'<path d="{ball}" fill="{c}" stroke="{c}" stroke-width="16" stroke-linejoin="round"/>' + creases
            + scaled(eye(140, 172, -0.2, 0.5, 22, 26, 11) + eye(186, 168, 0.2, 0.5, 22, 26, 11) + brow(120, 140, 156, 150, -4)
                     + brow(170, 146, 206, 136, -4) + mouth("wobble", 164, 206), 162, 180, 1.15))

def pesawat(c=COBALT):
    b = BACK[c]
    upper = "M28 128 C120 150 220 172 300 196 C220 192 150 192 120 196 C100 178 70 150 28 128 Z"
    lower = "M120 196 C160 192 230 192 300 196 C230 214 150 238 72 262 C92 240 108 220 120 196 Z"
    streaks = tube("M-20 150 H30", 14, LIME) + tube("M-40 196 H40", 14, LIME) + tube("M-10 240 H50", 14, LIME)
    return (streaks + f'<path d="{upper}" fill="{c}"/><path d="{lower}" fill="{b}"/>'
            + scaled(eye(150, 160, 0.7, -0.1, 18, 22, 9) + eye(190, 166, 0.7, -0.1, 18, 22, 9) + brow(134, 132, 162, 134, 6)
                     + brow(178, 138, 206, 140, 6) + mouth("grin", 214, 186, 0.55), 175, 168))

def gulung(c=COBALT):
    b = BACK[c]
    roll = ("M70 214 C70 192 86 184 108 184 L262 186 C284 186 296 200 296 224 C296 252 284 266 262 266 L108 268 "
            "C86 268 70 254 70 230 Z")
    end = (f'<path d="M108 184 C82 184 62 200 62 226 C62 252 82 268 108 268 C132 268 150 252 150 226 C150 200 132 184 108 184 Z" fill="{b}"/>'
           + tube("M108 206 C122 206 130 216 128 228 C126 240 112 246 102 238 C94 232 96 220 106 220", 9, c))
    return (shadow(180, 290, 130)
            + tube("M284 236 L318 230 L330 220", 30, c) + tube("M280 252 L320 256 L334 248", 30, c)
            + f'<path d="{roll}" fill="{c}"/>' + end
            + scaled(f'<path d="M178 222 q10 -10 20 0" fill="none" stroke="{CHAR}" stroke-width="9" stroke-linecap="round"/>'
                     f'<path d="M214 220 q10 -10 20 0" fill="none" stroke="{CHAR}" stroke-width="9" stroke-linecap="round"/>'
                     + mouth("smirk", 210, 240, 0.7), 206, 230, 1.1)
            + f'<text x="232" y="168" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="34" fill="{CHAR}">z</text>'
            + f'<text x="258" y="140" font-family="Bricolage Grotesque, sans-serif" font-weight="800" font-size="24" fill="{CHAR}">z</text>')

def centil(c=COBALT):
    b = BACK[c]
    body = ("M86 40 C130 32 176 34 214 44 C236 50 244 62 240 80 C232 150 244 214 254 262 C256 278 246 288 230 288 "
            "C176 292 124 292 88 284 C72 281 66 270 70 256 C84 200 80 120 70 66 C66 50 72 42 86 40 Z")
    corner = "M86 40 C76 62 80 84 98 96 C104 76 106 58 118 36 C106 36 96 38 86 40 Z"
    return (shadow(162, 340, 100)
            + tube("M126 286 C120 304 116 316 112 328 L90 330", 34, c) + tube("M196 286 C206 302 210 314 214 326 L236 328", 34, c)
            + tube("M240 130 C270 112 276 84 256 64", 34, c) + tube("M76 180 C54 196 48 218 60 238", 34, c)
            + f'<path d="{body}" fill="{c}"/><path d="{corner}" fill="{b}"/>'
            + scaled(brow(112, 108, 146, 102, 8) + f'<path d="M114 146 Q132 126 152 144" fill="none" stroke="{CHAR}" stroke-width="11" stroke-linecap="round"/>'
                     + eye(196, 140, -0.4, -0.2) + brow(176, 94, 220, 92, 10) + mouth("tongue", 168, 196) + blush(128, 176) + blush(226, 172), 166, 150))

def spidol_face():
    """Marker-doodle face option: drawn on the paper, slightly rough, can be 'erased'."""
    m = CHAR
    return (f'<path d="M118 128 C112 140 116 160 128 160 C140 160 142 138 134 128 C128 120 122 122 118 128 Z" fill="{m}"/>'
            f'<path d="M184 122 C178 134 182 154 194 154 C206 154 208 132 200 122 C194 114 188 116 184 122 Z" fill="{m}"/>'
            f'<path d="M106 100 C118 94 134 94 146 98 M174 88 C186 82 202 80 216 84" fill="none" stroke="{m}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M136 186 C148 200 172 202 190 184 M138 188 C150 198 170 198 188 186" fill="none" stroke="{m}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M226 186 C240 180 250 190 244 200 C236 210 222 204 226 196" fill="#FFFFFF55"/>')

POSES = {"siap": siap, "semangat": semangat, "diremas": diremas, "pesawat": pesawat, "gulung": gulung, "centil": centil}

def pose(name, c=OFF, w=220, h=None, label=None):
    h = h or int(w * 360 / 320)
    RING["on"] = c == OFF
    out = svg(POSES[name](c), w, h, label or f"Maskot kanvas Tuntunly: {name}")
    RING["on"] = False
    return out

def intip_body(c=OFF):
    b = BACK[c]
    body = ("M70 60 C116 54 150 51 176 50 C206 76 234 104 258 120 C259 180 262 260 262 400 L62 400 C60 300 60 180 60 80 C60 68 62 61 70 60 Z")
    flap = "M176 50 C184 98 212 120 258 120 C234 108 214 86 176 50 Z"
    fsh = "M176 50 C184 98 212 120 258 120 C222 126 192 108 176 50 Z"
    RING["on"] = c == OFF
    f = scaled(eye(132, 158, 0.1, 0.55) + eye(194, 152, 0.1, 0.55) + brow(110, 114, 150, 110, 8) + brow(172, 104, 214, 104, 8)
               + mouth("smirk", 166, 210), 162, 170)
    RING["on"] = False
    return f'<path d="{body}" fill="{c}"/><path d="{fsh}" fill="#00000022"/><path d="{flap}" fill="{b}"/>' + f

def intip_hands(c=OFF):
    return tube("M96 196 C96 214 98 222 104 228", 40, c) + tube("M226 196 C226 214 224 222 218 228", 40, c)
