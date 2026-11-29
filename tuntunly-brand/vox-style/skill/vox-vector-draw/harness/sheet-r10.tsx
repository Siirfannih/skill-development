// sheet-r10.tsx: r10 sheets. props-sheet = construction worksheets of the worked props (lib/props.tsx);
// hands-sheet = the grip library (lib/grip.tsx) with real props attached.
// node harness/render.mjs out --entry harness/sheet-r10.tsx
import React from "react";
import { Grain, useTheme } from "../lib";
import { PropWorksheet } from "../lib/prop";
import { MUG, CUP, PITCHER, BASKET, BOAT, NET } from "../lib/props";
import { HandsSheet } from "./hands-sheet";

const PW = 7 * 316 + 80, ROW = 420;
const PropsSheet: React.FC = () => {
  const t = useTheme();
  const specs = [BOAT, BASKET, PITCHER, NET, CUP, MUG];
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={PW} height={specs.length * ROW + 120} viewBox={`0 0 ${PW} ${specs.length * ROW + 120}`}>
      <rect width="100%" height="100%" fill={t.paperShade} />
      <text x={40} y={60} fontFamily="Helvetica, Arial, sans-serif" fontSize={34} fontWeight={800} fill={t.ink}>r10 lembar kerja prop: siluet → primitif → bayangan → highlight → detail kunci → uji 120 px → skala</text>
      {specs.map((s, i) => <PropWorksheet key={s.name} spec={s} x={40} y={120 + 70 + i * ROW} />)}
      <Grain width={PW} height={specs.length * ROW + 120} />
    </svg>
  );
};

export const SHEETS = [
  { name: "props-sheet", w: PW, h: 6 * ROW + 120, render: () => <PropsSheet /> },
  { name: "hands-sheet", w: 2200, h: 1560, render: () => <HandsSheet /> },
];
