// gerak.ts — helper gerak gaya Vox: objek merakit diri (spring), jatuh gravitasi, snap, orbit, path-follow, duplikasi 1->banyak.
// Semua fungsi murni dari frame (aman di-scrub dan dirender paralel). Kurva dari toolkit (curves.ts), pegas dari Remotion.
import { spring, interpolate } from "remotion";
import { CURVE, move, react, lerp, clamp01 } from "./curves";
import { KANVAS } from "./tokens";

export { CURVE, move, react, lerp, clamp01 };
const FPS = KANVAS.fps;

/** Pegas per peran (kamera-gerak.md): snappy = pil/tombol/benda kecil; default = kartu/panel; berat = teks besar/benda besar. */
export const PEGAS = {
  snappy: { damping: 14, stiffness: 220, mass: 0.6 },
  normal: { damping: 18, stiffness: 140, mass: 1 },
  berat: { damping: 26, stiffness: 110, mass: 1.3 },
  lentur: { damping: 9, stiffness: 160, mass: 0.7 }, // overshoot jelas: hanya benda yang "plop" (gerobak, tokoh), bukan teks
} as const;
export type NamaPegas = keyof typeof PEGAS;

/** 0 -> 1 (boleh lewat 1 sesuai pegas) mulai di frame `at`. */
export const pegas = (frame: number, at: number, jenis: NamaPegas = "normal") =>
  frame < at ? 0 : spring({ frame: frame - at, fps: FPS, config: PEGAS[jenis] });

/** Bagian benda merakit diri: datang dari offset (dx, dy, putar, skala) ke posisi rakit. Kembalikan transform CSS/SVG. */
export const rakit = (frame: number, at: number, dari: { dx?: number; dy?: number; rot?: number; s?: number }, jenis: NamaPegas = "lentur") => {
  const p = pegas(frame, at, jenis);
  const s0 = dari.s ?? 0;
  return {
    x: (dari.dx ?? 0) * (1 - p),
    y: (dari.dy ?? 0) * (1 - p),
    rot: (dari.rot ?? 0) * (1 - p),
    s: lerp(s0, 1, p),
    tampak: frame >= at,
  };
};

/** Jatuh gravitasi dari tinggi h (px) lalu memantul kecil 2x; mendarat di frame `at + durasi`. y negatif = di atas tanah. */
export const jatuh = (frame: number, at: number, h: number) => {
  const turun = Math.max(6, Math.round(Math.sqrt((2 * h) / 2600) * FPS)); // g ~ 2600 px/s^2
  const t = frame - at;
  if (t < 0) return { y: -h, mendarat: at + turun, tampak: false };
  if (t <= turun) { const k = t / turun; return { y: -h * (1 - k * k), mendarat: at + turun, tampak: true }; }
  // pantul: dua busur parabola makin kecil
  const p1 = Math.round(turun * 0.45), h1 = h * 0.06;
  const t2 = t - turun;
  if (t2 <= p1) { const k = (t2 / p1) * 2 - 1; return { y: -h1 * (1 - k * k), mendarat: at + turun, tampak: true }; }
  const p2 = Math.round(p1 * 0.6), h2 = h1 * 0.3, t3 = t2 - p1;
  if (t3 <= p2) { const k = (t3 / p2) * 2 - 1; return { y: -h2 * (1 - k * k), mendarat: at + turun, tampak: true }; }
  return { y: 0, mendarat: at + turun, tampak: true };
};

/** Jatuh yang MENDARAT tepat di frame `mendaratF` (dipakai saat waktu benturan = kata VO / SFX). */
export const jatuhKe = (frame: number, mendaratF: number, h: number) => {
  const turun = Math.max(6, Math.round(Math.sqrt((2 * h) / 2600) * FPS));
  return jatuh(frame, mendaratF - turun, h);
};

/** Squash saat mendarat: scaleY turun 8 % 3 f lalu kembali (dipakai bersama jatuh()). */
export const squash = (frame: number, mendarat: number) => {
  const t = frame - mendarat;
  if (t < 0 || t > 8) return { sx: 1, sy: 1 };
  const k = Math.sin((t / 8) * Math.PI) * Math.exp(-t / 5);
  return { sx: 1 + 0.08 * k, sy: 1 - 0.1 * k };
};

/** Geser satu arah dari a ke b (kurva heavy) — dipakai untuk gerobak berpindah. */
export const geser = (frame: number, at: number, durasi: number, a: number, b: number, kurva: keyof typeof CURVE = "heavy") =>
  lerp(a, b, move(frame, at, durasi, kurva));

/** Rangkaian keadaan: daftar {at, v, dur}; nilai berpindah dengan kurva heavy antar keadaan, satu arah per langkah. */
export const langkah = (frame: number, awal: number, daftar: { at: number; v: number; dur: number; kurva?: keyof typeof CURVE }[]) => {
  let v = awal;
  for (const d of daftar) v = lerp(v, d.v, move(frame, d.at, d.dur, d.kurva ?? "heavy"));
  return v;
};

/** Orbit: sudut (rad) untuk benda ke-i dari n mengelilingi pusat, berputar pelan. */
export const orbit = (frame: number, i: number, n: number, putaranPerDetik = 0.08) =>
  (i / n) * Math.PI * 2 + (frame / FPS) * putaranPerDetik * Math.PI * 2;

/** Path-follow: progres 0..1 garis yang menggambar diri (strokeDasharray=panjang, strokeDashoffset=panjang*(1-p)). */
export const gambarGaris = (frame: number, at: number, durasi: number) => move(frame, at, durasi, "reveal");

/** Duplikasi 1 -> banyak: frame muncul benda ke-i, menyebar dari asal (indeks terdekat dulu), jeda tidak rata (react). */
export const duplikasi = (i: number, asal: number, at: number) => at + react(Math.abs(i - asal), FPS, 1);

/** Idle sinus (napas): nilai -1..1 berbiji supaya tokoh tidak serempak. */
export const napas = (frame: number, seed = 0, periodeDtk = 2.6) => Math.sin(((frame / FPS) / periodeDtk) * Math.PI * 2 + seed * 1.7);

/** Guncang kecil saat benturan (C14): <= 10 px, 7 f, meluruh. */
export const guncang = (frame: number, at: number, amp = 8) => {
  const t = frame - at;
  if (t < 0 || t > 7) return 0;
  return amp * Math.sin(t * 2.4) * (1 - t / 7);
};

/** Detik -> frame (dibulatkan pada grid 30 fps). */
export const f = (detik: number) => Math.round(detik * FPS);

/** Nilai keluar (0 -> 1) dengan kurva leave, ±0,65x masuk. */
export const keluar = (frame: number, at: number, durasi: number) => move(frame, at, durasi, "leave");

export const ip = interpolate;
