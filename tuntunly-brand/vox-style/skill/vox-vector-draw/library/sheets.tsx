// library/sheets.tsx: review sheets of the asset library. node harness/render.mjs library/sheets --entry library/sheets.tsx
import React from "react";
import { Grain } from "../lib/Grain";
import { tuntunly } from "../lib/themes/tuntunly";
import { Cast, CAST, CAST_IDS, POSE_KEYS, act, person, type View } from "./cast";
import { Character } from "../lib/Character";
import { CATALOG, type Entry } from "./catalog";
import { Interactions, PANELS } from "./interactions";

const T = tuntunly;
const label = (x: number, y: number, s: string, size = 26, w = 700) =>
  <text x={x} y={y} fontFamily="Helvetica, Arial, sans-serif" fontSize={size} fontWeight={w} fill={T.ink} textAnchor="middle">{s}</text>;

const Drawn: React.FC<{ id: (typeof CAST_IDS)[number]; x: number; y: number; h: number; pose: (typeof POSE_KEYS)[number]; view?: View }> = ({ id, x, y, h, pose, view }) => {
  const a = act(person(id, { x, y, height: h }, { view }), pose);
  return <>{a.back}<Character {...a.who} layer="body" />{a.item}<Character {...a.who} layer="hands" /></>;
};

const ViewsSheet: React.FC = () => {
  const cw = 300, W = CAST_IDS.length * cw * 1 + 40, Hh = 3 * 620 + 120;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={Hh} viewBox={`0 0 ${W} ${Hh}`}>
      <rect width={W} height={Hh} fill={T.paper} />
      {(["front", "3q", "side"] as View[]).map((v, r) => (
        <g key={v}>
          <rect x={10} y={80 + r * 620} width={W - 20} height={600} rx={18} fill={r % 2 ? T.paper : T.paperShade} />
          {CAST_IDS.map((id, i) => <Drawn key={id} id={id} x={40 + cw / 2 + i * cw} y={80 + r * 620 + 560} h={480} pose="stand" view={v} />)}
          <text x={24} y={110 + r * 620} fontFamily="Helvetica" fontSize={26} fontWeight={800} fill={T.ink}>{v}</text>
        </g>
      ))}
      {CAST_IDS.map((id, i) => label(40 + cw / 2 + i * cw, 50, `${CAST[id].name} · ${CAST[id].age}`))}
      <Grain width={W} height={Hh} />
    </svg>
  );
};

const PosesSheet: React.FC<{ ids: (typeof CAST_IDS)[number][] }> = ({ ids }) => {
  const cw = 280, rh = 520, W = POSE_KEYS.length * cw + 40, Hh = ids.length * rh + 90;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={Hh} viewBox={`0 0 ${W} ${Hh}`}>
      <rect width={W} height={Hh} fill={T.paper} />
      {POSE_KEYS.map((p, i) => label(20 + cw / 2 + i * cw, 50, p))}
      {ids.map((id, r) => (
        <g key={id}>
          <rect x={10} y={70 + r * rh} width={W - 20} height={rh - 12} rx={16} fill={r % 2 ? T.paper : T.paperShade} />
          {POSE_KEYS.map((p, i) => <Drawn key={p} id={id} x={20 + cw / 2 + i * cw - 20} y={70 + r * rh + rh - 40} h={430} pose={p} />)}
        </g>
      ))}
      <Grain width={W} height={Hh} />
    </svg>
  );
};

const ApiDemo: React.FC = () => (
  <svg xmlns="http://www.w3.org/2000/svg" width={1080} height={900} viewBox="0 0 1080 900">
    <rect width={1080} height={900} fill={T.paper} />
    <Cast.Rina x={300} y={840} height={720} pose="give" />
    <Cast.Dika x={780} y={840} height={720} pose="wave" />
  </svg>
);

const Cell: React.FC<{ e: Entry; x: number; y: number; c: number; thumb?: boolean }> = ({ e, x, y, c, thumb }) => (
  <g>
    <rect x={x} y={y} width={c} height={c} rx={16} fill={thumb ? T.paper : T.paperShade} />
    {e.draw(x + c / 2, y + c - (thumb ? 18 : 64), thumb ? c : c * 0.86)}
    {thumb ? null : <>
      {label(x + c / 2, y + c - 30, e.name, 22)}
      <text x={x + 14} y={y + 28} fontFamily="Helvetica" fontSize={17} fontWeight={700} fill={e.status === "ok" ? T.accent.forest : T.accent.burnt}>{e.status}</text>
      <text x={x + c - 14} y={y + 28} fontFamily="Helvetica" fontSize={17} fill={T.ink} textAnchor="end">{e.topic}</text>
    </>}
  </g>
);
const PropsSheet: React.FC<{ list: Entry[] }> = ({ list }) => {
  const c = 340, cols = 5, rows = Math.ceil(list.length / cols), W = cols * (c + 20) + 20, Hh = rows * (c + 20) + 20;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={W} height={Hh} viewBox={`0 0 ${W} ${Hh}`}>
      <rect width={W} height={Hh} fill={T.paper} />
      {list.map((e, i) => <Cell key={e.id} e={e} x={20 + (i % cols) * (c + 20)} y={20 + Math.floor(i / cols) * (c + 20)} c={c} />)}
      <Grain width={W} height={Hh} />
    </svg>
  );
};
const half = Math.ceil(CATALOG.length / 2);
const sheetH = (n: number) => Math.ceil(n / 5) * 360 + 20;

export const SHEETS = [
  { name: "props-1", w: 5 * 360 + 20, h: sheetH(half), render: () => <PropsSheet list={CATALOG.slice(0, half)} /> },
  { name: "props-2", w: 5 * 360 + 20, h: sheetH(CATALOG.length - half), render: () => <PropsSheet list={CATALOG.slice(half)} /> },
  { name: "interactions", w: 3 * 560 + 80, h: 2 * 1050 + 40, render: () => <Interactions /> },
  ...PANELS.map(([name, C]) => ({ name: name, w: 1080, h: 1920, render: () => <C /> })),
  ...CATALOG.map((e) => ({ name: `thumb-${e.id}`, w: 240, h: 240, render: () => (
    <svg xmlns="http://www.w3.org/2000/svg" width={240} height={240} viewBox="0 0 240 240"><Cell e={e} x={0} y={0} c={240} thumb /></svg>
  ) })),
  { name: "cast-front-3q-side", w: CAST_IDS.length * 300 + 40, h: 3 * 620 + 120, render: () => <ViewsSheet /> },
  { name: "cast-poses", w: POSE_KEYS.length * 280 + 40, h: CAST_IDS.length * 520 + 90, render: () => <PosesSheet ids={CAST_IDS} /> },
  { name: "api-demo", w: 1080, h: 900, render: () => <ApiDemo /> },
];
