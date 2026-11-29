// sheet-r11.tsx: the seven shot templates, each filled with one example (slots + interaction solver + mood).
//   node harness/render.mjs rounds/r11 templates-sheet --entry harness/sheet-r11.tsx       (the overview sheet)
//   node harness/render.mjs /tmp/t --entry harness/sheet-r11.tsx --check                   (every template full size + checks)
import React from "react";
import {
  shot, Shot, Cast, exchange, touch, pourIt, carryIt, rest, withPose, pointAt, useTheme,
  Mug, MUG, Cup, CUP, Pitcher, PITCHER, Bowl, BOWL, Steam, Bike, BIKE, Bag, BAG,
  Cart, Facade, Tree, Window, Mountains, POSES, walk, propPoint, type Pose, type ShotKind,
} from "../lib";

type Nest = { nested?: { x: number; y: number; width: number } };
const front = (o: Partial<Pose> = {}): Pose => ({ ...POSES.stand, ...o });
const side = (o: Partial<Pose> = {}): Pose => ({ ...POSES.stand, view: "side", look: 1, ...o });

// 1. HeroMedium: one person waist up, mug held at the chest with both hands
const TMedium: React.FC<Nest> = ({ nested }) => {
  const L = shot("HeroMedium", { mood: "indoor", names: ["ana"] });
  const ana = { ...L.hero, build: "slim" as const, pose: front({ head: 6, look: 0.4, smile: true }) };
  const mugP = { x: L.prop.x - 0.06 * ana.height, y: L.prop.y + 0.06 * ana.height, size: 0.11 * ana.height };
  const a = touch(ana, MUG, mugP, "handle", { side: "R" });
  const b = touch(withPose(ana, a.pose), MUG, mugP, "side", { side: "L", hand: "hold" });
  return (
    <Shot layout={L} nested={nested} contacts={[...a.contacts, ...b.contacts]} caption="Pagi dulu"
      bg={<Window x={880} y={1300} size={300} panes={2} />}>
      <Cast people={[{ ...ana, pose: b.pose, top: "sweater", topColor: "orange", skin: "tan", hairStyle: "bun", hair: "black" }]}>
        <Mug {...mugP} focus />
      </Cast>
    </Shot>
  );
};

// 2. HeroFull: one person head to toe + one big object (the bike), hand on the saddle; dusk
const TFull: React.FC<Nest> = ({ nested }) => {
  const L = shot("HeroFull", { mood: "dusk", names: ["dimas"] });
  const H = L.hero.height;
  const dimas = { ...L.hero, build: "regular" as const, pose: front({ head: -3, look: 0.8, smile: true }) };
  const bikeP = { x: L.prop.x, y: L.hero.y, size: 0.44 * H };
  const s = touch(dimas, BIKE, bikeP, "saddle", { side: "R", hand: "hold" });
  return (
    <Shot layout={L} nested={nested} contacts={s.contacts} caption="Pulang kerja"
      bg={<><Mountains x={540} y={L.planes.far} peaks={[[-300, 380, 340], [180, 300, 320]]} depth={2} /><Tree x={90} y={L.planes.mid} size={520} depth={1} simple /></>}>
      <Bike {...bikeP} focus />
      <Cast people={[{ ...dimas, pose: s.pose, top: "shirt", topColor: "blue", collarColor: "cream", skin: "brown", hairStyle: "short", shadow: true }]} />
    </Shot>
  );
};

// 3. Exchange: barista hands the cup over the counter; both near hands on the saucer, free hands on the counter
const TExchange: React.FC<Nest> = ({ nested }) => {
  const L = shot("Exchange", { mood: "indoor", counter: true, names: ["barista", "pelanggan"] });
  const g = { ...L.hero, build: "broad" as const, pose: side({ head: 8, eyes: "down" }) };
  const r = { ...L.partner!, build: "slim" as const, pose: side({ smile: true }) };
  const ex = exchange(CUP, g, r, { from: "saucerL", to: "saucerR", size: 0.13 * g.height, at: { x: L.prop.x, y: L.surface!.y - 0.06 * g.height } });
  const top = L.surface!.y;
  const a = rest(withPose(g, ex.giver), "L", g.x + 0.03 * g.height, top + 4), b = rest(withPose(r, ex.receiver), "L", r.x - 0.03 * r.height, top + 4);
  return (
    <Shot layout={L} nested={nested} contacts={[...ex.contacts, ...a.contacts, ...b.contacts]} caption="Satu kopi"
      bg={<Window x={540} y={L.surface!.y - 0.25 * g.height} size={360} panes={4} />}>
      <Cast people={[
        { ...g, pose: a.pose, top: "tee", topColor: "forest", skin: "deep", hairStyle: "buzz" },
        { ...r, pose: b.pose, top: "hoodie", topColor: "pink", skin: "light", hairStyle: "long", hair: "brown" },
      ]}>
        <Cart x0={-40} x1={1120} top={top} bottom={1960} color="sand" />
        <Cup {...ex.place} hero />
      </Cast>
    </Shot>
  );
};

// 4. HeroAtWork (standing at a bench): pouring milk into a cup
const TWork: React.FC<Nest> = ({ nested }) => {
  const L = shot("HeroAtWork", { mood: "indoor", names: ["sari"] });
  const H = L.hero.height, top = L.surface!.y;
  const sari = { ...L.hero, build: "slim" as const, pose: front({ head: 10, eyes: "down", look: 0.7 }) };
  const cupP = { x: L.prop.x, y: top, size: 0.12 * H };
  const p = pourIt(sari, "R", PITCHER, { target: propPoint(CUP, cupP, "rim"), size: 0.09 * H, tilt: 40 });
  const r = rest(withPose(sari, p.pose), "L", sari.x - 0.1 * H, top + 4);
  return (
    <Shot layout={L} nested={nested} contacts={[...p.contacts, ...r.contacts]} caption="Latte art">
      <Cast people={[{ ...sari, pose: r.pose, top: "shirt", topColor: "sky", collarColor: "ink", skin: "tan", hairStyle: "hijab", headwearColor: "forest" }]}>
        <Cart x0={-40} x1={1120} top={top} bottom={1960} color="burnt" />
        <Cup {...cupP} hero />
        <Pitcher {...p.place} />
      </Cast>
    </Shot>
  );
};

// 5. CloseProp: two hands + the bowl filling the middle (the person is cropped)
const TClose: React.FC<Nest> = ({ nested }) => {
  const L = shot("CloseProp", { mood: "indoor", text: "bottom", names: ["tangan"] }); // caption on the table front
  const who = { ...L.hero, build: "regular" as const, pose: front({ eyes: "down" }) };
  const bowlP = { x: L.prop.x, y: L.prop.y, size: L.prop.size };
  const a = touch(who, BOWL, bowlP, "rimL", { side: "L", hand: "hold", fore: 0.8 });
  const b = touch(withPose(who, a.pose), BOWL, bowlP, "rimR", { side: "R", hand: "hold", fore: 0.8 });
  return (
    <Shot layout={L} nested={nested} contacts={[...a.contacts, ...b.contacts]} caption="Masih panas">
      <Cast people={[{ ...who, pose: b.pose, top: "tee", topColor: "blue", skin: "brown" }]}>
        <Cart x0={-40} x1={1120} top={L.surface!.y} bottom={1960} color="cream" />
        <Bowl {...bowlP} focus />
        <Steam x={bowlP.x} y={bowlP.y - 0.6 * bowlP.size} size={260} />
      </Cast>
    </Shot>
  );
};

// 6. OutdoorHero, night: walking home with a shopping bag in the near hand
const TOutdoor: React.FC<Nest> = ({ nested }) => {
  const L = shot("OutdoorHero", { mood: "night", names: ["rio"] });
  const H = L.hero.height;
  const rio = { ...L.hero, build: "broad" as const, pose: { ...walk(0.6), head: 2, look: 1 } as Pose };
  const c = carryIt(rio, "R", BAG, { size: 0.19 * H, out: 0.03 });
  return (
    <Shot layout={L} nested={nested} contacts={c.contacts} caption="Jam sepuluh malam"
      bg={<><Facade x={200} y={L.planes.far} size={620} floors={3} depth={2} color="cream" /><Facade x={880} y={L.planes.far} size={600} floors={3} depth={2} color="burnt" /></>}>
      <Cast people={[{ ...rio, pose: c.pose, top: "hoodie", topColor: "yellow", skin: "tan", hairStyle: "curly", shadow: true }]}>
        <Bag {...c.place} vars={{ color: "sky", goods: "bread" }} hero />
      </Cast>
    </Shot>
  );
};

// 7. Pair: the front one points at the cup the other one holds
const TPair: React.FC<Nest> = ({ nested }) => {
  const L = shot("Pair", { mood: "indoor", names: ["nina", "budi"] });
  const nina = { ...L.hero, build: "slim" as const, pose: front({ smile: true }) };
  const budi = { ...L.partner!, build: "broad" as const, pose: front({ look: -0.8, turn: -1 as const }) };
  const cupP = { x: budi.x - 0.25 * budi.height, y: budi.y - 0.58 * budi.height, size: 0.12 * budi.height };
  const h = touch(budi, CUP, cupP, "saucerR", { hand: "hold" }); // side omitted: the solver takes the arm nearer the cup (flip-safe)
  const pt = pointAt(nina, cupP.x - 0.03 * budi.height, cupP.y - 0.1 * budi.height, "R", { gap: 0.05 * nina.height });
  return (
    <Shot layout={L} nested={nested} contacts={h.contacts} caption="Yang ini?">
      <Cast people={[
        { ...budi, pose: h.pose, top: "shirt", topColor: "green", collarColor: "cream", skin: "deep", hairStyle: "short" },
        { ...nina, pose: pt, top: "sweater", topColor: "orange", skin: "light", hairStyle: "wavy", hair: "ginger" },
      ]}>
        <Cup {...cupP} focus />
      </Cast>
    </Shot>
  );
};

const LIST: [ShotKind, React.FC<Nest>][] = [
  ["HeroMedium", TMedium], ["HeroFull", TFull], ["Exchange", TExchange], ["HeroAtWork", TWork],
  ["CloseProp", TClose], ["OutdoorHero", TOutdoor], ["Pair", TPair],
];

const Sheet: React.FC = () => {
  const t = useTheme(), cw = 420, gap = 40, cols = 4, W = cols * cw + (cols + 1) * gap;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={1720} viewBox={`0 0 ${W} 1720`}>
      <rect width={W} height={1720} fill={t.paper} />
      <text x={gap} y={70} fontFamily="Helvetica, Arial, sans-serif" fontWeight={800} fontSize={40} fill={t.ink}>vox-vector-draw r11 · templat shot (isi slot → pemecah interaksi → suasana)</text>
      {LIST.map(([name, C], i) => {
        const x = gap + (i % cols) * (cw + gap), y = 120 + Math.floor(i / cols) * 800;
        return (
          <g key={name}>
            <text x={x} y={y + 30} fontFamily="Helvetica, Arial, sans-serif" fontWeight={800} fontSize={30} fill={t.ink}>{i + 1}. {name}</text>
            <C nested={{ x, y: y + 50, width: cw }} />
          </g>
        );
      })}
    </svg>
  );
};

export const SHEETS = [
  { name: "templates-sheet", w: 4 * 420 + 5 * 40, h: 1720, render: () => <Sheet /> },
  ...LIST.map(([name, C]) => ({ name: "t-" + name, w: 1080, h: 1920, render: () => <C /> })),
];
