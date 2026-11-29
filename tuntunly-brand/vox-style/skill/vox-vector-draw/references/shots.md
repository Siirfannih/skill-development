# Shot templates, interaction solvers, moods (r11)

Why this exists: blind tests 4 and 5 stalled at ±6.5/10 although props and hands were fine. What failed was the SCENE:
small figures in the lower third with an empty top, hands near an object but not on it, a "rain" scene under a clear blue
sky, a backdrop more saturated than the people. Rules did not fix it; a layer that already holds the composition does.
Code: `lib/shots.tsx`, `lib/interact.tsx`, `lib/mood.tsx`, `lib/sets.tsx`, `lib/props2.tsx`. Examples: `harness/sheet-r11.tsx`
(every template filled), `rounds/r11/scenes.tsx` (blind test 5 redone).

## 1. Templates (`shot(kind, opts)` → layout)

| Kind | When | Figure | Slots it gives |
|---|---|---|---|
| `HeroMedium` | one person talks, shows, holds something | H 2000, waist up, fill ≥ 0.6 | `hero`, `prop` (chest), `backing` |
| `HeroFull` | one person beside a big object (bike, boat, cart) | H 1250 head to toe | `hero`, `prop` (on the ground, the other side) |
| `Exchange` | serah-terima, paying, serving | 2 × side view, H 1650 (1820 with `counter`) | `hero`, `partner`, `prop` (between them), `surface` |
| `HeroAtWork` | working at a bench (standing) or on the floor (`crouch`) | H 1750 / crouch H 1650 | `hero`, `prop`, `surface` (standing) |
| `CloseProp` | hands + one object | H 3300, chin above the frame, table at 0.68 | `hero` (cropOk), `prop` (on the table), `surface` |
| `OutdoorHero` | walking/standing outside, weather | H 1300 | `hero`, `planes.far/mid`, rain kept out of `quiet` |
| `Pair` | two people talk / point | front H 1260, back 0.92 × | `hero`, `partner`, `prop` |

Options: `mood`, `text` ("top" default, "bottom", "none"; a raised umbrella or a close-up needs "none"/"bottom"),
`side` ("R" mirrors the layout), `counter`, `crouch`, `backing` (default on indoors), `names`.
Slots are placements (`x, y, height, anchor, flip, name`): spread them into the person, add `pose`, `build`, clothes.
Do not move a slot by more than ≈ 5 % of the width; if the story does not fit the template, pick another template.

Measured while building: two FRONT-view people cannot share 1080 px at a medium crop (0.36 H wide each), so `Exchange`
uses side views; side-view arms that hold something close fold the elbow behind the back, so `exchange` foreshortens the
forearm to 0.75 and the template puts the object just above the counter, not at chest height. A near arm bent in front of
a side-view torso now takes the light tone (it vanished into the same colour).

## 2. Draw order inside `<Shot>`

`<Shot layout bg contacts caption>` draws: mood backdrop → backing disc → `bg` (set pieces, depth 1/2) → rain behind →
children → sparse rain in front (outside `quiet`) → `fg` → contact markers → caption → grain. Inside, use
`<Cast people={[...]} back={...}>props</Cast>`: every body → props → every hand, so two people's fingers both close over
one object. `back` = props behind all bodies (bags in a far hand; give that person `farHand: "body"`).

## 3. Interaction solvers (`lib/interact.tsx`)

| Call | Does | Returns |
|---|---|---|
| `exchange(spec, giver, receiver, {from, to, at?, size, giver2?, receiver2?})` | object between two people, giver hand on `from`, receiver on `to`; `*2` = the other hand on another anchor | `place, giver, receiver, contacts` |
| `use(who, tool, target, {tip, handle, size, spin?})` | tool tip on the work point, turned so the handle points to the shoulder, fist on the handle | `pose, place, contacts` |
| `touch(who, spec, place, anchor, {side?, hand})` | hand on an anchor of a placed prop | `pose, contacts` |
| `holdIt(who, side, spec, handPt, {anchor, size, angle})` | hand at a point, prop hangs from it (umbrella, sign) | `pose, place, contacts` |
| `carryIt(who, side, spec, {size, out})` | bag/basket hanging plumb from the fist | `pose, place, contacts` |
| `pourIt(who, side, spec, {target, tilt, size})` | spout over the target, fist on the handle | `pose, place, stream, contacts` |
| `rest(who, side, x, y)` | free hand flat on a surface (counts as a job) | `pose, contacts` |

Chain them on one person with `withPose(who, previous.pose)`. Leave `side` out and the solver takes the hand nearer the
object (`sideToward`, flip-safe: with `flip` the "L" arm is drawn on screen-right). Each solver tries forearm lengths and
both elbow sides and keeps the closest; out of reach shows up as a CONTACT failure, fix it by moving the PERSON.

**Check.** Pass all contacts to `<Shot contacts>`. `render.mjs --check` then fails `CONTACT` when the assigned hand is
farther than `tol` (0.025 H) from its point OR the prop's anchor as drawn (invisible marker inside every built prop) is
not there (a prop nudged after solving: `rounds/r11/cek-kontak-gagal.tsx`), warns `FREE` for a hand with no job, and
fails `FILL` when the hero fills less of the frame height than the template asks.
`hero` on a prop held by two hands (cup, bowl) fails HERO by design (the hands cover > 15 %): tag it `focus` instead.

## 4. Moods (`lib/mood.tsx`)

`day dusk night rain indoor indoorNight`: one call sets sky, wall, floor, haze, backing colour and weather together.
Rain = grey sky + low clouds, darker wet street, puddles, pale streaks (never saturated blue), no sun. Every background
colour goes through `bgTone/bgColor` (or `useBgTone`), and `Facade/Tree/Mountains/RiceField` inside a Shot fade into the
mood's haze and desaturate, so the backdrop stays under the hero (`ramai.py` warns when it does not).

## 5. Set pieces and props added

`lib/sets.tsx`: `Cart` (counter / cart front, sign, optional wheel), `Pegboard` (workshop wall: hole grid, hanging
tools, spare tyre), `CanShelf`. `lib/props2.tsx` (from blind test 5, reworked): `BOWL` (rimL/rimR/under), `POT` (steel
stock pot), `Steam`, `UMBRELLA` (long shaft: canopy clears the head when the hand is at the chest), `BAG`, `WRENCH`
(jaw/tip, handle), `BIKE` (rearAxle, rimTop, saddle). Pose `POSES.crouch` (side view squat, ≈ 0.66 H tall).

## 6. Known limits

Exchange only in side view; the second of two bags in one hand hides behind the first; a crouched figure working on a
wheel reads as behind the bike (the wheel overlaps the knee); free scene drawing (SKILL §10) is still the fallback for
crowds and anything no template covers.
