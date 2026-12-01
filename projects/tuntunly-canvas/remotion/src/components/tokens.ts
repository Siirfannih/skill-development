import type { BuddyRole } from './TuntunlyBuddy';

export const COLORS = {
  paper: '#F9F7F3',
  surface: '#FFFFFF',
  surfaceSunk: '#F2EFEA',
  line: '#E7E4DE',
  lineStrong: '#D6D2CA',
  ink: '#141414',
  ink2: '#5C5A63',
  ink3: '#8A8892',
  accent: '#7B5CE1',
  accentInk: '#6A4BD0',
  tint: '#ECE6FF',
  spark: '#FFDA4E',
  success: '#237A55',
  warning: '#9A6408',
  danger: '#C2362B',
  redSoft: '#FCA5A5',
  darkVoid: '#07060B',
  darkDeep: '#1C1338',
  darkPurple: '#5838B0',
  lavenderSoft: '#D4C5F9',
  lavenderText: '#C4B3FA',
  claudeCream: '#FAF9F5',
  claudeAccent: '#D97757',
} as const;

/** Strictly LINEAR gradients extracted from addxstudio.mp4 and adapted to Tuntunly Purple & Failure Crimson (ZERO radial gradients). */
export const GRADIENTS = {
  darkLinearBottom:
    'linear-gradient(180deg in oklab, #07060B 0%, #090710 38%, #1C1338 68%, #3B2575 88%, #5838B0 100%)',
  darkLinearTop:
    'linear-gradient(0deg in oklab, #07060B 0%, #090710 38%, #1C1338 68%, #3B2575 88%, #5838B0 100%)',
  darkRedBottom:
    'linear-gradient(180deg in oklab, #0B0506 0%, #14070A 38%, #450A14 70%, #881320 88%, #C81E2E 100%)',
  lightLinearBottom:
    'linear-gradient(180deg in oklab, #F9F7F3 0%, #F9F7F3 48%, #F1ECFC 74%, #E3D9FB 90%, #D4C5F9 100%)',
  lightLinearTop:
    'linear-gradient(0deg in oklab, #F9F7F3 0%, #F9F7F3 48%, #F1ECFC 74%, #E3D9FB 90%, #D4C5F9 100%)',
  cloudSky:
    'linear-gradient(180deg in oklab, #68BEFA 0%, #86CEFC 55%, #BCE6FF 100%)',
} as const;

export const buddyColors: Record<BuddyRole, string> = {
  plan: '#7B5CE1',
  research: '#7EBB3C',
  build: '#E85D2A',
  review: '#141414',
};

export const CANVAS = {
  width: 1920,
  height: 1080,
  fps: 30,
  totalFrames: 2130,
  v2TotalFrames: 2085, // R8b: VO v5 67,68 s mulai f24 + ekor
} as const;

export const SAFE_FRAME = {
  xMin: 165,
  xMax: 1755,
  yMin: 140,
  yMax: 935,
  width: 1590,
  height: 795,
} as const;

export const SHADOWS = {
  shadow1: '0 1px 2px rgba(20, 20, 20, 0.06), 0 0 0 1px rgba(20, 20, 20, 0.05)',
  shadow2: '0 8px 24px -8px rgba(20, 20, 20, 0.14), 0 0 0 1px rgba(20, 20, 20, 0.06)',
  darkCard: '0 16px 40px -12px rgba(7, 6, 11, 0.55), 0 0 0 1px rgba(196, 179, 250, 0.16)',
} as const;

export const FONTS = {
  // R8: huruf ala Grokbot (Inter, OFL) untuk semua teks; Geist hanya untuk "Every strong idea" (FONTS.hero)
  sans: "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
  hero: "'Geist', -apple-system, BlinkMacSystemFont, sans-serif",
  whimsical: "'Londrina Solid', 'Geist', sans-serif",
  mono: "'JetBrains Mono', ui-monospace, SFMono-Regular, monospace",
} as const;

export const RADII = {
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  pill: 9999,
} as const;

export const TOKENS = {
  colors: COLORS,
  gradients: GRADIENTS,
  buddyColors,
  canvas: CANVAS,
  safeFrame: SAFE_FRAME,
  shadows: SHADOWS,
  fonts: FONTS,
  radii: RADII,
} as const;
