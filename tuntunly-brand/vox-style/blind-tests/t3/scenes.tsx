// blind-test-3: three 9:16 scenes built from lib/ following SKILL.md only.
import React from "react";
import {
  Character, POSES, Grain, Backdrop, Sun, Phone, Whiteboard, whiteboardSlot, DeskFront, Book, Pencil, PaperSheet,
  seatedFront, Fitted, handPositions, pointAt, handAt, torsoFrame, useTheme, useScene, rrect, roundPoly, capsule, FIG_9x16, FRAME_9x16,
  type Pose,
} from "../lib";

const W = 1080, H = 1920;
const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>{children}<Grain width={W} height={H} /></svg>
);

// ------------------------------------------------------------------ scene 1: courier checks an address
/** Parked scooter (side view, faces screen-right). Origin = bottom-centre of the rear wheel contact, size = wheelbase. */
const Scooter: React.FC<{ x: number; y: number; size?: number }> = ({ x, y, size = 700 }) => {
  const t = useTheme(), s = size / 700, body = t.cloth.burnt, box = t.cloth.green;
  const R = 130; // wheel radius
  const wheel = (cx: number) => (
    <g>
      <circle cx={cx} cy={-R} r={R} fill={t.ink} />
      <path d={`M ${cx + 40} ${-R - 110} A 118 118 0 0 1 ${cx + 112} ${-R + 40} L ${cx + 40} ${-R} Z`} fill={t.cloth.ink.light} />
      <circle cx={cx} cy={-R} r={56} fill={t.cloth.cream.base} />
      <circle cx={cx} cy={-R} r={20} fill={t.cloth.cream.shade} />
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {/* delivery box on the rear rack */}
      <path d={rrect(-250, -540, 250, 230, 18)} fill={box.base} />
      <path d={rrect(-70, -540, 70, 230, 18)} fill={box.shade} />
      <path d={rrect(-250, -540, 250, 36, 14)} fill={box.light} />
      <path d={capsule(-208, -392, -92, -392, 10)} fill={t.white} />
      {wheel(0)}{wheel(700)}
      {/* one continuous body: tail, floorboard, front shield */}
      <path d={roundPoly([[-120, -250], [40, -330], [330, -312], [470, -230], [560, -330], [650, -340], [630, -190], [560, -112], [-10, -110], [-70, -150]], 28)} fill={body.base} />
      <path d={roundPoly([[130, -112], [560, -112], [630, -190], [600, -196], [520, -150], [200, -150]], 16)} fill={body.shade} />
      <path d="M 40 -300 L 300 -292" stroke={body.light} strokeWidth={7} strokeLinecap="round" />
      {/* seat */}
      <path d={roundPoly([[-100, -330], [60, -362], [330, -352], [340, -312], [-60, -300]], 20)} fill={t.ink} />
      <path d="M -70 -334 L 120 -352" stroke={t.cloth.ink.light} strokeWidth={6} strokeLinecap="round" />
      {/* steering column, bar, headlight */}
      <path d={capsule(640, -320, 610, -560, 30)} fill={t.cloth.ink.base} />
      <path d={capsule(560, -580, 660, -586, 22)} fill={t.ink} />
      <path d={roundPoly([[640, -540], [700, -540], [712, -480], [650, -470]], 14)} fill={t.accent.yellow} />
      <path d="M 662 -528 L 690 -528" stroke={t.white} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

/** Phone with a real screen: a route line and a destination pin (the story: checking the address). Rig units, origin bottom-centre. */
const RoutePhone: React.FC = () => {
  const t = useTheme();
  return (
    <g transform="translate(0 40) scale(0.6)">
      <path d={rrect(-66, -260, 132, 260, 22)} fill={t.ink} />
      <path d={rrect(-56, -246, 112, 232, 14)} fill={t.tint.green} />
      <path d="M -40 -40 L -40 -110 L 10 -110 L 10 -180 L 36 -180" stroke={t.white} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={-40} cy={-40} r={11} fill={t.accent.blue} />
      <path d="M 36 -222 C 20 -222 12 -208 12 -196 C 12 -180 36 -158 36 -158 C 36 -158 60 -180 60 -196 C 60 -208 52 -222 36 -222 Z" fill={t.accent.burnt} />
      <circle cx={36} cy={-198} r={8} fill={t.white} />
    </g>
  );
};
const Helmet: React.FC<{ x: number; y: number; w: number }> = ({ x, y, w }) => {
  const t = useTheme(), c = t.cloth.yellow;
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={`M ${-w * 0.55} ${w * 0.12} C ${-w * 0.6} ${-w * 0.5} ${w * 0.5} ${-w * 0.62} ${w * 0.58} ${w * 0.1} L ${w * 0.3} ${w * 0.16} L ${-w * 0.3} ${w * 0.16} Z`} fill={c.base} />
      <path d={`M ${w * 0.1} ${-w * 0.5} C ${w * 0.5} ${-w * 0.5} ${w * 0.58} ${-w * 0.1} ${w * 0.58} ${w * 0.1} L ${w * 0.3} ${w * 0.16} L ${w * 0.12} ${w * 0.14} Z`} fill={c.shade} />
      <path d={`M ${-w * 0.4} ${-w * 0.14} Q ${-w * 0.3} ${-w * 0.4} ${-w * 0.05} ${-w * 0.45}`} stroke={t.white} strokeWidth={7} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const Courier: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const GROUND = 1500, FY = 1650, FH = FIG_9x16.standObject; // courier stands nearer than the scooter
  const c0 = { x: 400, y: FY, height: FH, pose: POSES.stand, anchor: "feet" as const, build: "regular" as const };
  const k = FH / 930;
  // right hand brings the phone up to chest height just in front of the torso; left hand rests on the strap
  let pose: Pose = handAt(c0, "R", c0.x + 150 * k, FY - 0.64 * FH, { hand: "hold", angle: -10, fore: 0.5 });
  pose = { ...pose, head: 14, eyes: "down", look: 0.4, turn: 1, torso: 1,
    shoulderL: -5, elbowL: 10, handL: "relaxed" };
  return (
    <Svg>
      <Backdrop width={W} height={H} ground={GROUND} outdoor />
      {/* sun low behind the buildings: a morning street, kept out of the caption band */}
      <Sun x={880} y={520} size={170} halo />
      {/* far buildings: flat tints, one shade each, cropped by the frame */}
      <g>
        <path d={rrect(-40, 820, 330, 690, 10)} fill={t.tint.blue} />
        <path d={rrect(210, 820, 80, 690, 10)} fill={t.paperShade} />
        <path d={rrect(300, 960, 300, 550, 10)} fill={t.tint.orange} />
        <path d={rrect(540, 960, 60, 550, 10)} fill={t.tint.burnt} />
        <path d={rrect(640, 760, 480, 750, 10)} fill={t.tint.pink} />
        <path d={rrect(1060, 760, 60, 750, 10)} fill={t.tint.burnt} />
        {[0, 1, 2].map((r) => [0, 1].map((cc) => (
          <path key={`${r}${cc}`} d={rrect(20 + cc * 120, 880 + r * 150, 80, 100, 8)} fill={t.white} />
        )))}
        {[0, 1, 2].map((r) => [0, 1, 2].map((cc) => (
          <path key={`b${r}${cc}`} d={rrect(680 + cc * 130, 830 + r * 160, 90, 110, 8)} fill={t.white} />
        )))}
      </g>
      {/* kerb + pavement: filled bands */}
      <rect y={GROUND - 54} width={W} height={54} fill={t.paperShade} />
      <rect y={GROUND - 54} width={W} height={12} fill={t.paper} />
      <rect y={GROUND} width={W} height={26} fill={S.floorShade} />
      {/* scooter parked at the kerb, behind the courier */}
      <Scooter x={170} y={GROUND + 150} size={760} />
      <Character {...c0} pose={pose} name="courier" top="hoodie" topColor="green" bottom="pants" bottomColor="ink" shoeColor="cream"
        hairStyle="buzz" skin="tan" hair="black" shadow
        holdR={<RoutePhone />} />
      <Helmet {...torsoFrame({ ...c0, pose }).toScene(34, -380)} w={150 * k} />
    </Svg>
  );
};

// ------------------------------------------------------------------ scene 2: fractions at the board
const Pie: React.FC<{ x: number; y: number; r: number; parts: number; filled: number }> = ({ x, y, r, parts, filled }) => {
  const t = useTheme();
  const wedge = (i: number) => {
    const a0 = (i / parts) * 2 * Math.PI - Math.PI / 2, a1 = ((i + 1) / parts) * 2 * Math.PI - Math.PI / 2;
    return `M ${x} ${y} L ${x + r * Math.cos(a0)} ${y + r * Math.sin(a0)} A ${r} ${r} 0 ${a1 - a0 > Math.PI ? 1 : 0} 1 ${x + r * Math.cos(a1)} ${y + r * Math.sin(a1)} Z`;
  };
  return (
    <g>
      <circle cx={x} cy={y} r={r} fill={t.tint.blue} />
      {Array.from({ length: filled }, (_, i) => <path key={i} d={wedge(i)} fill={t.accent.orange} />)}
      {Array.from({ length: parts }, (_, i) => {
        const a = (i / parts) * 2 * Math.PI - Math.PI / 2;
        return <path key={`l${i}`} d={`M ${x} ${y} L ${x + r * Math.cos(a)} ${y + r * Math.sin(a)}`} stroke={t.ink} strokeWidth={3} strokeLinecap="round" />;
      })}
    </g>
  );
};

export const Classroom: React.FC = () => {
  const t = useTheme(), S = useScene().day;
  const FLOOR = 1740, TH = 1000, SH = 600;
  const board = { x: 560, y: 1000, size: 900, tall: 540 };
  const slot = whiteboardSlot(board);
  // teacher on the left, front; points at the 3/4 pie
  const teacher = { x: 270, y: FLOOR, height: TH, anchor: "feet" as const, build: "broad" as const, pose: POSES.stand };
  const target = slot.at(0.78, 0.5);
  const tPose = pointAt(teacher, target.x - 150, target.y + 40);
  // two seated students right, in front of desks
  const sPoseA: Pose = { ...POSES.deskWrite, turn: -1, look: -1, head: 4 };
  const sPoseB: Pose = { ...POSES.deskRead, turn: -1, look: -1, head: 4 };
  const fitA = seatedFront({ x: 640, floor: FLOOR, height: SH, pose: sPoseA, build: "slim" });
  const fitB = seatedFront({ x: 925, floor: FLOOR, height: SH, pose: sPoseB, build: "regular" });
  const nearA = fitA.hands, nearB = fitB.hands;
  return (
    <Svg>
      <Backdrop width={W} height={H} ground={FLOOR - 40} />
      <Whiteboard {...board} color="forest">
        {/* the lesson: 3/4 and 1/2 with the matching pies */}
        <Pie x={slot.at(0.4, 0.5).x} y={slot.at(0.4, 0.5).y} r={105} parts={4} filled={3} />
        <Pie x={slot.at(0.78, 0.5).x} y={slot.at(0.78, 0.5).y} r={105} parts={2} filled={1} />
        <text x={slot.at(0.4, 0.5).x} y={slot.at(0.4, 0.5).y - 140} textAnchor="middle" fontSize={92} fontWeight={800} fontFamily="Inter, Arial, sans-serif" fill={t.ink}>3/4</text>
        <text x={slot.at(0.78, 0.5).x} y={slot.at(0.78, 0.5).y - 140} textAnchor="middle" fontSize={92} fontWeight={800} fontFamily="Inter, Arial, sans-serif" fill={t.ink}>1/2</text>
      </Whiteboard>
      {/* students (back to front: far desk first) */}
      <Fitted fit={fitB} layer="body" pose={sPoseB} name="murid2" top="tee" topColor="yellow" hairStyle="curly" skin="deep" hair="black" />
      <DeskFront x={fitB.character.x} y={FLOOR} size={270} tall={fitB.tall} color="sand" />
      <Book x={fitB.character.x} y={fitB.surface + 4} size={Math.max(120, nearB.R.x - nearB.L.x)} color="orange" open lying />
      <Fitted fit={fitB} layer="hands" name="murid2" pose={sPoseB} top="tee" topColor="yellow" hairStyle="curly" skin="deep" hair="black" />
      <Fitted fit={fitA} layer="body" pose={sPoseA} name="murid1" top="sweater" topColor="pink" hairStyle="long" skin="light" hair="brown" />
      <DeskFront x={fitA.character.x} y={FLOOR} size={270} tall={fitA.tall} color="sand" />
      <PaperSheet x={fitA.character.x} y={fitA.surface + 2} size={170} lines={3} />
      <Fitted fit={fitA} layer="hands" name="murid1" pose={sPoseA} top="sweater" topColor="pink" hairStyle="long" skin="light" hair="brown" holdR={<Pencil />} />
      {/* teacher in front */}
      <Character {...teacher} pose={tPose} name="guru" top="shirt" topColor="sky" bottom="pants" bottomColor="forest" shoeColor="ink" hairStyle="short" glasses skin="brown" hair="grey" shadow />
    </Svg>
  );
};

// ------------------------------------------------------------------ scene 3: farmer harvesting rice, morning
const Hat: React.FC<{ x: number; y: number; w: number }> = ({ x, y, w }) => {
  const t = useTheme(), c = t.cloth.sand;
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={roundPoly([[-w / 2, 0], [0, -w * 0.5], [w / 2, 0], [w * 0.28, w * 0.06], [-w * 0.28, w * 0.06]], 10)} fill={c.base} />
      <path d={roundPoly([[0, -w * 0.5], [w / 2, 0], [w * 0.28, w * 0.06], [w * 0.05, w * 0.03]], 8)} fill={c.shade} />
      <path d={`M ${-w * 0.2} ${-w * 0.12} L ${-w * 0.02} ${-w * 0.36}`} stroke={t.white} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
};

/** One rice clump: stalks fanning up, heavy panicles drooping to the right. Origin = base, h = height px. */
const Clump: React.FC<{ x: number; y: number; h: number; hue?: 0 | 1 }> = ({ x, y, h, hue = 0 }) => {
  const t = useTheme(), c = hue ? t.cloth.yellow : t.cloth.sand, w = Math.max(3, h * 0.045);
  return (
    <g>
      {[-1, 0, 1].map((d) => {
        const tx = x + d * h * 0.16, ty = y - h * (1 - Math.abs(d) * 0.12);
        return (
          <g key={d}>
            <path d={`M ${x + d * h * 0.03} ${y} Q ${x + d * h * 0.1} ${y - h * 0.6} ${tx} ${ty}`} stroke={t.cloth.forest.light} strokeWidth={w} fill="none" strokeLinecap="round" />
            <path d={`M ${tx} ${ty} Q ${tx + h * 0.2} ${ty - h * 0.05} ${tx + h * 0.24} ${ty + h * 0.2}`} stroke={c.base} strokeWidth={w * 2.2} fill="none" strokeLinecap="round" />
            <path d={`M ${tx + h * 0.03} ${ty + h * 0.02} Q ${tx + h * 0.2} ${ty - h * 0.02} ${tx + h * 0.23} ${ty + h * 0.1}`} stroke={c.light} strokeWidth={w * 0.7} fill="none" strokeLinecap="round" />
          </g>
        );
      })}
    </g>
  );
};

export const Farmer: React.FC = () => {
  const t = useTheme();
  const HORIZON = 940, FY = 1680, FH = 1020, k = FH / 930;
  const c0 = { x: 430, y: FY, height: FH, anchor: "feet" as const, pose: { ...POSES.bow, torso: 36, head: 4 } as Pose };
  let pose = handAt(c0, "R", c0.x + 250 * k, FY - 215 * k, { hand: "hold", angle: 20, fore: 1 });
  const placed = { ...c0, pose };
  pose = handAt(placed, "L", c0.x + 300 * k, FY - 175 * k, { hand: "hold", angle: 10, fore: 1 });
  const f = torsoFrame({ ...c0, pose });
  const head = f.toScene(30, -450);
  const lh = handPositions({ ...c0, pose }).L;
  // field rows (far → near): y of the stalk base and clump height grow with depth
  const rows = Array.from({ length: 8 }, (_, i) => {
    const u = (i + 1) / 8, y = HORIZON + Math.pow(u, 1.5) * (H - HORIZON - 40), h = 40 + u * u * 300;
    return { i, y, h };
  });
  const rowClumps = (r: { i: number; y: number; h: number }) => {
    const gap = r.h * 0.62, n = Math.ceil((W + 200) / gap);
    return Array.from({ length: n }, (_, j) => <Clump key={`${r.i}-${j}`} x={-60 + j * gap + (r.i % 2 ? gap / 2 : 0)} y={r.y} h={r.h} hue={(r.i + j) % 3 === 0 ? 0 : 1} />);
  };
  const mountain = (x: number, peak: number, half: number, fill: string, shade: string) => (
    <g>
      <path d={`M ${x - half} ${HORIZON} C ${x - half * 0.55} ${HORIZON - 40} ${x - half * 0.3} ${peak + 60} ${x} ${peak} C ${x + half * 0.3} ${peak + 60} ${x + half * 0.55} ${HORIZON - 40} ${x + half} ${HORIZON} Z`} fill={fill} />
      <path d={`M ${x} ${peak} C ${x + half * 0.3} ${peak + 60} ${x + half * 0.55} ${HORIZON - 40} ${x + half} ${HORIZON} L ${x + half * 0.2} ${HORIZON} C ${x + half * 0.28} ${HORIZON - 120} ${x + half * 0.12} ${peak + 140} ${x} ${peak} Z`} fill={shade} />
    </g>
  );
  return (
    <Svg>
      <Backdrop width={W} height={H} ground={HORIZON} outdoor />
      {/* sun rising behind the far range, upper left of the focus band */}
      <Sun x={190} y={560} size={190} rays halo />
      {mountain(820, 470, 560, t.tint.forest, t.paperShade)}
      {mountain(250, 560, 520, t.cloth.forest.base, t.cloth.forest.shade)}
      {/* palm/tree line at the foot of the mountain */}
      {[40, 130, 260, 380, 520, 640, 780, 900, 1020].map((x, i) => <circle key={i} cx={x} cy={HORIZON - 8} r={30 + (i % 3) * 9} fill={t.cloth.forest.shade} />)}
      {/* paddy ground: far strip, then bands that grow toward the camera; each row is bands + clumps */}
      <rect y={HORIZON} width={W} height={H - HORIZON} fill={t.cloth.sand.base} />
      {rows.map((r) => (
        <g key={r.i}>
          <rect y={r.y - r.h * 0.12} width={W} height={H} fill={r.i % 2 ? t.cloth.sand.base : t.cloth.sand.light} />
          <rect y={r.y - r.h * 0.12} width={W} height={Math.max(4, r.h * 0.07)} fill={t.cloth.sand.shade} />
          {rowClumps(r)}
        </g>
      )).filter((_, i) => i < 6)}
      {/* the farmer works in the sixth row; two nearer rows are drawn after him so stalks cover his shins */}
      {/* cut bundle already lying on the stubble */}
      <g transform={`translate(${c0.x + 520 * k} ${FY + 8})`}>
        <path d={roundPoly([[-120, 0], [-100, -46], [100, -54], [124, 0]], 16)} fill={t.cloth.yellow.base} />
        <path d={roundPoly([[10, 0], [30, -50], [100, -54], [124, 0]], 14)} fill={t.cloth.yellow.shade} />
        <path d="M -20 -44 L -16 4" stroke={t.cloth.burnt.base} strokeWidth={9} strokeLinecap="round" />
      </g>
      {/* stalks he has gathered in his far hand */}
      <g transform={`translate(${lh.x - 8} ${lh.y + 40})`}>
        {[-2, -1, 0, 1, 2].map((d) => <path key={d} d={`M ${d * 8} 0 Q ${d * 14} -90 ${d * 26} -170`} stroke={t.cloth.green.base} strokeWidth={6} fill="none" strokeLinecap="round" />)}
        {[-2, -1, 0, 1, 2].map((d) => <path key={`p${d}`} d={`M ${d * 26} -170 Q ${d * 26 + 36} -176 ${d * 26 + 44} -130`} stroke={t.cloth.yellow.base} strokeWidth={13} fill="none" strokeLinecap="round" />)}
      </g>
      <Character {...c0} pose={pose} name="petani" top="shirt" topColor="orange" bottom="pants" bottomColor="forest" shoeColor="sand"
        hairStyle="short" skin="brown" hair="black" shadow
        holdR={<g transform="rotate(32)"><path d={capsule(0, -10, 0, 50, 14)} fill={t.cloth.burnt.base} /><path d="M -2 -14 C 95 -40 110 30 60 40 C 80 6 40 -8 -2 -2 Z" fill={t.cloth.cream.base} /><path d="M 20 -22 C 60 -30 90 -14 96 6" stroke={t.white} strokeWidth={4} fill="none" strokeLinecap="round" /></g>} />
      <Hat x={head.x} y={head.y} w={250 * k} />
      {/* foreground stalks in front of the legs */}
      <rect y={FY - 20} width={W} height={H} fill={t.cloth.sand.shade} />
      <rect y={FY - 20} width={W} height={14} fill={t.cloth.sand.line} />
      {[0, 1].map((n) => {
        const r = { i: 20 + n, y: FY + 100 + n * 130, h: 300 + n * 70 };
        const gap = r.h * 0.62, cnt = Math.ceil((W + 200) / gap);
        return Array.from({ length: cnt }, (_, j) => <Clump key={`f${n}-${j}`} x={-60 + j * gap + (n ? gap / 2 : 0)} y={r.y} h={r.h} hue={(n + j) % 3 === 0 ? 0 : 1} />);
      })}
    </Svg>
  );
};

export const SHEETS = [
  { name: "scene1-courier", w: W, h: H, render: () => <Courier /> },
  { name: "scene2-classroom", w: W, h: H, render: () => <Classroom /> },
  { name: "scene3-farmer", w: W, h: H, render: () => <Farmer /> },
];
