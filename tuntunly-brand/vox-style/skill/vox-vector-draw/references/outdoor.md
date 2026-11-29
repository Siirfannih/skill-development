# Outdoor scenes, landscapes and focus hierarchy (9:16)

Open this for any scene outside a room (street, field, sea, hills) and whenever a backdrop has many parts.

## Depth: at most three planes
| Plane | `depth` | What goes there | Colour |
|---|---|---|---|
| far | 2 | mountain range, skyline | mixed 62 % toward the sky, shade nearly flat, no small details (`simple`) |
| middle | 1 | hills, facades across the street, tree line | mixed 38 % toward the sky, one shade |
| near | 0 | ground the figure stands on, hero props, 1–2 framing elements at the frame sides | full colour |
Every part in `lib/outdoor.tsx` takes `depth`; for inline parts use `fade(colour, sky, d)` / `fadeTone(tone, sky, d)`.
Never put a saturated brand colour in the far plane (blind test: pink/purple buildings beat the courier).

## Sky and horizon
- Sky = theme `day.sky` (a clear blue); a sun is optional and only with a story reason (morning, heat). Keep it out of
  the 0–380 px caption field and away from the face.
- Horizon in 9:16: 0.47–0.55 × the height (≈ 900–1060 px). The sky above holds the caption; the figure's feet stand
  well below the horizon, so the head overlaps the far plane (a pale field) and reads.
- Street: the far kerb/pavement at ≈ 1520–1600 px, facades stand on it and are cropped by the frame top or sides.

## Repeated elements (fields, waves, windows, crowds, trees)
- Far: no repeats at all, a flat band (plus at most one thin line).
- Middle: ≤ 2 rows, ≤ 8 per row, each a simple 3-stroke version.
- Near: ≤ 4 big detailed ones, at the frame SIDES, framing the figure.
- Quiet zone: nothing repeated inside the figure's own zone (its width + ¼ of its height around it). `RiceField quiet`.
- `render.mjs --check` runs `harness/ramai.py`: BUSY fails when the edge density around the figure is > 0.8 × the
  figure's own (blind test 3 farmer: 0.86 → fail; r9: 0.59 → pass).

## Focus hierarchy (one hero per frame)
1. The hero (the screen, the board, the net of fish) has the highest contrast in the frame: ink frame or bright accent
   on a pale field. Tag it `data-vox-hero` (or `Phone hero`): `--check` HERO fails when hands/figures cover > 15 %.
2. The face and the key action are never covered: FACE fails when a figure's own arms/hands cover > 25 % of its head.
3. Backdrop is muted: lower saturation and value than the figure (`ramai.py` warns when the halo around the figure is
   more saturated than the figure itself).
4. Secondary figures are at least 0.75 × the main figure's head size (SCALE fails < 0.6). A deliberately tiny far
   person gets `extra`.
5. Context objects (the parked scooter, a desk) take a calm colour that still separates from the backdrop by value.
