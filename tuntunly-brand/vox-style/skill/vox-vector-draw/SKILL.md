---
name: vox-vector-draw
description: "Use when a video or design needs flat-vector people or objects in the Vox / editorial-explainer look (no outlines, flat shade shapes, small heads, dot eyes, paper grain) drawn with code. Scenes start from a shot template (lib/shots.tsx) filled with people, props, interaction solvers and a mood; parts come from lib/ (React SVG, Remotion-ready)."
---

# vox-vector-draw: flat explainer people and objects, drawn in code

**A scene = a shot template filled in, not a drawing from scratch** (§1.1). `lib/` holds a person rig (`Character`), pose presets, objects, props built from specs (`lib/props.tsx`), a grip library that attaches hands to props (`lib/grip.tsx`) and a paper `Grain`, all React SVG with no runtime dependency besides React. Use it as is, extend it, or copy its rules when drawing something new. Brand colours come from a theme file; this folder ships the Tuntunly theme. Style references are data, not law: a project's own reference and the owner's words win over the numbers below.

## 1. Quick start

```bash
cd claude/vox-vector-draw && npm install          # once
node harness/render.mjs out                       # every sheet → out/*.png (headless Chrome, auto-found; or VOX_CHROME=…)
node harness/render.mjs /tmp/x --entry my/scene.tsx [--check|--kritik]  # YOUR file (SHEETS or default <svg>); --check §1.1/§10.1; --kritik §12
harness/anchors.sh; python3 harness/kosong.py /tmp/x/scene.png; npx tsc -p .   # reference frames once · empty-band check · types
```
### 1.1 Every scene: template → slots → interaction → mood → render → critique (r11)
Blind tests 4–5 stalled at ±6.5/10 with good props and hands: the scene failed (small people in the lower third, an
empty top, hands beside the object instead of on it, rain under a blue sky, a backdrop louder than the people). A
template holds the composition, so you only fill it. Details, options and measured limits: `references/shots.md`.
1. **Pick the template** for the story beat: `HeroMedium` (one person waist up, object at the chest) · `HeroFull` (one
   person + one big object) · `Exchange` (two people, object between them held by both; `counter`) · `HeroAtWork`
   (bench, or `crouch` on the floor) · `CloseProp` (hands + object) · `OutdoorHero` (outside, weather) · `Pair` (two talk/point).
   One frame = one beat: "pours, then hands over" → draw the handover (the beat with the contact).
2. **Fill the slots**: `const L = shot("Exchange", { mood: "day", counter: true, names: ["penjual","pembeli"] })`;
   people = `{ ...L.hero, pose, build, clothes }`; the object goes at `L.prop`, furniture on `L.surface`. Do not move a
   slot by more than ≈ 5 % of the width; a story that does not fit means another template.
3. **Interaction** (`lib/interact.tsx`): `exchange`, `use` (tool on a work point), `touch`, `holdIt`, `carryIt`, `pourIt`,
   `rest` place the object and pose every hand involved, and return `contacts`. Chain on one person with `withPose`;
   omit `side` and the nearer hand is chosen (flip-safe). Every hand gets a job (hold, rest, point) or a reason to hang.
4. **Mood** (`lib/mood.tsx`): `day dusk night rain indoor indoorNight` set sky, walls, floor, weather and background
   saturation together. Set pieces in `bg` use depth 1/2 or `useBgTone` (`lib/sets.tsx`: `Cart`, `Pegboard`, `CanShelf`).
5. **Render**: `<Shot layout={L} bg={…} contacts={[...]} caption="…"><Cast people={[…]}>{props}</Cast></Shot>` →
   `node harness/render.mjs out --entry my/scene.tsx --kritik`. `--check` fails CONTACT (an assigned hand off its anchor,
   or the prop's drawn anchor not under the hand), FILL (hero smaller than the template asks) and the §10.1 checks.
6. **Critique** (§12), fix, render once more. Worked: `harness/sheet-r11.tsx` (all seven), `rounds/r11/scenes.tsx`.
**Small model or a quick scene: `EASY.md`** (assemble from the asset library `library/`: fixed cast, catalogued props, no new drawing).
Free scene drawing (§3.5–3.6, §10) is the advanced path: crowds, diagrams, anything no template covers.

Library sheets live in `harness/sheets.tsx` (`new-parts` = r7 backdrop, light, furniture, hands). Your own scenes go in your own file via `--entry` (example: `rounds/r7/scenes.tsx`); never judge a drawing you have not rendered and looked at at 100 % crop.

In Remotion: copy `lib/` into the project (or import it) and render inside an `<svg>`:
```tsx
const f = useCurrentFrame();
const pose = idle(blendPose(POSES.stand, POSES.point, spring(f - 20, 30)), f, 30);
<svg viewBox="0 0 1080 1920"><Character x={540} y={1500} height={700} pose={pose} top="hoodie" topColor="blue" shadow /><Grain width={1080} height={1920} /></svg>
```
`examples/DeskScene.tsx` is a complete animated beat (typing → hand to chin → bulb pops), a pure function of `frame`.

## 2. The look, measured
Measured on the reference crops (third-party promo; frames kept local only): 37.5 s meditating man, 40.5 s two people at a desk, 50.5 s people around a giant laptop.
- **No silhouette outlines.** Every shape is a filled path. Thin dark lines (≈ 1.5 px at 1080, colour = theme `ink`) appear only *inside* shapes: fold creases, cuff ribbing, finger gaps, glasses, pocket edges.
- **Flat light from upper-left.** Each material gets at most one flat shade shape on the side away from the light and at most one flat highlight. No gradients, no blur, no opacity tricks.
- **Small heads, solid bodies.** Head (face + hair) ≈ 1/6.4 of height; torso at the shoulders ≈ 3× face width; pelvis at 0.48 of height; hands ≈ 0.6 × face height (they read big when open).
- **Faces nearly empty.** Two dot eyes (r ≈ 4.5 % of face width), or closed arcs, optional tiny smile, no nose except the profile bump. Most heads are three-quarter, not frontal.
- **Hair = silhouette with tufts or curls**, plus one light glint stroke.
- **Paper grain over the whole frame**, static.
- **Limited palette**: paper background, ink, a few saturated brand hues for clothes and objects, skin tones.

## 3. Building a person
### 3.1 Rig and units
Rig units: a standing figure is `RIG.total` = 930 units from sole to hair top; `height` (px) scales it. All proportions are in `lib/rig.ts`; change them there, never per drawing.

Hierarchy (each a `<g transform="translate(joint) rotate(angle)">`): pelvis → legs (thigh → shin → shoe) and torso (→ neck → head; → upper arm → forearm → hand). Every limb is a `taper()` capsule: full half-circle at both ends, so a child rotating at the joint never opens a gap. Shoulder pivots sit **inside** the torso silhouette (±100, −258) so the arm cap never pokes above the shoulder line.

**Angle convention, one rule:** limbs hang at 0; positive swings the lower end toward screen-right. Torso and head stand at 0; positive leans the top toward screen-right. Child joints are relative to the parent. `L`/`R` = screen-left/right. In `view: "side"` the figure faces screen-right and the `L` limbs are the far ones.

### 3.2 Layer order (back → front)
long hair/bun back layer · far arm (side view) · legs · skirt · pelvis · neck (shade tone) · torso + shade panel + garment details · hood · head (back hair, ears, face, eyes, front hair, glasses) · near arms · held prop · hands.
Hands are drawn after the prop so the thumb sits over the edge it grips.

### 3.3 Props that matter
```tsx
<Character x={540} y={1500} height={700} pose={POSES.read}
  build="slim" skin="brown" hairStyle="hijab" headwearColor="pink" top="sweater" topColor="sky"
  bottom="longSkirt" bottomColor="forest" holdBoth={<Book x={0} y={30} size={115} open />} shadow />
```
`build` slim | regular | broad (vary it inside one cast); `top` tee | hoodie | shirt | sweater; `bottom` pants | skirt | longSkirt; `hairStyle` short | curly | wavy | long | bun | buzz | hijab; `glasses`, `smile`, `flip`, `anchor` feet | hip, `shadow`; `headgear` "helmet" | "caping" | any node + `headgearColor`: hats live in the HEAD frame (same pivot, they turn and tilt with the head), never placed by hand on top of a figure.

**Held props are in rig units**, not px: they inherit the character scale. A book open is `size` ≈ 110–120, a phone ≈ 150. A prop wider than the shoulders (≈ 300 units) is wrong.

### 3.4 Poses
Presets: `stand point wave think read meditate sitType sitRead walk(phase)` + action poses (§3.6) `deskRead deskWrite countCoins countPalm holdUp bow`. Hands: `relaxed fist point open hold pinch cup`; eyes `dots closed down` (`down` = looking at a desk/counter). Write new poses as data, not new drawing code:
- **Aim from screen coordinates** (`lib/aim.ts`), never by trying angles: `handAt(c, "R", X, Y, {hand, angle, fore})` puts the hand's grip point at scene px; `pointAt(c, X, Y)` aims the index finger (straight arm when out of reach) and turns the head; `placeInto(c, slot)` = pinch with fingers down over a slot. `c` = the same placement you pass to `<Character>`; the result is a Pose. The elbow goes to the lower side by default (no chicken wing). Verify with `handPositions(...).R.grip`. Low-level `reach()` stays for torso-frame poses.
- **Foreshortening**: an arm pointing at the camera cannot be drawn by rotation. Set `foreL/foreR` < 1 (e.g. 0.5) so the forearm shortens; this is how `read` keeps elbows down at the sides.
- **Cross-legged** front view uses `legs: "crossed"` (a drawn lap), because thighs pointing at the camera cannot be foreshortened by FK.
- **Turn**: `turn` 1 (default) = three-quarter head; 0 = frontal (use for direct address only); side view forces 1.

### 3.5 Sitting at a desk
Fit furniture to the character, not the reverse (`harness/sheets.tsx` `SeatedAt`, `examples/DeskScene.tsx`):
```ts
const seat = seatHeightFor(h);                       // feet flat on the floor
const hip = seatedHipY(floor - seat, h);             // anchor="hip"
const hands = handPositions({ x, y: hip, height: h, anchor: "hip", pose: POSES.sitType });
const surface = Math.max(hands.L.y, hands.R.y) + 22 * h / RIG.total;   // desk top just under the hands
```
Draw order: Chair → Character → Desk (`overhang` keeps its leg clear of the knees) → laptop. A side-view person uses `LaptopSide`, never the front `Laptop`. `seatedSide()` in `lib/scene.tsx` returns all of this (chair, character, desk, surface) in one call.

### 3.6 An action with a prop (read, write, count, show)
An action reads only when hands, prop and surface agree. Never place a desk or counter by eye, and never leave a prop resting against the belly.
| Action | Pose | Fit helper → furniture | Prop |
|---|---|---|---|
| reading at a desk | `deskRead` (front, `legs:"seated"`) | `seatedFront` → `DeskFront tall={fit.tall}` | `Book open lying`, width = `hands.R.x − hands.L.x` |
| writing | `deskWrite` | `seatedFront` → `DeskFront` | `holdR={<Pencil/>}` + `PaperSheet` under the hands |
| counting coins on a counter | `countCoins` | `standingBehind` (rest hand L) → `Counter tall={fit.tall}` | `holdR={<Coin/>}`, `Coins` stacks at `hands.R.grip.x` |
| counting into the palm | `countPalm` (`cup` + `pinch`) | none (standing) | `holdL` coins `edge`, `holdR={<Coin/>}` |
| showing an object | `holdUp` | none | `holdR` = coin, card, phone |
| leaning over a counter | `bow` (side) | counter behind the hands | — |
| dropping a coin into a container | `placeInto(fit.character, piggySlot(pig), "R", {fore: 0.9, angle: 40})` | `standingBehind` → `KitchenCounter tall={fit.tall}` | `holdR={<Coin/>}`, `PiggyBank` ≈ 0.18 H, slot ≥ 0.2 H from the shoulder sideways |
| pointing at a board | `pointAt(front, slot.point(points, i))` | `pairAtBoard` → `Whiteboard {...board}` | `Whiteboard points hero={i}`; `whiteboardSlot(board).point/at` |
**Holding, carrying, pouring, pulling, passing, typing (r10): never pose a hand by eye around a prop.** The prop gives the anchor and the hand follows (`gripOn`, `pour`, `give`), or the hand gives the point and the prop hangs from it (`carry`, `inHand`); `pull` returns the pose and the rope points; the free hand of anyone at a counter is `restOn` it. Draw with `<Held>` (body → props → hands). Vocabulary, signatures and sizes: `references/props-and-hands.md` §3; examples: `harness/hands-sheet.tsx`.
**Layering (the fix for hands cut by the desk top):** `<Character {...fit.character} layer="body"/>` → furniture → props lying on it → `<Character … layer="hands"/>` (same props both times). `<Fitted fit={fit} layer=… holdR=… top=…/>` is the short form: every Character prop passes through.
**Coins**: `size` = coin diameter, `count` = coins in ONE stack, `loose` (default true) adds one coin on its edge to the right; several stacks = several `<Coins/>`.
**Prop size, in units of the figure height H** (held props are in rig units: × 930/H): coin in a pinch 0.05 H (≈ 50 units, 2× real: hero props are drawn big), coin stack 0.05–0.06 H wide, phone 0.16 H, book lying open = hand gap ≈ 0.22 H, closed book held 0.12 H, laptop 0.3 H, desk lamp 0.25–0.3 H, desk surface: from the helper, counter top ≈ 0.47 H, desk top (seated, front) ≈ 0.28 H, door ≈ 0.75 H (a door shorter than half the figure means the building is a toy).

## 4. Drawing an object
Every object in `lib/objects.tsx` follows one recipe; new objects must too.
1. **Origin at bottom-centre** so it stands on `y` (objects never hang in the air; SLOP-L07). `size` = one named reference dimension, documented on the component.
2. **Base shapes** from `rrect`, `roundPoly` (polygon with rounded corners), `capsule`, `taper`: geometric, corners rounded 6–22 units, no perfect sharp boxes, no free blobs.
3. **One flat shade** on the right/bottom side (light from upper-left), same hue: `tone.shade`.
4. **One flat highlight** on the lit edge: a short `tone.light` or `white` stroke (width 4–9) or sliver.
5. **Every object has a story reason** you can say in one sentence (moon = it is night, clock at 23:45 = it is late, coin stacks = counting). No reason → delete it. Coins on the floor, a plant "for balance", a second lamp: out.
6. **Small details last**: thin lines (`ink` or `tone.line`, width ≈ 2.6–3 units), dots, a label bar. Stop when it reads at thumbnail size; more detail than one glance needs is noise.
```tsx
// pot: base → one shade → rim → highlight
<path d="M -70 -120 L 70 -120 L 54 -6 Q 52 0 44 0 L -44 0 Q -52 0 -54 -6 Z" fill={pot.base} />
<path d="M 26 -120 L 70 -120 L 54 -6 Q 52 0 44 0 L 14 0 Z" fill={pot.shade} />
<path d={rrect(-80, -142, 160, 30, 8)} fill={pot.base} />
<path d="M -66 -130 L 20 -130" stroke={pot.light} strokeWidth={5} strokeLinecap="round" />
```
Screens (`Laptop`, `Phone`) ship a placeholder UI. In a real scene pass the real screen (`Laptop screen={…}`, `Phone screen={…} hero`); a generic dashboard left on screen is SLOP S-V6. A held phone: the thumb on the bezel only (`references/new-object.md`, phone in hand).

### 4.1 An object the library does not have
**A prop someone holds or uses** (cup, jug, basket, net, boat, tool): write it as a `PropSpec` and build it with `buildProp` (`lib/prop.tsx`), copying the nearest worked spec in `lib/props.tsx` (`BOAT BASKET PITCHER NET CUP MUG`); render its `PropWorksheet` (silhouette → primitives → shade → highlight → key details → 120 px → true scale) and fix it there before it enters a scene. Recipe and template: `references/props-and-hands.md` §1–2. **Scenery** (mountains, fields, buildings, vehicles in the background): do not improvise a blob. Follow `references/new-object.md` (read it before drawing any new object): name the 3–6 key details that make it that thing → silhouette in one view, readable at ≈ 120 px → shape budget (hero ≤ 25, context ≤ 12, repeated ≤ 4) → rounded primitives → one shade + one highlight → key details ≥ 12 px apart → size in units of H → render next to a figure. Worked examples there: scooter, mountain range, sickle + rice bundle, outrigger boat. Built this way (`lib/outdoor.tsx`): `Scooter`, `Mountains` (hill/volcano/ridge), `Tree` (round/palm), `Facade` (ruko), `Sickle`, `RiceBundle`, `RiceClump`, `RiceField`; `lib/room.tsx` `Pie`.

## 5. Palette and tokens
- `lib/themes/tuntunly.ts` is the **only** file with hex values (brand values from `BRAND.md`, same names as the Tuntunly kit `tokens.ts`). Components read roles through `useTheme()`: `paper`, `paperShade` (contact shadows), `ink`, `skin.*`, `hair.*`, `cloth.*`, `accent.*`, `tint.*`.
- Each `cloth`/`skin`/`hair` entry is a `Tone` {base, shade, light, line} derived with `tone()` / `shift()` (hue fixed, lightness moved). Large pale fills (light pools, chart areas) use `tint.*`, a solid mix toward paper, never `opacity`.
- New brand: copy the theme file, change values, wrap the scene in `<VoxTheme theme={…}>`.
- Check: `grep -rnE "#[0-9a-fA-F]{3,6}\b" lib examples | grep -v themes/` must print nothing.

## 6. Grain
`<Grain width height />` as the **last** child of the root `<svg>`: two static `feTurbulence` layers (dark multiply + pale screen), fixed seed so it never flickers, default opacity 0.14. Above ~0.2 it reads as digital noise on dark clothes. A project that already has a grain tile (e.g. `kit/Grain.tsx`) can use that instead; use one grain per frame, not both.

## 7. Animation
- Move by **rotating at pivots**; never morph a limb path.
- Pose changes: `blendPose(a, b, spring(frame - start, fps))` (closed-form spring, slight overshoot allowed up to 1.06). Discrete fields (hand shape, view, eyes) switch at t = 0.5: hide that frame behind fast motion.
- Always add `idle(pose, frame, fps, seed)` to on-screen people: breathing + head/shoulder sway under 3°. Different `seed` per person so a crowd does not breathe in sync.
- Walking: `walk(phase)` in side view; advance x by ≈ 0.9 × height per stride; contact with the ground is automatic (the lowest shoe is pinned to `y` when `anchor="feet"`).
- Do not cut between `view: "front"` and `"side"` without a cut or a fast move covering it.

## 8. Do / don't
| Do | Don't |
|---|---|
| Fill shapes; put thin `ink` lines only inside | Stroke the silhouette |
| One shade + one highlight per material, flat | Gradients, blur, `opacity` to fake light |
| Three-quarter heads, dot eyes, no mouth or a tiny one | Frontal symmetric emoji faces, big ears, drawn noses |
| Vary `build`, skin, hair inside a cast | Same body for everyone with different hair |
| Darken a part that lies over a same-coloured part | Same colour on same colour (the arm disappears) |
| Size held props in rig units ≈ shoulder width or less | Props bigger than the person holding them |
| Place objects on a surface (origin bottom-centre) | Objects floating without footing |
| Furniture fitted to `handPositions` | Hands hovering in front of a desk |

## 9. Failure patterns found while building (check each sheet against these)
| Code | What was visible | Cause → fix | Check |
|---|---|---|---|
| VX01 | Airport-pictogram people | Narrow torso (2.1× face), long straight legs → widths in `rig.ts` | torso ≥ 2.8× face width |
| VX02 | Puffed-sleeve shoulders | Shoulder pivot outside torso → pivot inside the silhouette | arm cap below shoulder line at rest |
| VX03 | Boxing-glove hands / tiny mitten hands | Hand scale 1.45 / 0.9 → 1.22, slim relaxed hand | hand ≈ 0.6 face height |
| VX04 | Emoji face | Frontal default, wide eyes, big ears → three-quarter default | eye gap ≤ 0.3 face width |
| VX05 | Helmet hair | Smooth cap → tufted/curly silhouette + glint | silhouette has ≥ 3 lobes |
| VX06 | Waist shelf | Pelvis wider than shirt hem → pelvis ≤ hem width | no notch at the waist |
| VX07 | Invisible detail lines | Same-hue dark lines → `ink` | lines visible at 100 % crop |
| VX08 | Crab-claw grip | Two fists over the prop → `hold` hand: palm + thumb in front, fingers hidden | thumb over the edge |
| VX09 | Elbows flared at shoulder height | IK bend sign / no foreshortening → flip `bend`, `fore` < 1 | elbows below the chest |
| VX10 | Front laptop with a side-view typist; desk leg through the knee | Mixed views; desk not fitted → `LaptopSide`, `overhang` | same view for all props of one person |
| VX11 | Clone cast | One build → `build` slim/regular/broad | ≥ 2 builds in any group of 3+ |
| VX12 | Arm across the body vanishes, crease marks float like scribbles | Same colour over same colour → auto shade tone, no crease | crossing arm has a different value |
| VX13 | Grain as TV noise | Opacity 0.22, high frequency → 0.14 | grain invisible on paper at thumbnail |

| VX14 | Window frame drawn as a thick black line | Outline habit → `Window`: frame, mullions and sill are filled trim material with one shade | no ink stroke wider than 3 units on architecture |
| VX15 | Top 40 % of a 9:16 frame empty, subject small in the lower third | No vertical layout → §10 zones, figure 0.6–0.7 × frame height | `kosong.py` passes; face inside the focus band |
| VX16 | Hands crossed on the chest, coin a speck, book on the belly | Action without a pose/prop/surface triple → §3.6 table, `layer` | prop ≥ 0.05 H, hand touches prop and prop touches a surface |
| VX17 | Night scene with invented colours; wall and floor one value | No backdrop roles → `Backdrop mode="night"` (theme `scene` roles) | `valueGap(wall, floor) ≥ 10` |
| VX18 | Sun = plain disc, lamp halo = transparent circle, moon = disc covered by a sky disc | → `Sun` (shade + glow steps), `LightPool` (solid steps), `Moon` (real crescent) | no `opacity`, no fill-coloured cover-ups |
| VX19 | Building smaller than the person in front of it | Scale by eye → door ≈ 0.75 H, crop the facade instead of shrinking it | door/figure ratio ≥ 0.7 |
| VX20 | Pointing finger lands on a friend's shoulder; both figures cut by the frame; board hidden | Two figures at single-figure size, angles guessed → §10.1 recipe, `pointAt` | `--check` passes |
| VX21 | Elbow raised at shoulder height reaching down into something (chicken wing), wrist folded back | `reach()` bend guessed, slot too close to the shoulder → `handAt`/`placeInto` (elbow low), slot ≥ 0.2 H sideways, hand angle ≈ 40° | elbow below the hand |
| VX22 | Lamp cone painted over the book it lights; big wall pool + cone together | Cone drawn last → `DeskLamp part` order; one light shape | prop text visible inside the cone |
| VX23 | Morning window shows a lilac sky | Sky = brand blue + paper only → theme day sky, `Window dawn` | sky reads blue at thumbnail |
| VX24 | New object = a smooth blob (scooter as one orange shape, cone mountain, unreadable sickle) | No design process → §4.1 recipe | you can name it from its silhouette at 120 px |
| VX25 | Field/waves as a dense texture that competes with the figure | Repeats everywhere at one detail level → repeat budget + quiet zone (`references/outdoor.md`) | `--check` BUSY passes |
| VX26 | Saturated far buildings/mountains beat the hero | No depth → `depth` 1/2 (`fadeTone`), max 3 planes | backdrop less saturated than the figure (ramai.py) |
| VX27 | Fingers over the phone screen; hat/helmet floating above the head | Prop at the hand centre; hat placed by scene coords → `Phone hero` offset, `headgear` in the head frame | `--check` HERO passes; hat tilts with `head` |
| VX28 | Secondary figures tiny next to the main one | Seated height guessed → students ≥ 0.75 × the teacher's scale | `--check` SCALE passes |
| VX29 | Improvised held prop: boat as one tilted plane, milk jug the size of a teapot, net as a ball | Drawn inline by eye → `PropSpec` + worksheet (§4.1) | silhouette panel nameable; size within `sizeH` |
| VX30 | Carried basket tilted, handle beside the hand; hand angles guessed around a prop | Prop rotated/moved by hand → `carry` / `gripOn` / `pour` (§3.6) | 100 % crop: fist closed on the anchor, hanging prop plumb |
| VX31 | Customer hands limp in the air, or a hanging hand drawn over the counter | No job for the free hand → `restOn` the surface, `give` to receive | every hand at a counter touches the counter or a prop |
| VX32 | People ≈ 25 % of the frame height in the lower third, top half empty sky/wall | Scene composed by hand → shot template (§1.1) | `--check` FILL passes |
| VX33 | Buyer's hand beside the bowl, handover that never happens | Hands posed separately from the object → `exchange`/`use`/`touch` + `<Shot contacts>` | `--check` CONTACT passes |
| VX34 | Rain under a clear blue sky; far buildings more saturated than the people | Sky and weather chosen separately → one `mood` | ramai.py: backdrop chroma < figure |

## 10. Free scenes (advanced): backdrop, light, composition (9:16)
Use a template (§1.1) first; this section is for scenes no template covers, and explains what the templates encode.
- **Backdrop from roles, not invented hues.** `<Backdrop width height ground mode="day"|"night" outdoor?/>` reads `useScene()[mode]`: `sky wall wallShade floor floorShade trim glow light`. Night = the brand blue stepped down (wall L* 27, floor 13, window sky 10); day = paper wall, pale blue sky, sand street. A theme without `scene` falls back to tuntunly's. New brand: give its theme a `scene` block and check `valueGap()` ≥ 10 for wall/floor and sky/wall.
- **Architecture** (`lib/scene.tsx`): `Window` (children = Moon/Sun/stars inside the panes), `WallClock time`, `Door`, `DeskFront` (front desk with modesty panel), `Counter` (warung etalase), `Shop` (facade); `lib/room.tsx`: `KitchenCounter` (standing height, open `shelf`), `Whiteboard` (+ `whiteboardSlot`), `PiggyBank` (+ `piggySlot`). All filled, one shade, one highlight, no outline.
- **Light is a flat shape**: `LightPool` (two solid glow steps on the wall), `DeskLamp on mode="night" facing` (cone in the scene light colour, landing on the prop, not across a face or torso), `Sun` (halo steps, optional rays). Never `opacity`, blur or gradient. **Light sits behind what it lights**: `<DeskLamp part="light"/>` → book/paper → `<DeskLamp part="lamp"/>`; one light shape per lamp (cone OR a pool no wider than ≈ 1.3 × the lamp, centred on its head), never both at full size.
- **Sky**: day = clear light blue (theme `day.sky`); morning/evening = `<Window dawn>` (two warm `horizon` steps low in the glass, sun low behind a mullion). A lilac or grey sky reads as dusk.
- **Composition 1080×1920** (`FRAME_9x16`): 0–380 px calm field for a caption (wall or sky; a sign is fine); focus band 620–1300 px holds face + hands + hero prop; ground line 1400–1700 px. One focus per frame: the hero prop is the highest-contrast small shape; big furniture takes a muted colour. Figure size: `FIG_9x16` (the 1080 px width is the limit, not the height):

| Scene | `height` | Note |
|---|---|---|
| 1 seated, front desk | 1280 | `seatedFront` + `DeskFront` ≈ 1000 wide |
| 1 seated, side view + desk + lamp | 1100 | the desk runs sideways; 1300 crops the lamp |
| 1 standing behind a counter | 1220 | ground ≈ 1700–1820; counter with `shelf` (no dead colour band) |
| 1 standing + hero object | 1150 | |
| 2 people + board | 1000 / 900 | `pairAtBoard` (§10.1) |
| crowd 3–5 | ≈ 720 | two depth rows, back row 0.85 × and feet 40–80 px higher |

Crop furniture and buildings at the frame edge rather than shrinking them. `python3 harness/kosong.py frame.png` fails when a background-only band (rows ≥ 75 % one colour) longer than 22 % of the height sits outside the caption zone; it does not judge subject size, so check the focus band by eye.

### 10.1 Two or more people
A front figure with arms down is ≈ 0.36 × `height` wide, so two side by side at 1180 cannot share 1080 px with a board. Recipe (`pairAtBoard`, details and the crowd variant in `references/multi-figure.md`): the actor (who points or acts) in front at one side, the partner 0.9 × and 60 px higher at the other (= further back, drawn first), the board's writing area ABOVE the shoulders between them so a gesture never crosses a body; heads never overlap; each figure fully inside the frame unless it is a cropped extra (`cropOk`).
`render.mjs --check` samples the real geometry (tags written by `Character`) and fails on: EDGE (head/torso/arm/hand outside the frame; legs may leave through the bottom), TOUCH (a hand or arm on another figure; `allowTouch` for a handshake), HEAD (a head covered by another figure), FOCUS (`data-vox-focus` prop such as the board or piggy bank > 20 % covered by figures). r9 adds HERO (a `data-vox-hero` shape, e.g. `Phone hero`, > 15 % covered by a hand or figure), FACE (a head > 25 % covered by its own arms/hands), SCALE (a head < 0.6 × the largest; `extra` exempts a deliberate far figure) and BUSY (`harness/ramai.py`: edge density around the figures > 0.8 × the figures' own; it also warns when the backdrop is more saturated than the figures). Give figures a `name` so the report is readable.

### 10.2 Outdoors and focus
Outside a room read `references/outdoor.md` first: max three depth planes (far `depth={2}` pale, middle 1, near 0), horizon at 0.47–0.55 × the height, repeat budget (far none, middle ≤ 2 simple rows, near ≤ 4 at the frame sides, a quiet zone around the figure), one hero with the highest contrast, a muted backdrop, context objects (a parked scooter) in a calm colour separated by value.

### 10.3 Layering for a moving camera
A scene that a video camera will push, pull or pan must be built in depth layers, not as one flat drawing, so the camera can
parallax (worked: `projects/tuntunly-vox/kit/Kamera.tsx`, `ep01/kamera.ts`).
- Group shapes by depth: **bg** (sky, sea, far hills: k ≈ 0.3–0.5) · **mid** (floor/sand whose back edge shows, far side of a
  street: k ≈ 0.85) · **char** (people, props, the ground their feet touch, diagram labels: k = 1) · **fg** (one calm shape near
  the lens: k ≈ 1.3). Layer k moves as zoom s^k with focus shifted k of the way; screen grain is never in a layer.
- Everything that stands on a surface shares that surface's layer (feet never slide); a hand and the thing it touches differ
  by k ≤ 0.05 (pointing still lands).
- Extend overlapped planes 300–400 px past the frame and under the plane in front, so parallax never opens a gap.
- Keep the scene readable at the strongest zoom it gets: a person at the frame edge must keep the body in frame, not only a hand.

## 11. QA before handing a drawing over
1. Render the sheet (`node harness/render.mjs`), open it, then crop key figures at 100 %.
2. Put it next to the project's own reference crops (`harness/banding.py sheet.png out.png ref.png:x,y,w,h … --zoom x,y,w,h`); third-party crops stay out of git.
3. Walk VX01–VX34 and §8; for a scene also §10, `--check` and `kosong.py`. For anything that moves, render a strip (see `motion-strip` in `harness/sheets.tsx`) and check joints in every sampled frame.
4. `npx tsc -p .` passes; the hex grep (§5) prints nothing.
5. §12 is done for every scene.

## 12. Self-critique (mandatory, never skipped)
A scene is not finished when it renders or when `--check` passes: both were true for every 6/10 blind-test scene. Why this step exists: the defects that cost the most (a prop that does not read, a hand that does not hold, a second focus) are only visible side by side with a good drawing at 100 %.
1. Render with `--kritik`. It writes `<out>/kritik/<scene>.png`: the scene, 2–3 anchors (reference frames from `harness/anchors.sh`, else `anchors/own/`) and 100 % crops of every hand and of the props nearest to the hands. Never commit `kritik/local/` (third-party frames).
2. Look at the crops before the whole frame. Write the **three worst defects** in the round's `KRITIK.md`, one each for PROP (reads from its silhouette? size in H? tilted by itself?), HAND (fingers closed on the handle/rope/edge? free hand resting, not limp?) and COMPOSITION (one focus; face + hands + hero in the focus band; backdrop calmer than the figure). "Nothing" is allowed only with the crop that proves it.
3. Fix those three, render again **once** with `--kritik`, keep both sheets (`draf1`, `final`), note what is still weak. Then hand over.

Known limits: no back view; a 20–40° shaded arm keeps a small shoulder notch at 100 % crop; walk arms swing only ±16°; side-view gestures are limited to reaching/holding (Exchange); template limits in `references/shots.md` §6.
