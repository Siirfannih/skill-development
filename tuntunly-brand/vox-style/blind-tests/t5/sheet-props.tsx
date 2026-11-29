import React from "react";
import { Grain, useTheme } from "../lib";
import { PropWorksheet } from "../lib/prop";
import { POT, BOWL, UMBRELLA, BAG, WRENCH, BIKE } from "./props5";
const PW = 7 * 316 + 80, ROW = 420;
const S: React.FC = () => { const t = useTheme(); const specs = [POT, BOWL, UMBRELLA, BAG, WRENCH, BIKE];
  return (<svg xmlns="http://www.w3.org/2000/svg" width={PW} height={specs.length * ROW + 120} viewBox={`0 0 ${PW} ${specs.length * ROW + 120}`}>
    <rect width="100%" height="100%" fill={t.paperShade} />
    {specs.map((s, i) => <PropWorksheet key={s.name} spec={s} x={40} y={120 + i * ROW} />)}<Grain width={PW} height={specs.length * ROW + 120} /></svg>); };
export const SHEETS = [{ name: "props-sheet", w: PW, h: 6 * ROW + 120, render: () => <S /> }];
