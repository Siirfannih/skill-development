// r9: the three blind-test-3 scenes redrawn with the r9 parts and rules (depth layers, repeat budget, hierarchy,
// headgear in the head frame, phone held clear of the screen) + scene 4, a NEW topic drawn with the general
// new-object recipe only (no library part for the boat, sea or net).
// Render + check: node harness/render.mjs rounds/r9 --entry rounds/r9/scenes.tsx --check
import React from "react";
import {
  Character, POSES, Grain, Backdrop, Phone, Whiteboard, whiteboardSlot, DeskFront, Book, Pencil, PaperSheet, Pie,
  seatedFront, Fitted, pointAt, handAt, useTheme, useScene, capsule, mix, FIG_9x16 as FIG,
  Scooter, Mountains, Tree, Facade, Sickle, RiceBundle, RiceClump, RiceField, Sun, type Pose,
} from "../../lib";
import { MapScreen } from "../../harness/sheet-r9";

const W = 1080, H = 1920;
const Frame: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>{children}<Grain width={W} height={H} /></svg>
);

// ------------------------------------------------------------------ 1. courier checks the address on his phone
// Hero = the map on the phone (highest contrast, held clear of the fingers at chest height, face looking at it).
// Street = depth-1/2 facades (muted, cropped by the frame), the scooter parked behind = context in a calm colour.
export const Courier = () => {
  const t = useTheme(), S = useScene().day;
  const KERB = 1560, FY = 1760, FH = FIG.standObject, k = FH / 930;
  const c0 = { x: 400, y: FY, height: FH, pose: POSES.stand as Pose, anchor: "feet" as const, build: "regular" as const };
  const pose: Pose = { ...handAt(c0, "R", c0.x + 130 * k, FY - 0.63 * FH, { hand: "hold", angle: -8, fore: 0.55 }),
    head: 14, eyes: "down", look: 0.5, shoulderL: -6, elbowL: 8 };
  return (
    <Frame>
      <Backdrop width={W} height={H} ground={KERB} outdoor />
      <Facade x={130} y={KERB - 40} size={520} floors={4} color="sky" depth={2} sign="orange" />
      <Facade x={700} y={KERB - 40} size={560} floors={3} color="pink" depth={2} sign="yellow" />
      {/* pavement + kerb: flat bands */}
      <rect y={KERB - 40} width={W} height={40} fill={t.paperShade} />
      <rect y={KERB - 40} width={W} height={10} fill={t.paper} />
      <rect y={KERB} width={W} height={22} fill={S.floorShade} />
      <Scooter x={1130} y={KERB + 120} size={1100} color="orange" box="green" flip />
      <Character {...c0} pose={pose} name="kurir" top="hoodie" topColor="green" bottom="pants" bottomColor="ink" shoeColor="cream"
        hairStyle="short" skin="tan" headgear="helmet" headgearColor="yellow" shadow
        holdR={<Phone x={-44} y={36} size={150} hero screen={<MapScreen />} />} />
    </Frame>
  );
};

// ------------------------------------------------------------------ 2. fractions at the board
// Hierarchy: the board's pies are the hero (accent on cream), the teacher points with a straight arm (target ≥ arm
// length away), students are ≥ 0.75 × the teacher's scale (SCALE check) and look up at the board.
export const Classroom = () => {
  const t = useTheme();
  const FLOOR = 1780, TH = 1000, SH = 790;
  const board = { x: 600, y: 1090, size: 900, tall: 560 };
  const slot = whiteboardSlot(board);
  const pA = slot.at(0.4, 0.42), pB = slot.at(0.78, 0.42);
  const teacher = { x: 190, y: FLOOR, height: TH, anchor: "feet" as const, build: "broad" as const, pose: POSES.stand as Pose };
  const tPose = pointAt(teacher, pA.x - 120, pA.y + 30);
  const sA: Pose = { ...POSES.deskWrite, turn: -1, look: -1, head: -6, eyes: "dots" };
  const sB: Pose = { ...POSES.deskRead, turn: -1, look: -1, head: -8, eyes: "dots", smile: true };
  const fitA = seatedFront({ x: 565, floor: FLOOR, height: SH, pose: sA, build: "slim" });
  const fitB = seatedFront({ x: 905, floor: FLOOR, height: SH * 0.97, pose: sB, build: "regular" });
  const A = { top: "sweater" as const, topColor: "pink" as const, hairStyle: "hijab" as const, headwearColor: "forest" as const, skin: "light" as const, bottomColor: "forest" as const };
  const B = { top: "tee" as const, topColor: "yellow" as const, hairStyle: "curly" as const, skin: "deep" as const, hair: "black" as const };
  return (
    <Frame>
      <Backdrop width={W} height={H} ground={FLOOR - 40} />
      <Whiteboard {...board} color="forest">
        <Pie x={pA.x} y={pA.y} r={110} parts={4} filled={3} />
        <Pie x={pB.x} y={pB.y} r={110} parts={2} filled={1} color="blue" />
        {[[pA, "3/4"], [pB, "1/2"]].map(([p, s], i) => (
          <text key={i} x={(p as { x: number }).x} y={(p as { y: number }).y - 150} textAnchor="middle" fontSize={96} fontWeight={800} fontFamily="Inter, Arial, sans-serif" fill={t.ink}>{s as string}</text>
        ))}
      </Whiteboard>
      <Fitted fit={fitB} layer="body" pose={sB} name="murid2" {...B} />
      <DeskFront x={fitB.character.x} y={FLOOR} size={300} tall={fitB.tall} color="sand" />
      <Book x={fitB.character.x} y={fitB.surface + 4} size={Math.max(140, fitB.hands.R.x - fitB.hands.L.x)} color="orange" open lying />
      <Fitted fit={fitB} layer="hands" pose={sB} name="murid2" {...B} />
      <Fitted fit={fitA} layer="body" pose={sA} name="murid1" {...A} />
      <DeskFront x={fitA.character.x} y={FLOOR} size={300} tall={fitA.tall} color="sand" />
      <PaperSheet x={fitA.character.x} y={fitA.surface + 2} size={190} lines={3} />
      <Fitted fit={fitA} layer="hands" pose={sA} name="murid1" {...A} holdR={<Pencil />} />
      <Character {...teacher} pose={tPose} name="guru" top="shirt" topColor="sky" bottom="pants" bottomColor="ink" shoeColor="ink"
        hairStyle="short" glasses skin="brown" hair="grey" shadow />
    </Frame>
  );
};

// ------------------------------------------------------------------ 3. farmer harvesting rice, morning
// Three depth layers (volcano d2 → hills + palms d1 → field d0), repeat budget with a quiet zone around the farmer,
// hero clump at his hands: left hand gathers stalks, right hand cuts low with the sickle. Caping in the head frame.
export const Farmer = () => {
  const HORIZON = 960, FY = 1740, FH = 1060, k = FH / 930;
  const c0 = { x: 470, y: FY, height: FH, anchor: "feet" as const, pose: { ...POSES.bow, torso: 34, head: 2, eyes: "down" } as Pose };
  const cut = { x: c0.x + 330 * k, y: FY - 250 * k };
  let pose = handAt(c0, "R", cut.x - 10, cut.y + 70 * k, { hand: "fist", angle: 30, fore: 1 });
  pose = handAt({ ...c0, pose }, "L", cut.x + 30, cut.y - 40 * k, { hand: "hold", angle: 0, fore: 1 });
  return (
    <Frame>
      <Backdrop width={W} height={H} ground={HORIZON} outdoor />
      <Sun x={250} y={600} size={130} halo />
      <Mountains x={640} y={HORIZON} peaks={[[80, 400, 420], [-430, 210, 300]]} kind="volcano" depth={2} />
      <Mountains x={540} y={HORIZON + 4} peaks={[[-380, 150, 300], [420, 120, 280]]} kind="hill" depth={1} />
      {[60, 160, 900, 1010].map((x, i) => <Tree key={i} x={x} y={HORIZON + 6} size={220 + (i % 2) * 40} kind="palm" depth={1} simple lean={i % 2 ? -8 : 8} />)}
      <RiceField horizon={HORIZON} bottom={H} quiet={[c0.x - 330, c0.x + 420]} near={2} />
      {/* the clump being cut, at his hands, and the cut bundle lying behind him */}
      <g transform={`translate(${c0.x - 250} ${FY + 20})`}><RiceBundle size={240} rotate={-90} /></g>
      <RiceClump x={cut.x + 30} y={FY + 10} size={330} />
      <Character {...c0} pose={pose} name="petani" top="shirt" topColor="orange" bottom="pants" bottomColor="forest" shoeColor="sand"
        hairStyle="short" skin="brown" hair="black" headgear="caping" shadow
        holdR={<Sickle size={190} rotate={100} />} />
      <RiceClump x={cut.x + 80} y={FY + 60} size={260} flip />
    </Frame>
  );
};

// ------------------------------------------------------------------ 4. NEW topic (never drawn before in this library)
// Prompt: "Seorang nelayan Bali menarik jaring berisi ikan ke atas jukung (perahu bercadik) di laut pagi; bukit pantai di
// kejauhan." Boat, sea, net and fish are drawn inline with the new-object recipe (references/new-object.md, worked
// example 4): silhouette first, shape budget, rounded primitives, one shade + one highlight, key details only.
const Jukung: React.FC<{ x: number; y: number; size: number; part: "back" | "front" }> = ({ x, y, size, part }) => {
  const t = useTheme(), hull = t.cloth.cream, stripe = t.cloth.blue, s = size / 1000;
  // silhouette: long thin hull, both ends sweep up, the bow (right) ends in a beak; outriggers = two bamboo booms + floats
  if (part === "back") return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d={capsule(-260, -150, -330, -40, 16)} fill={t.cloth.sand.shade} />
      <path d={capsule(260, -150, 330, -40, 16)} fill={t.cloth.sand.shade} />
      <path d={capsule(-560, -30, 540, -30, 30)} fill={t.cloth.sand.shade} />
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M -520 -170 Q -540 -250 -590 -290 Q -520 -270 -470 -200 L 440 -200 Q 520 -250 560 -330 Q 600 -320 590 -280 L 560 -280 Q 520 -170 440 -90 L -430 -90 Q -500 -110 -520 -170 Z" fill={hull.base} />
      <path d="M -430 -90 L 440 -90 Q 500 -130 530 -180 L -500 -150 Q -480 -100 -430 -90 Z" fill={hull.shade} />
      <path d="M -500 -186 L 470 -186" stroke={stripe.base} strokeWidth={22} strokeLinecap="round" />
      <path d="M -470 -150 L 480 -150" stroke={t.accent.burnt} strokeWidth={10} strokeLinecap="round" />
      <circle cx={430} cy={-232} r={20} fill={t.white} /><circle cx={436} cy={-232} r={10} fill={t.ink} />
      <path d="M -440 -214 L 300 -214" stroke={hull.light} strokeWidth={8} strokeLinecap="round" />
      {/* near boom + float (in front of the hull) */}
      <path d={capsule(-120, -200, -60, 60, 18)} fill={t.cloth.sand.base} />
      <path d={capsule(-400, 70, 300, 70, 40)} fill={t.cloth.sand.base} />
      <path d={capsule(-380, 80, 280, 80, 16)} fill={t.cloth.sand.shade} />
    </g>
  );
};
export const Fisher = () => {
  const t = useTheme(), S = useScene().day, sky = S.sky;
  const SEA = 1060, BOAT = 1640, FH = 960, k = FH / 930, GUN = BOAT - 0.2 * 1150;
  const c0 = { x: 400, y: BOAT - 110, height: FH, anchor: "feet" as const, pose: { ...POSES.stand, torso: 12, head: 18, eyes: "down" } as Pose };
  // both fists on the net rope just over the gunwale on his right: he is hauling the net up out of the water
  const grip = { x: c0.x + 300 * k, y: GUN - 70 };
  let pose = handAt(c0, "R", grip.x, grip.y, { hand: "fist", angle: 10, fore: 0.95 });
  pose = handAt({ ...c0, pose }, "L", grip.x - 70, grip.y - 90, { hand: "fist", angle: 20, fore: 0.9 });
  const teal = t.accent.forest, water = [mix(sky, teal, 0.12), mix(sky, teal, 0.26), mix(sky, teal, 0.42)];
  const net = { x: grip.x + 70, top: grip.y + 30, bottom: BOAT + 150 };
  return (
    <Frame>
      <Backdrop width={W} height={H} ground={SEA} outdoor />
      <Sun x={190} y={640} size={130} halo />
      <Mountains x={760} y={SEA} peaks={[[-60, 190, 320], [260, 120, 240]]} kind="hill" depth={2} color="forest" />
      {/* sea: three flat bands (far pale → near one shade step); a few wave dashes, simpler far away, none near the figure */}
      <rect y={SEA} width={W} height={H - SEA} fill={water[0]} />
      <rect y={SEA + 170} width={W} height={H - SEA} fill={water[1]} />
      <rect y={BOAT + 40} width={W} height={H} fill={water[2]} />
      {[[80, SEA + 70], [640, SEA + 60], [960, SEA + 110], [990, SEA + 260], [60, SEA + 300]].map(([x, y], i) => (
        <path key={i} d={`M ${x} ${y} q 26 -14 52 0`} stroke={mix(sky, t.white, 0.5)} strokeWidth={6} fill="none" strokeLinecap="round" />
      ))}
      <Jukung x={470} y={BOAT} size={1150} part="back" />
      <Character {...c0} pose={pose} name="nelayan" top="tee" topColor="orange" bottom="pants" bottomColor="burnt" shoeColor="ink"
        hairStyle="short" skin="deep" hair="black" headgear="caping" headgearColor="sand" />
      <Jukung x={470} y={BOAT} size={1150} part="front" />
      {/* the hero: net bag hanging from his fists over the side, full of fish, dripping into the water */}
      <g data-vox-hero="jaring ikan">
        <path d={`M ${grip.x - 80} ${grip.y - 70} L ${grip.x} ${grip.y} Q ${net.x - 20} ${net.top - 30} ${net.x} ${net.top + 6}`} stroke={t.cloth.burnt.shade} strokeWidth={9} fill="none" strokeLinecap="round" />
        <path d={`M ${net.x - 70} ${net.top} Q ${net.x - 150} ${net.bottom - 60} ${net.x + 10} ${net.bottom} Q ${net.x + 170} ${net.bottom - 70} ${net.x + 80} ${net.top} Z`} fill={t.cloth.sand.base} />
        <path d={`M ${net.x + 40} ${net.top} Q ${net.x + 170} ${net.bottom - 70} ${net.x + 10} ${net.bottom} Q ${net.x + 100} ${net.bottom - 90} ${net.x + 80} ${net.top} Z`} fill={t.cloth.sand.shade} />
        {[[-40, 110, 30], [40, 170, -20], [-20, 240, 10], [50, 300, -35], [-50, 330, 15]].map(([dx, dy, r], i) => (
          <g key={i} transform={`translate(${net.x + dx} ${net.top + dy}) rotate(${r}) scale(1.25)`}>
            <path d="M -44 0 Q -10 -26 30 0 Q -10 26 -44 0 Z" fill={i % 2 ? t.accent.yellow : t.cloth.blue.light} />
            <path d="M 26 0 L 50 -16 L 50 16 Z" fill={i % 2 ? t.cloth.yellow.shade : t.cloth.blue.base} />
            <circle cx={-28} cy={-4} r={4} fill={t.ink} />
          </g>
        ))}
        {[0.25, 0.5, 0.75].map((u) => <path key={u} d={`M ${net.x - 110} ${net.top + u * (net.bottom - net.top)} Q ${net.x + 10} ${net.top + u * (net.bottom - net.top) + 30} ${net.x + 130} ${net.top + u * (net.bottom - net.top) - 10}`} stroke={t.cloth.sand.line} strokeWidth={3} fill="none" />)}
        {[-60, 0, 60].map((dx) => <path key={dx} d={`M ${net.x + dx * 0.4} ${net.top} Q ${net.x + dx * 1.6} ${(net.top + net.bottom) / 2} ${net.x + dx * 0.3 + 10} ${net.bottom - 10}`} stroke={t.cloth.sand.line} strokeWidth={3} fill="none" />)}
      </g>
      <path d={`M ${net.x - 150} ${net.bottom + 20} q 40 -22 80 0 q 40 22 80 0 q 40 -22 80 0 q 40 22 80 0`} stroke={t.white} strokeWidth={8} fill="none" strokeLinecap="round" />
      {[[-30, 50], [40, 80]].map(([dx, dy], i) => <circle key={i} cx={net.x + dx} cy={net.bottom + dy} r={7} fill={t.white} />)}
    </Frame>
  );
};

export const SHEETS = [
  { name: "scene1", w: W, h: H, render: () => <Courier /> },
  { name: "scene2", w: W, h: H, render: () => <Classroom /> },
  { name: "scene3", w: W, h: H, render: () => <Farmer /> },
  { name: "scene4", w: W, h: H, render: () => <Fisher /> },
];
