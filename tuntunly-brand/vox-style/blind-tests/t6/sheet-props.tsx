import React from "react";
import { PropWorksheet, useTheme } from "../lib";
import { STETH, CAN, SCALE, CHILI, PBAG } from "./props";
export const SHEETS = [
  { name: "ws-steth", w: 1500, h: 700, render: () => <svg xmlns="http://www.w3.org/2000/svg" width={1500} height={700}><rect width={1500} height={700} fill="#f5efe2"/><PropWorksheet spec={STETH} x={20} y={40} /></svg> },
  { name: "ws-can", w: 1500, h: 700, render: () => <svg xmlns="http://www.w3.org/2000/svg" width={1500} height={700}><rect width={1500} height={700} fill="#f5efe2"/><PropWorksheet spec={CAN} x={20} y={40} /></svg> },
  { name: "ws-scale", w: 1500, h: 700, render: () => <svg xmlns="http://www.w3.org/2000/svg" width={1500} height={700}><rect width={1500} height={700} fill="#f5efe2"/><PropWorksheet spec={SCALE} x={20} y={40} /></svg> },
  { name: "ws-chili", w: 1500, h: 700, render: () => <svg xmlns="http://www.w3.org/2000/svg" width={1500} height={700}><rect width={1500} height={700} fill="#f5efe2"/><PropWorksheet spec={CHILI} x={20} y={40} /></svg> },
  { name: "ws-pbag", w: 1500, h: 700, render: () => <svg xmlns="http://www.w3.org/2000/svg" width={1500} height={700}><rect width={1500} height={700} fill="#f5efe2"/><PropWorksheet spec={PBAG} x={20} y={40} /></svg> },
];
