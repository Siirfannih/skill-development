// props2.tsx (r11): props first written in blind test 5 (blind-test-5/props5.tsx), reworked after its critique
// (pot read as an orange box → steel stock pot with two side handles; bowl/umbrella/bag got the anchors the interaction
// solvers need: two rim grips, an under grip, a hand grip). Same PropSpec method as props.tsx.
import React from "react";
import { buildProp, type PropShape, type PropSpec } from "./prop";
import { rrect, roundPoly, capsule } from "./geom";
import { useTheme, type ClothName } from "./theme";

const ell = (cx: number, cy: number, rx: number, ry: number) =>
  `M ${cx - rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx + rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx - rx} ${cy} Z`;

// ---------------------------------------------------------------- Bowl (bakso / soup)
type BowlV = { color: ClothName; band: ClothName; food: "bakso" | "soup" | "none" };
export const BOWL: PropSpec<BowlV> = {
  name: "Bowl", ref: 100, refNote: "lebar bibir mangkuk", sizeH: [0.12, 0.16], budget: "context",
  keyDetails: ["mangkuk setengah bulat di atas kaki cincin", "kuah dengan bakso bulat menyembul", "pita warna di bawah bibir"],
  box: [120, 86],
  materials: (t, v) => ({ bowl: t.cloth[v.color ?? "cream"], band: t.cloth[v.band ?? "burnt"], broth: t.cloth.sand, ball: t.hair.brown, leaf: t.cloth.green, noodle: t.cloth.yellow }),
  shapes: (_m, _t, v) => [
    { part: "food", mat: "ball", role: "base", key: true, d: ell(-18, -60, 15, 13) },
    { part: "food", mat: "ball", role: "base", d: ell(12, -63, 15, 13) },
    { part: "food", mat: "ball", role: "light", d: "M -26 -66 Q -22 -71 -16 -71", w: 3 },
    ...(v.food === "none" ? [] : [{ part: "leaf", mat: "leaf", role: "base", d: ell(32, -56, 9, 4.5) } as PropShape]),
    { part: "bowl", role: "base", d: "M -54 -56 L 54 -56 C 54 -22 34 -8 0 -8 C -34 -8 -54 -22 -54 -56 Z" },
    { part: "bowl", role: "shade", d: "M 16 -62 L 62 -62 L 62 0 L 8 0 Z" },
    { part: "bowl", role: "light", d: "M -44 -46 Q -42 -28 -30 -20", w: 5 },
    { part: "bowl", mat: "band", role: "detail", key: true, d: "M -53 -46 L 53 -46 L 52 -40 L -52 -40 Z" },
    { part: "foot", mat: "bowl", role: "base", tone: "shade", d: rrect(-22, -10, 44, 10, 3) },
    { part: "rim", mat: "broth", role: "base", d: ell(0, -56, 52, 8) },
    { part: "rim", mat: "broth", role: "shade", d: "M -52 -56 A 52 8 0 0 0 52 -56 L 52 -53 A 52 6 0 0 1 -52 -53 Z" },
    { part: "top", mat: "ball", role: "base", d: "M -32 -58 A 15 13 0 0 1 -3 -58 Z" },
    { part: "top", mat: "ball", role: "base", d: "M -3 -59 A 15 12 0 0 1 27 -59 Z" },
  ],
  anchors: { base: [0, 0], rim: [0, -56], rimL: [-50, -44], rimR: [50, -44], under: [0, 4], underL: [-26, 2], underR: [26, 2] },
  vars: { color: "cream", band: "burnt", food: "bakso" },
};
export const Bowl = buildProp(BOWL);

// ---------------------------------------------------------------- Stock pot (dandang kuah): steel, two side handles, lid off
export const POT: PropSpec = {
  name: "Pot", ref: 100, refNote: "lebar badan panci", sizeH: [0.16, 0.22], budget: "context",
  keyDetails: ["silinder baja lebih lebar dari tinggi", "dua telinga gagang di kiri dan kanan", "bibir tebal + kuah keruh", "garis cincin di badan"],
  box: [150, 100],
  materials: (t) => ({ steel: t.hair.grey, broth: t.cloth.sand, dark: t.cloth.ink }),
  shapes: () => [
    { part: "ears", mat: "dark", role: "base", key: true, d: rrect(-70, -66, 22, 12, 6) },
    { part: "ears", mat: "dark", role: "base", d: rrect(48, -66, 22, 12, 6) },
    { part: "pot", role: "base", d: roundPoly([[-52, -80], [52, -80], [52, -2], [-52, -2]], 8) },
    { part: "pot", role: "shade", d: "M 22 -90 L 62 -90 L 62 4 L 22 4 Z" },
    { part: "pot", role: "light", d: "M -40 -68 L -40 -14", w: 7 },
    { part: "pot", role: "line", d: "M -52 -30 L 52 -30 M -52 -24 L 52 -24" },
    { part: "rim", role: "base", tone: "light", d: rrect(-56, -86, 112, 10, 5) },
    { part: "rim", mat: "broth", role: "detail", tone: "shade", d: ell(0, -85, 48, 3.5) },
  ],
  anchors: { base: [0, 0], top: [0, -86], earL: [-60, -60], earR: [60, -60] },
};
export const Pot = buildProp(POT);

/** Steam: 2–3 soft S-curves rising from (x, y), in the warm white, constant width. Story: it is hot / just poured. */
export const Steam: React.FC<{ x: number; y: number; size?: number; n?: 2 | 3 }> = ({ x, y, size = 120, n = 3 }) => {
  const t = useTheme(), s = size / 120;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {[-34, 0, 34].slice(0, n).map((dx, i) => (
        <path key={i} d={`M ${dx} 0 C ${dx - 18} -24 ${dx + 18} -46 ${dx} -70 C ${dx - 16} -90 ${dx + 10} -108 ${dx + 2} -${118 - i * 8}`}
          fill="none" stroke={t.white} strokeWidth={9} strokeLinecap="round" />
      ))}
    </g>
  );
};

// ---------------------------------------------------------------- Umbrella (held upright by the J handle)
type UmbV = { color: ClothName };
export const UMBRELLA: PropSpec<UmbV> = {
  name: "Umbrella", ref: 200, refNote: "lebar kubah", sizeH: [0.55, 0.65], budget: "hero",
  keyDetails: ["kubah lebar dengan tepi bergerigi", "tiang lurus", "gagang melengkung (J)", "ujung puncak", "rusuk dari puncak"],
  box: [210, 282],
  materials: (t, v) => ({ canopy: t.cloth[v.color ?? "yellow"], shaft: t.cloth.ink }),
  shapes: () => [
    { part: "shaft", mat: "shaft", role: "base", d: capsule(0, -14, 0, -220, 6) },
    { part: "shaft", mat: "shaft", role: "base", key: true, d: "M -3 -18 Q -3 2 -17 2 Q -28 2 -28 -12 L -20 -12 Q -20 -5 -16 -5 Q -10 -5 -10 -18 Z" },
    { part: "canopy", role: "base", d: "M -104 -184 Q -100 -244 0 -262 Q 100 -244 104 -184 Q 78 -198 52 -184 Q 26 -198 0 -184 Q -26 -198 -52 -184 Q -78 -198 -104 -184 Z" },
    { part: "canopy", role: "shade", d: "M 10 -272 L 112 -272 L 112 -170 L 30 -170 Q 30 -222 10 -272 Z" },
    { part: "canopy", role: "light", d: "M -80 -210 Q -62 -238 -24 -250", w: 8 },
    { part: "canopy", role: "line", d: "M 0 -262 L -52 -188 M 0 -262 L 0 -188 M 0 -262 L 52 -188" },
    { part: "tip", mat: "shaft", role: "base", d: capsule(0, -260, 0, -278, 5) },
  ],
  anchors: { base: [0, 0], handle: [0, -40], top: [0, -278], edgeL: [-104, -184], edgeR: [104, -184] },
  vars: { color: "yellow" },
};
export const Umbrella = buildProp(UMBRELLA);

// ---------------------------------------------------------------- Shopping bag (two straps meet at the grip)
type BagV = { color: ClothName; goods: "veg" | "bread" | "none" };
export const BAG: PropSpec<BagV> = {
  name: "Bag", ref: 100, refNote: "lebar badan tas", sizeH: [0.17, 0.22], budget: "context",
  keyDetails: ["badan trapesium melebar ke atas", "dua tali lengkung menyatu di genggaman", "belanjaan menyembul (daun / roti)"],
  box: [110, 140],
  materials: (t, v) => ({ bag: t.cloth[v.color ?? "pink"], strap: t.cloth.ink, leaf: t.cloth.green, bread: t.cloth.sand }),
  shapes: (_m, _t, v) => [
    { part: "strap", mat: "strap", role: "base", key: true, d: "M -28 -90 C -28 -132 28 -132 28 -90 L 20 -90 C 20 -120 -20 -120 -20 -90 Z" },
    ...(v.goods === "none" ? [] : v.goods === "bread"
      ? [{ part: "item", mat: "bread", role: "base", d: capsule(-4, -86, 14, -112, 13) } as PropShape]
      : [{ part: "item", mat: "leaf", role: "base", d: "M -22 -86 Q -30 -118 -8 -114 Q -10 -100 -4 -86 Z" } as PropShape,
         { part: "item", mat: "leaf", role: "base", d: "M 2 -86 Q 6 -122 22 -108 Q 14 -98 16 -86 Z" } as PropShape]),
    { part: "bag", role: "base", d: roundPoly([[-46, -92], [46, -92], [36, 0], [-36, 0]], 7) },
    { part: "bag", role: "shade", d: "M 12 -98 L 58 -98 L 58 6 L 8 6 Z" },
    { part: "bag", role: "light", d: "M -36 -80 L -30 -14", w: 5 },
    { part: "bag", role: "line", d: "M -44 -78 L 44 -78" },
  ],
  anchors: { base: [0, 0], grip: [0, -118] },
  vars: { color: "pink", goods: "veg" },
};
export const Bag = buildProp(BAG);

// ---------------------------------------------------------------- Wrench (open jaw at the tip, ring at the handle end)
export const WRENCH: PropSpec = {
  name: "Wrench", ref: 100, refNote: "panjang total", sizeH: [0.18, 0.24], budget: "context",
  keyDetails: ["batang panjang lurus", "kepala dengan mulut terbuka (U)", "ring di ujung gagang"],
  box: [50, 130],
  materials: (t) => ({ steel: t.hair.grey, dark: t.cloth.ink }),
  shapes: () => [
    { role: "base", d: capsule(0, -12, 0, -86, 10) },
    { part: "head", role: "base", key: true, d: "M -18 -84 Q -22 -112 -8 -118 L -6 -104 L 6 -104 L 8 -118 Q 22 -112 18 -84 Q 10 -78 0 -78 Q -10 -78 -18 -84 Z" },
    { part: "head", role: "shade", d: "M 6 -124 L 30 -124 L 30 -70 L 6 -70 Z" },
    { part: "ring", role: "base", d: ell(0, -10, 13, 13) },
    { part: "ring", mat: "dark", role: "detail", d: ell(0, -10, 5.5, 5.5) },
    { role: "light", d: "M -3 -78 L -3 -26", w: 3 },
  ],
  anchors: { base: [0, 0], handle: [0, -36], tip: [0, -106], jaw: [0, -104] },
};
export const Wrench = buildProp(WRENCH);

// ---------------------------------------------------------------- Bicycle, side view facing screen-right. Wheel = 100 units.
type BikeV = { frame: ClothName };
export const BIKE: PropSpec<BikeV> = {
  name: "Bike", ref: 100, refNote: "diameter roda", sizeH: [0.42, 0.48], budget: "hero",
  keyDetails: ["dua roda besar berjari-jari", "rangka segitiga", "sadel di atas tiang", "stang di depan", "rantai + gir belakang"],
  box: [280, 140],
  materials: (t, v) => ({ frame: t.cloth[v.frame ?? "blue"], tire: t.cloth.ink, steel: t.hair.grey, seat: t.cloth.ink }),
  shapes: () => {
    const R = [-80, -50], F = [80, -50], BB = [-6, -34], ST = [-30, -108], HT = [64, -104];
    const spokes = (c: number[]) => [0, 30, 60, 90, 120, 150].map((a) => {
      const r = (a * Math.PI) / 180, dx = Math.cos(r) * 41, dy = Math.sin(r) * 41;
      return `M ${c[0] - dx} ${c[1] - dy} L ${c[0] + dx} ${c[1] + dy}`;
    }).join(" ");
    const ring = (c: number[]) => `${ell(c[0], c[1], 50, 50)} ${ell(c[0], c[1], 42, 42)}`;
    return [
      { part: "wheelR", mat: "tire", role: "base", evenodd: true, d: ring(R) },
      { part: "wheelR", mat: "steel", role: "line", d: spokes(R) },
      { part: "hubR", mat: "steel", role: "base", key: true, d: ell(R[0], R[1], 9, 9) },
      { part: "cog", mat: "steel", role: "base", tone: "shade", d: ell(R[0], R[1], 5, 5) },
      { part: "wheelF", mat: "tire", role: "base", evenodd: true, d: ring(F) },
      { part: "wheelF", mat: "steel", role: "line", d: spokes(F) },
      { part: "hubF", mat: "steel", role: "base", d: ell(F[0], F[1], 6, 6) },
      { part: "chain", mat: "steel", role: "base", tone: "shade", d: `M ${R[0]} ${R[1] - 5} L ${BB[0]} ${BB[1] - 7} L ${BB[0]} ${BB[1] + 7} L ${R[0]} ${R[1] + 5} Z` },
      { part: "frame", role: "base", key: true, d: capsule(R[0], R[1], BB[0], BB[1], 5) },
      { part: "frame", role: "base", d: capsule(R[0], R[1], ST[0] + 2, ST[1] + 6, 4) },
      { part: "frame", role: "base", d: capsule(BB[0], BB[1], ST[0], ST[1], 5) },
      { part: "frame", role: "base", d: capsule(ST[0], ST[1] + 6, HT[0], HT[1], 5) },
      { part: "frame", role: "base", d: capsule(BB[0], BB[1], HT[0] + 3, HT[1] + 12, 6) },
      { part: "frame", role: "base", d: capsule(HT[0] + 4, HT[1] + 12, F[0], F[1], 4) },
      { part: "frame", role: "shade", d: "M -120 -60 L 120 -60 L 120 0 L -120 0 Z" },
      { part: "bar", mat: "seat", role: "base", d: capsule(HT[0], HT[1], HT[0] - 2, HT[1] - 14, 5) },
      { part: "bar", mat: "seat", role: "base", key: true, d: capsule(HT[0] - 6, HT[1] - 14, HT[0] + 14, HT[1] - 18, 5) },
      { part: "saddle", mat: "seat", role: "base", key: true, d: roundPoly([[-48, -120], [-14, -122], [-10, -113], [-46, -112]], 3) },
      { part: "saddle", mat: "seat", role: "base", d: capsule(ST[0], ST[1], ST[0] + 2, -115, 3) },
      { part: "crank", mat: "steel", role: "base", d: ell(BB[0], BB[1], 12, 12) },
      { part: "crank", mat: "seat", role: "base", d: capsule(BB[0], BB[1], BB[0] + 6, BB[1] + 20, 3.5) },
    ] as PropShape[];
  },
  anchors: { base: [0, 0], rearAxle: [-80, -50], frontAxle: [80, -50], rimTop: [-80, -96], rimBack: [-126, -50], rimFront: [-36, -50], tireLow: [-112, -18], saddle: [-30, -116] },
  vars: { frame: "blue" },
};
export const Bike = buildProp(BIKE);
