// props.tsx: props written for blind-test-6 (not in the lib): stethoscope, watering can, market scale, chili, plastic bag.
// Built with buildProp (lib/prop.tsx) following references/props-and-hands.md.
import { buildProp, rrect, roundPoly, capsule, type PropSpec, type PropShape, type ClothName } from "../lib";

const ell = (cx: number, cy: number, rx: number, ry: number) =>
  `M ${cx - rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx + rx} ${cy} A ${rx} ${ry} 0 1 0 ${cx - rx} ${cy} Z`;

// ---- Stethoscope: chest piece (tip) + stem the hand holds + tube running away toward the neck
export const STETH: PropSpec = {
  name: "Stetoskop", ref: 100, refNote: "panjang kepala dada sampai ujung selang", sizeH: [0.1, 0.14], budget: "context",
  keyDetails: ["cakram dada bundar", "batang genggam", "selang panjang menjauh"],
  box: [60, 130],
  materials: (t) => ({ steel: t.hair.grey, tube: t.cloth.ink }),
  shapes: () => [
    { part: "tube", mat: "tube", role: "base", key: true, d: capsule(0, -30, 0, -128, 4.5) },
    { part: "stem", mat: "steel", role: "base", d: capsule(0, -10, 0, -46, 8) },
    { part: "stem", mat: "steel", role: "light", d: "M -3 -40 L -3 -16", w: 3 },
    { part: "disc", mat: "steel", role: "base", key: true, d: ell(0, -8, 22, 12) },
    { part: "disc", mat: "steel", role: "shade", d: "M 4 -30 L 30 -30 L 30 4 L 4 4 Z" },
    { part: "disc", mat: "steel", role: "light", d: "M -16 -11 L -6 -14", w: 4 },
  ],
  anchors: { tip: [0, 0], handle: [0, -30], tube: [0, -126] },
};

// ---- Watering can (gembor): body, long spout with rose, top handle; spout faces +x
type CanV = { color: ClothName };
export const CAN: PropSpec<CanV> = {
  name: "Gembor", ref: 100, refNote: "tinggi badan gembor", sizeH: [0.1, 0.14], budget: "context",
  keyDetails: ["badan silinder", "corong panjang miring dengan kepala sprinkler", "gagang lengkung di atas"],
  box: [170, 140],
  materials: (t, v) => ({ metal: t.cloth[v.color ?? "sky"], dark: t.cloth.ink }),
  shapes: () => [
    { part: "spout", role: "base", key: true, d: "M 30 -22 L 36 -42 L 104 -112 L 122 -98 L 56 -4 Z" },
    { part: "spout", role: "shade", d: "M 80 -50 L 140 -50 L 140 -80 Z" },
    { part: "rose", role: "base", key: true, d: "M 96 -120 Q 112 -136 134 -112 Q 138 -100 120 -88 Q 104 -92 96 -120 Z" },
    { part: "rose", role: "shade", d: "M 118 -140 L 150 -140 L 150 -84 L 112 -84 Z" },
    { part: "top", role: "base", d: "M -22 -74 C -22 -104 8 -118 36 -96 L 24 -82 C 8 -92 -4 -90 -6 -74 Z" },
    { part: "body", role: "base", d: roundPoly([[-40, -78], [40, -78], [44, -4], [-44, -4]], 9) },
    { part: "body", role: "shade", d: "M 16 -90 L 60 -90 L 60 10 L 10 10 Z" },
    { part: "body", role: "light", d: "M -30 -66 L -32 -16", w: 6, tone: "light" },
    { part: "body", mat: "dark", role: "line", d: "M -42 -58 L 42 -58" },
  ],
  anchors: { base: [0, 0], handle: [-34, -100], spout: [118, -104], rim: [0, -78] },
  vars: { color: "sky" },
};

// ---- Market scale (timbangan meja): base with dial, stem, steel pan; chili heap optional
export const SCALE: PropSpec = {
  name: "Timbangan", ref: 100, refNote: "lebar piring timbangan", sizeH: [0.13, 0.17], budget: "context",
  keyDetails: ["badan dengan dial bundar + jarum", "piring baja lebar di atas", "tiang pendek"],
  box: [120, 150],
  materials: (t) => ({ body: t.cloth.green, steel: t.hair.grey, face: t.cloth.cream, ink: t.cloth.ink, red: t.cloth.burnt }),
  shapes: () => [
    { part: "base", role: "base", d: roundPoly([[-44, -68], [44, -68], [54, 0], [-54, 0]], 10) },
    { part: "base", role: "shade", d: "M 18 -76 L 70 -76 L 70 10 L 20 10 Z" },
    { part: "base", role: "light", d: "M -38 -58 L -44 -12", w: 5, tone: "light" },
    { part: "dial", mat: "face", role: "base", key: true, d: ell(0, -38, 26, 26) },
    { part: "dial", mat: "ink", role: "line", d: "M 0 -38 L 14 -54", w: 3.5 },
    { part: "dial", mat: "ink", role: "line", d: "M -20 -28 L -17 -30 M -14 -50 L -11 -47 M 0 -62 L 0 -58 M 14 -50 L 11 -47 M 20 -28 L 17 -30", w: 2.5 },
    { part: "stem", mat: "steel", role: "base", d: capsule(0, -66, 0, -92, 8) },
    { part: "pan", mat: "steel", role: "base", key: true, d: "M -62 -108 Q -60 -94 -34 -92 L 34 -92 Q 60 -94 62 -108 Z" },
    { part: "pan", mat: "steel", role: "shade", d: "M 10 -110 L 70 -110 L 70 -88 L 6 -88 Z" },
    { part: "pan", mat: "steel", role: "light", d: "M -54 -104 L -30 -98", w: 4, tone: "light" },
  ],
  anchors: { base: [0, 0], pan: [0, -108], dial: [0, -38] },
};

// ---- Chili heap lying on a pan: origin bottom-centre
export const CHILI: PropSpec = {
  name: "Cabai", ref: 100, refNote: "lebar tumpukan", sizeH: [0.1, 0.14], budget: "repeat",
  keyDetails: ["buah ramping melengkung", "tangkai hijau", "merah"],
  box: [110, 60],
  materials: (t) => ({ red: t.cloth.burnt, green: t.cloth.green }),
  shapes: () => {
    const pods: [number, number, number, number][] = [[-40, -8, -10, -30], [-24, -10, 6, -40], [-8, -12, 22, -34], [10, -8, 40, -26], [-30, -22, 0, -46], [0, -22, 30, -44]];
    const s: PropShape[] = [];
    pods.forEach(([x0, y0, x1, y1], i) => {
      s.push({ part: "p" + i, role: "base", d: capsule(x0, y0, x1, y1, 7) });
      s.push({ part: "p" + i, role: "shade", d: `M ${x0 + 6} ${y0 + 8} L ${x1 + 14} ${y1 + 8} L ${x1 + 14} ${y1 + 20} L ${x0 + 6} ${y0 + 20} Z` });
      s.push({ part: "s" + i, mat: "green", role: "base", d: capsule(x0, y0, x0 - 6, y0 + 4, 3.5) });
    });
    return s;
  },
  anchors: { base: [0, 0] },
};

// ---- Plastic bag (kantong plastik) with chili inside: pale bag, red goods showing, two handle ears
export const PBAG: PropSpec = {
  name: "Kantong plastik", ref: 100, refNote: "lebar kantong", sizeH: [0.16, 0.2], budget: "context",
  keyDetails: ["kantong pucat menggembung", "dua telinga pegangan diikat", "cabai merah terlihat di dalam"],
  box: [110, 140],
  materials: (t) => ({ bag: t.cloth.cream, red: t.cloth.burnt, green: t.cloth.green, knot: t.hair.grey }),
  shapes: (_m, t) => [
    { part: "ears", mat: "knot", role: "base", key: true, d: "M -14 -96 C -26 -130 -6 -140 0 -122 C 6 -140 26 -130 14 -96 Z" },
    { part: "chili", mat: "red", role: "base", d: capsule(-16, -86, 6, -104, 8) },
    { part: "chili", mat: "red", role: "base", d: capsule(4, -86, 22, -100, 8) },
    { part: "chili", mat: "green", role: "base", d: capsule(-18, -98, -24, -102, 3.5) },
    { part: "bag", role: "base", d: "M -22 -96 C -52 -92 -62 -40 -52 -10 Q -46 0 -30 0 L 30 0 Q 46 0 52 -10 C 62 -40 52 -92 22 -96 Z" },
    { part: "bag", role: "shade", d: "M 14 -104 L 70 -104 L 70 10 L 8 10 Z" },
    { part: "bag", role: "light", d: "M -40 -70 L -44 -24", w: 5, color: t.white },
    { part: "goods", mat: "red", role: "base", key: true, d: roundPoly([[-34, -50], [34, -50], [40, -10], [-40, -10]], 14) },
    { part: "goods", mat: "red", role: "shade", d: "M 8 -56 L 50 -56 L 50 0 L 4 0 Z" },
  ],
  anchors: { base: [0, 0], grip: [0, -124], belly: [0, -40] },
};

export const Steth = buildProp(STETH);
export const Can = buildProp(CAN);
export const Scale = buildProp(SCALE);
export const Chili = buildProp(CHILI);
export const PBag = buildProp(PBAG);
