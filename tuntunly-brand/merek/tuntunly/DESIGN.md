---
name: tuntunly
brand: BRAND.md
overrides: {}
layout:
  canvas: "{kanvas.carousel-4x5}"
  margin: 64px
shapes:
  radius: [12px, 18px, 999px]
---
# Tuntunly · static design profile (DRAFT)

Brand-specific rules only. How to design (reading path, composition, message, decisions) lives in `claude/vibedesign/`; this file never repeats it.

## Overview
Tuntunly is a design family, not one template: every piece shares the same DNA (Bricolage + Plus Jakarta, cobalt/orange/cream/charcoal, the paper mascot and its curl, 64 px margins, big type with one keyword device), while ground, lighting and layout change with the scene. The default look is printed: paper ground, two inks, big type that overprints a big mascot. A scene that needs light (a screen, a lamp) may switch to the charcoal ground with a light gradient; then type is cream, small text grey #B7B1A7, and multiply is not used on text. The mascot is a living blank canvas sheet, so its emotions are things that happen to paper: crumpled (a rejected draft), folded into a plane (sending, uploading), rolled up (procrastinating), unfolded with crease marks (a draft that survived).

## Mascot
- **Two versions.** On a coloured ground the mascot is cream paper with a cream-tone back for curls. On the paper ground it is printed in orange ink with white eyes.
- **Detail lines and overlaps.** Creases are a dark multiply valley line plus a light ridge on the side facing the light. Limbs in front of the body are separated with occlusion + a dark multiply shadow, never with a paper-colour outline (vibedesign ILS-02).
- **Face.** Two white egg eyes with a dark pupil and a highlight, thick brows, thick mouth. On cream paper the eye whites get a thick ink ring. Default mood: cheerful, a bit cheeky. No sleepy or angry default.
- **Limbs.** Chunky tubes in the body colour, round ends, no fingers. Never stick limbs.
- **Signature.** The curled top-right corner, or the whole body in a paper state (crumpled, plane, roll). Front view: the body edge is the fold line and the corner is a cream flap (#F6F1E7) folded over the body with an orange rim and a small shadow; never paper-colour (it reads as a bite). Back view: the top-left corner folds as a light-orange (#FF8A5C) flap built with `lipatSudut`. Generator: `aset/kode/riso.py` `sheet_body`.
- **Light.** Default scene light comes from the top left; shadows fall to the bottom right (vibedesign ILS-01).
- **Approved pose:** crumpled ball (`contoh/bagus/maskot-diremas.png`). Pose files: `aset/maskot/kertas-*.svg`; regenerate or add poses with `aset/kode/sheet.py` (cream) and `aset/kode/riso.py` (ink).
- **Rejected:** `contoh/ditolak/` (letter/cursor/canvas v1, six primitive shapes v2, heavy-lidded eyes v2, v5 carousel flow).

## Colors
Two-ink system from `BRAND.md`: cobalt type with `mix-blend-mode: multiply` over the orange mascot on the paper ground. Dark-ground variant: charcoal #121116–#17161C, cream type, cobalt keyword band, light from the scene's own source. Lime or other accents are not part of this system.

## Typography
Headline 98–128 px Bricolage SemiBold on 1080 px wide slides; small text 32–40 px Plus Jakarta Sans; meta 19 px uppercase.

## Layout
Margin 64 px. Footer "Canvas by Tuntunly" bottom-left. Header (tuntunly.com + page number) is under review: the owner removed it on some slides of the first carousel.

## Components
- Motif: crumpled paper ball = a draft; a whole orange sheet = the draft that works.
- Design-editor scenes use a generic editor (no third-party UI or logos).

## Do's and Don'ts
- First carousel (`projects/tuntunly-carousel-draf-pertama/`) is the working reference; its `DECISIONS.md` holds the owner's corrections.
