// PutarRingan · spin/rotate ringan 2D (C16 rotate-settle + whip). A dan B satu pita yang bergeser searah `arah` sambil
// berputar kecil (±`sudut`°) dan mengecil sedikit; B mengendap −sudut → 0. Blur searah dari kecepatan translasi lewat
// MotionBlurWrapper toolkit (rotasi tidak diblur, sesuai batas primitif). Sudut ruang terbuka memperlihatkan `latar`.
import React from "react";
import { MotionBlurWrapper } from "../../toolkit/inti/ae-primitives/kamera/MotionBlurWrapper";
import { TOKENS } from "../../ui/tokens";
import { PENUH, geserPenuh, tandaArah, useWaktu, type TransisiProps } from "./waktu";

export type PutarRinganProps = TransisiProps & {
  /** sudut putar maksimum (°), 6–15 */
  sudut?: number;
  /** jarak pita sebagai pecahan frame (0,6–1) */
  jarak?: number;
  /** skala di frame potong */
  skalaTengah?: number;
  latar?: string;
};

export const PutarRingan: React.FC<PutarRinganProps> = ({
  a, b, arah = "kiri", sudut = 12, jarak = 0.85, skalaTengah = 0.86, latar = TOKENS.colors.surfaceSunk, ...w
}) => {
  const { cur, W, H, D, lf, eDi } = useWaktu(w, 14, "whip");
  if (lf <= 0) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;
  const g = geserPenuh(arah, W, H);
  const t = tandaArah(arah);
  const tanda = t.x !== 0 ? t.x : t.y; // ke kanan/bawah = searah jarum jam
  const u = (x: number) => eDi(lf + (x - cur));
  const sk = (q: number) => 1 - (1 - skalaTengah) * Math.sin(Math.PI * q);
  const poseA = (x: number) => {
    const q = u(x);
    return { x: g.x * jarak * q, y: g.y * jarak * q, rotate: tanda * sudut * q, scale: sk(q) };
  };
  const poseB = (x: number) => {
    const q = u(x);
    return { x: g.x * jarak * (q - 1), y: g.y * jarak * (q - 1), rotate: -tanda * sudut * (1 - q), scale: sk(q) };
  };
  const e = eDi(lf);
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: latar }}>
      {e < 0.75 ? (
        <MotionBlurWrapper pose={poseA} fill opaque maxBlur={28}>
          <div style={{ ...PENUH, borderRadius: 24, overflow: "hidden" }}>{a}</div>
        </MotionBlurWrapper>
      ) : null}
      {e > 0.25 ? (
        <MotionBlurWrapper pose={poseB} fill opaque maxBlur={28}>
          <div style={{ ...PENUH, borderRadius: 24, overflow: "hidden" }}>{b}</div>
        </MotionBlurWrapper>
      ) : null}
    </div>
  );
};
