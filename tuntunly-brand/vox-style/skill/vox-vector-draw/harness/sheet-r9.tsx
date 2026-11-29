// sheet-r9.tsx: r9 review sheet (outdoor parts, depth layers, headgear in the head frame, phone in hand, tools).
// node harness/render.mjs out --entry harness/sheet-r9.tsx   → out/new-parts-r9.png
import React from "react";
import {
  Character, POSES, Grain, useTheme, useScene, Scooter, Mountains, Tree, Facade, Sickle, RiceBundle, RiceClump, Pie, Phone,
  handAt, type Pose, type Depth,
} from "../lib";

const Label: React.FC<{ x: number; y: number; children: string }> = ({ x, y, children }) => {
  const t = useTheme();
  return <text x={x} y={y} textAnchor="middle" fontFamily="JetBrains Mono, DejaVu Sans Mono, monospace" fontSize={22} fill={t.ink} opacity={0.6}>{children}</text>;
};

/** Phone screen used on the sheet: a map route + pin (the story screen of the courier scene). */
export const MapScreen: React.FC = () => {
  const t = useTheme();
  return (
    <g>
      <path d="M -56 -246 h 112 v 232 h -112 Z" fill={t.tint.green} />
      <path d="M -56 -170 L 56 -150 M -56 -80 L 56 -104 M -10 -246 L 6 -14" stroke={t.white} strokeWidth={10} />
      <path d="M -34 -40 L -34 -110 L 20 -118 L 24 -188" stroke={t.accent.blue} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={-34} cy={-40} r={10} fill={t.accent.blue} />
      <path d="M 24 -232 C 8 -232 0 -220 0 -208 C 0 -192 24 -170 24 -170 C 24 -170 48 -192 48 -208 C 48 -220 40 -232 24 -232 Z" fill={t.accent.burnt} />
      <circle cx={24} cy={-209} r={8} fill={t.white} />
    </g>
  );
};

export const NewPartsR9 = () => {
  const t = useTheme(), S = useScene().day;
  const heads: { pose: Pose; gear: "helmet" | "caping"; x: number; hair: "short" | "long" | "bun" | "curly" }[] = [
    { pose: POSES.stand, gear: "helmet", x: 1280, hair: "short" },
    { pose: { ...POSES.stand, head: -14 }, gear: "helmet", x: 1500, hair: "long" },
    { pose: { ...POSES.stand, turn: 0 }, gear: "helmet", x: 1720, hair: "curly" },
    { pose: { ...POSES.stand, head: 16 }, gear: "caping", x: 1960, hair: "short" },
  ];
  const ph = { x: 1460, y: 2620, height: 760, pose: POSES.stand as Pose };
  const k = ph.height / 930;
  const phPose = { ...handAt(ph, "R", ph.x + 120 * k, ph.y - 0.62 * ph.height, { hand: "hold", angle: -8, fore: 0.55 }), head: 12, eyes: "down" as const };
  const fa = { x: 1820, y: 2620, height: 760, pose: POSES.stand as Pose };
  let faPose = handAt(fa, "R", fa.x + 190 * k, fa.y - 0.5 * fa.height, { hand: "fist", angle: 10, fore: 0.9 });
  faPose = handAt({ ...fa, pose: faPose }, "L", fa.x - 150 * k, fa.y - 0.52 * fa.height, { hand: "hold", angle: -6, fore: 0.9 });
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={2160} height={2700} viewBox="0 0 2160 2700">
      <rect width={2160} height={2700} fill={t.paper} />
      {/* row 1: scooter (plain / with box), headgear follows the head */}
      <Scooter x={300} y={760} size={520} color="sky" />
      <Scooter x={840} y={760} size={520} color="orange" box="green" />
      <Label x={560} y={810}>Scooter (size = length) · box</Label>
      {heads.map((h, i) => (
        <Character key={i} x={h.x} y={760} height={620} pose={h.pose} headgear={h.gear} hairStyle={h.hair} skin={(["tan", "light", "deep", "brown"] as const)[i]}
          top={i === 3 ? "shirt" : "hoodie"} topColor={(["green", "pink", "blue", "orange"] as const)[i]} headgearColor={i === 1 ? "cream" : undefined} />
      ))}
      <Label x={1620} y={810}>headgear: helmet ¾ / tilt −14° / front · caping tilt 16°</Label>
      {/* row 2: depth layers on a sky panel */}
      <rect x={0} y={860} width={2160} height={760} fill={S.sky} />
      <Mountains x={420} y={1360} size={840} peaks={[[-120, 360, 300], [180, 260, 260]]} kind="volcano" depth={2} color="forest" />
      <Mountains x={420} y={1440} size={840} peaks={[[-260, 200, 260], [160, 240, 300]]} kind="hill" depth={1} color="forest" />
      <Mountains x={420} y={1560} size={840} peaks={[[-60, 160, 380]]} kind="ridge" depth={0} color="green" />
      <rect x={0} y={1560} width={2160} height={60} fill={S.floor} />
      <Label x={420} y={900}>Mountains volcano d2 · hill d1 · ridge d0</Label>
      {([2, 1, 0] as Depth[]).map((d, i) => <Tree key={i} x={980 + i * 150} y={1560} size={200 + i * 110} depth={d} simple={d === 2} />)}
      <Tree x={1450} y={1560} size={480} kind="palm" depth={0} lean={10} />
      <Label x={1200} y={900}>Tree round d2/d1/d0 · palm</Label>
      {([2, 1, 0] as Depth[]).map((d, i) => <Facade key={i} x={1640 + i * 190} y={1560} size={180 + i * 30} floors={3 - (i === 2 ? 1 : 0)} depth={d} color={(["pink", "sky", "cream"] as const)[i]} />)}
      <Label x={1840} y={1660}>Facade depth 2 / 1 / 0</Label>
      {/* row 3: clumps by depth, pie, phone in hand, sickle + rice bundle in hands */}
      <rect x={0} y={1700} width={1100} height={1000} fill={t.paper} />
      {([2, 1, 0] as Depth[]).map((d, i) => <RiceClump key={i} x={120 + i * 170} y={2100} size={[70, 140, 260][i]} depth={d} />)}
      <Label x={290} y={2160}>RiceClump d2 / d1 / d0</Label>
      <Pie x={720} y={1900} r={110} parts={4} filled={3} />
      <Pie x={960} y={1900} r={110} parts={2} filled={1} color="blue" />
      <Label x={840} y={2160}>Pie 3/4 · 1/2</Label>
      <g transform="translate(300 2560)"><Sickle size={260} rotate={10} /></g>
      <g transform="translate(700 2560)"><RiceBundle size={320} rotate={-6} /></g>
      <Label x={500} y={2650}>Sickle · RiceBundle (rig units)</Label>
      <Character {...ph} pose={phPose} name="phone" headgear="helmet" hairStyle="short" top="hoodie" topColor="green" skin="tan"
        holdR={<Phone x={-44} y={36} size={150} hero screen={<MapScreen />} />} />
      <Label x={1460} y={2670}>Phone: hand at the lower edge</Label>
      <Character {...fa} pose={faPose} name="farmer" headgear="caping" hairStyle="short" top="shirt" topColor="orange" bottomColor="forest" skin="brown"
        holdR={<Sickle rotate={-20} />} holdL={<RiceBundle size={220} rotate={-10} />} />
      <Label x={1960} y={2700 - 60}>Sickle (fist) + RiceBundle (hold)</Label>
      <Grain width={2160} height={2700} />
    </svg>
  );
};

export const SHEETS = [{ name: "new-parts-r9", w: 2160, h: 2700, render: () => <NewPartsR9 /> }];
