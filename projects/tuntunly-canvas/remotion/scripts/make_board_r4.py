import json, pathlib, html

out_dir = pathlib.Path('/home/irfan/work/skill-development/projects/tuntunly-canvas/remotion/out/layout-r4')
stills = json.loads((out_dir / 'stills.json').read_text())

groups = []
seen = {}
for s in stills:
    act = s['act']
    if act not in seen:
        seen[act] = []
        groups.append((act, seen[act]))
    seen[act].append(s)

sections_html = []
for act, items in groups:
    cards = []
    for s in items:
        sec_f = f"{s['frame']/30:.1f}s · f{s['frame']}"
        img_uri = (out_dir / f"{s['id']}.png").as_uri()
        is_red = 'RED' in s['theme']
        is_new = s['id'] in ('F00','F01a','F01b','F01c')
        is_dark = 'DARK' in s['theme'] or 'CLAUDE AI' in s['theme']
        pill_cls = 'pill-red' if is_red else ('pill-dark' if is_dark else 'pill-light')
        cards.append(f"""
        <div class="card">
          <div class="card-top">
            <span class="fid">{html.escape(s['id'])}</span>{'<span class="new">R4</span>' if is_new else ''}
            <span class="pill {pill_cls}">{html.escape(s['theme'])}</span>
            <span class="cam">{html.escape(s['camera'])}</span>
            <span class="tc">{sec_f}</span>
          </div>
          <div class="thumb-wrap"><img src="{img_uri}" /></div>
          <div class="vo">“{html.escape(s['vo'])}”</div>
          <div class="note">{html.escape(s['note'])}</div>
        </div>
        """)
    sections_html.append(f"""
    <section class="act">
      <div class="act-hdr">{html.escape(act)}</div>
      <div class="grid">{''.join(cards)}</div>
    </section>
    """)

font_dir = pathlib.Path('/home/irfan/work/skill-development/projects/tuntunly-canvas/remotion/public/fonts')
doc = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @font-face {{
    font-family: 'Geist';
    src: url('{(font_dir / "geist-latin-500-normal.woff2").as_uri()}') format('woff2');
    font-weight: 500;
  }}
  @font-face {{
    font-family: 'Geist';
    src: url('{(font_dir / "geist-latin-700-normal.woff2").as_uri()}') format('woff2');
    font-weight: 700;
  }}
  @font-face {{
    font-family: 'JetBrains Mono';
    src: url('{(font_dir / "jetbrains-mono-latin-500-normal.woff2").as_uri()}') format('woff2');
    font-weight: 500;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 2680px;
    background: #F2EFEA;
    color: #141414;
    font-family: 'Geist', sans-serif;
    padding: 56px 64px 80px;
  }}
  header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2px solid #D6D2CA;
    padding-bottom: 24px;
    margin-bottom: 36px;
  }}
  .eyebrow {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    letter-spacing: 0.08em;
    color: #6A4BD0;
    margin-bottom: 8px;
  }}
  h1 {{ font-size: 42px; font-weight: 700; letter-spacing: -0.025em; }}
  .meta {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    color: #5C5A63;
    text-align: right;
    line-height: 1.5;
  }}
  .act {{ margin-bottom: 40px; }}
  .act-hdr {{
    background: #141414;
    color: #F9F7F3;
    font-family: 'JetBrains Mono', monospace;
    font-size: 16px;
    letter-spacing: 0.06em;
    padding: 10px 18px;
    border-radius: 10px;
    margin-bottom: 18px;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 22px;
  }}
  .card {{
    background: #FFFFFF;
    border: 1px solid #D6D2CA;
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 2px 6px rgba(20,20,20,0.05);
  }}
  .card-top {{
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 12px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
  }}
  .fid {{
    background: #ECE6FF;
    color: #6A4BD0;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
  }}
  .new {{ background:#7EBB3C; color:#141414; font-weight:700; padding:3px 8px; border-radius:6px; font-size:12px; }}
  .pill {{
    padding: 3px 9px;
    border-radius: 6px;
    font-size: 12px;
  }}
  .pill-light {{ background: #F2EFEA; color: #141414; }}
  .pill-dark {{ background: #1C1338; color: #C4B3FA; }}
  .pill-red {{ background: #450A14; color: #FCA5A5; }}
  .cam {{ color: #5C5A63; font-size: 13px; }}
  .tc {{ margin-left: auto; color: #8A8892; font-size: 13px; }}
  .thumb-wrap {{
    width: 100%;
    aspect-ratio: 16 / 9;
    border-radius: 10px;
    overflow: hidden;
    border: 1px solid #E7E4DE;
    background: #F9F7F3;
    margin-bottom: 12px;
  }}
  .thumb-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .vo {{
    font-size: 18px;
    font-weight: 700;
    color: #141414;
    margin-bottom: 6px;
    line-height: 1.3;
  }}
  .note {{
    font-size: 15px;
    color: #5C5A63;
    line-height: 1.4;
  }}
</style>
</head>
<body>
  <header>
    <div>
      <div class="eyebrow">TUNTUNLY CANVAS · PUTARAN 4 · OPENING REVISED (BUDDY RISE · WHIMSICAL TYPE · CAMERA FLIES THROUGH IDEA)</div>
      <h1>Tuntunly Canvas — 27 Sequential Motion Keyframes (R4)</h1>
    </div>
    <div class="meta">
      27 KEYFRAMES · 10 SCENES · 64.0s · 100% VECTOR + 5 OFFICIAL LOGOS<br/>
      1920x1080 @ 30 FPS · LIGHT LAVENDER / DARK PURPLE / RED FAILURE LINEAR THEMES
    </div>
  </header>
  {''.join(sections_html)}
</body>
</html>
"""
(out_dir / 'board-r4.html').write_text(doc)
print('WROTE_BOARD_R4_HTML_OK')
