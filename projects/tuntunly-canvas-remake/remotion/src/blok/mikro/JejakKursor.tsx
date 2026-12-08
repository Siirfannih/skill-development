// JejakKursor · kursor kolaborasi (blok KursorKolab, lintasan arc toolkit) dengan jejak gerak di belakangnya: polyline dari
// posisi `panjang` frame terakhir (posKursor murni), menipis ke ekor. Jejak hanya terlihat saat kursor bergerak cepat,
// jadi berfungsi sebagai motion trail, bukan hiasan. Koordinat layar/dunia blok induk.
import React from "react";
import { useVideoConfig } from "remotion";
import { TOKENS } from "../../ui/tokens";
import { KursorKolab, posKursor, type TitikKursor } from "../KursorKolab";
import { useF } from "../dasar";

export type JejakKursorProps = {
  jalur: TitikKursor[];
  nama?: string;
  warna?: string;
  klik?: number[];
  tahan?: { dari: number; sampai: number }[];
  skala?: number;
  muncul?: number;
  /** panjang jejak (frame ke belakang) */
  panjang?: number;
  /** tebal jejak di kepala (px) */
  tebal?: number;
  /** ukuran ruang SVG jejak; bawaan frame komposisi */
  w?: number;
  h?: number;
  f?: number;
};

export const JejakKursor: React.FC<JejakKursorProps> = ({
  jalur, nama = "You", warna, klik, tahan, skala = 2.2, muncul = -Infinity, panjang = 7, tebal = 6, w, h, f: fProp,
}) => {
  const f = useF(fProp);
  const { fps, width, height } = useVideoConfig();
  const c = warna ?? (nama === "Claude" ? TOKENS.colors.cursors.claude : TOKENS.colors.cursors.you);
  if (f < muncul) return null;
  // sampel setengah frame supaya ekor halus; segmen diberi tebal menurun ke ekor
  const titik = Array.from({ length: panjang * 2 + 1 }, (_, k) => posKursor(jalur, Math.max(muncul, f - k / 2), fps));
  const segmen = titik.slice(1).map((p, k) => {
    const q = titik[k];
    const ekor = 1 - k / (titik.length - 1);
    return Math.hypot(p.x - q.x, p.y - q.y) < 0.3 ? null : (
      <line key={k} x1={q.x} y1={q.y} x2={p.x} y2={p.y} stroke={c} strokeOpacity={0.35 * ekor} strokeWidth={tebal * ekor} strokeLinecap="round" />
    );
  });
  return (
    <>
      <svg width={w ?? width} height={h ?? height} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} aria-hidden>{segmen}</svg>
      <KursorKolab akar={false} f={f} nama={nama} warna={c} jalur={jalur} klik={klik} tahan={tahan} skala={skala} muncul={muncul} />
    </>
  );
};
