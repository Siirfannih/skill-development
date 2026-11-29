// props5.tsx (uji buta 5): prop baru sebagai PropSpec, mengikuti references/props-and-hands.md §2.
import React from "react";
import { buildProp, type PropShape, type PropSpec } from "../lib/prop";
import { rrect, roundPoly, capsule } from "../lib/geom";
import type { ClothName } from "../lib";

const ell = (cx: number, cy: number, rx: number, ry: number) =>
  `M ${cx - rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx + rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx - rx} ${cy} Z`;

// ---------------------------------------------------------------- panci kuah (satu gagang panjang di kiri, bibir tuang di kanan)
type PotV = { color: ClothName };
export const POT: PropSpec<PotV> = {
  name: "Panci", ref: 100, refNote: "lebar badan panci", sizeH: [0.13, 0.17], budget: "context",
  keyDetails: ["badan silinder lebar", "gagang panjang di kiri", "bibir tuang di kanan", "kuah di bibir atas"],
  box: [190, 90],
  materials: (t, v) => ({ steel: t.hair.grey, handle: t.cloth.ink, broth: t.cloth.sand, pot: t.cloth[v.color ?? "orange"] }),
  shapes: () => [
    { part: "handle", mat: "handle", role: "base", key: true, d: capsule(-44, -62, -96, -70, 10) },
    { part: "pot", mat: "pot", role: "base", d: roundPoly([[-46, -74], [46, -74], [42, -4], [-42, -4]], 10) },
    { part: "pot", mat: "pot", role: "shade", d: "M 14 -80 L 60 -80 L 60 6 L 10 6 Z" },
    { part: "pot", mat: "pot", role: "light", d: "M -34 -62 L -32 -16", w: 6 },
    { part: "pot", mat: "pot", role: "line", d: "M -44 -50 L 44 -50" },
    { part: "lip", mat: "pot", role: "base", key: true, d: "M 38 -74 L 62 -80 Q 68 -80 64 -74 L 48 -58 Z" },
    { part: "rim", mat: "steel", role: "base", d: rrect(-50, -80, 100, 10, 5) },
    { part: "rim", mat: "broth", role: "detail", d: ell(0, -76, 42, 4) },
  ],
  anchors: { base: [0, 0], handle: [-70, -66], spout: [64, -76], rim: [0, -76] },
  vars: { color: "orange" },
};
export const Pot = buildProp(POT);

// ---------------------------------------------------------------- mangkuk bakso
type BowlV = { color: ClothName };
export const BOWL: PropSpec<BowlV> = {
  name: "Mangkuk", ref: 100, refNote: "lebar bibir mangkuk", sizeH: [0.1, 0.13], budget: "context",
  keyDetails: ["mangkuk setengah bulat di atas kaki cincin", "kuah dengan bakso bulat", "bibir lebar"],
  box: [110, 70],
  materials: (t, v) => ({ bowl: t.cloth[v.color ?? "cream"], band: t.cloth.blue, broth: t.cloth.sand, ball: t.cloth.cream, leaf: t.cloth.green }),
  shapes: () => [
    { part: "foot", mat: "band", role: "base", d: rrect(-20, -8, 40, 8, 3) },
    { part: "bowl", role: "base", d: "M -52 -54 L 52 -54 C 52 -22 32 -6 0 -6 C -32 -6 -52 -22 -52 -54 Z" },
    { part: "bowl", role: "shade", d: "M 14 -60 L 60 -60 L 60 0 L 6 0 Z" },
    { part: "bowl", role: "light", d: "M -42 -46 Q -40 -28 -28 -18", w: 5 },
    { part: "bowl", mat: "band", role: "detail", d: "M -50 -40 L 50 -40 L 49 -35 L -49 -35 Z" },
    { part: "broth", mat: "broth", role: "base", key: true, d: ell(0, -54, 50, 9) },
    { part: "broth", mat: "ball", role: "base", key: true, d: ell(-16, -60, 12, 10) },
    { part: "broth", mat: "ball", role: "base", d: ell(10, -62, 12, 10) },
    { part: "broth", mat: "leaf", role: "detail", d: ell(30, -55, 8, 4) },
  ],
  anchors: { base: [0, 0], rim: [0, -54], rimL: [-52, -54], rimR: [52, -54], underL: [-30, -4], underR: [30, -4], baseR: [34, -14] },
  vars: { color: "cream" },
};
export const Bowl = buildProp(BOWL);

// ---------------------------------------------------------------- payung (gagang di bawah, kubah bergerigi di atas)
type UmbV = { color: ClothName };
export const UMBRELLA: PropSpec<UmbV> = {
  name: "Payung", ref: 200, refNote: "lebar kubah", sizeH: [0.5, 0.62], budget: "hero",
  keyDetails: ["kubah lebar dengan tepi bergerigi", "tiang lurus", "gagang melengkung (J)", "ujung puncak"],
  box: [200, 215],
  materials: (t, v) => ({ canopy: t.cloth[v.color ?? "yellow"], shaft: t.cloth.ink }),
  shapes: () => [
    { part: "shaft", mat: "shaft", role: "base", d: capsule(0, -10, 0, -150, 7) },
    { part: "shaft", mat: "shaft", role: "base", key: true, d: "M -3 -14 Q -3 2 -16 2 Q -26 2 -26 -10 L -19 -10 Q -19 -4 -16 -4 Q -10 -4 -10 -14 Z" },
    { part: "canopy", role: "base", d: "M -100 -112 Q -96 -176 0 -196 Q 96 -176 100 -112 Q 75 -126 50 -112 Q 25 -126 0 -112 Q -25 -126 -50 -112 Q -75 -126 -100 -112 Z" },
    { part: "canopy", role: "shade", d: "M 8 -204 L 110 -204 L 110 -100 L 28 -100 Q 28 -150 8 -204 Z" },
    { part: "canopy", role: "light", d: "M -76 -140 Q -60 -170 -22 -184", w: 8 },
    { part: "canopy", role: "line", d: "M 0 -196 L -50 -116 M 0 -196 L 0 -116 M 0 -196 L 50 -116" },
    { part: "tip", mat: "shaft", role: "base", key: true, d: capsule(0, -196, 0, -212, 5) },
  ],
  anchors: { base: [0, 0], handle: [0, -34], top: [0, -212], edgeL: [-100, -112], edgeR: [100, -112] },
  vars: { color: "yellow" },
};
export const Umbrella = buildProp(UMBRELLA);

// ---------------------------------------------------------------- kantong belanja
type BagV = { color: ClothName; leaf: boolean };
export const BAG: PropSpec<BagV> = {
  name: "Tas belanja", ref: 100, refNote: "lebar badan tas", sizeH: [0.17, 0.22], budget: "context",
  keyDetails: ["badan trapesium melebar ke atas", "dua tali lengkung menyatu di atas", "belanjaan menyembul"],
  box: [100, 130],
  materials: (t, v) => ({ bag: t.cloth[v.color ?? "pink"], strap: t.cloth.ink, leaf: t.cloth.green, bread: t.cloth.sand }),
  shapes: (_m, _t, v) => [
    { part: "strap", mat: "strap", role: "base", key: true, d: "M -26 -92 C -26 -130 26 -130 26 -92 L 19 -92 C 19 -118 -19 -118 -19 -92 Z" },
    ...(v.leaf === false ? [] : [{ part: "item", mat: "leaf", role: "base", d: "M -18 -86 Q -22 -112 -6 -108 Q -8 -98 -4 -86 Z" } as PropShape,
      { part: "item", mat: "bread", role: "base", d: capsule(8, -84, 22, -104, 12) } as PropShape]),
    { part: "bag", role: "base", d: roundPoly([[-44, -90], [44, -90], [34, 0], [-34, 0]], 7) },
    { part: "bag", role: "shade", d: "M 12 -96 L 56 -96 L 56 6 L 8 6 Z" },
    { part: "bag", role: "light", d: "M -34 -78 L -28 -14", w: 5 },
    { part: "bag", mat: "strap", role: "detail", d: rrect(-12, -60, 24, 16, 5) },
  ],
  anchors: { base: [0, 0], grip: [0, -112] },
  vars: { color: "pink", leaf: true },
};
export const Bag = buildProp(BAG);

// ---------------------------------------------------------------- kunci pas (ring di satu ujung, mulut terbuka di ujung lain)
export const WRENCH: PropSpec = {
  name: "Kunci pas", ref: 100, refNote: "panjang total", sizeH: [0.16, 0.22], budget: "context",
  keyDetails: ["batang panjang lurus", "kepala bulat di ujung dengan mulut terbuka", "ring di ujung gagang"],
  box: [40, 120],
  materials: (t) => ({ steel: t.hair.grey, dark: t.cloth.ink }),
  shapes: () => [
    { role: "base", d: capsule(0, -10, 0, -88, 11) },
    { part: "head", role: "base", key: true, d: ell(0, -94, 17, 17) },
    { part: "head", mat: "dark", role: "detail", key: true, d: "M -5 -114 L 5 -114 L 5 -100 L -5 -100 Z" },
    { part: "head", role: "shade", d: "M 4 -120 L 30 -120 L 30 -60 L 6 -60 Z" },
    { part: "ring", role: "base", d: ell(0, -8, 12, 12) },
    { part: "ring", mat: "dark", role: "detail", d: ell(0, -8, 5, 5) },
    { role: "light", d: "M -3 -80 L -3 -26", w: 3 },
  ],
  anchors: { base: [0, 0], handle: [0, -28], jaw: [0, -100] },
};
export const Wrench = buildProp(WRENCH);

// ---------------------------------------------------------------- sepeda, tampak samping (menghadap kanan). Roda = 100 satuan.
type BikeV = { frame: ClothName };
export const BIKE: PropSpec<BikeV> = {
  name: "Sepeda", ref: 100, refNote: "diameter roda", sizeH: [0.4, 0.46], budget: "hero",
  keyDetails: ["dua roda besar bersuara jari-jari", "rangka segitiga", "sadel di atas tiang", "stang di depan", "pedal engkol"],
  box: [270, 130],
  materials: (t, v) => ({ frame: t.cloth[v.frame ?? "blue"], tire: t.cloth.ink, steel: t.hair.grey, seat: t.cloth.ink }),
  shapes: () => {
    const R = [-80, -50], F = [80, -50], BB = [-6, -34], ST = [-30, -108], HT = [64, -104];
    const spokes = (c: number[]) => [0, 40, 80, 120, 160].map((a) => {
      const r = (a * Math.PI) / 180, dx = Math.cos(r) * 40, dy = Math.sin(r) * 40;
      return `M ${c[0] - dx} ${c[1] - dy} L ${c[0] + dx} ${c[1] + dy}`;
    }).join(" ");
    const ring = (c: number[]) => `${ell(c[0], c[1], 50, 50)} ${ell(c[0], c[1], 42, 42)}`;
    return [
      { part: "wheelR", mat: "tire", role: "base", evenodd: true, d: ring(R) },
      { part: "wheelR", mat: "steel", role: "line", d: spokes(R) },
      { part: "wheelR", mat: "steel", role: "base", key: true, d: ell(R[0], R[1], 6, 6) },
      { part: "wheelF", mat: "tire", role: "base", evenodd: true, d: ring(F) },
      { part: "wheelF", mat: "steel", role: "line", d: spokes(F) },
      { part: "wheelF", mat: "steel", role: "base", d: ell(F[0], F[1], 6, 6) },
      { part: "frame", role: "base", key: true, d: capsule(R[0], R[1], BB[0], BB[1], 5) },
      { part: "frame", role: "base", d: capsule(R[0], R[1], ST[0] + 2, ST[1] + 6, 4) },
      { part: "frame", role: "base", d: capsule(BB[0], BB[1], ST[0], ST[1], 5) },
      { part: "frame", role: "base", d: capsule(ST[0], ST[1] + 6, HT[0], HT[1], 5) },
      { part: "frame", role: "base", d: capsule(BB[0], BB[1], HT[0] + 3, HT[1] + 12, 6) },
      { part: "frame", role: "base", d: capsule(HT[0] + 4, HT[1] + 12, F[0], F[1], 4) },
      { part: "frame", role: "shade", d: "M -120 -62 L 120 -62 L 120 0 L -120 0 Z" },
      { part: "bar", mat: "seat", role: "base", d: capsule(HT[0], HT[1], HT[0] - 2, HT[1] - 14, 5) },
      { part: "bar", mat: "seat", role: "base", key: true, d: capsule(HT[0] - 6, HT[1] - 14, HT[0] + 12, HT[1] - 18, 5) },
      { part: "saddle", mat: "seat", role: "base", key: true, d: roundPoly([[-46, -118], [-14, -120], [-10, -112], [-44, -111]], 3) },
      { part: "saddle", mat: "seat", role: "base", d: capsule(ST[0], ST[1], ST[0] + 2, -114, 3) },
      { part: "crank", mat: "steel", role: "base", d: capsule(BB[0], BB[1], BB[0] + 4, BB[1] + 16, 4) },
      { part: "crank", mat: "seat", role: "base", d: rrect(BB[0] - 3, BB[1] + 14, 14, 4, 2) },
    ] as PropShape[];
  },
  anchors: { base: [0, 0], rearAxle: [-80, -50], frontAxle: [80, -50], rimTop: [-80, -100], rimFront: [-30, -50] },
  vars: { frame: "blue" },
};
export const Bike = buildProp(BIKE);
