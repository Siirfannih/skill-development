// props.tsx (r10): worked props built with buildProp (lib/prop.tsx). Each spec IS the worksheet: key details in words,
// primitives with roles, anchors for the hands. Copy one as the template for a new prop (references/props.md).
// Drawing units ≈ px at the typical on-screen size, so highlight widths stay sane; detail lines are constant-width.
import React from "react";
import { buildProp, type PropShape, type PropSpec } from "./prop";
import { rrect, roundPoly, capsule } from "./geom";
import { useTheme, type ClothName } from "./theme";

const ell = (cx: number, cy: number, rx: number, ry: number) =>
  `M ${cx - rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx + rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx - rx} ${cy} Z`;

// ---------------------------------------------------------------- Mug
type MugV = { color: ClothName; drink: boolean };
export const MUG: PropSpec<MugV> = {
  name: "Mug", ref: 100, refNote: "tinggi badan mug", sizeH: [0.08, 0.1], budget: "context",
  keyDetails: ["gagang cincin di samping", "bibir dengan minuman gelap", "badan silinder sedikit mengecil ke bawah"],
  box: [140, 112],
  materials: (t, v) => ({ body: t.cloth[v.color ?? "blue"], drink: t.hair.brown }),
  shapes: (_m, _t, v) => [
    { part: "handle", role: "base", d: "M 30 -80 C 72 -82 76 -24 30 -26 L 30 -40 C 56 -40 56 -66 30 -66 Z" },
    { part: "handle", role: "shade", d: "M 40 -54 L 90 -54 L 90 0 L 40 0 Z" },
    { role: "base", d: roundPoly([[-42, -100], [42, -100], [38, 0], [-38, 0]], 10) },
    { role: "shade", d: "M 16 -110 L 60 -110 L 60 10 L 12 10 Z" },
    { role: "light", d: "M -30 -86 L -28 -22", w: 7 },
    { part: "rim", role: "base", tone: "light", d: ell(0, -100, 42, 8) },
    ...(v.drink === false ? [] : [{ part: "rim", role: "detail", mat: "drink", key: true, d: ell(0, -99, 35, 5.5) } as PropShape]),
  ],
  anchors: { base: [0, 0], handle: [56, -53], rim: [0, -100], side: [-40, -50] },
  vars: { color: "blue", drink: true },
};
export const Mug = buildProp(MUG);

// ---------------------------------------------------------------- Cup + saucer (cappuccino)
type CupV = { art: boolean; saucer: boolean };
export const CUP: PropSpec<CupV> = {
  name: "Cup", ref: 100, refNote: "lebar bibir cangkir", sizeH: [0.1, 0.13], budget: "context",
  keyDetails: ["tatakan pipih lebih lebar dari cangkir", "mangkuk membulat di bawah", "crema + hati latte art", "gagang kecil"],
  box: [170, 74],
  materials: (t) => ({ cup: t.cloth.cream, coffee: t.hair.brown, saucer: t.cloth.cream }),
  shapes: (_m, t, v) => [
    ...(v.saucer === false ? [] : [
      { part: "saucer", mat: "saucer", role: "base", d: "M -84 -10 Q -84 0 -62 0 L 62 0 Q 84 0 84 -10 Q 84 -16 70 -16 L -70 -16 Q -84 -16 -84 -10 Z" },
      { part: "saucer", mat: "saucer", role: "shade", d: "M -90 -6 L 90 -6 L 90 4 L -90 4 Z" },
      { part: "saucer", mat: "saucer", role: "light", d: "M -66 -13 L 6 -13", w: 3 },
    ] as PropShape[]),
    { part: "handle", mat: "cup", role: "base", d: "M 40 -54 C 72 -56 72 -22 36 -24 L 38 -34 C 56 -34 56 -46 40 -44 Z" },
    { part: "handle", mat: "cup", role: "shade", d: "M 40 -40 L 80 -40 L 80 0 L 40 0 Z" },
    { part: "cup", mat: "cup", role: "base", d: "M -50 -62 L 50 -62 C 50 -32 36 -14 0 -14 C -36 -14 -50 -32 -50 -62 Z" },
    { part: "cup", mat: "cup", role: "shade", d: "M 16 -70 L 60 -70 L 60 0 L 8 0 Z" },
    { part: "cup", mat: "cup", role: "light", d: "M -40 -54 Q -38 -36 -26 -26", w: 4 },
    { part: "crema", mat: "coffee", role: "base", tone: "light", d: ell(0, -62, 50, 9) },
    ...(v.art === false ? [] : [{ part: "crema", role: "detail", key: true, color: t.cloth.cream.base, d: "M 0 -57 C -16 -63 -14 -71 -6 -70 C -2 -70 0 -67 0 -66 C 0 -67 2 -70 6 -70 C 14 -71 16 -63 0 -57 Z" } as PropShape]),
    { part: "crema", mat: "coffee", role: "shade", tone: "base", d: "M -50 -62 A 50 9 0 0 1 50 -62 L 50 -60 A 50 6 0 0 0 -50 -60 Z" },
  ],
  anchors: { base: [0, 0], rim: [0, -62], handle: [56, -39], saucerL: [-76, -8], saucerR: [76, -8], under: [0, 2] },
  vars: { art: true, saucer: true },
};
export const Cup = buildProp(CUP);

// ---------------------------------------------------------------- Milk pitcher (barista)
type PitcherV = { color: ClothName | "steel" };
export const PITCHER: PropSpec<PitcherV> = {
  name: "Pitcher", ref: 100, refNote: "tinggi badan pitcher", sizeH: [0.08, 0.1], budget: "context",
  keyDetails: ["paruh runcing di bibir depan", "gagang lingkar di belakang", "badan baja melebar ke bawah", "kilap vertikal"],
  box: [150, 112],
  materials: (t, v) => ({ steel: v.color && v.color !== "steel" ? t.cloth[v.color] : t.hair.grey }),
  shapes: (_m, t) => [
    { part: "handle", role: "base", d: "M -32 -88 C -78 -90 -82 -26 -38 -24 L -36 -38 C -62 -40 -62 -74 -34 -74 Z" },
    { part: "handle", role: "shade", d: "M -90 -50 L -30 -50 L -30 0 L -90 0 Z" },
    { role: "base", d: roundPoly([[-38, -96], [32, -96], [46, -2], [-48, -2]], 8) },
    { role: "base", key: true, d: "M 24 -96 L 66 -114 Q 72 -115 68 -108 L 40 -78 Z" },
    { role: "shade", d: "M 14 -120 L 80 -120 L 80 10 L 22 10 Z" },
    { role: "light", d: "M -26 -84 L -32 -16", w: 8, tone: "light" },
    { role: "light", d: "M -14 -84 L -16 -60", w: 3, color: t.white },
    { role: "line", d: "M -38 -84 L 30 -84" },
  ],
  anchors: { base: [0, 0], handle: [-60, -56], spout: [68, -110], rim: [0, -96] },
  vars: { color: "steel" },
};
export const Pitcher = buildProp(PITCHER);

// ---------------------------------------------------------------- Shopping basket
type BasketV = { color: ClothName; items: boolean };
export const BASKET: PropSpec<BasketV> = {
  name: "Basket", ref: 100, refNote: "lebar badan keranjang", sizeH: [0.24, 0.28], budget: "hero",
  keyDetails: ["gagang lengkung menyatu di atas (tempat genggam)", "bibir tebal", "lubang anyaman plastik 2 baris", "belanjaan menyembul"],
  box: [112, 112],
  materials: (t, v) => ({ plastic: t.cloth[v.color ?? "burnt"], grip: t.cloth.ink, leaf: t.cloth.green, box: t.cloth.cream, bread: t.cloth.sand }),
  shapes: (_m, _t, v) => {
    const holes: PropShape[] = [];
    for (const [row, y, k] of [[0, -46, 1], [1, -26, 0.9]] as const) for (let i = 0; i < 4; i++) {
      const x = (-31 + i * 18) * k;
      holes.push({ role: "detail", tone: "line", key: row === 0 && i === 0, d: rrect(x - 5, y, 10, 14, 4) });
    }
    return [
      { part: "handle", role: "base", d: "M -44 -58 C -44 -98 -22 -102 0 -102 C 22 -102 44 -98 44 -58 L 36 -58 C 36 -90 18 -94 0 -94 C -18 -94 -36 -90 -36 -58 Z" },
      { part: "handle", role: "shade", d: "M 10 -110 L 60 -110 L 60 -50 L 10 -50 Z" },
      { part: "grip", mat: "grip", role: "base", key: true, d: rrect(-14, -106, 28, 12, 6) },
      ...(v.items === false ? [] : [
        { part: "items", mat: "bread", role: "base", d: capsule(-30, -58, -12, -88, 14) },
        { part: "items", mat: "bread", role: "light", d: "M -26 -66 L -16 -80", w: 2.5 },
        { part: "items", mat: "box", role: "base", d: roundPoly([[2, -82], [24, -86], [28, -56], [4, -56]], 3) },
        { part: "items", mat: "box", role: "shade", d: "M 18 -90 L 34 -90 L 34 -50 L 20 -50 Z" },
        { part: "items", mat: "leaf", role: "base", d: "M 26 -58 Q 30 -84 40 -76 Q 36 -66 34 -58 Z" },
      ] as PropShape[]),
      { role: "base", d: roundPoly([[-50, -60], [50, -60], [41, 0], [-41, 0]], 8) },
      { role: "shade", d: "M 22 -70 L 60 -70 L 60 10 L 16 10 Z" },
      ...holes,
      { part: "rim", role: "base", d: rrect(-53, -64, 106, 11, 5) },
      { part: "rim", role: "light", d: "M -46 -60 L 14 -60", w: 3 },
    ];
  },
  anchors: { base: [0, 0], grip: [0, -100], rim: [0, -64] },
  vars: { color: "burnt", items: true },
};
export const Basket = buildProp(BASKET);

// ---------------------------------------------------------------- Outrigger fishing boat (jukung), side view
type BoatV = { hull: ClothName; band: ClothName; oar: boolean; outrigger: boolean };
export const BOAT: PropSpec<BoatV> = {
  name: "Boat", ref: 1000, refNote: "panjang lambung", sizeH: [1.3, 1.6], budget: "hero",
  keyDetails: ["haluan & buritan melengkung naik", "lambung berlapis: badan + pita papan + bibir", "mata di haluan", "cadik: dua lengan bambu ke pelampung"],
  box: [1120, 420],
  materials: (t, v) => ({ hull: t.cloth[v.hull ?? "cream"], band: t.cloth[v.band ?? "blue"], rim: t.cloth.sand, bamboo: t.cloth.sand, wood: t.cloth.burnt }),
  shapes: (_m, t, v) => [
    ...(v.oar === false ? [] : [
      { part: "oar", mat: "wood", role: "base", d: capsule(-300, -120, -200, -380, 14) },
      { part: "oar", mat: "wood", role: "base", d: roundPoly([[-214, -330], [-180, -318], [-196, -440], [-226, -436]], 14) },
      { part: "oar", mat: "wood", role: "shade", d: "M -205 -460 L -170 -460 L -170 -300 L -200 -300 Z" },
    ] as PropShape[]),
    // hull body: one crescent, bow (+x) and stern rise
    { part: "hull", mat: "hull", role: "base", d: "M -470 -170 L 430 -170 Q 500 -190 545 -285 Q 560 -292 557 -270 Q 520 -120 420 -32 Q 384 0 320 0 L -330 0 Q -400 0 -440 -50 Q -500 -140 -524 -250 Q -527 -264 -513 -258 Q -500 -182 -470 -170 Z" },
    { part: "hull", mat: "hull", role: "shade", d: "M -620 -64 L 620 -64 L 620 30 L -620 30 Z" },
    { part: "hull", mat: "hull", role: "light", d: "M -420 -100 L 330 -100", w: 7 },
    { part: "hull", mat: "hull", role: "line", d: "M -470 -64 L 470 -64" },
    // painted plank band under the gunwale (the layered hull)
    { part: "band", mat: "band", role: "base", d: "M -472 -170 L 432 -170 Q 500 -190 545 -285 L 553 -262 Q 516 -152 440 -126 L -452 -126 Q -500 -150 -520 -240 L -514 -258 Q -500 -182 -472 -170 Z" },
    { part: "band", mat: "band", role: "shade", d: "M -620 -142 L 620 -142 L 620 -100 L -620 -100 Z" },
    { part: "band", role: "detail", key: true, color: t.white, d: ell(470, -190, 22, 16) },
    { part: "band", role: "detail", color: t.ink, d: ell(476, -190, 9, 9) },
    // gunwale cap
    { part: "rim", mat: "rim", role: "base", d: "M -474 -180 L 432 -180 Q 497 -198 540 -294 L 552 -286 Q 506 -178 434 -166 L -472 -166 Q -500 -176 -516 -262 L -506 -262 Q -496 -186 -474 -180 Z" },
    { part: "rim", mat: "rim", role: "light", d: "M -440 -176 L 200 -176", w: 4 },
    ...(v.outrigger === false ? [] : [
      // two curved bamboo booms come over the gunwale toward the camera, down to the float
      { part: "boom", mat: "bamboo", role: "base", key: true, d: "M -330 -186 Q -300 -236 -262 -200 Q -226 -150 -232 40 L -250 40 Q -246 -140 -276 -184 Q -298 -210 -318 -178 Z" },
      { part: "boom", mat: "bamboo", role: "base", d: "M 230 -186 Q 260 -236 298 -200 Q 334 -150 328 40 L 310 40 Q 314 -140 284 -184 Q 262 -210 242 -178 Z" },
      { part: "boom", mat: "bamboo", role: "shade", d: "M -250 -150 L -226 -150 L -226 50 L -250 50 Z M 310 -150 L 334 -150 L 334 50 L 310 50 Z" },
      { part: "float", mat: "bamboo", role: "base", d: capsule(-420, 46, 420, 46, 30) },
      { part: "float", mat: "bamboo", role: "shade", d: "M -460 50 L 460 50 L 460 70 L -460 70 Z" },
      { part: "float", mat: "bamboo", role: "light", d: "M -380 38 L 120 38", w: 4 },
    ] as PropShape[]),
  ],
  anchors: { base: [0, 0], deck: [0, -70], deckL: [-220, -70], deckR: [200, -70], gunwaleR: [430, -176], gunwaleL: [-440, -176], bow: [548, -288], stern: [-518, -258], waterline: [0, -40] },
  vars: { hull: "cream", band: "blue", oar: true, outrigger: true },
};
export const Boat = buildProp(BOAT);

// ---------------------------------------------------------------- Cast net (jala) hauled up, with the catch
type NetV = { fish: number; color: ClothName };
const meshPath = (x0: number, x1: number, y0: number, y1: number, step: number) => {
  let d = "";
  for (let c = x0 - (y1 - y0); c <= x1; c += step) {
    d += `M ${c} ${y1} L ${c + (y1 - y0)} ${y0} `;
    d += `M ${c} ${y0} L ${c + (y1 - y0)} ${y1} `;
  }
  return d;
};
export const NET: PropSpec<NetV> = {
  name: "Net", ref: 100, refNote: "tinggi jala dari tali ke tepi bawah", sizeH: [0.3, 0.4], budget: "hero",
  keyDetails: ["bentuk lonceng menggantung dari satu tali", "mata jaring belah ketupat", "rantai pemberat gelap di tepi bawah", "ikan perak di dalam"],
  box: [86, 110],
  materials: (t, v) => ({ net: t.cloth[v.color ?? "green"], fish: t.hair.grey, lead: t.cloth.ink }),
  shapes: (_m, t, v) => {
    const fish: PropShape[] = [];
    const spots: [number, number, number][] = [[-12, -22, -12], [12, -34, 20], [-2, -46, -4], [16, -14, 8], [-20, -38, 30]];
    spots.slice(0, v.fish ?? 3).forEach(([x, y, r], i) => {
      const c = Math.cos((r * Math.PI) / 180), s = Math.sin((r * Math.PI) / 180);
      const P = (px: number, py: number) => `${x + px * c - py * s} ${y + px * s + py * c}`;
      fish.push({ part: "fish", mat: "fish", role: "base", key: i === 0, d: `M ${P(-13, 0)} Q ${P(-2, -8)} ${P(9, -1)} L ${P(15, -6)} L ${P(14, 6)} L ${P(9, 1)} Q ${P(-2, 8)} ${P(-13, 0)} Z` });
      fish.push({ part: "fish", mat: "fish", role: "detail", color: t.ink, d: ell(x + -8 * c, y + -8 * s, 1.4, 1.4) });
    });
    const hem: PropShape[] = [];
    for (let i = 0; i <= 8; i++) {
      const u = i / 8, x = -32 + 64 * u, y = -4 + 7 * Math.sin(Math.PI * u);
      hem.push({ part: "hem", mat: "lead", role: "base", key: i === 0, d: ell(x, y, 3.4, 3.4) });
    }
    return [
      { part: "net", role: "base", d: "M -4 -100 C -14 -82 -30 -62 -35 -32 Q -38 -8 -30 -3 Q 0 8 30 -3 Q 38 -8 35 -32 C 30 -62 14 -82 4 -100 Z" },
      { part: "net", role: "shade", d: "M 10 -110 L 60 -110 L 60 12 L 14 12 Z" },
      ...fish,
      { part: "mesh", role: "line", clip: "net", key: true, tone: "line", d: meshPath(-40, 40, -100, 6, 11), w: 1.6 },
      { part: "mesh", role: "light", clip: "net", d: "M -24 -60 Q -30 -40 -28 -16", w: 2.5 },
      ...hem,
      { part: "knot", role: "base", tone: "shade", d: rrect(-6, -104, 12, 10, 4) },
    ];
  },
  anchors: { base: [0, 0], rope: [0, -102], hemL: [-32, -4], hemR: [32, -4] },
  vars: { fish: 4, color: "green" },
};
export const Net = buildProp(NET);

// ---------------------------------------------------------------- linear things: rope and pouring stream (scene px)
/** Rope through scene points (smoothed). Ends where you put them: pass the hands' grip points and the prop anchor. */
export const Rope: React.FC<{ points: { x: number; y: number }[]; width?: number; color?: ClothName }> = ({ points, width = 9, color = "sand" }) => {
  const t = useTheme(), c = t.cloth[color];
  if (points.length < 2) return null;
  let d = `M ${points[0].x} ${points[0].y}`;
  for (let i = 1; i < points.length - 1; i++) {
    const m = { x: (points[i].x + points[i + 1].x) / 2, y: (points[i].y + points[i + 1].y) / 2 };
    d += ` Q ${points[i].x} ${points[i].y} ${m.x} ${m.y}`;
  }
  const last = points[points.length - 1];
  d += ` L ${last.x} ${last.y}`;
  return (
    <g data-vox-prop="Rope">
      <path d={d} fill="none" stroke={c.shade} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke={c.light} strokeWidth={Math.max(1.5, width * 0.28)} strokeLinecap="round" strokeDasharray={`${width * 0.9} ${width * 1.1}`} transform={`translate(${-width * 0.15} ${-width * 0.2})`} />
    </g>
  );
};

/** Pouring stream from a spout to a surface: a filled tapered ribbon (never a plain stroke). */
export const Stream: React.FC<{ from: { x: number; y: number }; to: { x: number; y: number }; width?: number; color?: string; bend?: number }> = ({ from, to, width = 12, color, bend = 0.25 }) => {
  const t = useTheme(), col = color ?? t.white;
  const mx = (from.x + to.x) / 2 + (to.y - from.y) * bend * 0.3, my = (from.y + to.y) / 2;
  const a = width * 0.35, b = width / 2;
  const d = `M ${from.x - a} ${from.y} Q ${mx - b} ${my} ${to.x - b} ${to.y} L ${to.x + b} ${to.y} Q ${mx + b} ${my} ${from.x + a} ${from.y} Z`;
  return <path d={d} fill={col} data-vox-prop="Stream" />;
};
