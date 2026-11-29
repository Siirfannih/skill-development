// mood.tsx (r11): weather/time-of-day presets that change sky, backdrop, background saturation and weather TOGETHER,
// so a scene cannot say "rain" with a clear blue sky. Every background colour goes through bgTone()/bgColor(): pushed
// toward the mood's haze and desaturated, so the backdrop always sits below the hero in chroma and contrast.
// Colours are derived from the theme (scene roles + cloth tones); no hex here.
import React from "react";
import { useTheme, useScene, type ClothName, type Theme, type SceneRoles } from "./theme";
import { mix, shift, type Tone } from "./color";

export type MoodName = "day" | "dusk" | "night" | "rain" | "indoor" | "indoorNight";
export type Mood = {
  name: MoodName;
  outdoor: boolean;
  /** sky outside (outdoor) or what a window shows (indoor) */
  sky: string;
  /** back wall (indoor) — outdoor: the colour far planes fade into */
  wall: string; wallShade: string;
  floor: string; floorShade: string;
  /** every background colour is mixed this far toward `haze` (0..1) and loses `desat` saturation */
  haze: string; mute: [number, number, number]; desat: number;
  trim: Tone;
  weather?: "rain";
  /** rain drop / puddle / cloud colours (rain only) */
  drop: string; puddle: string; cloud: string;
  /** sun / moon in the sky (outdoor) */
  light?: "sun" | "lowSun" | "moon";
  /** backing disc behind the hero (Vox reference: a big flat circle behind the subject) */
  backing: string;
};

/** Build a mood from the active theme. Rules baked in: rain = grey sky, darker wet ground, no sun;
 *  dusk = warm low sky; night = the theme's night set; indoor = the day/night wall + floor. */
export const moodOf = (t: Theme, name: MoodName, S: SceneRoles): Mood => {
  const d = S.day, n = S.night, ink = t.cloth.ink.light, paper = t.paper;
  const base = {
    name, drop: mix(d.sky, paper, 0.5), puddle: mix(d.sky, paper, 0.3), cloud: mix(d.sky, paper, 0.6),
    backing: mix(t.cloth.yellow.base, d.wall, 0.55),
  };
  switch (name) {
    case "rain": {
      const sky = shift(mix(d.sky, ink, 0.32), 0.02, -0.28);
      const floor = shift(d.floor, -0.16, -0.18);
      return {
        ...base, outdoor: true, sky, wall: sky, wallShade: shift(sky, -0.06), floor, floorShade: shift(floor, -0.07),
        haze: sky, mute: [0.2, 0.42, 0.62], desat: 0.32, trim: tone2(shift(d.trim.base, -0.08, -0.2)),
        weather: "rain", drop: mix(sky, paper, 0.55), puddle: mix(sky, paper, 0.22), cloud: shift(sky, -0.07, -0.05),
        backing: shift(sky, 0.06),
      };
    }
    case "dusk": {
      const sky = shift(mix(t.cloth.orange.base, paper, 0.58), 0, -0.25);
      return {
        ...base, outdoor: true, sky, wall: sky, wallShade: shift(sky, -0.06), floor: shift(d.floor, -0.1), floorShade: shift(d.floor, -0.18),
        haze: mix(sky, t.cloth.pink.base, 0.2), mute: [0.15, 0.4, 0.6], desat: 0.2, trim: d.trim, light: "lowSun", backing: shift(sky, 0.08),
      };
    }
    case "night":
      return {
        ...base, outdoor: true, sky: n.sky, wall: n.wall, wallShade: n.wallShade, floor: n.floor, floorShade: n.floorShade,
        haze: n.sky, mute: [0.3, 0.5, 0.68], desat: 0.25, trim: n.trim, light: "moon", backing: n.wall,
      };
    case "indoor":
      return {
        ...base, outdoor: false, sky: d.sky, wall: d.wall, wallShade: d.wallShade, floor: d.floor, floorShade: d.floorShade,
        haze: d.wall, mute: [0.12, 0.35, 0.55], desat: 0.18, trim: d.trim,
      };
    case "indoorNight":
      return {
        ...base, outdoor: false, sky: n.sky, wall: n.wall, wallShade: n.wallShade, floor: n.floor, floorShade: n.floorShade,
        haze: n.wall, mute: [0.2, 0.42, 0.6], desat: 0.2, trim: n.trim, backing: shift(n.wall, 0.08),
      };
    default:
      return {
        ...base, outdoor: true, sky: shift(d.sky, 0.03, -0.14), wall: d.sky, wallShade: d.wallShade, floor: d.floor, floorShade: d.floorShade,
        haze: shift(d.sky, 0.04, -0.2), mute: [0.1, 0.38, 0.62], desat: 0.16, trim: d.trim,
      };
  }
};
const tone2 = (b: string): Tone => ({ base: b, shade: shift(b, -0.1), light: shift(b, 0.08), line: shift(b, -0.25) });

const Ctx = React.createContext<MoodName | null>(null);
/** Wrap a scene (Shot does it for you): every bgTone/bgColor and every depth-faded outdoor part follows this mood. */
export const MoodProvider: React.FC<{ mood: MoodName; children: React.ReactNode }> = ({ mood, children }) =>
  React.createElement(Ctx.Provider, { value: mood }, children);
/** The active mood (null outside a MoodProvider: callers fall back to the plain day look). */
export const useMoodName = () => React.useContext(Ctx);
export const useMood = (): Mood => { const t = useTheme(), sc = useScene(), n = useMoodName(); return moodOf(t, n ?? "day", sc); };

/** depth 0 = props on the ground next to the hero (lightly muted), 1 = middle plane, 2 = far plane. */
export type Plane = 0 | 1 | 2;
export const bgColor = (m: Mood, c: string, d: Plane = 1) => mix(shift(c, 0, -m.desat * (0.6 + 0.2 * d)), m.haze, m.mute[d]);
export const bgTone = (m: Mood, t: Tone, d: Plane = 1): Tone => ({
  base: bgColor(m, t.base, d), light: bgColor(m, t.light, d),
  shade: bgColor(m, mix(t.shade, t.base, d === 2 ? 0.5 : 0.2), d), line: bgColor(m, mix(t.line, t.base, 0.3 * d), d),
});
export const useBgTone = (name: ClothName, d: Plane = 1) => { const t = useTheme(); return bgTone(useMood(), t.cloth[name], d); };

// ---------------------------------------------------------------- sky + ground + weather
/** Sky (outdoor) or wall (indoor) down to `ground`, floor below, plus the mood's sky light and clouds.
 *  The caption zone (0–`calm`) stays one flat value: no sun/moon/cloud is drawn inside it. */
export const MoodBackdrop: React.FC<{ w: number; h: number; ground: number; calm?: number }> = ({ w, h, ground, calm = 380 }) => {
  const m = useMood(), sc = useScene();
  return (
    <g data-vox-mood={m.name}>
      <rect width={w} height={ground} fill={m.outdoor ? m.sky : m.wall} />
      <rect y={ground} width={w} height={Math.max(0, h - ground)} fill={m.floor} />
      {m.outdoor
        ? <rect y={ground} width={w} height={16} fill={m.floorShade} />
        : <g><rect y={ground - 30} width={w} height={30} fill={m.trim.base} /><rect y={ground - 9} width={w} height={9} fill={m.trim.shade} /></g>}
      {m.weather === "rain" ? <Clouds w={w} y={calm + 40} color={m.cloud} /> : null}
      {m.light === "moon" ? <circle cx={w * 0.8} cy={calm + 120} r={44} fill={sc.moon.base} /> : null}
      {m.light === "lowSun" ? <g><circle cx={w * 0.78} cy={ground - 60} r={150} fill={mix(m.sky, sc.sun.base, 0.35)} /><circle cx={w * 0.78} cy={ground - 60} r={96} fill={mix(m.sky, sc.sun.base, 0.75)} /></g> : null}
    </g>
  );
};

/** Low flat cloud bank (rain): three overlapping rounded lobes per cloud, one value darker than the sky. */
const Clouds: React.FC<{ w: number; y: number; color: string }> = ({ w, y, color }) => (
  <g>
    {[[0.12, 0, 1], [0.62, 70, 1.25], [1.02, 10, 0.9]].map(([u, dy, k], i) => {
      const cx = w * u, cy = y + dy, r = 70 * k;
      return (
        <g key={i}>
          <circle cx={cx - r * 1.1} cy={cy + r * 0.25} r={r * 0.8} fill={color} />
          <circle cx={cx} cy={cy} r={r} fill={color} />
          <circle cx={cx + r * 1.15} cy={cy + r * 0.2} r={r * 0.85} fill={color} />
          <rect x={cx - r * 1.9} y={cy + r * 0.2} width={r * 3.9} height={r * 0.85} rx={r * 0.42} fill={color} />
        </g>
      );
    })}
  </g>
);

/** Rain: short slanted strokes in the pale drop colour (never a saturated blue), two lengths, seeded (no flicker).
 *  `avoid` = boxes kept clear (the hero's face, the hero prop). Drawn behind the hero; `front` draws a sparser layer. */
export const Rain: React.FC<{ w: number; y0: number; y1: number; avoid?: [number, number, number, number][]; count?: number; seed?: number; front?: boolean }> = ({ w, y0, y1, avoid = [], count = 90, seed = 11, front }) => {
  const m = useMood();
  let s = seed;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const out: React.ReactNode[] = [];
  for (let i = 0; i < count; i++) {
    const x = rnd() * (w + 80), y = y0 + rnd() * (y1 - y0), long = rnd() > 0.5;
    if (avoid.some(([a, b, c, d]) => x > a - 20 && x < c + 20 && y > b - 60 && y < d)) continue;
    const L = long ? 64 : 40;
    out.push(<path key={i} d={`M ${x} ${y} l ${-L * 0.3} ${L}`} stroke={m.drop} strokeWidth={front ? 5 : 3.6} strokeLinecap="round" />);
  }
  return <g data-vox-weather="rain">{out}</g>;
};

/** Puddle on wet ground: flat ellipse in the puddle colour + one pale reflection stroke + 2 ripple arcs. */
export const Puddle: React.FC<{ x: number; y: number; w: number }> = ({ x, y, w }) => {
  const m = useMood();
  return (
    <g>
      <ellipse cx={x} cy={y} rx={w / 2} ry={w * 0.07} fill={m.puddle} />
      <path d={`M ${x - w * 0.28} ${y - w * 0.015} L ${x - w * 0.05} ${y - w * 0.015}`} stroke={m.drop} strokeWidth={5} strokeLinecap="round" />
      <ellipse cx={x + w * 0.18} cy={y + w * 0.01} rx={w * 0.08} ry={w * 0.018} fill="none" stroke={m.drop} strokeWidth={3} />
    </g>
  );
};
