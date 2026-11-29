import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import {
  Character, POSES, idle, Grain, Chair, Desk, LaptopSide, DeskLamp, Book, Plant, Shop, Coins,
  seatHeightFor, seatedHipY, handPositions, chairSizeFor, reach, RIG, useTheme, type Pose,
} from "../lib";

const W = 1080, H = 1920;

export const Scene1: React.FC = () => {
  const t = useTheme();
  const FLOOR = 1600, FIG = 880, k = FIG / RIG.total;
  const down = reach(RIG.shoulderXSide, RIG.shoulderY, 230, -120, -1);
  const pose: Pose = idle({ ...POSES.sitType, torso: 14, head: 22, look: 0.8 }, 20, 30, 1);
  const seat = seatHeightFor(FIG);
  const ch = { x: 250, y: seatedHipY(FLOOR - seat, FIG), height: FIG, anchor: "hip" as const, pose };
  const hands = handPositions(ch);
  const surface = Math.max(hands.L.y, hands.R.y) + 22 * k;
  const dSize = ((FLOOR - surface) * 700) / 370;
  const deskX = Math.min(hands.L.x, hands.R.x) - 30 * k + (350 * dSize) / 700;
  const kneeFront = ch.x + (RIG.hipXSide + RIG.thigh + RIG.thighW[1] / 2 + 24) * k;
  const overhang = Math.max(0, ((kneeFront - deskX) * 700) / dSize + 330);
  const night = t.cloth.blue;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill={night.shade} />
      {/* window */}
      <rect x={640} y={260} width={330} height={460} rx={14} fill={t.dark} />
      <rect x={656} y={276} width={298} height={428} rx={8} fill={night.shade} />
      <path d="M 805 276 L 805 704 M 656 490 L 954 490" stroke={t.dark} strokeWidth={12} />
      <circle cx={730} cy={380} r={46} fill={t.cloth.cream.base} />
      <circle cx={750} cy={368} r={40} fill={night.shade} />
      {[[690, 560], [870, 340], [900, 600], [720, 450], [880, 450]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={4} fill={t.white} />)}
      {/* lamp glow */}
      <circle cx={deskX + dSize * 0.3} cy={surface - 150} r={330} fill={night.base} />
      <rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill={t.cloth.blue.line} />
      <Chair x={ch.x + 20 * k} y={FLOOR} size={chairSizeFor(seat)} color="burnt" />
      <Character {...ch} top="sweater" topColor="orange" hairStyle="short" skin="tan" glasses bottomColor="ink" shoeColor="cream" />
      <Desk x={deskX} y={FLOOR} size={dSize} overhang={overhang} />
      <Book x={hands.R.x + 80 * k} y={surface} size={150} open color="sky" />
      <DeskLamp x={deskX + dSize * 0.3} y={surface} size={FIG * 0.4} on />
      <Grain width={W} height={H} />
    </svg>
  );
};

export const Scene2: React.FC = () => {
  const t = useTheme();
  const FLOOR = 1500, FIG = 780;
  const hold = reach(RIG.shoulderX, RIG.shoulderY, 100, -150, -1);
  const pose: Pose = idle({
    ...POSES.stand, head: 14, look: 0.5, turn: 1,
    shoulderR: hold.shoulder, elbowR: hold.elbow, wristR: 4, handR: "open", foreR: 0.9,
    shoulderL: -10, elbowL: 8, handL: "relaxed",
  }, 12, 30, 3);
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill={t.paper} />
      <circle cx={540} cy={520} r={130} fill={t.accent.yellow} />
      <rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill={t.paperShade} />
      <Plant x={80} y={FLOOR} size={260} />
      <Shop x={690} y={FLOOR} size={700} />
      <Character x={300} y={FLOOR + 150} height={FIG} pose={pose} build="broad" top="shirt" topColor="green" hairStyle="buzz" hair="grey" skin="deep" glasses smile bottom="pants" bottomColor="sand" shoeColor="burnt" shadow
        holdR={<Coins x={0} y={30} size={70} count={3} />} />
      <Coins x={560} y={FLOOR + 150} size={70} count={5} />
      <Grain width={W} height={H} />
    </svg>
  );
};
export const toSvg = (C: React.FC) => renderToStaticMarkup(<C />);
