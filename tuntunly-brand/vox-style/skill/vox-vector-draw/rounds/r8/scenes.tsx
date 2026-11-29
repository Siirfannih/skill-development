// r8: the three blind-test-2 scenes redrawn with the r8 rules (aim helpers, new parts, light layering, size table, check).
// Render + check: node harness/render.mjs rounds/r8 --entry rounds/r8/scenes.tsx --check
import React from "react";
import {
  Character, POSES, idle, Grain, Backdrop, Window, Moon, Sun, WallClock, Chair, Desk, DeskLamp, Book, PaperSheet,
  Coin, Coins, seatedSide, standingBehind, Fitted, FIG_9x16 as FIG, pairAtBoard, Whiteboard, whiteboardSlot,
  PiggyBank, piggySlot, KitchenCounter, placeInto, pointAt, handPositions, type Pose,
} from "../../lib";

const W = 1080, H = 1920;
const Frame: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={W} height={H} viewBox={`0 0 ${W} ${H}`}>{children}<Grain width={W} height={H} /></svg>
);

// Scene 1: a student studies late at night. Story props: moon (night), clock 23:45 (late), the lamp = the only light,
// its cone drawn BEHIND the book (DeskLamp part="light" → props → part="lamp").
export const Scene1 = () => {
  const GROUND = 1640, FIG1 = FIG.seatedSide;
  const pose = idle({ ...POSES.sitType, head: 16, torso: 10, eyes: "down" } as Pose, 12, 30, 1);
  const fit = seatedSide({ x: 250, floor: GROUND, height: FIG1, pose });
  const surf = fit.surface, hx = Math.max(fit.hands.L.x, fit.hands.R.x);
  const lampX = 960, bookX = hx + 150;
  return (
    <Frame>
      <Backdrop width={W} height={H} ground={GROUND} mode="night" />
      <Window x={720} y={900} size={360} tall={470} mode="night" panes={2} stars><Moon x={60} y={-300} size={120} /></Window>
      <WallClock x={250} y={640} size={190} time={23.75} color="sky" />
      <Chair {...fit.chair} />
      <Character {...fit.character} pose={pose} top="hoodie" topColor="sky" hairStyle="short" skin="brown" bottomColor="ink" shoeColor="cream" />
      <Desk {...fit.desk} />
      <DeskLamp x={lampX} y={surf} size={360} on mode="night" facing={-1} part="light" />
      <PaperSheet x={hx + 30} y={surf} size={190} lines={4} />
      <Book x={bookX} y={surf + 6} size={230} open lying color="burnt" />
      <DeskLamp x={lampX} y={surf} size={360} on mode="night" facing={-1} part="lamp" />
    </Frame>
  );
};

// Scene 2: a mother drops a coin into a piggy bank in the kitchen, morning. Story props: piggy bank (saving),
// the coin in her pinch over the slot (the action), a small stack waiting (more to come), morning window (time).
export const Scene2 = () => {
  const GROUND = 1820, FIG2 = FIG.standCounter;
  const base = idle({ ...POSES.countCoins, head: 10 } as Pose, 8, 30, 3);
  const pre = standingBehind({ x: 430, floor: GROUND, height: FIG2, pose: base, build: "regular", rest: "L" });
  const pig = { x: 790, y: pre.surface + 10, size: 200 };
  const pose = placeInto(pre.character, piggySlot(pig), "R", { fore: 0.9, angle: 40 });
  const fit = { ...pre, character: { ...pre.character, pose } };
  const C = { top: "sweater" as const, topColor: "orange" as const, hairStyle: "hijab" as const, headwearColor: "forest" as const, skin: "tan" as const, bottom: "longSkirt" as const, bottomColor: "burnt" as const, smile: true, holdR: <Coin size={58} /> };
  return (
    <Frame>
      <Backdrop width={W} height={H} ground={GROUND} mode="day" />
      <Window x={860} y={1010} size={330} tall={460} mode="day" panes={4} dawn><Sun x={-40} y={-120} size={120} halo={false} /></Window>
      <Fitted fit={fit} layer="body" {...C} />
      <KitchenCounter x={540} y={GROUND} size={980} tall={fit.tall} />
      <PiggyBank {...pig} />
      <Coins x={960} y={fit.surface} size={76} count={4} loose={false} />
      <Fitted fit={fit} layer="hands" {...C} />
    </Frame>
  );
};

// Scene 3: two friends at a whiteboard; one points at the jump in a growth line, the other follows it.
// Recipe pairAtBoard: board above the shoulders, front figure (points) at one side, back figure 0.9 × at the other.
const POINTS = [0.12, 0.22, 0.18, 0.62, 0.74, 0.92];
export const Scene3 = () => {
  const L = pairAtBoard({ floor: 1720, side: "L" });
  const slot = whiteboardSlot(L.board), target = slot.point(POINTS, 3);
  const front = { ...L.front, pose: idle({ ...POSES.stand, smile: true } as Pose, 20, 30, 1) };
  const fpose = pointAt(front, target.x, target.y, "R");
  const back = { ...L.back, pose: idle({ ...POSES.read, head: -4, eyes: "dots", look: 1 } as Pose, 20, 30, 2) };
  return (
    <Frame>
      <Backdrop width={W} height={H} ground={1720} mode="day" />
      <Whiteboard {...L.board} points={POINTS} hero={3} />
      <Character {...back} name="teman" build="broad" top="hoodie" topColor="orange" hairStyle="curly" skin="light" glasses bottomColor="forest" shoeColor="burnt" shadow
        holdBoth={<Book x={0} y={30} size={112} open color="blue" />} />
      <Character {...front} name="penunjuk" pose={fpose} build="slim" top="shirt" topColor="blue" hairStyle="bun" skin="deep" bottom="pants" bottomColor="ink" shoeColor="cream" shadow />
    </Frame>
  );
};

export const SHEETS = [
  { name: "scene1", w: W, h: H, render: () => <Scene1 /> },
  { name: "scene2", w: W, h: H, render: () => <Scene2 /> },
  { name: "scene3", w: W, h: H, render: () => <Scene3 /> },
];
void handPositions;
