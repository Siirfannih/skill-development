// themes/tuntunly.ts: the ONLY file in lib/ allowed to contain hex values.
// Brand values: ~/work/tuntunly-launch/referensi/brand/BRAND.md, same names as projects/tuntunly-vox/kit/tokens.ts
// (MEREK + TURUNAN). Everything else is derived from those with shift()/mix(), hue kept.
import { mix, shift, tone } from "../color";
import type { Theme } from "../theme";

export const MEREK = {
  krem: "#EAE6E0", tinta: "#282427", teksTerang: "#FBF8E0", gelap: "#0F1110",
  kuning: "#FBE246", oranye: "#F1A748", pink: "#DE7DBA", hijau: "#0CCE4E", biru: "#2536A3",
} as const;

export const TURUNAN = {
  bakar: "#B9471C", hijauTua: "#0F4A2E", pasir: "#E9C48F", pinkTua: "#B8528F",
  kremGelap: "#D6D0C7", kulit: "#C98E66", kulit2: "#8F5B3C",
} as const;

const M = MEREK, T = TURUNAN;

export const tuntunly: Theme = {
  paper: M.krem,
  paperShade: T.kremGelap,
  ink: M.tinta,
  dark: M.gelap,
  white: M.teksTerang,
  skin: {
    light: tone(shift(T.kulit, 0.12, -0.05), { shade: 0.07, line: 0.22 }),
    tan: tone(T.kulit, { shade: 0.07, line: 0.22 }),
    brown: tone(shift(T.kulit2, 0.05), { shade: 0.06, line: 0.18 }),
    deep: tone(shift(T.kulit2, -0.1), { shade: 0.05, line: 0.12 }),
  },
  hair: {
    black: tone(M.tinta, { shade: -0.06, light: 0.1, line: -0.12 }),
    brown: tone(shift(T.kulit2, -0.14), { shade: 0.06 }),
    ginger: tone(shift(M.oranye, -0.12, -0.1), { shade: 0.08 }),
    grey: tone(mix(M.tinta, M.krem, 0.62), { shade: 0.08 }),
  },
  cloth: {
    blue: tone(M.biru, { shade: 0.08, light: 0.12, line: 0.16 }),
    sky: tone(mix(M.biru, M.krem, 0.55), { shade: 0.08 }),
    yellow: tone(M.kuning, { shade: 0.12, line: 0.35 }),
    orange: tone(M.oranye, { shade: 0.1 }),
    burnt: tone(T.bakar, { shade: 0.08, line: 0.2 }),
    pink: tone(M.pink, { shade: 0.1 }),
    green: tone(shift(M.hijau, -0.1, -0.3), { shade: 0.08, line: 0.22 }),
    forest: tone(T.hijauTua, { shade: 0.05, light: 0.08, line: -0.12 }),
    cream: tone(M.teksTerang, { shade: 0.08, line: 0.4 }),
    sand: tone(T.pasir, { shade: 0.09 }),
    ink: tone(M.tinta, { shade: 0.04, light: 0.08, line: -0.14 }),
  },
  accent: {
    yellow: M.kuning, orange: M.oranye, pink: M.pink, green: M.hijau, blue: M.biru, burnt: T.bakar, forest: T.hijauTua,
  },
  tint: {
    yellow: mix(M.kuning, M.krem, 0.55), orange: mix(M.oranye, M.krem, 0.6), pink: mix(M.pink, M.krem, 0.6),
    green: mix(M.hijau, M.krem, 0.65), blue: mix(M.biru, M.krem, 0.7), burnt: mix(T.bakar, M.krem, 0.65), forest: mix(T.hijauTua, M.krem, 0.7),
  },
  // Backdrops. Night = the brand blue stepped down in value (wall) and further down (floor, sky outside);
  // day = paper wall / pale brand-blue sky / sand street. Light = the brand yellow mixed into the surface it falls on.
  scene: (() => {
    const nWall = shift(M.biru, -0.05, -0.12), nFloor = mix(M.biru, M.gelap, 0.62), nSky = mix(M.biru, M.gelap, 0.78);
    // day sky (r8): the brand blue alone mixes to a lilac grey toward the paper (read as dusk, not morning); a third of
    // the brand green moves it to a clear daylight blue, saturation lifted back after the paper mix.
    const dWall = M.krem, dSky = shift(mix(mix(M.biru, M.hijau, 0.3), M.krem, 0.55), 0.05, 0.32), dFloor = shift(T.pasir, -0.14, -0.2);
    return {
      day: {
        sky: dSky, wall: dWall, wallShade: T.kremGelap, floor: dFloor, floorShade: shift(dFloor, -0.08),
        trim: tone(shift(T.pasir, -0.02), { shade: 0.1, light: 0.08 }),
        glow: [mix(M.krem, M.kuning, 0.22), mix(M.krem, M.kuning, 0.45)], light: mix(M.kuning, M.krem, 0.55),
        horizon: [mix(M.kuning, M.krem, 0.55), mix(M.oranye, M.krem, 0.45)],
      },
      night: {
        sky: nSky, wall: nWall, wallShade: shift(nWall, -0.06), floor: nFloor, floorShade: shift(nFloor, -0.05),
        trim: tone(mix(M.biru, M.krem, 0.42), { shade: 0.1, light: 0.08 }),
        glow: [mix(nWall, M.krem, 0.14), mix(nWall, M.krem, 0.28)], light: mix(M.kuning, M.krem, 0.35),
      },
      sun: tone(M.kuning, { shade: 0.1, light: 0.12 }),
      moon: tone(M.teksTerang, { shade: 0.1 }),
      star: M.teksTerang,
    };
  })(),
};
