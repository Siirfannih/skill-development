// library/demo/scenes.tsx: the three blind-test-6 scenes rebuilt ONLY with EASY.md + the library (no new drawing).
//   node harness/render.mjs library/demo --entry library/demo/scenes.tsx --kritik
import React from "react";
import {
  shot, Shot, Cast, person, act, exchange, touch, rest, withPose, sizeFor, handOnShoulder, BodyAnchors, chestOf, neckOf,
  PlasticBag, PLASTIC_BAG, Scale, Stethoscope, STETHOSCOPE, StethoscopeTube, WateringCan, Clipboard, CLIPBOARD, carryIt,
  Calendar, Window, Cart, Facade, Tree, Plant, Stream, propPoint, WATERING_CAN, type PropPlace,
} from "..";

// ================================================================ 1. doctor checks a child, the mother beside him
// Template Pair (doctor = hero, mother = partner) + the child standing between them (a child slot at 0.55 W).
export const Scene1: React.FC = () => {
  const L = shot("Pair", { mood: "indoor", names: ["dokter", "ibu"] });
  const H = L.hero.height;
  let doc = person("sari", L.hero, { view: "side", outfit: "dokter" });
  doc = { ...doc, pose: { ...doc.pose, torso: 10, head: 12, eyes: "down" }, allowTouch: true };
  const ibu0 = person("rina", L.partner!, { view: "side", flip: true });
  const kid = person("dika", { x: 0.56 * L.w, y: L.hero.y + 20, height: H, name: "anak" }, { view: "3q", flip: true });
  // stethoscope: the disc on the child's chest, the doctor's near hand pinches its stem
  const chest = chestOf(kid);
  const piece = { x: chest.x - 0.01 * H, y: chest.y, at: "face", size: 0.085 * H, angle: -62 };
  const st = touch(doc, STETHOSCOPE, piece, "grip", { side: "R", hand: "pinch" });
  // far hand: the clipboard hangs at her side, behind the body
  const cb = carryIt(withPose(doc, st.pose), "L", CLIPBOARD, { size: sizeFor(CLIPBOARD, H) * 0.9, anchor: "grip", out: 0.02 });
  // mother: near hand on the child's shoulder
  const sh = handOnShoulder({ ...ibu0, allowTouch: true }, kid);
  const ibu = { ...ibu0, pose: sh.pose, allowTouch: true };
  const docP = { ...doc, pose: cb.pose, farHand: "body" as const };
  return (
    <Shot layout={L} caption="Periksa dulu ya" contacts={[...st.contacts, ...cb.contacts, ...sh.contacts]}
      bg={<>
        <Window x={0.8 * L.w} y={L.planes.far - 0.18 * H} size={300} />
        <Calendar x={0.15 * L.w} y={L.planes.far - 0.3 * H} size={0.15 * H} />
      </>}>
      <Cast people={[ibu, { ...kid, allowTouch: true }, docP]} back={<Clipboard {...cb.place} />}>
        <StethoscopeTube neck={neckOf(doc)} w={neckOf(doc).w} piece={piece} />
        <Stethoscope {...piece} />
      </Cast>
      <BodyAnchors list={[sh.body]} />
    </Shot>
  );
};

// ================================================================ 2. market: the seller hands over a bag of chili
export const Scene2: React.FC = () => {
  const L = shot("Exchange", { mood: "day", counter: true, names: ["penjual", "pembeli"] });
  const seller = person("joko", L.hero, { view: "side", fill: true });
  const buyer = person("sari", L.partner!, { view: "side", fill: true });
  const H = seller.height!, top = L.surface!.y;
  // the bag hangs by its ears ABOVE the counter (bottom ≈ 0.04 H over the top), between the two
  const ex = exchange(PLASTIC_BAG, seller, buyer, { from: "ears", to: "under", size: sizeFor(PLASTIC_BAG, H), at: { x: L.prop.x, y: top - 0.15 * H }, giverHand: { hand: "fist", angle: 10 } });
  const r1 = rest(withPose(seller, ex.giver), "L", seller.x + 0.07 * H, top + 4);
  const r2 = rest(withPose(buyer, ex.receiver), "L", buyer.x - 0.04 * H, top + 4);
  return (
    <Shot layout={L} caption="Seperempat kilo" contacts={[...ex.contacts, ...r1.contacts, ...r2.contacts]}
      bg={<Tree x={0.5 * L.w} y={L.planes.far} size={620} depth={2} simple />}>
      <Cast people={[{ ...seller, pose: { ...r1.pose, eyes: "down" } }, { ...buyer, pose: r2.pose }]}>
        <Cart x0={-40} x1={L.w + 40} top={top} bottom={L.h + 120} color="sand" sign="CABAI" signX={L.w / 2} />
        <Scale x={0.11 * L.w} y={top + 4} size={0.13 * H} />
        <PlasticBag {...ex.place} hero />
      </Cast>
    </Shot>
  );
};

// ================================================================ 3. a child waters the plants at dusk
export const Scene3: React.FC = () => {
  const L = shot("HeroFull", { mood: "dusk", names: ["anak"] });
  const kid = person("ayu", L.hero, { view: "side", fill: true });
  const H = kid.height!;
  const plant = { x: L.prop.x - 0.04 * L.w, y: L.prop.y, size: 0.34 * H };
  const pot = { x: plant.x - 0.02 * H, y: plant.y - (plant.size / 300) * 130 };
  // the spout stays above the leaves; the stream falls from it into the pot
  const a = act(kid, "pour", { prop: WateringCan, target: { x: pot.x - 0.06 * H, y: plant.y - plant.size * 0.95 }, size: 0.2 * H, hero: true });
  const spout = a.place ? a.place : undefined;
  // two-handed, like a child: the far hand supports the can at its back
  const sup = a.place ? touch(a.who, WATERING_CAN, a.place, "back", { side: "L", hand: "hold" }) : undefined;
  const who = sup ? { ...a.who, pose: sup.pose } : a.who;
  return (
    <Shot layout={L} caption="Sore di halaman" contacts={[...a.contacts, ...(sup?.contacts ?? [])]}
      bg={<>
        <Facade x={0.2 * L.w} y={L.planes.far} size={640} floors={2} depth={2} color="cream" />
        <Tree x={0.88 * L.w} y={L.planes.mid} size={520} depth={1} simple />
      </>}>
      <Plant x={plant.x} y={plant.y} size={plant.size} />
      <Cast people={[who]}>
        {spout ? <Stream from={streamFrom(spout)} to={pot} width={10} /> : null}
        {a.item}
      </Cast>
    </Shot>
  );
};
const streamFrom = (p: PropPlace) => propPoint(WATERING_CAN, p, "spout");

export const SHEETS = [
  { name: "scene1", w: 1080, h: 1920, render: () => <Scene1 /> },
  { name: "scene2", w: 1080, h: 1920, render: () => <Scene2 /> },
  { name: "scene3", w: 1080, h: 1920, render: () => <Scene3 /> },
];
