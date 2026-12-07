// SpeedGraphEase.ts — kurva Speed Graph bernama untuk gerak "onset tajam + ekor panjang" (AE Graph Editor).
// Melengkapi `CURVE` (toolkit/gerak/curves.ts) tanpa mengubahnya: `CURVE_V2 = { ...CURVE, snappyOut, inOutStrong }`.
// Semua fungsi murni dari frame, aman di-scrub dan dirender paralel.
//
// DEFAULT, bukan aturan: dua kurva di bawah adalah titik awal; proyek boleh memakai kurva lain atau `bezierKustom`.
import { Easing, interpolate } from "remotion";
import { CURVE, type CurveName } from "../../curves";

/** Kurva Speed Graph. snappyOut: nyaris seluruh jarak di awal, ekor panjang. inOutStrong: mulai dan mendarat sama tegas. */
export const SPEED_GRAPH = {
  snappyOut: Easing.bezier(0.16, 1, 0.3, 1),
  inOutStrong: Easing.bezier(0.76, 0, 0.24, 1),
} as const;
export type SpeedGraphName = keyof typeof SPEED_GRAPH;

/** Titik kendali bezier mentah (x1,y1,x2,y2), untuk dokumentasi dan uji. */
export const SPEED_GRAPH_BEZIER: Record<SpeedGraphName, readonly [number, number, number, number]> = {
  snappyOut: [0.16, 1, 0.3, 1],
  inOutStrong: [0.76, 0, 0.24, 1],
};

/** Gabungan kurva lama (`CURVE`) dan dua kurva v2. Kunci lama tidak berubah. */
export const CURVE_V2 = { ...CURVE, ...SPEED_GRAPH } as const;
export type CurveNameV2 = CurveName | SpeedGraphName;

/** Kurva bernama dari gabungan; nama tak dikenal jatuh ke `snappyOut`. */
export const kurvaV2 = (nama: CurveNameV2) => CURVE_V2[nama] ?? SPEED_GRAPH.snappyOut;

/** Bezier kustom (x1,y1,x2,y2) untuk kurva yang tidak diberi nama. */
export const bezierKustom = (x1: number, y1: number, x2: number, y2: number) => Easing.bezier(x1, y1, x2, y2);

/** Nilai 0→1 pada `frame` untuk gerak yang mulai di `start` sepanjang `frames`, dengan kurva v2 bernama. */
export const speedMove = (frame: number, start: number, frames: number, nama: CurveNameV2 = "snappyOut") =>
  interpolate(frame, [start, start + Math.max(1, frames)], [0, 1], {
    easing: kurvaV2(nama), extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });

/** Interpolasi a→b dengan kurva v2. */
export const speedLerp = (frame: number, start: number, frames: number, a: number, b: number, nama: CurveNameV2 = "snappyOut") =>
  a + (b - a) * speedMove(frame, start, frames, nama);

/** Kecepatan sesaat (unit 0..1 per frame) dari `speedMove`, diferensi tengah ±0,5 f. */
export const speedVelocity = (frame: number, start: number, frames: number, nama: CurveNameV2 = "snappyOut") =>
  speedMove(frame + 0.5, start, frames, nama) - speedMove(frame - 0.5, start, frames, nama);
