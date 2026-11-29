# EASY mode: assemble a scene from the asset library (for small models)

You assemble; you do not draw. Every person, vehicle, tool and held object comes from the library
(`library/`, catalogue `library/CATALOG.md`). Why: people, props and hand contacts drawn from scratch are where scenes
fail; the library assets are reviewed one by one, and the solvers put every hand on its object. One import gives everything:
`import { … } from "../library";` (path relative to your scene file).

## The flow (mandatory, in this order)
1. **Template** (one beat per frame): `const L = shot(kind, { mood, names, counter?, crouch?, side? })`.
   `HeroMedium` 1 person waist up · `HeroFull` 1 person + big object on the ground · `Exchange` 2 people hand an
   object over (`counter: true` = across a stall/counter) · `HeroAtWork` bench or `crouch` · `CloseProp` hands + object ·
   `OutdoorHero` 1 person outside · `Pair` 2 people (+ a child slot you add between them, see the example).
2. **Cast** (never invent a person): `const a = person("rina", L.hero, { view: "side", outfit?, flip? })`.
   Members: `budi` man · `rina` woman in hijab · `sari` woman (outfits `dokter`, `guru`) · `joko` trader/worker
   (`petani`, `kemeja`) · `wati` elder · `andi` student · `dika` boy ±7 · `ayu` girl ±6. A child next to an adult
   keeps its own scale (0.72); a child alone in a shot: `{ fill: true }`. Views: `front` `3q` `side`.
3. **Props**: only rows with `status: ok` in `library/CATALOG.md`. Size = `sizeFor(SPEC, H)` (H = the holder's
   `height`), never a guessed px number. Each prop lists its anchors (where a hand closes).
4. **Interaction** (hands are solved, never posed by eye):
   - one person: `act(p, "hold" | "carry" | "give" | "receive" | "pour" | "phone" | "type" | "write" | "point" | "wave" |
     "think" | "sit" | "crouch" | "walk" | "stand", { prop: PlasticBag, target })` → `{ who, item, contacts, back }`.
   - two people + one object: `exchange(SPEC, giver, receiver, { from, to, size, at: L.prop })` (lib/interact).
   - person ↔ person: `handOnShoulder(who, of)`, `holdHands(a, b)` → draw `<BodyAnchors list={[r.body]} />` and set
     `allowTouch: true` on both people. Tool on a point: `use`; hand on a prop: `touch`; free hand on a counter: `rest`.
   - chain several jobs on one person with `withPose(p, previous.pose)`. Every hand gets a job or hangs on purpose.
5. **Mood / weather**: the `mood` of step 1 (`day dusk night rain indoor indoorNight`) sets sky, walls, weather and
   background saturation together. Background pieces: `Facade`, `Tree`, `Window`, `Cart`, `CanShelf` with `depth={2}`
   (far) or `{1}`; at most 3 background objects, each with a story reason.
6. **Camera (optional, video)**: move layers, not people: background × 0.3, people × 1.0 of the same pan; zoom ≤ 1.08.
7. **Render + check**: `node harness/render.mjs <out> --entry <scene.tsx> --check` (or `--kritik`). Must pass:
   CONTACT, EDGE, HERO/FOCUS, FILL, BUSY. Warnings FREE are allowed only for a hand you meant to hang. BUSY fails →
   remove a background piece. A pointing target out of reach straightens the arm; a target near the shoulder folds it.
8. **One fix round**: look at the PNG and the `kritik/` crops; fix the worst of prop / hand / composition by moving
   people or the prop placement (never by drawing new shapes); render once more. Then hand over.

## Forbidden
- Drawing a new complex asset: a person, vehicle, tool, appliance, animal, held object. Simple background shapes
  (a wall band, a shelf plank, a sign rectangle) are fine.
- Moving a template slot by more than ±5 % of the width; a story that does not fit = another template.
- Props with `status: draft`; guessed sizes; hands placed with raw angles.
**A prop you need is missing**: write `REQUEST.md` next to your scene (name, size in H, grip anchors, the scene it is
for) and use the nearest catalogue prop instead (e.g. a `Parcel` for any box, `Bag` for a tote).

## Example (complete): the market seller hands a bag of chili over the stall
```tsx
import { shot, Shot, Cast, person, exchange, rest, withPose, sizeFor, PlasticBag, PLASTIC_BAG, Scale, Cart, Tree } from "../library";
export default function Scene() {
  const L = shot("Exchange", { mood: "day", counter: true, names: ["penjual", "pembeli"] });
  const seller = person("joko", L.hero, { view: "side", fill: true });
  const buyer = person("sari", L.partner!, { view: "side", fill: true });
  const H = seller.height!, top = L.surface!.y;
  // the bag hangs by its ears above the counter; a fist lifting it (not the default edge grip) reads as handing over
  const ex = exchange(PLASTIC_BAG, seller, buyer, { from: "ears", to: "under", size: sizeFor(PLASTIC_BAG, H),
    at: { x: L.prop.x, y: top - 0.15 * H }, giverHand: { hand: "fist", angle: 10 } });
  const r1 = rest(withPose(seller, ex.giver), "L", seller.x + 0.07 * H, top + 4);
  const r2 = rest(withPose(buyer, ex.receiver), "L", buyer.x - 0.04 * H, top + 4);
  return (
    <Shot layout={L} caption="Seperempat kilo" contacts={[...ex.contacts, ...r1.contacts, ...r2.contacts]}
      bg={<Tree x={L.w / 2} y={L.planes.far} size={620} depth={2} simple />}>
      <Cast people={[{ ...seller, pose: r1.pose }, { ...buyer, pose: r2.pose }]}>
        <Cart x0={-40} x1={L.w + 40} top={top} bottom={L.h + 120} color="sand" sign="CABAI" signX={L.w / 2} />
        <Scale x={0.11 * L.w} y={top + 4} size={0.13 * H} />
        <PlasticBag {...ex.place} hero />
      </Cast>
    </Shot>
  );
}
```
Worked scenes: `library/demo/scenes.tsx` (doctor + mother + child, market, child watering at dusk).
