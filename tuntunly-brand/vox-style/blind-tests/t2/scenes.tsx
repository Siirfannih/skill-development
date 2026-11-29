import React from "react";
import {
  Character, POSES, idle, Grain, Backdrop, LightPool, Window, Moon, Sun, WallClock, Chair, Desk, DeskLamp, Book, Pencil, PaperSheet,
  DeskFront, Coin, Coins, LineChart, seatedSide, standingBehind, reach, RIG, useTheme, rrect, capsule, type Pose,
} from "../lib";

const W = 1080, H = 1920;

// ---------------------------------------------------------------- scene 1: student, late night
const Scene1: React.FC = () => {
  const GROUND = 1600, FIG = 1120;
  const pose = idle({ ...POSES.sitType, head: 18, torso: 12, look: 1, eyes: "down" } as Pose, 12, 30, 1);
  const fit = seatedSide({ x: 230, floor: GROUND, height: FIG, pose: POSES.sitType });
  const sx = fit.desk.x, surf = fit.surface;
  const hands = fit.hands;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <Backdrop width={W} height={H} ground={GROUND} mode="night" />
      <Window x={800} y={1000} size={330} tall={420} mode="night" panes={2} stars><Moon x={20} y={-300} size={110} /></Window>
      <WallClock x={560} y={680} size={150} time={11.75} />
      <Chair {...fit.chair} />
      <Character {...fit.character} pose={pose} top="hoodie" topColor="sky" hairStyle="short" skin="brown" bottomColor="ink" shoeColor="cream" />
      <Desk {...fit.desk} />
      <PaperSheet x={hands.R.x + 90} y={surf} size={300} lines={5} />
      <Book x={hands.R.x + 300} y={surf + 6} size={240} open lying color="burnt" />
      <DeskLamp x={930} y={surf} size={340} on mode="night" facing={-1} />
      <Grain width={W} height={H} />
    </svg>
  );
};

// ---------------------------------------------------------------- scene 2: mother saving coin, morning
const Celengan: React.FC<{ x: number; y: number; size: number }> = ({ x, y, size }) => {
  const t = useTheme(), c = t.cloth.pink, s = size / 300;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {/* legs */}
      <path d={rrect(-100, -34, 46, 34, 10)} fill={c.shade} /><path d={rrect(50, -34, 46, 34, 10)} fill={c.shade} />
      {/* ear */}
      <path d="M 70 -210 L 104 -262 L 128 -200 Z" fill={c.shade} />
      {/* body */}
      <path d="M -150 -120 C -150 -230 -60 -262 20 -262 C 110 -262 160 -200 160 -128 C 160 -62 110 -30 40 -30 L -60 -30 C -110 -30 -150 -60 -150 -120 Z" fill={c.base} />
      <path d="M 80 -250 C 140 -230 164 -180 160 -128 C 156 -66 110 -30 40 -30 L -10 -30 C 60 -50 110 -100 80 -250 Z" fill={c.shade} />
      {/* snout */}
      <path d={rrect(148, -160, 36, 66, 14)} fill={c.shade} />
      <circle cx={170} cy={-138} r={4} fill={t.ink} /><circle cx={170} cy={-118} r={4} fill={t.ink} />
      {/* tail */}
      <path d="M -150 -150 Q -190 -160 -176 -200" stroke={c.shade} strokeWidth={8} fill="none" strokeLinecap="round" />
      {/* slot */}
      <path d={capsule(-30, -252, 40, -252, 7)} fill={t.ink} />
      <circle cx={88} cy={-196} r={7} fill={t.ink} />
      <path d="M -100 -210 Q -70 -238 -30 -240" stroke={c.light} strokeWidth={8} fill="none" strokeLinecap="round" />
    </g>
  );
};

const Scene2: React.FC = () => {
  const GROUND = 1700, FIG = 1260;
  const t = useTheme();
  const r = reach(RIG.shoulderX, RIG.shoulderY, 58, -119, 1, RIG.upper, RIG.fore * 0.55);
  const drop: Pose = { ...POSES.countCoins, shoulderR: r.shoulder, elbowR: r.elbow } as Pose;
  const fit = standingBehind({ x: 440, floor: GROUND, height: FIG, pose: drop, build: "regular", rest: "L" });
  const surf = fit.surface, hx = fit.hands.R.grip.x;
  const char = { top: "sweater" as const, topColor: "orange" as const, hairStyle: "hijab" as const, headwearColor: "forest" as const, skin: "tan" as const, bottom: "longSkirt" as const, bottomColor: "burnt" as const, smile: true };
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <Backdrop width={W} height={H} ground={GROUND} mode="day" />
      <Window x={850} y={1000} size={330} tall={420} mode="day" panes={4}><Sun x={0} y={-250} size={110} halo={false} /></Window>
      <Fitted2 fit={fit} layer="body" {...char} />
      <DeskFront x={540} y={GROUND} size={900} tall={fit.tall} />
      <Coins x={hx + 250} y={surf} size={130} count={4} />
      <Celengan x={hx - 5 * 230 / 300 - 6} y={surf} size={230} />
      <Fitted2 fit={fit} layer="hands" {...char} />
      <Grain width={W} height={H} />
    </svg>
  );
};
const Fitted2: React.FC<any> = ({ fit, ...rest }) => (
  <Character {...fit.character} {...rest} holdR={<Coin size={56} />} />
);

// ---------------------------------------------------------------- scene 3: two friends at a whiteboard
const Whiteboard: React.FC<{ x: number; y: number; size: number }> = ({ x, y, size }) => {
  const t = useTheme(), s = size / 700, frame = t.cloth.sand;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d={rrect(-350, -470, 700, 470, 14)} fill={frame.base} />
      <rect x={300} y={-470} width={50} height={470} fill={frame.shade} />
      <path d={rrect(-326, -446, 652, 410, 8)} fill={t.white} />
      <rect x={280} y={-446} width={46} height={410} fill={t.cloth.cream.shade} />
      <path d={rrect(-200, -36, 400, 20, 6)} fill={frame.shade} />
      <path d="M -300 -430 L -270 -430" stroke={t.cloth.cream.line} strokeWidth={5} strokeLinecap="round" />
      <LineChart x={-10} y={-70} size={560} points={[0.1, 0.28, 0.22, 0.5, 0.62, 0.92]} />
    </g>
  );
};

const Scene3: React.FC = () => {
  const GROUND = 1680, FIG = 1180;
  const pointer: Pose = { ...POSES.point, shoulderR: 90, elbowR: -4, wristR: -4, head: 4, look: 1, smile: true } as Pose;
  const watcher: Pose = { ...POSES.think, head: -4, look: 0.8 } as Pose;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <Backdrop width={W} height={H} ground={GROUND} mode="day" />
      <Whiteboard x={540} y={1180} size={940} />
      <Character x={170} y={GROUND} height={FIG} pose={idle(pointer, 20, 30, 1)} build="slim" top="shirt" topColor="blue" hairStyle="bun" skin="deep" bottom="pants" bottomColor="ink" shoeColor="cream" shadow />
      <Character x={940} y={GROUND} height={FIG * 0.94} pose={idle(watcher, 20, 30, 2)} flip build="broad" top="hoodie" topColor="orange" hairStyle="curly" skin="light" glasses bottomColor="forest" shoeColor="burnt" shadow />
      <Grain width={W} height={H} />
    </svg>
  );
};

export const SHEETS = [
  { name: "scene1-student-night", w: W, h: H, render: () => <Scene1 /> },
  { name: "scene2-saving", w: W, h: H, render: () => <Scene2 /> },
  { name: "scene3-whiteboard", w: W, h: H, render: () => <Scene3 /> },
];
