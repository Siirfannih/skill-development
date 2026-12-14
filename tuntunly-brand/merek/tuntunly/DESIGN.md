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
Content looks printed: paper ground, two inks, big type that overprints a big mascot. The mascot is a living blank canvas sheet, so its emotions are things that happen to paper: crumpled (a rejected draft), folded into a plane (sending, uploading), rolled up (procrastinating), unfolded with crease marks (a draft that survived).

## Mascot
- **Two versions.** On a coloured ground the mascot is cream paper with a cream-tone back for curls. On the paper ground it is printed in orange ink, white eyes, detail lines in paper colour.
- **Face.** Two white egg eyes with a dark pupil and a highlight, thick brows, thick mouth. On cream paper the eye whites get a thick ink ring. Default mood: cheerful, a bit cheeky. No sleepy or angry default.
- **Limbs.** Chunky tubes in the body colour, round ends, no fingers. Never stick limbs.
- **Signature.** The curled top-right corner, or the whole body in a paper state (crumpled, plane, roll).
- **Approved pose:** crumpled ball (`contoh/bagus/maskot-diremas.png`). Pose files: `aset/maskot/kertas-*.svg`; regenerate or add poses with `aset/kode/sheet.py` (cream) and `aset/kode/riso.py` (ink).
- **Rejected:** `contoh/ditolak/` (letter/cursor/canvas v1, six primitive shapes v2, heavy-lidded eyes v2, v5 carousel flow).

## Colors
Two-ink system from `BRAND.md`: cobalt type with `mix-blend-mode: multiply` over the orange mascot. Lime or other accents are not part of this system.

## Typography
Headline 98–128 px Bricolage SemiBold on 1080 px wide slides; small text 32–40 px Plus Jakarta Sans; meta 19 px uppercase.

## Layout
Margin 64 px. Footer "Canvas by Tuntunly" bottom-left. Header (tuntunly.com + page number) is under review: the owner removed it on some slides of the first carousel.

## Components
- Motif: crumpled paper ball = a draft; a whole orange sheet = the draft that works.
- Design-editor scenes use a generic editor (no third-party UI or logos).

## Do's and Don'ts
- First carousel (`projects/tuntunly-carousel-draf-pertama/`) is the working reference; its `DECISIONS.md` holds the owner's corrections.
