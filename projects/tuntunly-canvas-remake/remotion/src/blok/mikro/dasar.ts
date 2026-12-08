// dasar.ts · fungsi murni bersama UI micro-animation. Semua dari toolkit (curves.ts, ae-primitives aeKeyframe), tanpa
// easing buatan sendiri; aman di-scrub dan dirender paralel.
import { move, type CurveName } from "../../toolkit/gerak/curves";
import { aeValue, overshootKeys } from "../../toolkit/inti/ae-primitives/inti/aeKeyframe";

import { tandaArah, type Arah } from "../transisi/waktu";

export type { CurveName, Arah };
/** Tanda sumbu arah gerak (kiri = −x, atas = −y); sama dengan pustaka transisi. */
export const tanda = tandaArah;

/** Progres 0 → 1 dengan overshoot (0 → 1 + lewat → 1), kunci AE overshootKeys toolkit. Overshoot UI ≤ 0,05–0,08. */
export const pantul = (f: number, mulai: number, durasi: number, lewat = 0.06) =>
  aeValue(overshootKeys(0, 1, mulai, durasi, lewat), f);

/** Denyut satu ketukan: 0 → 1 (land, `naik` f) → 0 (heavy, `turun` f). */
export const denyut = (f: number, at: number, naik = 3, turun = 8) =>
  move(f, at, naik, "land") - move(f, at + naik, turun, "heavy");

/** Angkat bertahan: naik di `di` (land), turun di `lepas` (leave, ±0,65× naik). */
export const angkat = (f: number, di: number, lepas = Infinity, naik = 8, turun = 6) =>
  move(f, di, naik, "land") - (Number.isFinite(lepas) ? move(f, lepas, turun, "leave") : 0);

/** Selubung redam 1 → 0 untuk goyang (land: turun cepat, mengendap). */
export const redam = (f: number, at: number, durasi: number) => (f < at ? 0 : 1 - move(f, at, durasi, "land"));
