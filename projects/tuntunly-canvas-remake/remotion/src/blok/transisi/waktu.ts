// waktu.ts · bagian bersama pustaka transisi: arah, progres lokal, kurva. Semua murni dari frame (atau prop `p`).
// Kontrak setiap transisi: dua adegan `a` (keluar) dan `b` (masuk) sebagai ReactNode, waktu lewat `mulai` + `durasi`
// (frame lokal Sequence) ATAU `p` (progres 0..1 dari luar), `kurva` dari toolkit/gerak/curves (pembengkok waktu),
// dan `arah` = arah konten bergerak ("kiri" = konten bergeser ke kiri, adegan baru datang dari kanan).
import type React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { CURVE, type CurveName, clamp01, lerp } from "../../toolkit/gerak/curves";
import { fr } from "../../toolkit/inti/ae-primitives/presets";

export { CURVE, clamp01, lerp, fr };
export type { CurveName };

export type Arah = "kiri" | "kanan" | "atas" | "bawah" | "kiri-atas" | "kanan-atas" | "kiri-bawah" | "kanan-bawah";
export const ARAH: Arah[] = ["kiri", "kanan", "atas", "bawah", "kiri-atas", "kanan-atas", "kiri-bawah", "kanan-bawah"];

/** Tanda sumbu (−1, 0, 1) arah gerak konten. */
export const tandaArah = (a: Arah): { x: number; y: number } => ({
  x: a.includes("kiri") ? -1 : a.includes("kanan") ? 1 : 0,
  y: a.includes("atas") ? -1 : a.includes("bawah") ? 1 : 0,
});

/** Vektor satuan arah (diagonal dinormalkan). */
export const vektorArah = (a: Arah) => {
  const t = tandaArah(a);
  const n = Math.hypot(t.x, t.y) || 1;
  return { x: t.x / n, y: t.y / n };
};

/** Geser sejauh satu frame penuh searah `a` (diagonal = ke sudut, jadi adegan benar-benar keluar frame). */
export const geserPenuh = (a: Arah, W: number, H: number) => {
  const t = tandaArah(a);
  return { x: t.x * W, y: t.y * H };
};

export const diagonal = (a: Arah) => a.includes("-");

/** Arah kardinal → arah WhipPan toolkit. */
export const keWhip = (a: Arah): "left" | "right" | "up" | "down" | null =>
  a === "kiri" ? "left" : a === "kanan" ? "right" : a === "atas" ? "up" : a === "bawah" ? "down" : null;

/** Tepi tempat gelombang dimulai (berlawanan arah gerak): konten ke kiri → mulai dari tepi kanan. */
export const tepiAsal = (a: Arah): "left" | "right" | "top" | "bottom" =>
  a === "kiri" ? "right" : a === "kanan" ? "left" : a === "atas" ? "bottom" : "top";

/** Sudut asal (0..1) untuk arah diagonal: konten ke kanan-bawah → gelombang dari kiri-atas. */
export const sudutAsal = (a: Arah) => {
  const t = tandaArah(a);
  return { x: t.x > 0 ? 0 : t.x < 0 ? 1 : 0.5, y: t.y > 0 ? 0 : t.y < 0 ? 1 : 0.5 };
};

export type Titik = { x: number; y: number };
export type Kotak = { x: number; y: number; w: number; h: number };
export const pusatKotak = (k: Kotak): Titik => ({ x: k.x + k.w / 2, y: k.y + k.h / 2 });

export type WaktuProps = {
  /** progres lokal 0..1 dari luar; bila diisi menimpa `mulai`/frame */
  p?: number;
  /** frame lokal transisi mulai (relatif Sequence) */
  mulai?: number;
  /** panjang transisi (f); bawaan per jenis, @30 fps diskalakan ke fps komposisi */
  durasi?: number;
  /** frame pengganti useCurrentFrame (pola prop `f` blok) */
  f?: number;
  /** kurva pembengkok waktu dari toolkit/gerak/curves */
  kurva?: CurveName;
};

export type TransisiProps = WaktuProps & {
  /** adegan keluar */
  a: React.ReactNode;
  /** adegan masuk */
  b: React.ReactNode;
  arah?: Arah;
};

/**
 * Waktu lokal satu transisi. lf = frame lokal (bisa < 0 atau > D), t = progres linear terjepit, e = progres berkurva.
 * k = fungsi kurva (untuk sub-fase: k(sub(lf, a, b))). eDi(x) = progres berkurva pada frame lokal x (dipakai untuk kecepatan → blur). `cur` = frame nyata (untuk
 * menggeser `from`/`at` primitif toolkit supaya frame internalnya = frame virtual transisi).
 */
export const useWaktu = (o: WaktuProps, durasi30: number, kurvaBawaan: CurveName) => {
  const cur = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const D = Math.max(1, o.durasi ?? fr(durasi30, fps));
  const lf = o.p !== undefined ? o.p * D : (o.f ?? cur) - (o.mulai ?? 0);
  const k = CURVE[o.kurva ?? kurvaBawaan];
  const eDi = (x: number) => k(clamp01(x / D));
  return { cur, fps, W, H, D, lf, t: clamp01(lf / D), e: eDi(lf), eDi, k };
};

/** Sub-progres 0..1 dari progres e pada rentang [a, b]. */
export const sub = (e: number, a: number, b: number) => clamp01((e - a) / Math.max(1e-6, b - a));

export const PENUH: React.CSSProperties = { position: "absolute", inset: 0 };

/** Potong poligon persegi frame dengan setengah bidang dot(P, v) <= c (Sutherland–Hodgman satu bidang). */
export const potongSetengahBidang = (W: number, H: number, v: Titik, c: number): Titik[] => {
  const kotak: Titik[] = [{ x: 0, y: 0 }, { x: W, y: 0 }, { x: W, y: H }, { x: 0, y: H }];
  const d = (p: Titik) => p.x * v.x + p.y * v.y - c;
  const out: Titik[] = [];
  for (let i = 0; i < kotak.length; i++) {
    const p = kotak[i], q = kotak[(i + 1) % kotak.length];
    const dp = d(p), dq = d(q);
    if (dp <= 0) out.push(p);
    if ((dp < 0 && dq > 0) || (dp > 0 && dq < 0)) {
      const s = dp / (dp - dq);
      out.push({ x: p.x + (q.x - p.x) * s, y: p.y + (q.y - p.y) * s });
    }
  }
  return out;
};

export const poligonCss = (pts: Titik[]) =>
  pts.length < 3 ? "polygon(0 0, 0 0, 0 0)" : `polygon(${pts.map((p) => `${p.x.toFixed(1)}px ${p.y.toFixed(1)}px`).join(", ")})`;

/** clip-path inset dari kotak layar. */
export const insetCss = (k: Kotak, W: number, H: number, r: number) =>
  `inset(${k.y.toFixed(1)}px ${(W - k.x - k.w).toFixed(1)}px ${(H - k.y - k.h).toFixed(1)}px ${k.x.toFixed(1)}px round ${Math.max(0, r).toFixed(1)}px)`;

export const lerpKotak = (a: Kotak, b: Kotak, p: number): Kotak => ({
  x: lerp(a.x, b.x, p), y: lerp(a.y, b.y, p), w: lerp(a.w, b.w, p), h: lerp(a.h, b.h, p),
});

/** Jarak terjauh dari titik ke sudut frame (radius iris penuh). */
export const radiusPenuh = (t: Titik, W: number, H: number) =>
  Math.max(Math.hypot(t.x, t.y), Math.hypot(W - t.x, t.y), Math.hypot(t.x, H - t.y), Math.hypot(W - t.x, H - t.y));
