# Mascot and logo generator

Python modules that draw the Tuntunly mascot and logo as SVG strings, so every session draws the same character instead of redrawing it.

| File | Draws |
|---|---|
| `hero.py` | shared primitives: egg shapes, eyes (with pupil and highlight), brows, mouths, palette |
| `sheet.py` | the cream paper mascot and its paper-state poses: `siap`, `semangat`, `diremas`, `pesawat`, `gulung`, `centil` |
| `riso.py` | the two-ink system: `sheet_body` (front, curl or torn corner), `crumple` (paper ball), `eyes` for the orange ink version |
| `logo4.py` | the logo icon (`icon`) and lockups |

Use: put this folder on `sys.path`, import, and embed the returned `<svg>` in a slide. Add new poses as new functions; keep face, limb and colour rules from `../../DESIGN.md`.
