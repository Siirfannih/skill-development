// r10: the three blind-test-4 briefs redrawn with the new flow: props from specs (lib/props.tsx, buildProp),
// hands from the grip library (lib/grip.tsx), self-critique sheet per scene (render.mjs --kritik).
// node harness/render.mjs rounds/r10 --entry rounds/r10/scenes.tsx --kritik
import React from "react";
import {
  Grain, Backdrop, Sun, shift, KitchenCounter, Mountains, POSES, useTheme, useScene, rrect, fadeTone, type Pose,
} from "../../lib";
import type { ClothName } from "../../lib";
import { buildProp, propPoint, type PropPlace, type PropSpec } from "../../lib/prop";
import { Held, pour, restOn, pull, carry, gripOn } from "../../lib/grip";
import { Cup, CUP, Pitcher, PITCHER, Mug, Boat, BOAT, Net, Rope, Stream, Basket, BASKET } from "../../lib/props";

const W = 1080, H = 1920;
const FONT = "Helvetica, Arial, sans-serif";

// ------------------------------------------------------------------ 1. barista pours for a customer
/** Pendant lamp: shade cone + cord. A context object (≤ 12 shapes). */
const LAMP: PropSpec<Record<string, never>> = {
  name: "PendantLamp", ref: 100, refNote: "lebar kap", sizeH: [0.12, 0.16], budget: "context",
  keyDetails: ["kap kerucut", "kabel lurus ke atas", "bohlam menyembul"], box: [110, 300],
  materials: (t) => ({ shade: t.cloth.forest, cord: t.cloth.ink, bulb: t.cloth.yellow }),
  shapes: () => [
    { part: "cord", mat: "cord", role: "base", d: rrect(-3, -400, 6, 330, 3) },
    { part: "bulb", mat: "bulb", role: "base", d: "M -16 -4 A 16 16 0 0 0 16 -4 Z" },
    { part: "shade", role: "base", d: "M -14 -76 L 14 -76 L 50 -6 Q 52 0 46 0 L -46 0 Q -52 0 -50 -6 Z" },
    { part: "shade", role: "shade", d: "M 8 -90 L 60 -90 L 60 6 L 22 6 Z" },
    { part: "shade", role: "light", d: "M -10 -64 L -34 -16", w: 5 },
  ],
  anchors: { base: [0, 0], top: [0, -400] },
};
const Lamp = buildProp(LAMP);

export const Scene1: React.FC = () => {
  const t = useTheme();
  const FLOOR = 1760, h = 1180, top = FLOOR - 0.47 * h;
  const bar = { x: 360, y: FLOOR, height: h, anchor: "feet" as const, build: "regular" as const };
  // the cup on its saucer sits on the counter in front of the customer side; pitcher spout above its rim
  const cupP: PropPlace = { x: 615, y: top, size: 0.13 * h };
  const rim = propPoint(CUP, cupP, "rim");
  const p0: Pose = { ...POSES.stand, head: 10, eyes: "down", look: 1, smile: true };
  const pr = pour({ ...bar, pose: p0 }, "R", PITCHER, { target: rim, size: 0.1 * h, tilt: 42, angle: 118, fore: 0.75 });
  const pose = restOn({ ...bar, pose: pr.pose }, "L", 200, top - 6);
  // customer: side view facing left, standing past the counter end, forearm on the counter
  const ch = 1120, cust = { x: 875, y: FLOOR + 40, height: ch, anchor: "feet" as const, flip: true, build: "slim" as const };
  const c0: Pose = { ...POSES.walk, torso: 6, head: 12, look: 1, eyes: "down", smile: true, hipL: -3, hipR: 3, kneeL: 0, kneeR: 0 };
  const cpose = restOn({ ...cust, pose: c0 }, "R", 795, top - 4, { fore: 1 });
  const mugs = [120, 230, 340];
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <Backdrop width={W} height={H} ground={FLOOR - 160} mode="day" />
      {/* back shelf with three mugs (repeat budget) + a window: it is a café, it is daytime */}
      <rect x={40} y={760} width={420} height={20} fill={t.cloth.sand.base} />
      <rect x={40} y={776} width={420} height={8} fill={t.cloth.sand.shade} />
      {mugs.map((x, i) => <Mug key={x} x={x} y={760} size={78} vars={{ color: (["orange", "cream", "orange"] as const)[i], drink: false }} />)}
      {/* menu board: says "café" without a window competing with the customer's head */}
      <path d={rrect(700, 420, 300, 230, 14)} fill={t.cloth.forest.base} />
      <path d={rrect(940, 420, 60, 230, 14)} fill={t.cloth.forest.shade} />
      <text x={830} y={490} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={46} fill={t.cloth.cream.base}>KOPI</text>
      {[530, 572, 614].map((y, i) => <path key={y} d={`M 736 ${y} L ${880 - i * 30} ${y} M 912 ${y} L 940 ${y}`} stroke={t.cloth.cream.shade} strokeWidth={6} strokeLinecap="round" />)}
      <Lamp x={640} y={560} size={150} />
      <Held {...bar} pose={pose} name="barista" skin="brown" hairStyle="short" top="shirt" topColor="blue" collarColor="cream" bottomColor="ink">
        <KitchenCounter x={430} y={FLOOR} size={860} tall={0.47 * h} color="sand" top="cream" shelf />
        <Cup {...cupP} hero />
        <Stream from={pr.stream.from} to={{ x: rim.x, y: rim.y + 3 }} width={10} />
        <Pitcher {...pr.place} />
      </Held>
      <Held {...cust} pose={cpose} name="pelanggan" skin="light" hairStyle="wavy" hair="brown" top="hoodie" topColor="yellow" bottomColor="forest" shoeColor="cream" />
      <Grain width={W} height={H} />
    </svg>
  );
};

// ------------------------------------------------------------------ 2. fisher hauls a net, late afternoon
export const Scene2: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const HOR = 900, SEA = { base: shift(S.sky, -0.14, -0.08), shade: shift(S.sky, -0.24, -0.06), light: shift(S.sky, 0.06), line: shift(S.sky, -0.4) };
  const warm = S.horizon ?? [t.tint.yellow, t.tint.orange];
  const fh = 1020, WL = 1560;
  const boatP: PropPlace = { x: 430, y: WL, at: "waterline", size: 1.12 * fh };
  const deck = propPoint(BOAT, boatP, [-90, -70]);
  const fisher = { x: deck.x, y: deck.y, height: fh, anchor: "feet" as const, build: "broad" as const, pose: POSES.walk };
  const ropeTop = { x: 820, y: 1300 };
  const pl = pull(fisher, ropeTop, { lean: 18 });
  const sea = SEA.base, seaNear = SEA.shade;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill={S.sky} />
      <rect y={HOR - 300} width={W} height={300} fill={warm[0]} />
      <rect y={HOR - 130} width={W} height={130} fill={warm[1]} />
      <Sun x={820} y={HOR - 70} size={150} halo />
      <Mountains x={200} y={HOR} peaks={[[-120, 130, 260], [140, 90, 220]]} kind="hill" depth={2} color="forest" />
      <rect y={HOR} width={W} height={H - HOR} fill={sea} />
      <rect y={HOR} width={W} height={90} fill={fadeTone(SEA, warm[1], 1).base} />
      {[[820, 30, 140], [860, 64, 90], [800, 96, 50]].map(([x, y, w], i) => <path key={i} d={rrect(x - w / 2, HOR + y, w, 10, 5)} fill={t.tint.yellow} />)}
      <Held {...fisher} pose={pl.pose} name="nelayan" skin="deep" hairStyle="short" top="tee" topColor="orange" bottomColor="ink" headgear="caping">
        <Boat {...boatP} vars={{ oar: false }} />
        <Net x={ropeTop.x} y={ropeTop.y} at="rope" size={0.36 * fh} hero vars={{ fish: 4 }} />
        <Rope points={pl.rope} width={9} />
      </Held>
      {/* near water band over the hull bottom, the float and the net's hem: the boat sits IN the sea */}
      <path d={`M 0 ${WL + 40} Q 140 ${WL + 20} 280 ${WL + 40} T 560 ${WL + 40} T 840 ${WL + 40} T 1120 ${WL + 40} L 1120 ${H} L 0 ${H} Z`} fill={seaNear} />
      <path d={`M 60 ${WL + 130} Q 120 ${WL + 112} 180 ${WL + 130} M 760 ${WL + 190} Q 830 ${WL + 170} 900 ${WL + 190}`} stroke={SEA.light} strokeWidth={8} fill="none" strokeLinecap="round" />
      <Grain width={W} height={H} />
    </svg>
  );
};

// ------------------------------------------------------------------ 3. comparing two prices, basket in hand
type PackV = { color: ClothName };
/** Snack/tea box: a new prop by the recipe (4 key details, ≤ 8 shapes, anchors for the hand). */
const PACK: PropSpec<PackV> = {
  name: "Pack", ref: 100, refNote: "tinggi kotak", sizeH: [0.12, 0.15], budget: "context",
  keyDetails: ["kotak tegak", "lipatan atas lebih gelap", "jendela label terang", "logo bulat"], box: [70, 100],
  materials: (t, v) => ({ box: t.cloth[v.color ?? "orange"], label: t.cloth.cream }),
  shapes: (_m, t) => [
    { role: "base", d: rrect(-32, -100, 64, 100, 6) },
    { role: "shade", d: "M 14 -110 L 40 -110 L 40 6 L 14 6 Z" },
    { role: "shade", d: "M -40 -110 L 40 -110 L 40 -88 L -40 -88 Z" },
    { role: "light", d: "M -24 -80 L -24 -14", w: 4 },
    { part: "label", mat: "label", role: "base", d: rrect(-24, -66, 40, 34, 5) },
    { part: "label", role: "detail", color: t.accent.burnt, d: "M -12 -49 A 8 8 0 1 0 4 -49 A 8 8 0 1 0 -12 -49 Z" },
  ],
  anchors: { base: [0, 0], sideL: [-30, -46], sideR: [30, -46], tag: [10, -88] },
  vars: { color: "orange" },
};
const Pack = buildProp(PACK);

const PriceTag: React.FC<{ x: number; y: number; label: string; w?: number; hot?: boolean; size?: number }> = ({ x, y, label, w = 170, hot, size = 44 }) => {
  const t = useTheme(), h = size * 1.5;
  return (
    <g transform={`translate(${x} ${y})`} data-vox-hero={hot ? `harga ${label}` : undefined}>
      <path d={rrect(-w / 2, -h / 2, w, h, 10)} fill={hot ? t.accent.yellow : t.white} />
      <path d={rrect(w / 2 - w * 0.22, -h / 2, w * 0.22, h, 10)} fill={t.cloth.yellow.shade} />
      <text x={-w * 0.08} y={size * 0.36} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={size} fill={t.ink}>{label}</text>
    </g>
  );
};

export const Scene3: React.FC = () => {
  const t = useTheme();
  const FLOOR = 1760, h = 1160, fx = 330;
  const base = { x: fx, y: FLOOR, height: h, anchor: "feet" as const, build: "slim" as const };
  const stand: Pose = { ...POSES.stand, head: -6, look: 1, turn: 1, eyes: "dots" };
  // L hand carries the basket (hand gives, basket follows); R hand holds a pack up beside the chest toward the shelf
  const car = carry({ ...base, pose: stand }, "L", BASKET, { size: 0.27 * h });
  const packP: PropPlace = { x: fx + 190, y: FLOOR - 0.62 * h, size: 0.19 * h, at: "sideL" };
  const pose = gripOn({ ...base, pose: car.pose }, "R", PACK, packP, "sideL", { hand: "hold", angle: 150, fore: 0.75 });
  const tagHeld = propPoint(PACK, packP, "tag");
  const shelfL = 640, rows = [800, 1090, 1380];
  const cols = ["sand", "cream", "sky", "sand"] as const;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <Backdrop width={W} height={H} ground={FLOOR - 90} mode="day" />
      {/* aisle sign in the caption zone */}
      <path d={rrect(560, 170, 420, 110, 18)} fill={t.cloth.blue.base} />
      <path d={rrect(880, 170, 100, 110, 18)} fill={t.cloth.blue.shade} />
      <text x={725} y={246} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={58} fill={t.white}>LORONG 4</text>
      {/* shelf unit: back panel, uprights and boards as filled material */}
      <rect x={shelfL} y={560} width={W - shelfL} height={FLOOR - 560} fill={t.cloth.sky.light} />
      <rect x={shelfL} y={560} width={26} height={FLOOR - 560} fill={t.cloth.sky.shade} />
      {rows.map((ry, i) => (
        <g key={ry}>
          {[0, 1, 2].map((j) => {
            const hot = i === 1 && j === 0;
            return <Pack key={j} x={shelfL + 110 + j * 150} y={ry} size={hot ? 0.15 * h : 0.13 * h} vars={{ color: hot ? "orange" : cols[(i + j) % 4] }} />;
          })}
          <rect x={shelfL} y={ry} width={W - shelfL} height={26} fill={t.cloth.sky.base} />
          <rect x={shelfL} y={ry + 20} width={W - shelfL} height={10} fill={t.cloth.sky.shade} />
        </g>
      ))}
      <PriceTag x={shelfL + 130} y={rows[1] + 60} label="9.800" hot w={190} />
      <Held {...base} pose={pose} name="pembeli" skin="tan" hairStyle="curly" top="hoodie" topColor="green" bottomColor="ink" shoeColor="cream" glasses>
        <Basket {...car.place} vars={{ color: "burnt" }} />
        <Pack {...packP} />
        <PriceTag x={tagHeld.x + 10} y={tagHeld.y - 4} label="12.900" hot w={176} size={40} />
      </Held>
      <Grain width={W} height={H} />
    </svg>
  );
};

export const SHEETS = [
  { name: "scene1", w: W, h: H, render: () => <Scene1 /> },
  { name: "scene2", w: W, h: H, render: () => <Scene2 /> },
  { name: "scene3", w: W, h: H, render: () => <Scene3 /> },
];
