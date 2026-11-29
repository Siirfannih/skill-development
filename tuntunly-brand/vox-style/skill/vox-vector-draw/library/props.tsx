// library/props.tsx (2026-11-29): finished props for the asset library (easy mode). Same PropSpec method as lib/props.tsx:
// origin bottom-centre, y up negative, one shade + one highlight per part, named anchors = where a hand closes.
// Every spec here lists its anchors in library/catalog.json; easy mode only uses the ones marked "ok".
import React from "react";
import { buildProp, propPoint, type PropPlace, type PropShape, type PropSpec } from "../lib/prop";
import { rrect, roundPoly, capsule } from "../lib/geom";
import { useTheme, type ClothName } from "../lib/theme";

const ell = (cx: number, cy: number, rx: number, ry: number) =>
  `M ${cx - rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx + rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx - rx} ${cy} Z`;
/** rounded rectangle rotated by `a` degrees around its centre */
const rotRect = (cx: number, cy: number, w: number, h: number, a: number, r: number) => {
  const c = Math.cos((a * Math.PI) / 180), s = Math.sin((a * Math.PI) / 180);
  const p = (x: number, y: number): [number, number] => [cx + x * c - y * s, cy + x * s + y * c];
  return roundPoly([p(-w / 2, -h / 2), p(w / 2, -h / 2), p(w / 2, h / 2), p(-w / 2, h / 2)], r);
};
/** chili pile as shapes (curved red pods + green stems), centred at (cx, cy) */
const chiliPods = (cx: number, cy: number, k: number, part: string): PropShape[] => {
  const pods: [number, number, number][] = [[-22, 0, -18], [-6, -6, 10], [10, -2, -6], [24, 2, 22], [2, 4, 2]];
  return pods.flatMap(([x, y, a], i) => {
    const r = (a * Math.PI) / 180, dx = Math.sin(r) * 16 * k, dy = Math.cos(r) * 16 * k;
    return [
      { part, mat: "chili", role: "base", key: i === 0, d: capsule(cx + x * k - dx, cy + y * k + dy, cx + x * k + dx * 0.7, cy + y * k - dy * 0.7, 9 * k) },
      { part, mat: "stem", role: "base", d: capsule(cx + x * k + dx * 0.7, cy + y * k - dy * 0.7, cx + x * k + dx * 1.15, cy + y * k - dy * 1.15, 3.4 * k) },
    ] as PropShape[];
  }).concat([{ part, mat: "chili", role: "light", d: `M ${cx - 26 * k} ${cy - 4 * k} L ${cx - 20 * k} ${cy - 14 * k}`, w: 3 }]);
};

// ---------------------------------------------------------------- Banknote (uang kertas), 1 or a fan of 3
type NoteV = { color: ClothName; count: 1 | 3 };
export const BANKNOTE: PropSpec<NoteV> = {
  name: "Banknote", ref: 100, refNote: "lebar lembar uang", sizeH: [0.1, 0.14], budget: "context",
  keyDetails: ["persegi panjang 2:1 dengan sudut sedikit bulat", "medalion oval di kiri", "angka nominal di kanan", "bingkai garis dalam"],
  box: [120, 70],
  materials: (t, v) => ({ note: t.cloth[v.color ?? "green"], back: t.cloth[v.color === "pink" ? "burnt" : "forest"], paper: t.cloth.cream }),
  shapes: (_m, t, v) => [
    ...(v.count === 3 ? [
      { part: "n3", mat: "back", role: "base", d: rotRect(6, -34, 100, 50, -14, 4) },
      { part: "n2", mat: "note", role: "base", tone: "shade", d: rotRect(3, -30, 100, 50, -7, 4) },
    ] as PropShape[] : []),
    { part: "n1", mat: "note", role: "base", d: rrect(-50, -50, 100, 50, 4) },
    { part: "n1", mat: "note", role: "shade", d: "M -60 -10 L 60 -10 L 60 4 L -60 4 Z" },
    { part: "n1", mat: "note", role: "light", d: "M -44 -45 L 10 -45", w: 3 },
    { part: "n1", mat: "note", role: "line", d: rrect(-44, -44, 88, 38, 3) },
    { part: "n1", mat: "paper", role: "detail", key: true, d: ell(-24, -25, 12, 14) },
    { part: "n1", role: "detail", color: t.ink, d: rrect(12, -34, 26, 8, 3) },
    { part: "n1", role: "detail", color: t.ink, d: rrect(18, -22, 18, 5, 2) },
  ],
  anchors: { base: [0, 0], center: [0, -25], pinchL: [-40, -30], pinchR: [40, -30], top: [0, -50] },
  vars: { color: "green", count: 1 },
};
export const Banknote = buildProp(BANKNOTE);

// ---------------------------------------------------------------- Wallet (dompet lipat) with a card peeking out
type WalletV = { color: ClothName };
export const WALLET: PropSpec<WalletV> = {
  name: "Wallet", ref: 100, refNote: "lebar dompet", sizeH: [0.1, 0.13], budget: "context",
  keyDetails: ["persegi lebar sudut bulat", "lipatan tengah/tutup dengan jahitan", "kartu dan uang menyembul di atas"],
  box: [110, 90],
  materials: (t, v) => ({ leather: t.cloth[v.color ?? "burnt"], card: t.cloth.blue, note: t.cloth.green }),
  shapes: () => [
    { part: "note", mat: "note", role: "base", d: rrect(-36, -82, 46, 30, 3) },
    { part: "card", mat: "card", role: "base", key: true, d: rrect(4, -78, 36, 26, 4) },
    { part: "card", mat: "card", role: "light", d: "M 10 -72 L 30 -72", w: 3 },
    { role: "base", mat: "leather", d: rrect(-50, -64, 100, 64, 10) },
    { role: "shade", mat: "leather", d: "M -60 -24 L 60 -24 L 60 6 L -60 6 Z" },
    { role: "light", mat: "leather", d: "M -42 -56 L 20 -56", w: 4 },
    { role: "line", mat: "leather", key: true, d: "M -44 -36 L 44 -36" },
    { role: "line", mat: "leather", d: "M -42 -8 L 42 -8" },
    { role: "detail", mat: "leather", tone: "line", d: rrect(32, -40, 14, 10, 4) },
  ],
  anchors: { base: [0, 0], grip: [0, -30], left: [-46, -32], right: [46, -32], top: [0, -64], under: [0, 2] },
  vars: { color: "burnt" },
};
export const Wallet = buildProp(WALLET);

// ---------------------------------------------------------------- Calculator
type CalcV = { color: ClothName };
export const CALCULATOR: PropSpec<CalcV> = {
  name: "Calculator", ref: 100, refNote: "tinggi kalkulator", sizeH: [0.12, 0.16], budget: "context",
  keyDetails: ["badan tegak sudut bulat", "layar hijau pucat di atas dengan angka", "kisi tombol 4×4", "satu tombol warna (=)"],
  box: [80, 110],
  materials: (t, v) => ({ body: t.cloth[v.color ?? "ink"], screen: t.cloth.sand, key: t.cloth.cream, eq: t.cloth.orange }),
  shapes: (_m, t) => {
    let keys = "";
    for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) if (!(r === 3 && c === 3)) keys += rrect(-27 + c * 14.5, -58 + r * 13, 10, 9, 2.5) + " ";
    return [
      { role: "base", mat: "body", d: rrect(-33, -100, 66, 100, 10) },
      { role: "shade", mat: "body", d: "M 18 -110 L 40 -110 L 40 6 L 18 6 Z" },
      { role: "light", mat: "body", d: "M -26 -92 L -26 -12", w: 4 },
      { part: "screen", mat: "screen", role: "base", key: true, d: rrect(-25, -90, 50, 22, 4) },
      { part: "screen", mat: "screen", role: "shade", d: "M -30 -74 L 30 -74 L 30 -60 L -30 -60 Z" },
      { part: "screen", role: "detail", color: t.ink, d: rrect(2, -84, 18, 8, 2) },
      { part: "keys", mat: "key", role: "base", key: true, d: keys },
      { part: "eq", mat: "eq", role: "base", d: rrect(16.5, -19, 10, 9, 2.5) },
    ];
  },
  anchors: { base: [0, 0], grip: [0, -34], hold: [-30, -40], screen: [0, -80], key: [0, -40] },
  vars: { color: "ink" },
};
export const Calculator = buildProp(CALCULATOR);

// ---------------------------------------------------------------- Card (ATM / debit) and QRIS stand
type CardV = { color: ClothName };
export const CARD: PropSpec<CardV> = {
  name: "Card", ref: 100, refNote: "lebar kartu", sizeH: [0.08, 0.11], budget: "context",
  keyDetails: ["persegi panjang 1,6:1 sudut bulat", "chip emas kotak di kiri", "garis nomor di bawah", "logo bulat di kanan bawah"],
  box: [110, 70],
  materials: (t, v) => ({ card: t.cloth[v.color ?? "blue"], chip: t.cloth.yellow, logo: t.cloth.orange, logo2: t.cloth.yellow }),
  shapes: (_m, t) => [
    { role: "base", mat: "card", d: rrect(-50, -63, 100, 63, 8) },
    { role: "shade", mat: "card", d: "M 10 -70 L 60 -70 L 60 6 L -20 6 Z" },
    { role: "light", mat: "card", d: "M -42 -55 L -6 -55", w: 3 },
    { part: "chip", mat: "chip", role: "base", key: true, d: rrect(-38, -44, 22, 16, 3) },
    { part: "chip", mat: "chip", role: "line", d: "M -27 -44 L -27 -28 M -38 -36 L -16 -36" },
    { part: "num", role: "base", color: t.white, d: rrect(-38, -20, 50, 5, 2) },
    { part: "logo", mat: "logo", role: "base", d: ell(28, -16, 8, 8) },
    { part: "logo2", mat: "logo2", role: "base", d: ell(38, -16, 8, 8) },
  ],
  anchors: { base: [0, 0], center: [0, -31], pinchL: [-42, -31], pinchR: [42, -31], top: [0, -63] },
  vars: { color: "blue" },
};
export const Card = buildProp(CARD);

/** QR pattern (three finder squares + a fixed scatter of modules) inside a square of side `s` at (x, y) top-left. */
const qr = (x: number, y: number, s: number) => {
  const m = s / 9, sq = (cx: number, cy: number, n: number) => rrect(x + cx * m, y + cy * m, n * m, n * m, 0.4);
  const cells = [[4, 0], [4, 2], [3, 4], [5, 4], [4, 5], [6, 4], [8, 4], [4, 7], [5, 8], [7, 6], [8, 8], [6, 7], [0, 4], [2, 4], [4, 4]];
  return [sq(0, 0, 3), sq(6, 0, 3), sq(0, 6, 3), ...cells.map(([cx, cy]) => sq(cx, cy, 1))].join(" ");
};
export const QRIS: PropSpec<{ color: ClothName }> = {
  name: "Qris", ref: 100, refNote: "tinggi papan QRIS berdiri", sizeH: [0.14, 0.2], budget: "context",
  keyDetails: ["papan tegak di kaki miring (akrilik)", "pita judul merah di atas", "kotak kode QR hitam-putih", "kaki penyangga"],
  box: [90, 110],
  materials: (t, v) => ({ panel: t.cloth.cream, band: t.cloth[v.color ?? "burnt"], foot: t.hair.grey }),
  shapes: (_m, t) => [
    { part: "foot", mat: "foot", role: "base", d: roundPoly([[-40, -10], [40, -10], [44, 0], [-44, 0]], 3) },
    { part: "panel", mat: "panel", role: "base", d: rrect(-34, -100, 68, 92, 6) },
    { part: "panel", mat: "panel", role: "shade", d: "M 22 -110 L 40 -110 L 40 0 L 22 0 Z" },
    { part: "panel", mat: "band", role: "detail", key: true, d: "M -40 -100 L 40 -100 L 40 -82 L -40 -82 Z" },
    { part: "panel", role: "detail", color: t.white, d: rrect(-16, -95, 32, 7, 2) },
    { part: "qr", role: "base", color: t.white, d: rrect(-25, -76, 50, 50, 3) },
    { part: "qr", role: "detail", key: true, color: t.ink, d: qr(-21, -72, 42) },
    { part: "panel", role: "detail", color: t.ink, d: rrect(-18, -20, 36, 4, 2) },
  ],
  anchors: { base: [0, 0], top: [0, -100], code: [0, -51] },
  vars: { color: "burnt" },
};
export const Qris = buildProp(QRIS);

// ---------------------------------------------------------------- Receipt (struk)
export const RECEIPT: PropSpec = {
  name: "Receipt", ref: 100, refNote: "panjang struk", sizeH: [0.1, 0.14], budget: "context",
  keyDetails: ["kertas sempit panjang", "tepi bawah bergerigi sobekan", "baris teks pendek + garis total tebal"],
  box: [60, 110],
  materials: (t) => ({ paper: t.cloth.cream }),
  shapes: (_m, t) => {
    let zig = "M -22 -100 L 22 -100 L 22 -6";
    for (let i = 0; i < 6; i++) zig += ` L ${22 - (i + 0.5) * 7.33} 0 L ${22 - (i + 1) * 7.33} -6`;
    zig += " Z";
    return [
      { role: "base", d: zig },
      { role: "shade", d: "M 12 -110 L 30 -110 L 30 6 L 12 6 Z" },
      { role: "detail", color: t.ink, d: rrect(-14, -90, 20, 4, 2) },
      { role: "detail", color: t.hair.grey.base, d: `${rrect(-14, -78, 28, 3, 1.5)} ${rrect(-14, -68, 22, 3, 1.5)} ${rrect(-14, -58, 26, 3, 1.5)} ${rrect(-14, -48, 18, 3, 1.5)}` },
      { role: "detail", key: true, color: t.ink, d: rrect(-14, -34, 28, 6, 2) },
    ];
  },
  anchors: { base: [0, 0], pinch: [0, -92], center: [0, -50] },
};
export const Receipt = buildProp(RECEIPT);

// ---------------------------------------------------------------- Plastic bag (kantong kresek) with two tied ears
type KresekV = { color: ClothName; contents: "chili" | "veg" | "none" };
export const PLASTIC_BAG: PropSpec<KresekV> = {
  name: "PlasticBag", ref: 100, refNote: "lebar badan kantong", sizeH: [0.13, 0.17], budget: "context",
  keyDetails: ["badan karung membulat di bawah", "dua telinga runcing di atas (tempat jinjing)", "kerut plastik di bahu", "isi berwarna terlihat samar (cabai)"],
  box: [110, 150],
  materials: (t, v) => ({ bag: t.cloth[v.color ?? "cream"], leaf: t.cloth.green }),
  shapes: (_m, t, v) => [
    // ears: two tapered loops rising from the shoulders, meeting where the fist closes
    { part: "ears", mat: "bag", role: "base", key: true, d: "M -40 -88 C -42 -118 -20 -136 -6 -130 C -10 -118 -18 -104 -20 -88 Z M 40 -88 C 42 -118 20 -136 6 -130 C 10 -118 18 -104 20 -88 Z" },
    { part: "ears", mat: "bag", role: "shade", d: "M 4 -140 L 50 -140 L 50 -86 L 4 -86 Z" },
    { role: "base", mat: "bag", d: "M -40 -92 C -54 -70 -56 -30 -48 -12 C -40 2 40 2 48 -12 C 56 -30 54 -70 40 -92 C 20 -84 -20 -84 -40 -92 Z" },
    ...(v.contents === "chili" ? [
      // seen through the plastic: three pale pods, one value, no stems
      { role: "detail", color: t.tint.burnt, key: true, d: `${capsule(-26, -16, -14, -58, 9)} ${capsule(-6, -14, 2, -60, 9)} ${capsule(14, -16, 26, -54, 9)}` },
    ] as PropShape[] : v.contents === "veg" ? [
      { role: "detail", mat: "leaf", tone: "shade", d: "M -24 -20 Q -30 -60 -6 -70 Q 0 -44 -4 -20 Z" },
    ] as PropShape[] : []),
    { role: "shade", mat: "bag", d: "M 20 -100 L 64 -100 L 64 8 L 14 8 Z" },
    { role: "light", mat: "bag", d: "M -40 -70 Q -46 -44 -38 -22", w: 5 },
    { role: "line", mat: "bag", d: "M -22 -86 Q -16 -76 -22 -66 M 18 -84 Q 24 -74 16 -62" },
  ],
  anchors: { base: [0, 0], ears: [0, -126], earL: [-26, -118], earR: [26, -118], under: [0, 2], belly: [-20, -50] },
  vars: { color: "cream", contents: "chili" },
};
export const PlasticBag = buildProp(PLASTIC_BAG);

// ---------------------------------------------------------------- Plate (piring) with rice + egg
type PlateV = { color: ClothName; food: "rice" | "none" };
export const PLATE: PropSpec<PlateV> = {
  name: "Plate", ref: 100, refNote: "lebar piring", sizeH: [0.14, 0.18], budget: "context",
  keyDetails: ["elips lebar pipih dengan bibir", "kaki tipis", "nasi putih membukit + telur ceplok"],
  box: [110, 50],
  materials: (t, v) => ({ plate: t.cloth[v.color ?? "sky"], rice: t.cloth.cream, yolk: t.cloth.yellow, egg: t.cloth.cream, leaf: t.cloth.green }),
  shapes: (_m, _t, v) => [
    { part: "plate", mat: "plate", role: "base", d: "M -50 -20 C -48 -6 -30 0 0 0 C 30 0 48 -6 50 -20 Z" },
    { part: "plate", mat: "plate", role: "shade", d: "M 10 -24 L 60 -24 L 60 4 L 4 4 Z" },
    { part: "top", mat: "plate", role: "base", tone: "light", d: ell(0, -20, 50, 10) },
    { part: "top", mat: "plate", role: "detail", d: ell(0, -20, 38, 7) },
    ...(v.food === "none" ? [] : [
      { part: "rice", mat: "rice", role: "base", key: true, d: "M -32 -20 C -30 -42 -6 -46 2 -34 C 4 -24 -4 -18 -32 -20 Z" },
      { part: "rice", mat: "rice", role: "shade", d: "M -6 -50 L 10 -50 L 10 -14 L -10 -14 Z" },
      { part: "egg", mat: "egg", role: "base", d: "M 2 -22 C 6 -34 34 -36 38 -24 C 30 -16 8 -16 2 -22 Z" },
      { part: "yolk", mat: "yolk", role: "base", key: true, d: ell(20, -26, 8, 5) },
      { part: "leaf", mat: "leaf", role: "base", d: "M -40 -20 Q -44 -32 -34 -32 Q -34 -24 -36 -19 Z" },
    ] as PropShape[]),
  ],
  anchors: { base: [0, 0], rimL: [-48, -18], rimR: [48, -18], under: [0, 2], underL: [-24, 0], underR: [24, 0] },
  vars: { color: "sky", food: "rice" },
};
export const Plate = buildProp(PLATE);

// ---------------------------------------------------------------- Kitchen spring scale (timbangan) with a pan of chili
type ScaleV = { color: ClothName; contents: "chili" | "none" };
export const SCALE: PropSpec<ScaleV> = {
  name: "Scale", ref: 100, refNote: "lebar badan timbangan", sizeH: [0.17, 0.22], budget: "hero",
  keyDetails: ["badan trapesium kokoh", "muka jam bulat dengan jarum dan skala", "piring timbang cekung di atas tiang", "isi di piring (cabai)"],
  box: [130, 150],
  materials: (t, v) => ({ body: t.cloth[v.color ?? "green"], dial: t.cloth.cream, pan: t.hair.grey, needle: t.cloth.burnt, chili: t.cloth.burnt, stem: t.cloth.green }),
  shapes: (_m, t, v) => {
    let ticks = "";
    for (let i = 0; i < 9; i++) { const a = (-120 + i * 30) * Math.PI / 180; ticks += `M ${Math.sin(a) * 22} ${-50 - Math.cos(a) * 22} L ${Math.sin(a) * 27} ${-50 - Math.cos(a) * 27} `; }
    return [
      { part: "stem", mat: "pan", role: "base", d: rrect(-6, -100, 12, 24, 3) },
      { part: "body", mat: "body", role: "base", d: roundPoly([[-42, -86], [42, -86], [50, 0], [-50, 0]], 12) },
      { part: "body", mat: "body", role: "shade", d: "M 22 -96 L 60 -96 L 60 6 L 24 6 Z" },
      { part: "body", mat: "body", role: "light", d: "M -38 -76 L -44 -12", w: 5 },
      { part: "dial", mat: "dial", role: "base", key: true, d: ell(0, -50, 32, 32) },
      { part: "dial", mat: "dial", role: "shade", d: "M 12 -90 L 40 -90 L 40 -10 L 12 -10 Z" },
      { part: "dial", role: "line", color: t.ink, d: ticks },
      { part: "dial", mat: "needle", role: "detail", key: true, d: "M -2 -50 L 14 -72 L 3 -48 Z" },
      { part: "dial", role: "detail", color: t.ink, d: ell(0, -50, 4, 4) },
      ...(v.contents === "chili" ? chiliPods(0, -118, 1.25, "chili") : []),
      { part: "pan", mat: "pan", role: "base", key: true, d: "M -60 -108 C -56 -94 -30 -90 0 -90 C 30 -90 56 -94 60 -108 Z" },
      { part: "pan", mat: "pan", role: "shade", d: "M 16 -112 L 64 -112 L 64 -86 L 12 -86 Z" },
      { part: "rim", mat: "pan", role: "base", tone: "light", d: rrect(-62, -112, 124, 6, 3) },
    ];
  },
  anchors: { base: [0, 0], pan: [0, -110], panL: [-50, -108], panR: [50, -108], dial: [0, -50] },
  vars: { color: "green", contents: "chili" },
};
export const Scale = buildProp(SCALE);

// ---------------------------------------------------------------- Calendar (wall/desk), one day circled
type CalV = { color: ClothName; circle: number };
export const CALENDAR: PropSpec<CalV> = {
  name: "Calendar", ref: 100, refNote: "lebar kalender", sizeH: [0.16, 0.24], budget: "context",
  keyDetails: ["kepala warna dengan cincin spiral di atas", "kisi tanggal 7 kolom", "satu tanggal dilingkari", "paku gantung"],
  box: [110, 120],
  materials: (t, v) => ({ page: t.cloth.cream, head: t.cloth[v.color ?? "burnt"], ring: t.cloth.ink, mark: t.cloth.burnt }),
  shapes: (_m, t, v) => {
    let grid = "";
    for (let r = 0; r < 4; r++) for (let c = 0; c < 7; c++) grid += rrect(-40 + c * 11.6, -66 + r * 14, 7, 7, 1.5) + " ";
    const ci = v.circle ?? 17, cx = -40 + (ci % 7) * 11.6 + 3.5, cy = -66 + Math.floor(ci / 7) * 14 + 3.5;
    return [
      { part: "page", mat: "page", role: "base", d: rrect(-48, -98, 96, 98, 5) },
      { part: "page", mat: "page", role: "shade", d: "M 30 -110 L 56 -110 L 56 6 L 30 6 Z" },
      { part: "page", role: "detail", color: t.hair.grey.base, d: grid },
      { part: "page", role: "line", color: t.accent.burnt, key: true, d: `M ${cx + 9} ${cy} A 9 8 0 1 0 ${cx + 7} ${cy + 5}` },
      { part: "head", mat: "head", role: "base", key: true, d: rrect(-48, -100, 96, 26, 5) },
      { part: "head", mat: "head", role: "shade", d: "M 30 -110 L 56 -110 L 56 -70 L 30 -70 Z" },
      { part: "head", role: "detail", color: t.white, d: rrect(-22, -90, 44, 7, 3) },
      { part: "rings", mat: "ring", role: "base", d: [-30, -10, 10, 30].map((x) => capsule(x, -106, x, -94, 3.2)).join(" ") },
    ];
  },
  anchors: { base: [0, 0], hang: [0, -108], top: [0, -100], pinch: [-44, -50] },
  vars: { color: "burnt", circle: 17 },
};
export const Calendar = buildProp(CALENDAR);

// ---------------------------------------------------------------- Parcel box (kotak paket), three-quarter view
export const PARCEL: PropSpec<{ color: ClothName }> = {
  name: "Parcel", ref: 100, refNote: "lebar muka depan kardus", sizeH: [0.2, 0.28], budget: "context",
  keyDetails: ["kardus 3/4: muka depan + atas + samping", "lakban melintang di atas dan turun di depan", "label alamat putih"],
  box: [130, 110],
  materials: (t, v) => ({ card: t.cloth[v.color ?? "sand"], tape: t.cloth.orange, label: t.cloth.cream }),
  shapes: (_m, t) => [
    { part: "top", mat: "card", role: "base", tone: "light", d: "M -50 -76 L 50 -76 L 70 -94 L -30 -94 Z" },
    { part: "top", mat: "tape", role: "detail", key: true, d: "M -8 -76 L 10 -76 L 30 -94 L 12 -94 Z" },
    { part: "side", mat: "card", role: "base", tone: "shade", d: "M 50 -76 L 70 -94 L 70 -18 L 50 0 Z" },
    { part: "front", mat: "card", role: "base", d: rrect(-50, -76, 100, 76, 3) },
    { part: "front", mat: "card", role: "shade", d: "M -60 -14 L 60 -14 L 60 6 L -60 6 Z" },
    { part: "front", mat: "tape", role: "detail", d: "M -8 -76 L 10 -76 L 10 -54 L -8 -54 Z" },
    { part: "front", mat: "label", role: "detail", d: rrect(-40, -48, 40, 26, 3) },
    { part: "front", role: "detail", color: t.ink, d: `${rrect(-35, -42, 28, 3, 1.5)} ${rrect(-35, -34, 20, 3, 1.5)}` },
    { part: "front", role: "line", color: t.ink, d: "M 22 -40 L 34 -40 M 22 -32 L 30 -32" },
  ],
  anchors: { base: [0, 0], gripL: [-48, -40], gripR: [48, -40], under: [0, 2], top: [10, -88] },
  vars: { color: "sand" },
};
export const Parcel = buildProp(PARCEL);

// ---------------------------------------------------------------- Watering can (gembor), side view, spout to +x
type CanV = { color: ClothName };
export const WATERING_CAN: PropSpec<CanV> = {
  name: "WateringCan", ref: 100, refNote: "lebar badan gembor", sizeH: [0.22, 0.28], budget: "hero",
  keyDetails: ["badan tong membulat", "corong panjang miring dari bawah depan", "kepala pancur melebar di ujung corong", "gagang lengkung di atas belakang"],
  box: [190, 130],
  materials: (t, v) => ({ can: t.cloth[v.color ?? "green"], rose: t.cloth[v.color ?? "green"], dark: t.cloth.forest }),
  shapes: () => [
    // spout from the lower front of the body up to +x; the rose (sprinkler head) a flared cap at its end
    { part: "spout", mat: "can", role: "base", key: true, d: "M 40 -26 L 104 -84 L 112 -74 L 48 -10 Z" },
    { part: "spout", mat: "can", role: "shade", d: "M 46 -6 L 118 -78 L 120 -70 L 50 2 Z" },
    { part: "rose", mat: "rose", role: "base", key: true, d: roundPoly([[98, -92], [114, -108], [128, -94], [114, -76]], 4) },
    { part: "rose", mat: "dark", role: "base", d: roundPoly([[114, -108], [122, -116], [136, -102], [128, -94]], 3) },
    // handle: one arch from the top front over to the back, the hand closes on its top
    { part: "handle", mat: "can", role: "base", d: "M -8 -78 C -8 -118 -66 -118 -62 -60 L -52 -60 C -54 -104 -18 -104 -18 -78 Z" },
    { part: "handle", mat: "can", role: "shade", d: "M -70 -80 L -54 -80 L -54 -56 L -70 -56 Z" },
    { part: "body", mat: "can", role: "base", d: "M -50 -76 C -50 -82 50 -82 50 -76 L 50 -8 C 50 -2 46 0 40 0 L -40 0 C -46 0 -50 -2 -50 -8 Z" },
    { part: "body", mat: "can", role: "shade", d: "M 24 -90 L 60 -90 L 60 6 L 24 6 Z" },
    { part: "body", mat: "can", role: "light", d: "M -38 -64 L -38 -16", w: 6 },
    { part: "body", mat: "dark", role: "detail", d: "M -50 -66 L 50 -66 L 50 -60 L -50 -60 Z" },
    { part: "cap", mat: "dark", role: "base", d: rrect(-30, -86, 30, 10, 4) },
  ],
  anchors: { base: [0, 0], handle: [-36, -108], spout: [126, -92], body: [0, -40], back: [-58, -52] },
  vars: { color: "green" },
};
export const WateringCan = buildProp(WATERING_CAN);

// ---------------------------------------------------------------- Stethoscope chest piece + tube (dynamic)
export const STETHOSCOPE: PropSpec = {
  name: "Stethoscope", ref: 100, refNote: "panjang kepala stetoskop (cakram + tangkai)", sizeH: [0.05, 0.07], budget: "context",
  keyDetails: ["cakram perak bulat (diafragma)", "tangkai pendek ke selang", "selang gelap melengkung ke leher (StethoscopeTube)"],
  box: [70, 110],
  materials: (t) => ({ steel: t.hair.grey, tube: t.cloth.ink }),
  shapes: (_m, t) => [
    { part: "stem", mat: "steel", role: "base", d: capsule(0, -40, 0, -96, 7) },
    { part: "disc", mat: "steel", role: "base", key: true, d: ell(0, -22, 24, 22) },
    { part: "disc", mat: "steel", role: "shade", d: "M 6 -50 L 30 -50 L 30 4 L 6 4 Z" },
    { part: "disc", mat: "steel", role: "light", d: "M -14 -32 Q -10 -40 -2 -40", w: 4 },
    { part: "disc", role: "detail", color: t.ink, d: ell(0, -22, 13, 12) },
    { part: "disc", mat: "steel", role: "detail", tone: "light", d: ell(0, -22, 10, 9) },
  ],
  anchors: { base: [0, 0], face: [0, -2], grip: [0, -30], tube: [0, -96] },
};
export const Stethoscope = buildProp(STETHOSCOPE);

/** The stethoscope tube: earpieces hang on both sides of the neck (`neck` = scene px of the collar centre, `w` = neck
 *  half-width in px), the two tubes join on the chest and run to the chest piece's `tube` anchor. Draw it BEFORE the
 *  hands layer (between <Cast> bodies and hands: put it in Cast children). */
export const StethoscopeTube: React.FC<{ neck: { x: number; y: number }; w: number; piece: PropPlace; drop?: number }> = ({ neck, w, piece, drop }) => {
  const t = useTheme();
  const end = propPoint(STETHOSCOPE, piece, "tube");
  const j = { x: neck.x + (end.x - neck.x) * 0.25, y: neck.y + (drop ?? w * 3.2) };
  const sw = Math.max(4, w * 0.22);
  const tube = `M ${neck.x - w} ${neck.y - w * 0.2} C ${neck.x - w * 1.1} ${neck.y + w * 1.6} ${j.x - w * 0.4} ${j.y - w * 0.6} ${j.x} ${j.y} `
    + `M ${neck.x + w} ${neck.y - w * 0.2} C ${neck.x + w * 1.1} ${neck.y + w * 1.6} ${j.x + w * 0.4} ${j.y - w * 0.6} ${j.x} ${j.y} `
    + `M ${j.x} ${j.y} C ${j.x} ${j.y + w * 2.4} ${end.x} ${end.y + w * 2.6} ${end.x} ${end.y}`;
  return (
    <g data-vox-prop="StethoscopeTube">
      <path d={tube} fill="none" stroke={t.cloth.ink.base} strokeWidth={sw} strokeLinecap="round" />
      <circle cx={j.x} cy={j.y} r={sw * 0.9} fill={t.hair.grey.base} />
    </g>
  );
};

// ---------------------------------------------------------------- First-aid kit (kotak P3K) with a top handle
export const FIRST_AID: PropSpec<{ color: ClothName }> = {
  name: "FirstAid", ref: 100, refNote: "lebar kotak", sizeH: [0.2, 0.26], budget: "context",
  keyDetails: ["kotak sudut bulat terang", "palang besar di tengah", "gagang di atas", "gesper/garis tutup"],
  box: [110, 100],
  materials: (t, v) => ({ box: t.cloth.cream, cross: t.cloth[v.color ?? "green"], grip: t.cloth.ink }),
  shapes: (_m, t) => [
    { part: "handle", mat: "grip", role: "base", d: "M -24 -72 L -24 -88 Q -24 -94 -18 -94 L 18 -94 Q 24 -94 24 -88 L 24 -72 L 16 -72 L 16 -86 L -16 -86 L -16 -72 Z" },
    { role: "base", mat: "box", d: rrect(-50, -74, 100, 74, 10) },
    { role: "shade", mat: "box", d: "M 26 -84 L 60 -84 L 60 6 L 26 6 Z" },
    { role: "light", mat: "box", d: "M -42 -66 L 0 -66", w: 4 },
    { role: "line", mat: "box", color: t.hair.grey.base, d: "M -50 -56 L 50 -56" },
    { part: "cross", mat: "cross", role: "base", key: true, d: "M -6 -48 L 6 -48 L 6 -36 L 18 -36 L 18 -24 L 6 -24 L 6 -12 L -6 -12 L -6 -24 L -18 -24 L -18 -36 L -6 -36 Z" },
  ],
  anchors: { base: [0, 0], handle: [0, -90], under: [0, 2], gripL: [-48, -40], gripR: [48, -40] },
  vars: { color: "green" },
};
export const FirstAid = buildProp(FIRST_AID);

// ---------------------------------------------------------------- Clipboard (papan jepit) with a form
export const CLIPBOARD: PropSpec<{ color: ClothName }> = {
  name: "Clipboard", ref: 100, refNote: "tinggi papan", sizeH: [0.16, 0.22], budget: "context",
  keyDetails: ["papan cokelat tegak", "penjepit logam di atas", "kertas formulir dengan baris + kotak centang"],
  box: [90, 110],
  materials: (t, v) => ({ board: t.cloth[v.color ?? "burnt"], paper: t.cloth.cream, clip: t.hair.grey, tick: t.cloth.green }),
  shapes: (_m, t) => [
    { part: "board", mat: "board", role: "base", d: rrect(-36, -100, 72, 100, 6) },
    { part: "board", mat: "board", role: "shade", d: "M 24 -110 L 44 -110 L 44 6 L 24 6 Z" },
    { part: "paper", mat: "paper", role: "base", d: rrect(-30, -88, 60, 82, 2) },
    { part: "paper", mat: "paper", role: "shade", d: "M 22 -90 L 34 -90 L 34 0 L 22 0 Z" },
    { part: "paper", role: "detail", tone: "line", d: `${rrect(-10, -70, 30, 3, 1.5)} ${rrect(-10, -54, 26, 3, 1.5)} ${rrect(-10, -38, 30, 3, 1.5)} ${rrect(-24, -20, 44, 3, 1.5)}` },
    { part: "paper", role: "line", color: t.ink, d: `${rrect(-24, -74, 9, 9, 1)} ${rrect(-24, -58, 9, 9, 1)} ${rrect(-24, -42, 9, 9, 1)}` },
    { part: "paper", role: "line", color: t.accent.forest, key: true, d: "M -23 -70 L -20 -66 L -14 -76 M -23 -54 L -20 -50 L -14 -60" },
    { part: "clip", mat: "clip", role: "base", key: true, d: roundPoly([[-16, -106], [16, -106], [20, -90], [-20, -90]], 4) },
    { part: "clip", mat: "clip", role: "light", d: "M -10 -100 L 8 -100", w: 3 },
  ],
  anchors: { base: [0, 0], grip: [-32, -50], gripR: [32, -50], pen: [10, -54], top: [0, -100] },
  vars: { color: "burnt" },
};
export const Clipboard = buildProp(CLIPBOARD);

// ---------------------------------------------------------------- Smartphone as a PropSpec (grip anchors for solvers)
export const SMARTPHONE: PropSpec<{ color: ClothName; screen: ClothName }> = {
  name: "Smartphone", ref: 100, refNote: "tinggi ponsel", sizeH: [0.14, 0.17], budget: "context",
  keyDetails: ["badan tegak sudut bulat 2:1", "layar terang hampir penuh", "notch/kamera kecil di atas", "kartu UI sederhana di layar"],
  box: [60, 110],
  materials: (t, v) => ({ body: t.cloth[v.color ?? "ink"], screen: t.cloth[v.screen ?? "sky"], ui: t.cloth.cream, accent: t.cloth.yellow }),
  shapes: (_m, t) => [
    { part: "body", mat: "body", role: "base", d: rrect(-25, -100, 50, 100, 9) },
    { part: "body", mat: "body", role: "shade", d: "M 16 -110 L 32 -110 L 32 6 L 16 6 Z" },
    { part: "screen", mat: "screen", role: "base", key: true, d: rrect(-21, -94, 42, 88, 6) },
    { part: "screen", mat: "screen", role: "shade", d: "M 8 -100 L 30 -100 L 30 0 L 8 0 Z" },
    { part: "screen", mat: "ui", role: "detail", d: rrect(-15, -76, 30, 22, 4) },
    { part: "screen", mat: "accent", role: "detail", d: rrect(-15, -46, 30, 8, 3) },
    { part: "screen", mat: "ui", role: "detail", d: `${rrect(-15, -32, 20, 4, 2)} ${rrect(-15, -24, 26, 4, 2)}` },
    { part: "screen", role: "detail", color: t.ink, key: true, d: rrect(-6, -91, 12, 4, 2) },
  ],
  anchors: { base: [0, 0], grip: [0, -28], side: [-24, -40], screen: [0, -60], top: [0, -100] },
  vars: { color: "ink", screen: "sky" },
};
export const Smartphone = buildProp(SMARTPHONE);

/** Every spec of this file, in catalogue order (sheets + worksheets iterate this). */
export const LIBRARY_SPECS: PropSpec<any>[] = [
  BANKNOTE, WALLET, CALCULATOR, CARD, QRIS, RECEIPT, PLASTIC_BAG, PLATE, SCALE, CALENDAR, PARCEL, WATERING_CAN,
  STETHOSCOPE, FIRST_AID, CLIPBOARD, SMARTPHONE,
];
