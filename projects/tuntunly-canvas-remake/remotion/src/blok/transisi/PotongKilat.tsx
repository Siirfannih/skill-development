// PotongKilat · hard cut dengan kilat 1–2 frame (X17 + GRK-01). Membungkus FlashCut toolkit (aksen/FlashCut).
// Urutan: momentum A (dorong 1 → 1,04 dengan `leave`, C20) → potong di frame `potongDi` → kilat penuh `kilat` frame
// tanpa naik/turun → B mendarat dengan sentakan kecil searah `arah` (kurva). Tidak ada crossfade.
import React from "react";
import { FlashCut } from "../../toolkit/inti/ae-primitives/aksen/FlashCut";
import { TOKENS } from "../../ui/tokens";
import { CURVE, PENUH, sub, tandaArah, useWaktu, type TransisiProps } from "./waktu";

export type PotongKilatProps = TransisiProps & {
  /** frame kilat intensitas penuh (1–2) */
  kilat?: 1 | 2;
  /** warna kilat; bawaan putih. Latar terang → pakai tinta/aksen supaya terbaca sebagai kilat */
  warna?: string;
  /** "solid" = bidang warna, "overexpose" = B dicerahkan (tanpa bidang) */
  mode?: "solid" | "overexpose";
  /** sentakan pendaratan B (px) searah `arah`; 0 = potong murni */
  sentak?: number;
  /** dorong momentum A sebelum potong (1 = mati) */
  dorongA?: number;
};

export const PotongKilat: React.FC<PotongKilatProps> = ({
  a, b, arah = "kiri", kilat = 2, warna = "#FFFFFF", mode = "solid", sentak = 28, dorongA = 1.04, ...w
}) => {
  const { cur, D, lf, k } = useWaktu(w, 8, "land");
  const potongDi = Math.round(D / 2);
  if (lf < potongDi) {
    const q = sub(lf, 0, potongDi);
    // momentum ke potong: makin cepat (CURVE.leave), puncak kecepatan tepat di frame potong
    const s = 1 + (dorongA - 1) * CURVE.leave(q);
    return <div style={{ ...PENUH, overflow: "hidden" }}><div style={{ ...PENUH, transform: `scale(${s})` }}>{a}</div></div>;
  }
  const t = tandaArah(arah);
  const land = k(sub(lf, potongDi, D));
  const off = (1 - land) * sentak;
  const isiB = <div style={{ ...PENUH, transform: `translate(${-t.x * off}px, ${-t.y * off}px)` }}>{b}</div>;
  // FlashCut membaca useCurrentFrame() − at: at = cur − (lf − potongDi) → frame internalnya = frame sejak potong
  const at = cur - (lf - potongDi);
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: TOKENS.colors.surface }}>
      <FlashCut at={at} hold={kilat} decay={0} color={warna} mode={mode}>{isiB}</FlashCut>
    </div>
  );
};
