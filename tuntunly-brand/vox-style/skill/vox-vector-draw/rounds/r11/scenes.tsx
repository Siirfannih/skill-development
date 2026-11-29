// rounds/r11/scenes.tsx: the three blind-test-5 scenes, redone ONLY with shot templates + interaction solvers + moods.
//   node harness/render.mjs rounds/r11 --entry rounds/r11/scenes.tsx --kritik
import React from "react";
import {
  shot, Shot, Cast, exchange, use, touch, carryIt, holdIt, rest, withPose,
  Bowl, BOWL, Pot, Steam, Umbrella, UMBRELLA, Bag, BAG, Wrench, WRENCH, Bike, BIKE,
  Cart, Pegboard, CanShelf, Facade, Tree, Puddle, POSES, walk, propPoint, type Pose,
} from "../../lib";

// ================================================================ 1. bakso: the seller hands the bowl over the cart
// Template Exchange (counter = the cart). Story beat chosen for the single frame: the HANDOVER (both hands on the bowl),
// the pot behind it still steaming says "just poured".
export const Scene1: React.FC = () => {
  const L = shot("Exchange", { mood: "day", counter: true, names: ["penjual", "pembeli"] });
  const side = { ...POSES.stand, view: "side" as const, look: 1 };
  const seller = { ...L.hero, build: "broad" as const, pose: { ...side, head: 10, eyes: "down" as const } as Pose };
  const buyer = { ...L.partner!, build: "slim" as const, pose: { ...side, head: -2, smile: true } as Pose };
  // near hands on the two rims, just above the cart top; both far hands rest on the cart (every hand has a job)
  const ex = exchange(BOWL, seller, buyer, { from: "rimL", to: "rimR", size: L.prop.size, at: L.prop });
  const top = L.surface!.y;
  const r = rest(withPose(seller, ex.giver), "L", seller.x + 0.03 * seller.height, top + 4);
  const rb = rest(withPose(buyer, ex.receiver), "L", buyer.x - 0.03 * buyer.height, top + 4);
  const potX = L.w * 0.13;
  return (
    <Shot layout={L} contacts={[...ex.contacts, ...r.contacts, ...rb.contacts]}
      bg={<>
        <Facade x={190} y={L.planes.far} size={640} floors={3} depth={2} color="cream" />
        <Facade x={900} y={L.planes.far} size={600} floors={3} depth={2} color="sky" />
        <Tree x={1030} y={L.planes.mid} size={560} depth={1} simple />
      </>}>
      <Cast people={[
        { ...seller, pose: r.pose, top: "shirt", topColor: "blue", collarColor: "cream", skin: "brown", hairStyle: "short", hair: "black", bottomColor: "ink" },
        { ...buyer, pose: rb.pose, top: "hoodie", topColor: "green", skin: "light", hairStyle: "curly", hair: "brown", bottomColor: "forest" },
      ]}>
        <Cart x0={-40} x1={L.w + 40} top={top} bottom={L.h + 120} color="sky" sign="BAKSO" signX={L.w * 0.5} />
        <Pot x={potX} y={top + 4} size={0.12 * seller.height} />
        <Steam x={potX} y={top - 0.13 * seller.height} size={120} n={2} />
        <Bowl {...ex.place} hero />
      </Cast>
    </Shot>
  );
};

// ================================================================ 2. a mother walks in the rain: umbrella + two bags
// Template OutdoorHero, mood rain: grey sky, low clouds, wet street, puddles, muted buildings, pale rain streaks.
export const Scene2: React.FC = () => {
  const L = shot("OutdoorHero", { mood: "rain", text: "none", names: ["ibu"] });
  const H = L.hero.height;
  const ibu = { ...L.hero, build: "regular" as const, pose: { ...walk(0.15), torso: 4, head: 4, look: 1 } as Pose };
  // far hand (L) carries the two bags behind the body; near hand (R) holds the umbrella up in front of the chest
  const bags = carryIt(ibu, "L", BAG, { size: 0.19 * H, out: 0.17 });
  const umb = holdIt(withPose(ibu, bags.pose), "R", UMBRELLA, { x: ibu.x + 0.24 * H, y: L.hero.y - 0.6 * H }, { anchor: "handle", size: 0.6 * H, angle: 3 });
  const bag2 = { ...bags.place, x: bags.place.x - 0.1 * H, size: 0.17 * H, angle: -10 };
  return (
    <Shot layout={L} contacts={[...bags.contacts, ...umb.contacts]}
      bg={<>
        <Facade x={170} y={L.planes.far} size={620} floors={3} depth={2} color="cream" />
        <Facade x={860} y={L.planes.far} size={600} floors={3} depth={2} color="sky" />
        <Tree x={1010} y={L.planes.mid} size={560} depth={1} simple />
        <Puddle x={250} y={1830} w={330} />
        <Puddle x={850} y={1760} w={260} />
      </>}>
      <Cast people={[{ ...ibu, pose: umb.pose, top: "sweater", topColor: "orange", bottom: "longSkirt", bottomColor: "forest", skin: "tan", hairStyle: "hijab", headwearColor: "pink", farHand: "body", shadow: true }]}
        back={<><Bag {...bag2} vars={{ color: "green", goods: "bread" }} /><Bag {...bags.place} /></>}>
        <Umbrella {...umb.place} hero />
      </Cast>
    </Shot>
  );
};

// ================================================================ 3. a mechanic crouches at a bike wheel with a wrench
// Template HeroAtWork crouch, mood indoor: pegboard wall with tools + spare tyre, a can shelf, the bike cropped at right.
export const Scene3: React.FC = () => {
  const L = shot("HeroAtWork", { mood: "indoor", crouch: true, backing: false, names: ["mekanik"] });
  const H = L.hero.height;
  const mek = { ...L.hero, build: "broad" as const, pose: POSES.crouch };
  const bikeP = { x: 0.7 * L.w, y: L.hero.y - 0.5 * L.prop.size, size: L.prop.size, at: "rearAxle" as const };
  const axle = propPoint(BIKE, bikeP, "rearAxle");
  const w = use(mek, WRENCH, axle, { tip: "jaw", handle: "handle", size: 0.15 * H, side: "R" });
  const t = touch(withPose(mek, w.pose), BIKE, bikeP, "rimTop", { side: "L", hand: "hold" });
  return (
    <Shot layout={L} contacts={[...w.contacts, ...t.contacts]}
      bg={<>
        <Pegboard x0={-20} x1={L.w + 20} y0={L.text.top![1] + 60} y1={1180} plane={2} />
                <CanShelf x={130} y={L.ground} w={300} />
      </>}>
      <Cast people={[{ ...mek, pose: t.pose, top: "tee", topColor: "orange", skin: "deep", hairStyle: "curly", hair: "black", bottomColor: "ink", shoeColor: "cream" }]}>
        <Bike {...bikeP} hero />
        <Wrench {...w.place} />
      </Cast>
    </Shot>
  );
};

export const SHEETS = [
  { name: "scene1", w: 1080, h: 1920, render: () => <Scene1 /> },
  { name: "scene2", w: 1080, h: 1920, render: () => <Scene2 /> },
  { name: "scene3", w: 1080, h: 1920, render: () => <Scene3 /> },
];
