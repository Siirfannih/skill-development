from hero import egg, OFF, CHAR, COBALT, ORANGE, LIME, WHITE
SQ = "M50 3 C86 3 97 14 97 50 C97 86 86 97 50 97 C14 97 3 86 3 50 C3 14 14 3 50 3 Z"
def sheetmark(eyes=True, paper=OFF, back="#DDD3C0"):
    body = "M31 22 C44 20 54 19 61 19 C66 27 72 33 78 37 C79 52 80 66 79 76 C79 80 76 82 72 82 C58 83 44 83 32 82 C28 82 25 79 25 75 C24 58 25 40 26 28 C26 24 28 22 31 22 Z"
    flap = "M61 19 C63 31 70 37 78 37 C72 33 67 28 61 19 Z"
    sh = "M61 19 C63 31 70 37 78 37 C68 39 62 33 61 19 Z"
    m = f'<g transform="translate(52 50) scale(1.22) translate(-52 -50) rotate(-6 52 50)"><path d="{body}" fill="{paper}"/><path d="{sh}" fill="#00000026"/><path d="{flap}" fill="{back}"/>'
    if eyes:
        for cx, cy in ((42, 46), (60, 44)):
            m += (f'<path d="M{cx} {cy-9.5} C{cx+8.6} {cy-9.5} {cx+7.8} {cy+9.5} {cx} {cy+9.5} C{cx-7.8} {cy+9.5} {cx-8.6} {cy-9.5} {cx} {cy-9.5} Z" '
                  f'fill="#FFFFFF" stroke="{CHAR}" stroke-width="2.6"/>')
            m += egg(cx + 2.6, cy - 1.8, 4, 4.2, CHAR) + egg(cx + 3.5, cy - 2.9, 1.1, 1.2, WHITE)
        m += f'<path d="M44 62 C49 67 56 67 61 61" fill="none" stroke="{CHAR}" stroke-width="3.6" stroke-linecap="round"/>'
    return m + '</g>'
def icon(size, bg=COBALT, label="Ikon Tuntunly", eyes=None):
    eyes = size >= 24 if eyes is None else eyes
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 100 100" role="img" aria-label="{label}">'
            f'<path d="{SQ}" fill="{bg}"/>{sheetmark(eyes)}</svg>')
WM = "font-family:'Bricolage Grotesque',sans-serif;font-weight:800;letter-spacing:-0.04em;line-height:1"
def lockup(fs=110, bg=COBALT, text=CHAR):
    return (f'<div style="display: flex; align-items: center; gap: {fs*0.2:.0f}px">{icon(int(fs*0.92), bg)}'
            f'<span style="{WM}; font-size: {fs}px; color: {text}; position: relative; top: -{fs*0.06:.1f}px">tuntunly</span></div>')
def canvas_lockup(fs=120, bg=COBALT, text=CHAR):
    return (f'<div style="display: flex; align-items: flex-start; gap: {fs*0.18:.0f}px">{icon(int(fs*0.86), bg)}'
            f'<div style="display: flex; flex-direction: column; gap: {fs*0.04:.0f}px">'
            f'<span style="{WM}; font-size: {fs}px; color: {text}; line-height: .8">Canvas</span>'
            f'<span style="font-family:\'Bricolage Grotesque\',sans-serif; font-weight: 600; letter-spacing: -0.02em; font-size: {fs*0.22:.0f}px; color: {text}; padding-left: {fs*0.03:.0f}px">by Tuntunly</span></div></div>')
if __name__ == "__main__":
    h = ('<html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&display=swap"></head>'
         '<body style="margin:0;background:#F6F1E7;padding:24px;display:flex;flex-direction:column;gap:30px">' + lockup() + canvas_lockup()
         + '<div style="display:flex;gap:18px;align-items:center">' + icon(120) + icon(64) + icon(32) + icon(16)
         + f'<div style="background:#17161C;padding:18px">{lockup(48, COBALT, OFF)}</div><div style="background:#FF5A1F;padding:18px">{lockup(48, CHAR, CHAR)}</div></div></body></html>')
    open('t10.html', 'w').write(h)
