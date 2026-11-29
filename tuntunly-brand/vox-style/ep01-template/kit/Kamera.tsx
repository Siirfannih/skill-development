// Kamera.tsx — kamera berlapis (v4, D-030): adegan dibangun per LAPIS (bg / mid / tokoh / fg / teks), tiap lapis punya faktor
// parallax k (0 = terkunci ke layar, 1 = dunia tokoh, > 1 = dekat lensa). Grain TIDAK lewat sini (tetap terkunci ke layar).
//
// Lintasan kamera = PCHIP (Fritsch-Carlson) per adegan atas sedikit waypoint {t, s, x, y}:
//  - monoton di antara waypoint (tanpa overshoot), kecepatan kontinu (tanpa berhenti-mulai di tiap waypoint),
//  - zoom diinterpolasi di ruang log (terasa konstan), dua waypoint bernilai sama = tahan (plateau),
//  - balik arah hanya setelah plateau dan bermotif cerita (pelajaran Soalnya Gini ep01 v3: tanpa "hit zoom" naik-turun).
// Pemetaan: titik dunia (x, y) muncul di layar pada jangkar (ax, ay) saat zoom s. Pada s = 1 dan (x, y) = (ax, ay) => identitas.
import React, { createContext, useContext } from "react";

export type Kam = { s: number; x: number; y: number; ax: number; ay: number };
export type Titik = { t: number; s: number; x: number; y: number };

/** PCHIP Fritsch-Carlson, kemiringan ujung 0 (mulai dan berhenti halus). pts urut naik menurut x. */
export const pchip = (pts: [number, number][]) => {
  const n = pts.length;
  if (n === 1) return () => pts[0][1];
  const h = pts.slice(1).map((p, i) => p[0] - pts[i][0]);
  const d = pts.slice(1).map((p, i) => (p[1] - pts[i][1]) / h[i]);
  const m: number[] = new Array(n).fill(0);
  for (let k = 1; k < n - 1; k++) {
    if (d[k - 1] * d[k] <= 0) m[k] = 0;
    else {
      const w1 = 2 * h[k] + h[k - 1], w2 = h[k] + 2 * h[k - 1];
      m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k]);
    }
  }
  return (x: number) => {
    if (x <= pts[0][0]) return pts[0][1];
    if (x >= pts[n - 1][0]) return pts[n - 1][1];
    let k = 0;
    while (x > pts[k + 1][0]) k++;
    const t = (x - pts[k][0]) / h[k], t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * pts[k][1] + (t3 - 2 * t2 + t) * h[k] * m[k] + (-2 * t3 + 3 * t2) * pts[k + 1][1] + (t3 - t2) * h[k] * m[k + 1];
  };
};

/** Jalur kamera satu adegan: waypoint dalam DETIK, jangkar layar tetap. Kembalikan fungsi detik -> Kam. */
export const jalur = (titik: Titik[], ax = 540, ay = 960) => {
  const ls = pchip(titik.map((p) => [p.t, Math.log(p.s)]));
  const lx = pchip(titik.map((p) => [p.t, p.x]));
  const ly = pchip(titik.map((p) => [p.t, p.y]));
  return (dtk: number): Kam => ({ s: Math.exp(ls(dtk)), x: lx(dtk), y: ly(dtk), ax, ay });
};

export const KAM_DIAM: Kam = { s: 1, x: 540, y: 960, ax: 540, ay: 960 };

/** Parameter lapis k: zoom s^k, titik fokus bergeser k bagian dari jangkar menuju fokus kamera. */
export const lapis = (c: Kam, k: number) => {
  const sc = Math.pow(c.s, k);
  const fx = c.ax + (c.x - c.ax) * k, fy = c.ay + (c.y - c.ay) * k;
  return { sc, fx, fy };
};
/** transform SVG untuk lapis k. */
export const tfLapis = (c: Kam, k: number) => {
  const { sc, fx, fy } = lapis(c, k);
  return `translate(${c.ax} ${c.ay}) scale(${sc}) translate(${-fx} ${-fy})`;
};
/** transform CSS (HTML) untuk lapis k (dipakai lapis teks). */
export const cssLapis = (c: Kam, k: number) => {
  const { sc, fx, fy } = lapis(c, k);
  return `translate(${c.ax}px, ${c.ay}px) scale(${sc}) translate(${-fx}px, ${-fy}px)`;
};
/** titik dunia lapis k -> layar. */
export const keLayar = (c: Kam, k: number, x: number, y: number) => {
  const { sc, fx, fy } = lapis(c, k);
  return { x: c.ax + (x - fx) * sc, y: c.ay + (y - fy) * sc };
};

/* ---------- komponen ---------- */
const Ctx = createContext<Kam>(KAM_DIAM);
export const useKamera = () => useContext(Ctx);

/** Panggung = satu <svg> 1080x1920 dengan kamera; isi = <Lapis k=…>. */
export const Panggung: React.FC<{ kam: Kam; children: React.ReactNode }> = ({ kam, children }) => (
  <Ctx.Provider value={kam}>
    <svg width={1080} height={1920} style={{ position: "absolute" }}>{children}</svg>
  </Ctx.Provider>
);

/** Satu lapis kedalaman. k: bg jauh 0,3-0,6 · mid 0,8-0,95 · tokoh 1 · fg dekat lensa 1,2-1,4. */
export const Lapis: React.FC<{ k: number; children: React.ReactNode }> = ({ k, children }) => {
  const c = useKamera();
  return <g transform={tfLapis(c, k)}>{children}</g>;
};

/** Faktor lapis baku (dipakai ulang tiap episode). */
export const K = { langit: 0, jauh: 0.45, mid: 0.85, tokoh: 1, dekat: 1.3, teks: 0.15 } as const;

/* ---------- whip (C07) antar adegan ---------- */
/** Whip pan: adegan lama dan baru bersebelahan pada satu pita (lebar 1080); pita digeser satu kali 1080 px.
 *  Percepatan 7 f (ease-in kubik) -> potongan di puncak kecepatan -> pendaratan 11 f (ease-out, tanpa overshoot);
 *  kecepatan kontinu di potongan. Blur arah horizontal sebanding kecepatan (puncak 2-4 f di sekitar potongan).
 *  lf = frame relatif ke potongan (0 = frame pertama adegan baru). arah 1 = isi bergerak ke kiri (maju). */
export const WHIP = { sebelum: 7, sesudah: 11, blurMaks: 28 } as const;
const PW = 3 * WHIP.sesudah / WHIP.sebelum; // pangkat sisi pendaratan supaya kecepatan sama di potongan
const pWhip = (t: number) => {
  if (t <= -WHIP.sebelum) return 0;
  if (t >= WHIP.sesudah) return 1;
  if (t < 0) return 0.5 * Math.pow((t + WHIP.sebelum) / WHIP.sebelum, 3); // motion-ok: kurva whip dua sisi dengan kecepatan sama di potongan (C07), tidak ada padanan di curves.ts
  return 0.5 + 0.5 * (1 - Math.pow(1 - t / WHIP.sesudah, PW)); // motion-ok: sisi pendaratan whip (pangkat PW menyamakan kecepatan di potongan)
};
export const whipPan = (lf: number, arah: 1 | -1 = 1) => {
  const p = pWhip(lf);
  const v = Math.abs(pWhip(lf + 0.5) - pWhip(lf - 0.5));
  const vMaks = 1.5 / WHIP.sebelum;
  return { lama: -arah * 1080 * p, baru: arah * 1080 * (1 - p), blur: WHIP.blurMaks * Math.min(1, v / vMaks) };
};

/* ---------- metrik (dipakai alat/metrik-kamera) ---------- */
/** Hitung balik arah (ekstrem lokal) sebuah besaran di [a, b] detik dengan ambang eps per langkah 1/30 dtk.
 *  Kembalikan daftar {t, dari, ke, v, tahan}: tahan = besaran diam ≥ 0,25 dtk tepat sebelum balik (plateau). */
export const balikArah = (f: (t: number) => number, a: number, b: number, eps: number) => {
  const dt = 1 / 30;
  let prev = f(a), dir = 0, diamSejak = a;
  const ev: { t: number; dari: string; ke: string; v: number; tahan: number }[] = [];
  for (let t = a + dt; t <= b + 1e-9; t += dt) {
    const v = f(t), d = v - prev;
    if (Math.abs(d) > eps) {
      const nd = d > 0 ? 1 : -1;
      if (dir !== 0 && nd !== dir) ev.push({ t: +(t - dt).toFixed(2), dari: dir > 0 ? "naik" : "turun", ke: nd > 0 ? "naik" : "turun", v: +prev.toFixed(3), tahan: +(t - dt - diamSejak).toFixed(2) });
      dir = nd; diamSejak = t;
    }
    prev = v;
  }
  return ev;
};
/** Overshoot: nilai keluar dari rentang [min, max] waypoint di segmen mana pun (PCHIP seharusnya 0). */
export const overshoot = (titik: Titik[], kam: (t: number) => Kam) => {
  let n = 0;
  for (let i = 0; i < titik.length - 1; i++) {
    const A = titik[i], B = titik[i + 1];
    for (let t = A.t; t <= B.t; t += 1 / 30) {
      const c = kam(t);
      const cek = (v: number, p: number, q: number) => v < Math.min(p, q) - 1e-6 || v > Math.max(p, q) + 1e-6;
      if (cek(c.s, A.s, B.s) || cek(c.x, A.x, B.x) || cek(c.y, A.y, B.y)) n++;
    }
  }
  return n;
};
