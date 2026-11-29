// USANG sejak v2 (D-013): benda ep01 kini dari kit/Benda.tsx (resep pustaka vox-vector-draw). Tidak diimpor lagi; disimpan untuk membaca ulang v1.
// benda.tsx — benda dunia ep01 (vektor datar tanpa outline). Titik asal = tengah alas di tanah.
import React from "react";
import { MEREK, TURUNAN } from "../../../kit/tokens";

export type WarnaPenjual = "pink" | "hijau";
export const WARNA_PENJUAL: Record<WarnaPenjual, { utama: string; gelap: string }> = {
  pink: { utama: MEREK.pink, gelap: TURUNAN.pinkTua },
  hijau: { utama: MEREK.hijau, gelap: TURUNAN.hijauGelap },
};

/** Gerobak es berpayung. lebar = lebar badan (px). payung 0..1 (kanopi membuka), roda = derajat putaran. */
export const Gerobak: React.FC<{ x: number; y: number; lebar?: number; warna: WarnaPenjual; payung?: number; roda?: number; sx?: number; sy?: number; tampak?: { roda?: number; badan?: number; tiang?: number } }> = ({
  x, y, lebar = 150, warna, payung = 1, roda = 0, sx = 1, sy = 1, tampak,
}) => {
  const s = lebar / 150;
  const w = WARNA_PENJUAL[warna];
  const sRoda = tampak?.roda ?? 1, sBadan = tampak?.badan ?? 1, sTiang = tampak?.tiang ?? 1;
  const Roda = ({ cx }: { cx: number }) => (
    <g transform={`translate(${cx} -17) scale(${sRoda}) rotate(${roda})`}>
      <circle r={17} fill={MEREK.tinta} />
      <circle r={6} fill={MEREK.krem} />
      <rect x={-1.5} y={-15} width={3} height={30} fill={MEREK.krem} opacity={0.5} />
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${s * sx} ${s * sy})`}>
      {/* tiang + kanopi */}
      <g transform={`scale(1 ${sTiang})`}>
        <rect x={-3.5} y={-212} width={7} height={120} fill={MEREK.tinta} />
      </g>
      <g transform={`translate(0 -206) scale(${payung} ${0.6 + 0.4 * payung})`} opacity={payung > 0.02 ? 1 : 0}>
        <path d="M -96 4 Q -90 -52 0 -60 Q 90 -52 96 4 Z" fill={w.utama} />
        <path d="M -32 4 Q -28 -46 0 -60 Q 28 -46 32 4 Z" fill={MEREK.teksTerang} />
        <path d="M -96 4 Q -64 16 -32 4 Q 0 16 32 4 Q 64 16 96 4 Z" fill={w.gelap} />
      </g>
      {/* badan */}
      <g transform={`translate(0 -30) scale(${sBadan}) translate(0 30)`}>
        <rect x={-75} y={-98} width={150} height={66} rx={10} fill={w.utama} />
        <rect x={-75} y={-104} width={150} height={14} rx={7} fill={w.gelap} />
        <rect x={-48} y={-80} width={96} height={22} rx={11} fill={MEREK.teksTerang} />
        <rect x={-68} y={-34} width={136} height={6} fill={MEREK.tinta} />
      </g>
      <Roda cx={-46} />
      <Roda cx={46} />
    </g>
  );
};

/** Toko minimarket generik (tampak depan): dinding, kanopi belang warna penjual, pintu kaca. Tanpa logo/nama merek asli. */
export const Toko: React.FC<{ x: number; y: number; lebar?: number; warna: WarnaPenjual; s?: number }> = ({ x, y, lebar = 300, warna, s = 1 }) => {
  const k = (lebar / 300) * s;
  const w = WARNA_PENJUAL[warna];
  return (
    <g transform={`translate(${x} ${y}) scale(${k})`}>
      <rect x={-150} y={-260} width={300} height={260} fill={MEREK.teksTerang} />
      <rect x={-150} y={-272} width={300} height={28} fill={w.gelap} />
      {[0, 1, 2, 3, 4].map((i) => (
        <path key={i} d={`M ${-150 + i * 60} -244 h 60 v 34 q -30 22 -60 0 Z`} fill={i % 2 === 0 ? w.utama : MEREK.teksTerang} />
      ))}
      <rect x={-118} y={-176} width={110} height={98} fill={MEREK.biru} opacity={0.85} />
      <rect x={20} y={-176} width={98} height={176} fill={MEREK.tinta} />
      <rect x={66} y={-176} width={6} height={176} fill={MEREK.teksTerang} opacity={0.6} />
    </g>
  );
};

/** Pin peta = toko kecil di atas tiang pin (dipakai di peta tampak atas). */
export const PinToko: React.FC<{ x: number; y: number; warna: WarnaPenjual; s?: number }> = ({ x, y, warna, s = 1 }) => {
  const w = WARNA_PENJUAL[warna];
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M 0 0 L -26 -46 L 26 -46 Z" fill={w.gelap} />
      <circle cx={0} cy={-86} r={56} fill={w.utama} />
      <g transform="translate(0 -60) scale(0.24)"><Toko x={0} y={0} warna={warna} /></g>
    </g>
  );
};

/** Rumah tampak atas: atap pelana (dua bidang) + bayangan kontak. */
export const RumahAtas: React.FC<{ x: number; y: number; s?: number; warna?: string; gelap?: string }> = ({ x, y, s = 1, warna = TURUNAN.bakar, gelap = "#8E3614" }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-40} y={-30} width={84} height={66} fill={TURUNAN.kremGelap} />
    <rect x={-44} y={-34} width={88} height={34} fill={warna} />
    <rect x={-44} y={0} width={88} height={34} fill={gelap} />
  </g>
);

/** Ikon rumah (tampak depan, bahasa ikon yang sama dengan pin toko): dinding, atap pelana, pintu, jendela. */
export const RumahIkon: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-90} y={-150} width={180} height={150} fill={TURUNAN.pasir} />
    <path d="M -112 -140 L 0 -236 L 112 -140 Z" fill={TURUNAN.bakar} />
    <rect x={-60} y={-104} width={50} height={50} fill={MEREK.biru} opacity={0.85} />
    <rect x={18} y={-96} width={48} height={96} fill={MEREK.tinta} />
  </g>
);

/** Sekolah tampak atas: bangunan U + lapangan + tiang bendera. */
export const SekolahAtas: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-130} y={-90} width={260} height={56} fill={MEREK.kuning} />
    <rect x={-130} y={-90} width={56} height={170} fill={MEREK.kuning} />
    <rect x={74} y={-90} width={56} height={170} fill={MEREK.kuning} />
    <rect x={-66} y={-26} width={132} height={100} fill={TURUNAN.pasir} />
    <circle cx={0} cy={24} r={6} fill={MEREK.tinta} />
    <path d="M 0 24 L 0 -14 L 30 -6 L 0 2" fill={TURUNAN.bakar} />
  </g>
);
