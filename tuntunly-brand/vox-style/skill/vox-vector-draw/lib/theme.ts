// theme.ts: the role-based palette every component reads. Swap the theme, not the components.
import React from "react";
import type { Tone } from "./color";
import { tuntunly } from "./themes/tuntunly";

export type SkinName = "light" | "tan" | "brown" | "deep";
export type HairColor = "black" | "brown" | "ginger" | "grey";
export type ClothName = "blue" | "sky" | "yellow" | "orange" | "burnt" | "pink" | "green" | "forest" | "cream" | "sand" | "ink";

export type Theme = {
  paper: string;      // background field
  paperShade: string; // contact shadow on paper
  ink: string;        // the one dark used for detail lines, eyes, screens' bezels
  dark: string;       // deepest dark (screens)
  white: string;      // warm white (paper of books, highlights on dark)
  skin: Record<SkinName, Tone>;
  hair: Record<HairColor, Tone>;
  cloth: Record<ClothName, Tone>;
  accent: Record<AccentName, string>;
  tint: Record<AccentName, string>; // accent mixed toward paper: large pale fills (light pools, chart areas). Solid, never opacity.
  scene?: SceneRoles; // backdrop roles (sky, wall, floor, window trim, light). Optional: themes without it fall back to tuntunly's.
};

/** One lighting set for backdrops. Rule: wall and floor differ by ≥ 10 L* (valueGap), sky and wall too. */
export type SceneSet = {
  sky: string;        // outdoor sky / what a window shows
  wall: string;       // back wall or building facade
  wallShade: string;  // flat shadow on the wall (corner, under shelves)
  floor: string;      // floor or street, always a different value from the wall
  floorShade: string; // contact shadows / far edge band on the floor
  trim: Tone;         // window frames, skirting, sills: a filled material, never an ink outline
  glow: [string, string]; // light pool on the wall: outer step, inner step (solid, never opacity)
  light: string;      // lamp cone / sunbeam shape
  horizon?: [string, string]; // r8, optional: low sky bands for a morning/evening window (upper, lower step). Window `dawn`.
};
export type SceneRoles = { day: SceneSet; night: SceneSet; sun: Tone; moon: Tone; star: string };
export type SceneMode = "day" | "night";
export type AccentName = "yellow" | "orange" | "pink" | "green" | "blue" | "burnt" | "forest";

const Ctx = React.createContext<Theme>(tuntunly);
export const VoxTheme: React.FC<{ theme: Theme; children: React.ReactNode }> = ({ theme, children }) =>
  React.createElement(Ctx.Provider, { value: theme }, children);
export const useTheme = () => React.useContext(Ctx);
/** Backdrop roles of the active theme (falls back to the tuntunly roles when a theme has none). */
export const useScene = (): SceneRoles => { const t = useTheme(); return t.scene ?? tuntunly.scene!; };
