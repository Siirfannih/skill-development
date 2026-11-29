# Several people in one 9:16 frame

Open this when a scene has two or more people. SKILL.md §10.1 has the short rule; this file has the numbers behind it.

## Why single-figure sizes fail
A front figure with arms down is about 0.36 × `height` wide (shoulders 0.32 ×, plus hands). At `height` 1180 that is 425 px, so two figures take 850 of the 1080 px and a board between them is covered. Each extra person needs the cast to shrink, or depth.

## Pair at a board (`pairAtBoard`)
```tsx
const L = pairAtBoard({ floor: 1720, side: "L" });          // front figure on the left
const slot = whiteboardSlot(L.board), t = slot.point(POINTS, 3);
const front = { ...L.front, pose: POSES.stand };
<Whiteboard {...L.board} points={POINTS} hero={3} />
<Character {...L.back} pose={...} name="partner" … />       // drawn first = further back
<Character {...front} pose={pointAt(front, t.x, t.y)} name="actor" … />
```
- Front (actor) 1000, back (partner) 0.9 ×, feet 60 px higher. Both at least 16 px plus 0.22–0.25 × height from the frame edge.
- Board pen tray at the partner's shoulder line, width 0.84 × frame, height 0.56 × its width: the writing area sits above both bodies, so the point gesture runs over the board, not across a body.
- Point at a data point near the actor (the middle of the chart), not the far end: a straight arm that ends 300 px short reads as vague; one that reaches reads as precise.
- The partner gets a reaction pose (reading notes, looking toward the actor or the board), not a mirror of the actor.

## Crowd (3–5)
`height` ≈ 720. Two depth rows: back row 0.85 ×, feet 40–80 px higher, drawn first, placed in the gaps of the front row; heads never overlap (`--check` HEAD). Vary `build`, skin and hair (VX11). Extras at the frame edge may be cropped: give them `cropOk`.

## Checks
`node harness/render.mjs out --entry scene.tsx --check`: EDGE, TOUCH, HEAD, FOCUS fail; a torso more than 50 % behind another figure only warns (fine in a crowd, wrong for the two leads). The check reads geometry, not taste: look at the PNG too.
