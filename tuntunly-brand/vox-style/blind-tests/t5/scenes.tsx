// scenes.tsx (uji buta 5): tiga adegan 1080x1920.  node harness/render.mjs blind-test-5/draf1 --entry blind-test-5/scenes.tsx --kritik
import React from "react";
import {
  Character, POSES, Grain, Backdrop, Facade, Tree, Window, Coin, standingBehind, useTheme, useScene, rrect, capsule, walk, handAt, handPositions, type Pose,
} from "../lib";
import { Held, restOn, gripOn, carry, pour, inHand } from "../lib/grip";
import { propPoint, type PropPlace } from "../lib/prop";
import { Stream } from "../lib/props";
import { Pot, POT, Bowl, BOWL, Umbrella, UMBRELLA, Bag, BAG, Wrench, WRENCH, Bike, BIKE } from "./props5";

const W = 1080, Ht = 1920;

// ================================================================ ADEGAN 1: bakso
const Gerobak: React.FC<{ x: number; y: number; w: number; tall: number }> = ({ x, y, w, tall }) => {
  const t = useTheme(), c = t.cloth.burnt, wood = t.cloth.sand, sign = t.cloth.yellow;
  const top = Math.max(26, tall * 0.07), body = tall - top;
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={rrect(-w / 2, -body, w, body - 14, 10)} fill={c.base} />
      <rect x={w / 2 - w * 0.09} y={-body} width={w * 0.09} height={body - 14} fill={c.shade} />
      <path d={`M ${-w / 2 + 40} ${-body + 30} L ${-w / 2 + 40} -70 M ${w / 2 - 40 - w * 0.09} ${-body + 30} L ${w / 2 - 40 - w * 0.09} -70`} stroke={c.line} strokeWidth={3} strokeLinecap="round" />
      <path d={rrect(w * 0.02, -body + 40, w * 0.44, body * 0.44, 14)} fill={sign.base} />
      <text x={w * 0.02 + w * 0.22} y={-body + 40 + body * 0.3} textAnchor="middle" fontFamily="Helvetica, Arial, sans-serif" fontWeight={800} fontSize={Math.round(w * 0.085)} fill={t.ink}>BAKSO</text>
      {/* roda di sisi, setengah terlihat */}
      <circle cx={-w / 2 + 70} cy={-34} r={46} fill={t.ink} /><circle cx={-w / 2 + 70} cy={-34} r={18} fill={wood.base} />
      <circle cx={w / 2 - 90} cy={-34} r={46} fill={t.ink} /><circle cx={w / 2 - 90} cy={-34} r={18} fill={wood.base} />
      {/* papan atas */}
      <path d={rrect(-w / 2 - 14, -tall, w + 28, top, 8)} fill={wood.base} />
      <rect x={-w / 2 - 14} y={-tall + top * 0.6} width={w + 28} height={top * 0.4} rx={4} fill={wood.shade} />
      <path d={`M ${-w / 2} ${-tall + 6} L ${w / 2 - 40} ${-tall + 6}`} stroke={wood.light} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

export const Scene1: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const floor = 1700;
  const seller0 = { x: 270, floor, height: 1000, build: "broad" as const, pose: { ...POSES.stand, eyes: "down" as const, look: 0.7, head: 6 } as Pose, rest: "L" as const };
  const fit = standingBehind(seller0);
  const top = fit.surface;
  const bowlP: PropPlace = { x: 650, y: top, size: 0.12 * 1000 };
  const rim = propPoint(BOWL, bowlP, "rim");
  const pr = pour(fit.character, "R", POT, { target: rim, size: 0.15 * 1000, tilt: 34, angle: 110, fore: 0.9 });
  const sellerPose = { ...restOn({ ...fit.character, pose: pr.pose }, "L", 150, top - 8, { fore: 1 }), eyes: "down" as const, look: 0.9, head: 8 };
  const sellerC = { ...fit.character, pose: sellerPose };
  // pembeli: tangan kiri (layar) menengadah di bawah mangkuk, kanan memegang koin
  const buyer0 = { x: 890, y: floor, height: 900, anchor: "feet" as const, flip: true, build: "slim" as const, pose: { ...POSES.stand, look: 1, head: -4, smile: true } as Pose };
  const bx = propPoint(BOWL, bowlP, "underR");
  let bp = handAt(buyer0, "L", bx.x, bx.y + 6, { hand: "cup", angle: 70, fore: 1 });
  bp = handAt({ ...buyer0, pose: bp }, "R", buyer0.x + 70, buyer0.y - 0.52 * 900, { hand: "pinch", angle: -10, fore: 0.7 });
  bp = { ...bp, eyes: "down" };
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={Ht} viewBox={`0 0 ${W} ${Ht}`}>
      <Backdrop width={W} height={Ht} ground={1560} outdoor />
      <Facade x={170} y={1560} size={620} floors={3} depth={2} color="cream" />
      <Facade x={860} y={1560} size={560} floors={2} depth={2} color="sky" />
      <rect x={0} y={1545} width={W} height={40} fill={S.floorShade} />
      <Held {...sellerC} top="shirt" topColor="blue" collarColor="cream" skin="brown" hairStyle="short" hair="black" bottomColor="ink" name="penjual">
        <Gerobak x={450} y={floor} w={700} tall={fit.tall} />
        <Bowl {...bowlP} hero />
        <Stream from={pr.stream.from} to={{ x: rim.x, y: rim.y + 2 }} width={9} color={t.cloth.sand.base} />
        <Pot {...pr.place} focus />
      </Held>
      <Character {...buyer0} pose={bp} top="hoodie" topColor="green" skin="light" hairStyle="short" hair="brown" bottomColor="forest" name="pembeli"
        holdR={<Coin size={46} />} />
      <Grain width={W} height={Ht} />
    </svg>
  );
};

// ================================================================ ADEGAN 2: ibu di trotoar saat hujan
const Rain: React.FC<{ avoid: [number, number, number, number] }> = ({ avoid }) => {
  const t = useTheme();
  const lines: React.ReactNode[] = [];
  let s = 7;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 70; i++) {
    const x = rnd() * W, y = 380 + rnd() * 1250;
    if (x > avoid[0] && x < avoid[2] && y > avoid[1] && y < avoid[3]) continue;
    lines.push(<path key={i} d={`M ${x} ${y} l -18 52`} stroke={t.cloth.blue.base} strokeWidth={4} strokeLinecap="round" />);
  }
  return <g>{lines}</g>;
};

export const Scene2: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const floor = 1700, H = 1000;
  const base = { x: 520, y: floor, height: H, anchor: "feet" as const, build: "regular" as const, pose: { ...walk(0.12), torso: 3, head: 4, eyes: "dots" as const, look: 1 } as Pose };
  // tas: tangan kiri (jauh) menjinjing; payung: tangan kanan (dekat) di depan bahu
  const car = carry(base, "L", BAG, { size: 0.2 * H });
  let pose = car.pose;
  const cu = { ...base, pose };
  pose = handAt(cu, "R", base.x + 0.2 * H, floor - 0.72 * H, { hand: "fist", angle: -4, fore: 1 });
  const c2 = { ...base, pose };
  const umbP: PropPlace = { ...inHand(c2, "R", "handle", { size: 0.56 * H }), angle: 4 };
  const bag2: PropPlace = { ...car.place, x: car.place.x - 46, size: 0.17 * H, angle: -8 };
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={Ht} viewBox={`0 0 ${W} ${Ht}`}>
      <Backdrop width={W} height={Ht} ground={1560} outdoor />
      <Facade x={140} y={1560} size={600} floors={3} depth={2} color="sky" />
      <Facade x={800} y={1560} size={560} floors={3} depth={2} color="cream" />
      <Tree x={990} y={1560} size={520} depth={1} simple />
      <rect x={0} y={1545} width={W} height={40} fill={S.floorShade} />
      <ellipse cx={250} cy={1760} rx={170} ry={16} fill={t.cloth.sky.light} />
      <ellipse cx={830} cy={1800} rx={190} ry={18} fill={t.cloth.sky.light} />
      <Rain avoid={[200, 480, 760, 1700]} />
      <Held {...base} pose={pose} top="sweater" topColor="orange" bottom="longSkirt" bottomColor="forest" skin="tan" hairStyle="hijab" headwearColor="pink" name="ibu" shadow>
        <Bag {...bag2} vars={{ color: "green", leaf: false }} />
        <Bag {...car.place} />
        <Umbrella {...umbP} hero />
      </Held>
      <Grain width={W} height={Ht} />
    </svg>
  );
};

// ================================================================ ADEGAN 3: mekanik jongkok di bengkel kecil
export const Scene3: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const floor = 1660, H = 900;
  const bikeP: PropPlace = { x: 790, y: 1500 + 0, size: 0.43 * H, at: "rearAxle" };
  bikeP.y = floor - 0.215 * H; // sumbu = jari-jari di atas lantai
  const axle = propPoint(BIKE, bikeP, "rearAxle");
  const crouch: Pose = { ...POSES.walk, view: "side", torso: 30, head: 12, look: 1, eyes: "down", hipL: 98, kneeL: -108, hipR: 106, kneeR: -112, footL: 0, footR: 0 };
  const m0 = { x: 330, y: floor, height: H, anchor: "feet" as const, build: "broad" as const, pose: crouch };
  const wrenchP: PropPlace = { x: axle.x - 4, y: axle.y - 4, size: 0.2 * H, at: "jaw", angle: 72 };
  let pose = gripOn(m0, "R", WRENCH, wrenchP, "handle", { hand: "fist", angle: 40 });
  pose = handAt({ ...m0, pose }, "L", axle.x - 0.1 * H, axle.y + 0.1 * H, { hand: "hold", angle: 20, fore: 0.9 });
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={Ht} viewBox={`0 0 ${W} ${Ht}`}>
      <Backdrop width={W} height={Ht} ground={floor - 40} />
      {/* papan alat: tiga kunci tergantung */}
      <rect x={60} y={700} width={420} height={300} rx={14} fill={S.wallShade} />
      
      {[130, 230, 330].map((px, i) => <g key={i} transform={`translate(${px} ${960})`}><Wrench x={0} y={0} size={190 - i * 20} /></g>)}
      <Window x={780} y={1000} size={300} panes={4} />
      <Held {...m0} pose={pose} top="tee" topColor="sky" skin="deep" hairStyle="curly" hair="black" bottomColor="ink" shoeColor="cream" name="mekanik">
        <Bike {...bikeP} hero />
        <Wrench {...wrenchP} />
      </Held>
      <Grain width={W} height={Ht} />
    </svg>
  );
};

export const SHEETS = [
  { name: "scene1-bakso", w: W, h: Ht, render: () => <Scene1 /> },
  { name: "scene2-rain", w: W, h: Ht, render: () => <Scene2 /> },
  { name: "scene3-mechanic", w: W, h: Ht, render: () => <Scene3 /> },
];
void capsule; void handPositions;
