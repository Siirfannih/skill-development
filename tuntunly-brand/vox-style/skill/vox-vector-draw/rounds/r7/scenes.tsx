// r7: the two blind-test-1 scenes redrawn with the r7 rules (backdrop roles, 9:16 zones, fit helpers, layering).
// Render: node harness/render.mjs rounds/r7 --entry rounds/r7/scenes.tsx
import React from "react";
import {
  Character, POSES, idle, Grain, Book, Coins, Shop, DeskLamp,
  Backdrop, LightPool, Window, Moon, WallClock, DeskFront, Counter, Coin, Sun,
  seatedFront, standingBehind, FRAME_9x16 as F,
} from "../../lib";

const Frame: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={F.w} height={F.h} viewBox={`0 0 ${F.w} ${F.h}`}>{children}<Grain width={F.w} height={F.h} /></svg>
);

// Scene 1: a student studies late at night at the desk. Story props: moon in the window (night), clock at 23:45 (late),
// lamp = the only light (pool on the wall, cone on the book). Nothing else.
export const Scene1 = () => {
  const FLOOR = 1680, FIG = 1300;
  const fit = seatedFront({ x: 470, floor: FLOOR, height: FIG, pose: idle(POSES.deskRead, 12, 30, 1) });
  const C = { ...fit.character, top: "sweater" as const, topColor: "orange" as const, hairStyle: "short" as const, skin: "tan" as const, glasses: true };
  const bookW = (fit.hands.R.x - fit.hands.L.x) * 0.98;
  const lampX = fit.hands.R.x + 290; // cone lands on the right page, clear of the torso
  return (
    <Frame>
      <Backdrop width={F.w} height={F.h} ground={FLOOR} mode="night" />
      <LightPool x={lampX - 60} y={fit.surface - 260} rx={380} ry={340} />
      <Window x={210} y={860} size={300} tall={400} mode="night" stars><Moon x={50} y={-270} size={96} /></Window>
      <WallClock x={860} y={640} size={170} time={23.75} color="sky" />
      <Character {...C} layer="body" />
      <DeskFront x={540} y={FLOOR} size={1000} tall={fit.tall} />
      <DeskLamp x={lampX} y={fit.surface} size={330} on mode="night" facing={-1} />
      <Book x={fit.character.x} y={fit.surface + 4} size={bookW} open lying color="sky" />
      <Character {...C} layer="hands" />
    </Frame>
  );
};

// Scene 2: a small-warung owner counts coins in front of the warung, daytime. Story props: the warung (place),
// the glass counter (where the money lives), coin stacks being sorted, the coin in the pinch. Sun = time of day.
export const Scene2 = () => {
  const GROUND = 1720, FIG = 1180;
  const fit = standingBehind({ x: 470, floor: GROUND, height: FIG, pose: idle(POSES.countCoins, 8, 30, 3), build: "broad" });
  const C = { ...fit.character, top: "shirt" as const, topColor: "green" as const, hairStyle: "buzz" as const, hair: "grey" as const, skin: "deep" as const, glasses: true, bottomColor: "sand" as const, holdR: <Coin size={54} /> };
  const gx = fit.hands.R.grip.x;
  return (
    <Frame>
      <Backdrop width={F.w} height={F.h} ground={GROUND} mode="day" outdoor />
      {/* warung at the same scale as its owner (door ≈ 0.75 × figure): the facade fills the frame, sky is a band, the sun peeks behind the roof */}
      <Sun x={900} y={170} size={190} />
      <Shop x={600} y={GROUND} size={1700} />
      <Character {...C} layer="body" />
      <Counter x={540} y={GROUND} size={900} tall={fit.tall} />
      <Coins x={gx + 135} y={fit.surface} size={66} count={6} />
      <Coins x={gx + 10} y={fit.surface} size={66} count={3} />
      <Coins x={gx + 270} y={fit.surface} size={66} count={4} />
      <Character {...C} layer="hands" />
    </Frame>
  );
};

export const SHEETS = [
  { name: "scene1", w: F.w, h: F.h, render: () => <Scene1 /> },
  { name: "scene2", w: F.w, h: F.h, render: () => <Scene2 /> },
];
