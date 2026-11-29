// color.ts: derive flat shade/light tones that keep the SAME hue as the base.
// Used only by theme files. Components never call this; they read finished tones from the theme.

type HSL = { h: number; s: number; l: number };

const toRgb = (hex: string) => {
  const n = parseInt(hex.replace("#", ""), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => v / 255);
};

const toHsl = (hex: string): HSL => {
  const [r, g, b] = toRgb(hex);
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  const l = (max + min) / 2;
  if (max === min) return { h: 0, s: 0, l };
  const d = max - min;
  const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  let h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return { h: h * 60, s, l };
};

const fromHsl = ({ h, s, l }: HSL): string => {
  const k = (n: number) => (n + h / 30) % 12;
  const a = s * Math.min(l, 1 - l);
  const f = (n: number) => l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)));
  return "#" + [f(0), f(8), f(4)].map((v) => Math.round(Math.max(0, Math.min(1, v)) * 255).toString(16).padStart(2, "0")).join("");
};

/** Move lightness by `dl` (-1..1) and saturation by `ds`; hue stays fixed. */
export const shift = (hex: string, dl: number, ds = 0): string => {
  const c = toHsl(hex);
  return fromHsl({ h: c.h, s: Math.max(0, Math.min(1, c.s + ds)), l: Math.max(0, Math.min(1, c.l + dl)) });
};

/** Mix two colours (t = 0 → a, 1 → b). For tints toward the paper colour. */
export const mix = (a: string, b: string, t: number): string => {
  const A = toRgb(a), B = toRgb(b);
  return "#" + A.map((v, i) => Math.round((v + (B[i] - v) * t) * 255).toString(16).padStart(2, "0")).join("");
};

/** A flat material: base fill, one flat shadow tone, one flat light tone, one line tone for creases. */
export type Tone = { base: string; shade: string; light: string; line: string };

export const tone = (base: string, o: { shade?: number; light?: number; line?: number } = {}): Tone => ({
  base,
  shade: shift(base, -(o.shade ?? 0.1), 0.02),
  light: shift(base, o.light ?? 0.08),
  line: shift(base, -(o.line ?? 0.28), 0.05),
});

/** CIE L* (0..100) of a hex colour: perceived value. Two fills "differ in value" when |ΔL*| ≥ 10. */
export const lstar = (hex: string): number => {
  const lin = toRgb(hex).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  const Y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2];
  return Y > 216 / 24389 ? 116 * Math.cbrt(Y) - 16 : (24389 / 27) * Y;
};
/** |ΔL*| between two fills. Backdrop rule: wall vs floor, sky vs wall, figure vs ground ≥ 10. */
export const valueGap = (a: string, b: string) => Math.abs(lstar(a) - lstar(b));
