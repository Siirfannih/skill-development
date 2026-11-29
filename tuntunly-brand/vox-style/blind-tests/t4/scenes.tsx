// blind-test-4: 3 scenes drawn only from lib/ + inline objects built by references/new-object.md.
import React from "react";
import {
  Character, POSES, Grain, Backdrop, Window, Sun, KitchenCounter, Mountains, Tree, Coin,
  handAt, pointAt, handPositions, useTheme, rrect, roundPoly, capsule, fade, fadeTone, useScene, type Pose,
} from "../lib";

const W = 1080, H = 1920;

// ------------------------------------------------------------------ scene 1: barista
/** Cup with saucer. size = cup width; origin bottom-centre. */
const Cup: React.FC<{ x: number; y: number; size?: number }> = ({ x, y, size = 150 }) => {
  const t = useTheme(), s = size / 150, c = t.cloth.cream, co = t.cloth.burnt;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d={rrect(-110, -12, 220, 12, 6)} fill={c.shade} />
      <path d="M -62 -108 L 62 -108 L 52 -20 Q 50 -12 40 -12 L -40 -12 Q -50 -12 -52 -20 Z" fill={c.base} />
      <path d="M 22 -108 L 62 -108 L 52 -20 Q 50 -12 40 -12 L 14 -12 Z" fill={c.shade} />
      <path d="M 62 -92 Q 100 -92 96 -62 Q 92 -40 56 -42" stroke={c.base} strokeWidth={14} fill="none" strokeLinecap="round" />
      <ellipse cx={0} cy={-108} rx={62} ry={12} fill={co.base} />
      <path d="M -40 -110 Q -20 -118 0 -110" stroke={co.light} strokeWidth={5} fill="none" strokeLinecap="round" />
    </g>
  );
};
/** Pouring pitcher, held by the handle at the origin of the grip. Spout points to screen-left (-x). size = body width. */
const Pitcher: React.FC<{ size?: number }> = ({ size = 150 }) => {
  const t = useTheme(), s = size / 150, m = t.hair.grey;
  return (
    <g transform={`scale(${s})`}>
      <path d="M -80 -90 L 70 -90 L 60 20 Q 58 30 48 30 L -62 30 Q -72 30 -74 20 Z" fill={m.light} />
      <path d="M 20 -90 L 70 -90 L 60 20 Q 58 30 48 30 L 10 30 Z" fill={m.base} />
      <path d="M -80 -90 L -118 -112 L -92 -72 Z" fill={m.light} />
      <path d="M 70 -76 Q 124 -76 118 -36 Q 112 0 62 -4" stroke={t.ink} strokeWidth={14} fill="none" strokeLinecap="round" />
      <path d="M -64 -76 L -62 -20" stroke={t.white} strokeWidth={7} strokeLinecap="round" />
    </g>
  );
};
/** Espresso machine on a shelf. size = width. */
const Espresso: React.FC<{ x: number; y: number; size?: number }> = ({ x, y, size = 330 }) => {
  const t = useTheme(), s = size / 330, c = t.cloth.burnt, m = t.hair.grey;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d={rrect(-165, -250, 330, 250, 18)} fill={c.base} />
      <path d={rrect(95, -250, 70, 250, 18)} fill={c.shade} />
      <path d={rrect(-165, -270, 330, 36, 14)} fill={c.shade} />
      <path d={rrect(-130, -190, 190, 40, 8)} fill={m.light} />
      <circle cx={110} cy={-150} r={24} fill={t.white} />
      <path d="M 110 -150 L 110 -168" stroke={t.ink} strokeWidth={5} strokeLinecap="round" />
      <path d={rrect(-70, -128, 36, 52, 6)} fill={m.base} />
      <path d={rrect(-100, -70, 96, 14, 5)} fill={t.ink} />
      <path d={rrect(-92, -56, 80, 56, 6)} fill={t.cloth.cream.base} />
      <path d="M -150 -240 L -150 -100" stroke={c.light} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
};

export const Scene1: React.FC = () => {
  const t = useTheme();
  const FLOOR = 1700, h = 1150, surface = FLOOR - 0.47 * h;
  const bx = 330;
  const base = { x: bx, y: FLOOR, height: h, anchor: "feet" as const };
  // L hand rests on the counter, R hand grips the pitcher over the cup
  const cupX = 640, cupY = surface;
  const p0: Pose = { ...POSES.stand, head: 8, eyes: "down", look: 0.6, smile: true };
  const pL = handAt({ ...base, pose: p0 }, "L", bx - 150, surface - 14, { hand: "relaxed", angle: -70, fore: 0.6 });
  const pose = handAt({ ...base, pose: pL }, "R", bx + 215, surface - 285, { hand: "hold", angle: 50, fore: 0.7 });
  const sb = 0.9, cx2 = 905, ch = 1040, cy2 = FLOOR + 92;
  const cust: Pose = { ...POSES.bow, torso: 7, head: 8, eyes: "down", look: 1, smile: true };
  const cbase = { x: cx2, y: cy2, height: ch, anchor: "feet" as const, flip: true };
  const cpose = handAt({ ...cbase, pose: cust }, "R", cx2 - 190, cy2 - 0.47 * ch - 100, { hand: "relaxed", angle: 30, fore: 0.9 });
  const hp = handPositions({ ...base, pose }).R;
  void sb; void hp;
  const pitcher = <g transform="translate(-4 8) rotate(-58) translate(-18 24)"><Pitcher size={120} /></g>;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <Backdrop width={W} height={H} ground={FLOOR - 120} mode="day" />
      {/* shelf wall behind barista: window + espresso machine on a back shelf */}
      <Window x={820} y={760} size={330} tall={420} mode="day" panes={2}>
        <Sun x={0} y={-230} size={80} halo={false} />
      </Window>
      <path d={rrect(-10, 770, 560, 22, 8)} fill={t.cloth.sand.shade} />
      <Espresso x={190} y={770} size={300} />
      <Cup x={420} y={770} size={90} />
      <Cup x={500} y={770} size={90} />
      <Character {...base} pose={pose} name="barista" build="regular" skin="brown" hairStyle="short" hair="black" top="shirt" topColor="forest" collarColor="cream" bottomColor="ink" smile layer="body" holdR={pitcher} />
      <KitchenCounter x={540} y={FLOOR} size={1160} tall={0.47 * h} color="burnt" top="sand" shelf />
      <Cup x={cupX} y={cupY} size={160} />
      <Character {...base} pose={pose} name="barista" build="regular" skin="brown" hairStyle="short" hair="black" top="shirt" topColor="forest" collarColor="cream" bottomColor="ink" smile layer="hands" holdR={pitcher} />
      {/* coffee stream */}
      <path d={`M ${cupX - 40} ${cupY - 232} Q ${cupX - 34} ${cupY - 150} ${cupX - 18} ${cupY - 112}`} stroke={t.cloth.burnt.base} strokeWidth={12} fill="none" strokeLinecap="round" />
      <Character {...cbase} pose={cpose} name="customer" build="slim" skin="light" hairStyle="wavy" hair="brown" top="hoodie" topColor="yellow" bottomColor="blue" shoeColor="cream" />
      <Grain width={W} height={H} />
    </svg>
  );
};

// ------------------------------------------------------------------ scene 2: fisher
export const Scene2: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const sky = S.sky, HOR = 960, SEA = t.cloth.sky;
  const warm = S.horizon ?? [t.tint.yellow, t.tint.orange];
  const fh = 1000, bx = 520, deck = 1560, fx = 300;
  const base = { x: fx, y: deck, height: fh, anchor: "feet" as const };
  const pole: Pose = { ...POSES.stand, torso: 7, head: 4, eyes: "down", look: 1, turn: 1 };
  const nx = 760, ny = 1500; // the net comes over the gunwale to the right
  const gripL = { x: fx + 150, y: deck - 0.5 * fh }, gripR = { x: fx + 215, y: deck - 0.43 * fh };
  const pL = handAt({ ...base, pose: pole }, "L", gripL.x, gripL.y, { hand: "fist", angle: 20, fore: 0.8 });
  const pose = handAt({ ...base, pose: pL }, "R", gripR.x, gripR.y, { hand: "fist", angle: 20, fore: 0.8 });
  void nx; void ny;
  const hullBase = t.cloth.burnt, hullTrim = t.cloth.sand;
  const hull = (
    <g transform={`translate(${bx} ${deck + 130})`}>
      <path d="M -430 -150 L 430 -150 Q 470 -150 500 -190 Q 480 -60 380 0 L -330 0 Q -440 -50 -470 -170 Q -450 -150 -430 -150 Z" fill={hullBase.base} />
      <path d="M 120 -150 L 430 -150 Q 470 -150 500 -190 Q 480 -60 380 0 L 100 0 Z" fill={hullBase.shade} />
      <path d="M -450 -148 L 460 -148 L 452 -122 L -438 -122 Z" fill={hullTrim.base} />
      <path d="M -450 -148 L -80 -148" stroke={hullTrim.light} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
  const hx = fx + 185, hy = deck - 0.46 * fh; // hands on the rope
  const net = (
    <g>
      {/* rope from the hands down to the net heaped over the right gunwale */}
      <path d={`M ${hx} ${hy} Q ${hx + 120} ${hy + 40} ${hx + 190} ${deck - 250}`} stroke={t.cloth.sand.shade} strokeWidth={12} fill="none" strokeLinecap="round" />
      <path d={`M ${hx + 150} ${deck - 270} C ${hx + 220} ${deck - 340} ${hx + 400} ${deck - 290} ${hx + 420} ${deck - 150} C ${hx + 440} ${deck - 20} ${hx + 280} ${deck + 20} ${hx + 150} ${deck - 20} C ${hx + 90} ${deck - 100} ${hx + 90} ${deck - 220} ${hx + 150} ${deck - 270} Z`} fill={t.cloth.sky.light} />
      <path d={`M ${hx + 330} ${deck - 320} C ${hx + 410} ${deck - 280} ${hx + 440} ${deck - 150} ${hx + 410} ${deck - 100} C ${hx + 380} ${deck - 20} ${hx + 330} ${deck - 10} ${hx + 270} ${deck - 14} Z`} fill={t.cloth.sky.shade} />
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M ${hx + 175 + i * 60} ${deck - 300 + i * 6} Q ${hx + 190 + i * 60} ${deck - 160} ${hx + 180 + i * 55} ${deck - 20}`} stroke={t.ink} strokeWidth={2.6} fill="none" />)}
      {[0, 1, 2].map((i) => <path key={"r" + i} d={`M ${hx + 120} ${deck - 250 + i * 70} Q ${hx + 270} ${deck - 280 + i * 70} ${hx + 430} ${deck - 230 + i * 60}`} stroke={t.ink} strokeWidth={2.6} fill="none" />)}
      {[[290, -110, 0], [370, -190, 25], [330, -50, -20]].map(([dx, dy, r], i) => (
        <g key={i} transform={`translate(${hx + dx} ${deck + dy}) rotate(${r})`} data-vox-hero={i === 0 ? "ikan" : undefined}>
          <path d="M -60 0 Q -20 -34 40 -4 Q 70 -30 82 -34 Q 78 -4 82 24 Q 66 2 40 8 Q -20 36 -60 0 Z" fill={i === 1 ? t.accent.orange : t.accent.yellow} />
          <path d="M -10 -4 Q 20 -20 40 -4 Q 20 12 -10 12 Z" fill={t.cloth.yellow.shade} />
          <circle cx={-38} cy={-6} r={5} fill={t.ink} />
        </g>
      ))}
    </g>
  );
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill={sky} />
      {/* evening: two warm steps low in the sky + a low sun */}
      <rect y={HOR - 330} width={W} height={330} fill={warm[0]} />
      <rect y={HOR - 150} width={W} height={150} fill={warm[1]} />
      <Sun x={760} y={HOR - 40} size={170} halo />
      <Mountains x={250} y={HOR} peaks={[[-80, 150, 260], [160, 110, 240]]} kind="hill" depth={2} color="forest" />
      <rect y={HOR} width={W} height={H - HOR} fill={SEA.base} />
      <rect y={HOR} width={W} height={150} fill={fadeTone(SEA, warm[1], 1).base} />
      {/* sun glints on the water: three flat strokes only */}
      {[[700, 20, 120], [780, 56, 90], [730, 96, 60]].map(([x, y, w], i) => <path key={i} d={rrect(x - w / 2, HOR + y, w, 9, 4)} fill={t.tint.yellow} />)}
      {/* two near waves at the sides */}
      <path d="M 40 1290 Q 90 1262 140 1290 Q 190 1318 240 1290" stroke={SEA.light} strokeWidth={8} fill="none" strokeLinecap="round" />
      <path d="M 860 1360 Q 910 1332 960 1360 Q 1010 1388 1060 1360" stroke={SEA.light} strokeWidth={8} fill="none" strokeLinecap="round" />
      <ellipse cx={bx} cy={deck + 150} rx={520} ry={26} fill={SEA.shade} />
      <Character {...base} pose={pose} name="fisher" build="broad" skin="deep" hairStyle="short" top="tee" topColor="cream" bottom="pants" bottomColor="forest" headgear="caping" shadow={false} />
      {hull}
      {net}
      <Grain width={W} height={H} />
    </svg>
  );
};

// ------------------------------------------------------------------ scene 3: supermarket
const Price: React.FC<{ x: number; y: number; label: string; hot?: boolean }> = ({ x, y, label, hot }) => {
  const t = useTheme();
  return (
    <g transform={`translate(${x} ${y})`} data-vox-hero={hot ? "harga" : undefined}>
      <path d={rrect(-78, -34, 156, 68, 10)} fill={hot ? t.accent.yellow : t.white} />
      <path d={rrect(30, -34, 48, 68, 10)} fill={hot ? t.cloth.yellow.shade : t.cloth.cream.shade} />
      <path d={rrect(-78, -34, 156, 68, 10)} fill="none" stroke={t.ink} strokeWidth={3} />
      <text x={-6} y={14} textAnchor="middle" fontFamily="Helvetica, Arial, sans-serif" fontWeight={800} fontSize={40} fill={t.ink}>{label}</text>
    </g>
  );
};
const Jar: React.FC<{ x: number; y: number; w: number; h: number; col: string; shade: string; light: string; lid?: string }> = ({ x, y, w, h, col, shade, light, lid }) => {
  const t = useTheme();
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={rrect(-w / 2, -h, w, h, 14)} fill={col} />
      <path d={rrect(w * 0.15, -h, w * 0.35, h, 14)} fill={shade} />
      <path d={rrect(-w / 2, -h * 0.62, w, h * 0.3, 4)} fill={t.white} />
      <path d={rrect(-w * 0.36, -h - 22, w * 0.72, 26, 8)} fill={lid ?? t.ink} />
      <path d={`M ${-w * 0.38} ${-h * 0.86} L ${-w * 0.38} ${-h * 0.32}`} stroke={light} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
};
const Basket: React.FC = () => {
  const t = useTheme(), c = t.cloth.orange;
  return (
    <g>
      <path d="M -110 -18 Q 0 -150 110 -18" stroke={t.ink} strokeWidth={12} fill="none" strokeLinecap="round" />
      <path d="M -150 0 L 150 0 L 126 110 Q 122 126 106 126 L -106 126 Q -122 126 -126 110 Z" fill={c.base} />
      <path d="M 40 0 L 150 0 L 126 110 Q 122 126 106 126 L 34 126 Z" fill={c.shade} />
      {[-90, -30, 30, 90].map((x) => <path key={x} d={`M ${x} 14 L ${x * 0.86} 112`} stroke={c.line} strokeWidth={3} strokeLinecap="round" />)}
      <path d="M -134 10 L 134 10" stroke={c.light} strokeWidth={6} strokeLinecap="round" />
      <path d="M -50 0 Q -30 -70 -10 -20 Q 10 -80 30 0 Z" fill={t.accent.green} />
    </g>
  );
};

export const Scene3: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const FLOOR = 1700, h = 1150, fx = 330;
  const wall = S.wall;
  const base = { x: fx, y: FLOOR, height: h, anchor: "feet" as const };
  const k = h / 930;
  // R hand holds up a jar next to the face-level; head turns toward the shelf jar on the right
  const stand: Pose = { ...POSES.stand, head: -4, look: 1, turn: 1, eyes: "dots" };
  const pHold = handAt({ ...base, pose: stand }, "R", fx + 215, FLOOR - 0.6 * h, { hand: "hold", angle: 20, fore: 0.7 });
  const pose = handAt({ ...base, pose: pHold }, "L", fx - 170, FLOOR - 0.36 * h, { hand: "hold", angle: -10, fore: 0.8 });
  const shelfX = 800, shelfW = 560;
  const rows = [880, 1130, 1380];
  const cols = [t.accent.pink, t.accent.blue, t.accent.green, t.accent.orange, t.accent.burnt];
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <Backdrop width={W} height={H} ground={FLOOR - 60} mode="day" />
      {/* aisle sign (story: which aisle) */}
      <path d={rrect(300, 150, 480, 110, 16)} fill={t.cloth.blue.base} />
      <path d={rrect(560, 150, 220, 110, 16)} fill={t.cloth.blue.shade} />
      <text x={470} y={228} textAnchor="middle" fontFamily="Helvetica, Arial, sans-serif" fontWeight={800} fontSize={64} fill={t.white}>LORONG 4</text>
      {/* shelf unit: frame, three boards, products */}
      <path d={rrect(shelfX - shelfW / 2, 640, shelfW + 120, 1070, 10)} fill={t.cloth.sky.base} />
      <path d={rrect(shelfX + shelfW / 2 - 20, 640, 140, 1070, 10)} fill={t.cloth.sky.shade} />
      <rect x={shelfX - shelfW / 2 + 20} y={660} width={shelfW + 80} height={1030} fill={t.paperShade} />
      {rows.map((ry, i) => (
        <g key={ry}>
          <rect x={shelfX - shelfW / 2 + 20} y={ry} width={shelfW + 80} height={20} fill={t.cloth.sky.base} />
          <rect x={shelfX - shelfW / 2 + 20} y={ry + 14} width={shelfW + 80} height={8} fill={t.cloth.sky.shade} />
          {i !== 1 ? [0, 1, 2, 3].map((j) => {
            const c = [t.cloth.pink, t.cloth.sand, t.cloth.green, t.cloth.orange][(i + j) % 4];
            return <Jar key={j} x={shelfX - 230 + j * 140 + 60} y={ry} w={100} h={150 + (j % 2) * 30} col={c.base} shade={c.shade} light={c.light} />;
          }) : null}
        </g>
      ))}
      {/* middle board: the second jar to compare + its price tag (the hero) */}
      <Jar x={shelfX - 90} y={rows[1]} w={130} h={200} col={t.cloth.yellow.base} shade={t.cloth.yellow.shade} light={t.white} lid={t.accent.burnt} />
      <Jar x={shelfX + 120} y={rows[1]} w={110} h={170} col={t.cloth.sand.base} shade={t.cloth.sand.shade} light={t.white} />
      <Price x={shelfX - 90} y={rows[1] + 58} label="9.800" hot />
      <Character {...base} pose={pose} name="pemuda" build="slim" skin="tan" hairStyle="curly" hair="black" top="hoodie" topColor="sky" bottomColor="ink" shoeColor="cream" glasses
        holdR={<g transform="translate(-4 4) rotate(0)"><Jar x={0} y={50} w={110} h={170} col={t.cloth.orange.base} shade={t.cloth.orange.shade} light={t.white} lid={t.accent.burnt} /><g transform="translate(-14 -112) scale(0.6)"><Price x={0} y={0} label="12.900" hot /></g></g>}
        holdL={<g transform={`translate(0 112) rotate(${(pose.shoulderL + pose.elbowL + pose.wristL)})`}><Basket /></g>} />
      <Grain width={W} height={H} />
    </svg>
  );
};

export const SHEETS = [
  { name: "scene1-barista", w: W, h: H, render: () => <Scene1 /> },
  { name: "scene2-fisher", w: W, h: H, render: () => <Scene2 /> },
  { name: "scene3-supermarket", w: W, h: H, render: () => <Scene3 /> },
];
