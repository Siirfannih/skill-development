// Transisi.tsx — tiga transisi gaya Vox (kamera diam; yang bergerak adalah bidang warna):
//  wipe  : medan warna solid adegan berikut menyapu dari tepi (referensi 0:14,5: oranye naik dari bawah ±5 f).
//  iris  : scale-push ke titik — satu titik/benda di adegan lama membesar sampai penuh dan menjadi latar adegan baru.
//  kolaps: match-cut morph — medan adegan lama menyusut menjadi satu bentuk (bilah/kartu) di adegan baru.
// Dipakai lewat <Adegan> di bawah: adegan baru dipotong clip-path selama masuk; adegan lama tetap dirender di bawahnya.
import React from "react";
import { AbsoluteFill } from "remotion";
import { move } from "./curves";
import { KANVAS, WAKTU } from "./tokens";

export type Masuk =
  | { jenis: "potong" }
  | { jenis: "wipe"; dari: "bawah" | "atas" | "kiri" | "kanan"; dur?: number }
  | { jenis: "iris"; x: number; y: number; r0?: number; dur?: number }
  | { jenis: "whip"; arah: 1 | -1 }; // v4: whip pan C07 (kit/Kamera WHIP), potongan di puncak kecepatan; klip tidak dipakai

export type Keluar = { jenis: "kolaps"; ke: { x: number; y: number; w: number; h: number; r?: number }; dur?: number } | { jenis: "biasa" };

/** clip-path untuk adegan yang MASUK pada frame lokal `lf` (0 = awal transisi). */
export const klipMasuk = (m: Masuk, lf: number): string | undefined => {
  if (m.jenis === "potong" || m.jenis === "whip") return undefined;
  if (m.jenis === "wipe") {
    const d = m.dur ?? WAKTU.transisi.wipe;
    const p = move(lf, 0, d, "whip");
    if (p >= 1) return undefined;
    const sisa = `${((1 - p) * 100).toFixed(3)}%`;
    return m.dari === "bawah" ? `inset(${sisa} 0 0 0)` : m.dari === "atas" ? `inset(0 0 ${sisa} 0)` : m.dari === "kiri" ? `inset(0 ${sisa} 0 0)` : `inset(0 0 0 ${sisa})`;
  }
  const d = m.dur ?? WAKTU.transisi.iris;
  const p = move(lf, 0, d, "heavy");
  if (p >= 1) return undefined;
  const rMaks = Math.hypot(Math.max(m.x, KANVAS.w - m.x), Math.max(m.y, KANVAS.h - m.y)) + 4;
  const r0 = m.r0 ?? 0;
  return `circle(${(r0 + (rMaks - r0) * p).toFixed(2)}px at ${m.x}px ${m.y}px)`;
};

/** Transform "dorong ke titik" untuk adegan LAMA selama iris: kamera seolah maju ke titik itu (skala 1 -> 1,35). */
export const dorongKe = (m: Masuk, lf: number) => {
  if (m.jenis !== "iris") return undefined;
  const p = move(lf, 0, m.dur ?? WAKTU.transisi.iris, "heavy");
  const s = 1 + 0.35 * p;
  return `translate(${m.x}px, ${m.y}px) scale(${s}) translate(${-m.x}px, ${-m.y}px)`;
};

/** clip-path untuk adegan yang KELUAR dengan kolaps; lf = frame lokal sejak kolaps mulai. */
export const klipKeluar = (k: Keluar, lf: number): string | undefined => {
  if (k.jenis !== "kolaps" || lf < 0) return undefined;
  const p = move(lf, 0, k.dur ?? WAKTU.transisi.kolaps, "heavy");
  const { x, y, w, h, r = 0 } = k.ke;
  const atas = y * p, kiri = x * p, kanan = (KANVAS.w - x - w) * p, bawah = (KANVAS.h - y - h) * p;
  return `inset(${atas.toFixed(2)}px ${kanan.toFixed(2)}px ${bawah.toFixed(2)}px ${kiri.toFixed(2)}px round ${(r * p).toFixed(2)}px)`;
};

/** Pembungkus adegan: mengatur klip masuk, klip keluar (kolaps), dan dorong (adegan lama saat adegan berikut iris). */
export const Adegan: React.FC<{
  lf: number; // frame lokal adegan ini (0 = mulai masuk)
  masuk: Masuk;
  keluar?: Keluar; lfKeluar?: number; // frame lokal kolaps (negatif = belum)
  dorong?: { m: Masuk; lf: number }; // adegan berikut masuk dengan iris: adegan ini didorong
  geser?: { dx: number; blur: number; id: string }; // whip: geser layar + blur arah horizontal (stdDeviation px)
  children: React.ReactNode;
}> = ({ lf, masuk, keluar, lfKeluar = -1, dorong, geser, children }) => {
  const klip = keluar && lfKeluar >= 0 ? klipKeluar(keluar, lfKeluar) : klipMasuk(masuk, lf);
  let tr = dorong && dorong.lf >= 0 ? dorongKe(dorong.m, dorong.lf) : undefined;
  const aktif = geser && (Math.abs(geser.dx) > 0.01 || geser.blur > 0.05);
  if (aktif) tr = `translateX(${geser.dx.toFixed(2)}px)${tr ? " " + tr : ""}`;
  const fid = aktif ? `whipblur-${geser.id}` : undefined;
  return (
    <AbsoluteFill style={{ clipPath: klip, transform: tr, overflow: "hidden" }}>
      {fid ? (
        <svg width={0} height={0} style={{ position: "absolute" }}>
          <filter id={fid} x="-10%" y="0%" width="120%" height="100%"><feGaussianBlur stdDeviation={`${geser!.blur.toFixed(2)} 0`} /></filter>
        </svg>
      ) : null}
      <AbsoluteFill style={{ filter: fid && geser!.blur > 0.05 ? `url(#${fid})` : undefined }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};
