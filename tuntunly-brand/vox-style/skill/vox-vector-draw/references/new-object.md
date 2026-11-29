# Designing an object the library does not have

Open this when a scene needs a thing `lib/` does not ship (a vehicle, tool, animal, building, crop). The blind tests
showed the failure: without a process the new object becomes a smooth blob (a scooter as one orange shape, a mountain
as a plain cone, a sickle nobody can read). The recipe below is the same one `lib/outdoor.tsx` was built with.

## The recipe (in this order)
1. **Name the key details first.** Write the 3–6 features that make the thing *that* thing and not its neighbour
   (scooter vs kick scooter vs moped). Test each by imagining it removed: if the object still reads, it is not key.
   Draw only key details plus the silhouette; everything else is noise.
2. **Silhouette in one view.** Pick the view where the key details are visible (vehicles and tools: side; buildings:
   front; landscapes: flat layers). Sketch the outline as one filled shape and render it at thumbnail size
   (≈ 120 px tall). If you cannot name it from the black shape alone, change the silhouette, not the details.
3. **Shape budget.** A hero object ≤ 25 shapes, a context object ≤ 12, a repeated background element ≤ 4 (it is drawn
   many times, see `outdoor.md`). Count before adding.
4. **Decompose into rounded primitives**: `rrect`, `roundPoly` (corner radius 6–40 units), `capsule`, circles,
   one or two `C`/`Q` curves for organic edges. Never a free hand-drawn blob path with 20 points.
5. **One flat shade + one highlight per material**: shade on the right/bottom (light from upper-left), highlight =
   one short `light` stroke on the lit upper-left edge. Separate parts of the same material by a shade band or a
   small gap, never by an outline.
6. **Key details last, with minimum spacing**: details ≥ 12 px apart and ≥ 6 px thick at the final scene size, so they
   survive the phone screen; thin `ink` lines (≈ 3 units) only inside shapes.
7. **Scale from the figure.** Write the size in units of the figure height H (scooter ≈ 1.0–1.1 H long, seat ≈ 0.42 H;
   door ≈ 0.75 H; held tool ≈ 0.15–0.25 H). Held props are in rig units (× 930 / H).
8. **Render at 100 % and at thumbnail**, next to a figure. Fix the silhouette first, details second.

## Worked example 1: scooter (`Scooter`)
- Key details: two SMALL wheels with fenders, step-through floorboard, front leg shield (apron) rising to the
  handlebar, long seat over a rounded tail, handlebar head with headlight, one mirror, tail light + number plate.
- Blind-test failure: tail + floor + apron drawn as ONE orange blob, steering column a stick → read as a kick scooter.
- Silhouette fix: the floorboard is a low separate slab (gap = the step-through), the apron is a BROAD shape
  (≈ 0.22 × length at the bottom), the tail has a wheel arch so the wheel shows under it.
- Budget: 26 shapes. Primitives: `roundPoly` for apron/floor/seat/head, circles for wheels, `capsule` for fork,
  mirror stalk and exhaust. Shade: under the tail, the floor slab's lower half, the apron's right edge.
- Removed after review: the kickstand (it looked like a third leg at thumbnail and is not a key detail).

## Worked example 2: mountain range (`Mountains`)
- Key details: several peaks of different heights, a volcano's flat crater top and concave flanks (for an Indonesian
  landscape), gullies, depth fade.
- Blind-test failure: two smooth cones, the far one dark and saturated, competing with the figure.
- Silhouette: peaks overlap (never one isolated cone); volcano = concave flanks + flat top; hills = bell tops.
- Shade = the right flank of each peak (a curved wedge), highlight = one stroke on the tallest left shoulder,
  2 gully strokes on a volcano. Depth: `depth={2}` mixes all colours 62 % toward the sky (`fadeTone`).

## Worked example 3: sickle (`Sickle`) and rice bundle (`RiceBundle`)
- Sickle key details: wooden handle, metal ferrule ring, a crescent blade that curls FORWARD from the handle top,
  a pale cutting edge on the inside of the curve. Blind-test failure: 30-unit blade in a 14-unit handle = a speck.
  Size it 0.15–0.2 H, then aim it with `rotate` so the blade points where the action is (into the stalks).
- Rice bundle: stalks fan up from a tie, golden panicles droop OUTWARD, a stub below the tie. Size 0.2–0.25 H so it
  reads in a hand; the tie is the origin (where the hand holds it).

## Worked example 4: jukung (outrigger boat), drawn inline for `rounds/r9` scene 4
- Prompt: a Balinese fisher hauls a net full of fish into a jukung on a morning sea. Nothing in `lib/`.
- Key details: long thin hull whose ends sweep up, a beak bow with a painted eye, a coloured stripe, bamboo booms
  and a float (the outrigger). Without the outrigger it is any canoe; without the eye/beak it is not Balinese.
- Split into two parts for layering: `back` (far booms + far float) → figure → `front` (hull covers the legs, near
  boom + float). Same trick as `layer="body"/"hands"` at a desk.
- Hero = the net bag with fish, tagged `data-vox-hero` so `--check` fails if a hand covers it.

## Phone in hand (held screen)
`hand: "hold"` draws the palm and thumb in FRONT of the prop. Offset the prop so the thumb overlaps only the bezel:
`holdR={<Phone x={-44} y={36} size={150} hero screen={…}/>}` with `handAt(c, "R", x + 130k, y − 0.63H, {hand:"hold", angle:-8, fore:0.55})`.
`hero` makes `--check` fail when fingers cover > 15 % of the glass.
