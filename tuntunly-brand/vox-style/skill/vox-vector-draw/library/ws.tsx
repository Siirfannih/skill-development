// library/ws.tsx: construction worksheets of every library prop (draft review). node harness/render.mjs <out> --entry library/ws.tsx
import React from "react";
import { PropWorksheet } from "../lib/prop";
import { tuntunly } from "../lib/themes/tuntunly";
import { LIBRARY_SPECS } from "./props";

const Page: React.FC<{ from: number; n: number }> = ({ from, n }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width={2400} height={n * 420 + 40} viewBox={`0 0 2400 ${n * 420 + 40}`}>
    <rect width={2400} height={n * 420 + 40} fill={tuntunly.paperShade} />
    {LIBRARY_SPECS.slice(from, from + n).map((s, i) => <PropWorksheet key={s.name} spec={s} x={30} y={90 + i * 420} />)}
  </svg>
);
export const SHEETS = [0, 4, 8, 12].map((f) => ({ name: `ws-${f / 4 + 1}`, w: 2400, h: 4 * 420 + 40, render: () => <Page from={f} n={4} /> }));
