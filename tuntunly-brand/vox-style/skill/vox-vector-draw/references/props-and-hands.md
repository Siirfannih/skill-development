# Props and hands (r10): build from a spec, attach by anchor

Read before drawing any prop that a person holds, carries, pours, pulls or passes, and before any new object. Why: in blind tests 3–4 the style held but improvised props (a boat as one tilted plane, a teapot-sized milk jug, a net like a ball) and guessed hands (a basket tilted with its handle off the hand, limp customer hands) kept scenes at 6–7/10.

## 1. The construction worksheet (one per new prop)
Write the prop as a `PropSpec` (`lib/prop.tsx`) and render its worksheet before using it in a scene:
```bash
node harness/render.mjs /tmp/x --entry my/props.tsx   # a sheet with <PropWorksheet spec={MY_PROP} x={40} y={190}/>
```
The worksheet shows 7 panels; each must read on its own:
1. **Silhouette** (all bases in ink): can you name the object? If not, change the outline, not the colours.
2. **Primitives**: 3–6 rounded base shapes (`rrect`, `roundPoly`, `capsule`, ellipse paths). Each material piece is a `part`.
3. **+ one shade** per part, on the side away from the upper-left light. Draw it as a big crude rectangle: it is clipped to the part's bases automatically.
4. **+ one highlight** per part on the lit edge (`role: "light"`, a stroke with `w`).
5. **+ 1–2 key details** (`key: true`): the details that make it THAT object (spout, handle loop, mesh, sinker chain, bow eye, basket holes).
6. **120 px thumbnail**: still nameable.
7. **True scale** beside a standing figure (`sizeH`): a prop larger than the shoulders or a cup as big as the head is wrong.
The header prints the shape count against the budget (hero ≤ 25, context ≤ 12, repeat ≤ 4).

## 2. PropSpec template
```tsx
type MyV = { color: ClothName };
export const MY: PropSpec<MyV> = {
  name: "Thermos", ref: 100, refNote: "body height", sizeH: [0.12, 0.15], budget: "context",
  keyDetails: ["screw cap", "handle strap", "steel band"], box: [80, 110],
  materials: (t, v) => ({ body: t.cloth[v.color ?? "forest"], steel: t.hair.grey }),
  shapes: (_m, t) => [
    { role: "base", d: rrect(-30, -96, 60, 96, 12) },                 // part "body" (default)
    { role: "shade", d: "M 10 -110 L 40 -110 L 40 6 L 10 6 Z" },      // clipped to the body
    { role: "light", d: "M -20 -84 L -20 -20", w: 5 },
    { part: "cap", mat: "steel", role: "base", key: true, d: rrect(-24, -112, 48, 18, 6) },
    { part: "cap", mat: "steel", role: "line", d: "M -18 -104 L 18 -104" }, // detail lines keep ~2.6 px on screen
  ],
  anchors: { base: [0, 0], grip: [0, -50], spout: [0, -112] },
  vars: { color: "forest" },
};
export const Thermos = buildProp(MY);
```
Rules the builder enforces: parts stack in listing order; inside a part base → shade → highlight → lines/details; everything but the bases is clipped to the part (`clip: "other"` clips to another part, e.g. net mesh over fish; `free: true` lets a fish tail poke out). Drawing units ≈ px at the typical on-screen size (highlight widths stay sane). Origin = bottom-centre. Tag `hero` / `focus` on the instance for `--check`.

Worked specs (`lib/props.tsx`, copy the nearest): `BOAT` (jukung: hull + painted plank band + gunwale, bow eye, outrigger booms + float, optional oar; anchors deck/deckL/deckR/gunwale/bow/waterline), `BASKET` (handle arch + grip, rim, 2 rows of holes, items; anchor grip), `PITCHER` (spout beak, handle loop, steel; anchors handle/spout), `NET` (cast net bell, diamond mesh clipped over the fish, sinker chain; anchor rope), `CUP` (saucer, bowl, crema + latte heart; anchors rim/handle/saucerL/saucerR), `MUG`. Linear things in scene px: `Rope` (through the hands' grip points), `Stream` (tapered pour, never a plain stroke).

Sizes in H (figure height): cup 0.1–0.13, mug/pitcher 0.08–0.1 (a milk jug is about one hand long), basket 0.24–0.28 wide, hauled net 0.3–0.4, boat hull 1.1–1.6 long (crop the stern, keep the bow in frame), pack/box in hand 0.15–0.19.

## 3. Grip vocabulary (`lib/grip.tsx`)
The prop gives the anchor, the hand follows; or the hand gives the point and the prop hangs from it. Never rotate a held prop by hand or move it by eye.
| Verb | Call | Hand | Note |
|---|---|---|---|
| hold | `gripOn(c, side, SPEC, place, "handle", {angle, fore})` | fist (`hold` for an edge, `pinch` small) | place the prop first (chest height for showing) |
| carry | `carry(c, side, BASKET, {size})` → `{pose, place}` | fist on the grip, arm almost straight, 0.08 H out from the hip | prop hangs plumb |
| pour | `pour(c, side, PITCHER, {target: propPoint(CUP, cupP, "rim"), size, tilt})` → `{pose, place, stream}` | fist on the handle | spout faces +x; `flip` pours to screen-left |
| pull | `pull(c, ropeEnd, {lean})` → `{pose, rope}` | two fists on the rope line, side view, torso back, front leg braced | draw `<Rope points={rope}/>` between body and hands |
| give / receive | `give({...a, side}, {...b, side}, CUP, place, {from: "saucerL", to: "saucerR"})` | giver `hold`, receiver `cup` | the prop stays between them, above any counter |
| type | `typeOn(c, {x, y, w})` | relaxed | side view + `LaptopSide` (front view hides the hands behind the lid) |
| point | `point(c, X, Y)` | point | = `pointAt` |
| rest | `restOn(c, side, X, surfaceY)` | relaxed, flat | the free hand of anyone at a counter; a hanging hand is drawn OVER the furniture by the hands layer |
Draw with `<Held {...character} pose={pose}>…props in scene px…</Held>` (body → props → hands, so the fingers close over the handle or rope). Two people on one prop: nest `Held`.

## 4. Self-critique (SKILL.md §12) in practice
`node harness/render.mjs <out> --entry scene.tsx --kritik` writes `<out>/kritik/<name>.png`: the scene, 2–3 anchors and 100 % crops of every hand and of the props nearest to the hands. Anchors: `harness/anchors.sh` extracts reference-video frames (timestamps in the script) into `anchors/local/` (gitignored, third-party); without them the sheet uses `anchors/own/` (our own best sheets, committed). Look at the crops first: a hand that does not close on its handle, a prop the size of a head, a tilted basket are visible only there.
