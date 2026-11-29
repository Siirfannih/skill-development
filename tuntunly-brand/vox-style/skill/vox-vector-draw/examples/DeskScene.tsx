// examples/DeskScene.tsx: one animated beat built only from lib/. Pure function of `frame`, so it drops into
// Remotion as-is:
//   import { useCurrentFrame, AbsoluteFill } from "remotion";
//   export const Beat = () => <AbsoluteFill><DeskScene frame={useCurrentFrame()} /></AbsoluteFill>;
// Beat: a student types, stops, lifts a hand to the chin to think (spring 0→1 from frame 40), a bulb pops in at frame 60.
import React from "react";
import {
  Character, POSES, blendPose, idle, spring, Grain, Chair, Desk, LaptopSide, Bulb, Plant,
  seatHeightFor, seatedHipY, handPositions, chairSizeFor, reach, RIG, useTheme, type Pose,
} from "../lib";

const W = 1080, H = 1920, FLOOR = 1560, FIG = 900;

export const DeskScene: React.FC<{ frame: number }> = ({ frame }) => {
  const t = useTheme();
  const k = FIG / RIG.total;
  // seated thinking = typing pose with the head lifted and the near hand at the chin
  const chin = reach(RIG.shoulderXSide, RIG.shoulderY, 40, -330, -1); // IK: near wrist just under the chin
  const think: Pose = { ...POSES.sitType, torso: 0, head: -8, look: 0.4, shoulderR: chin.shoulder, elbowR: chin.elbow, wristR: 10, handR: "fist" };
  const typing = { ...POSES.sitType, elbowR: POSES.sitType.elbowR + 4 * Math.sin(frame * 1.3) }; // finger tapping
  const pose = idle(blendPose(typing, think, spring(frame - 40, 30)), frame, 30, 2);
  const seat = seatHeightFor(FIG);
  const ch = { x: 200, y: seatedHipY(FLOOR - seat, FIG), height: FIG, anchor: "hip" as const, pose: POSES.sitType };
  const hands = handPositions(ch);                     // desk is fitted to the TYPING pose, then the pose animates
  const surface = Math.max(hands.L.y, hands.R.y) + 22 * k;
  const dSize = ((FLOOR - surface) * 700) / 370;
  const deskX = Math.min(hands.L.x, hands.R.x) - 30 * k + (350 * dSize) / 700;
  const pop = spring(frame - 60, 30, { stiffness: 220, damping: 14 });
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>
      <rect width={W} height={H} fill={t.paper} />
      <circle cx={600} cy={1020} r={430} fill={t.accent.burnt} />
      <rect x={0} y={FLOOR} width={W} height={H - FLOOR} fill={t.paperShade} />
      <Chair x={ch.x + 20 * k} y={FLOOR} size={chairSizeFor(seat)} />
      <Character {...ch} pose={pose} top="hoodie" topColor="blue" hairStyle="curly" skin="brown" bottomColor="ink" shoeColor="cream" />
      <Desk x={deskX} y={FLOOR} size={dSize} overhang={180} />
      <LaptopSide x={hands.R.x + 60 * k} y={surface} size={FIG * 0.3} />
      <Plant x={deskX + dSize * 0.36} y={surface} size={230} />
      <g transform={`translate(${ch.x + 40} ${ch.y - 560 * k}) scale(${pop})`}><Bulb x={0} y={0} size={190} /></g>
      <Grain width={W} height={H} />
    </svg>
  );
};
