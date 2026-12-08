// KilatPutih · white flash / blank frame (X12).
// - mode "kilat": A overexpose naik 1 f (FlashCut mode overexpose) → bidang putih penuh `tahan` frame → B muncul di bawah
//   putih yang luruh `luruh` frame (FlashCut solid + decay, X12 "up 1 f, down 3–4 f").
// - mode "kosong": frame kosong (warna kertas) ditahan `tahan` frame sebagai jeda napas, lalu B mendarat dari `arah`
//   (geser + skala, kurva) tanpa memudar.
// Takaran kiblat: kilat putih penuh 1–2× per video.
import React from "react";
import { FlashCut, flashEnvelope } from "../../toolkit/inti/ae-primitives/aksen/FlashCut";
import { PENUH, sub, tandaArah, useWaktu, type TransisiProps } from "./waktu";

export type KilatPutihProps = TransisiProps & {
  mode?: "kilat" | "kosong";
  /** warna kilat / frame kosong */
  warna?: string;
  /** frame naik (overexpose A) sebelum putih penuh */
  naik?: number;
  /** frame putih/kosong penuh */
  tahan?: number;
  /** frame putih luruh di atas B (mode kilat) */
  luruh?: number;
  /** geser pendaratan B (px), mode kosong */
  geser?: number;
};

export const KilatPutih: React.FC<KilatPutihProps> = ({
  a, b, arah = "atas", mode = "kilat", warna = "#FFFFFF", naik = 1, tahan, luruh = 4, geser = 48, ...w
}) => {
  const hold = tahan ?? (mode === "kilat" ? 2 : 6);
  const { cur, D, lf, k } = useWaktu(w, mode === "kilat" ? 12 : 16, "land");
  const potong = naik + hold; // frame B pertama
  if (lf < naik) {
    // overexpose A: kecerahan naik di frame terakhir sebelum putih
    return (
      <div style={{ ...PENUH, overflow: "hidden" }}>
        {mode === "kilat" ? <FlashCut at={cur - lf} hold={naik} decay={0} mode="overexpose" brightness={2.2}>{a}</FlashCut> : a}
      </div>
    );
  }
  if (lf < potong) return <div style={{ ...PENUH, background: warna }} />;
  const q = k(sub(lf, potong, D));
  if (mode === "kilat") {
    const env = flashEnvelope(lf - potong, 0, 0, luruh);
    return (
      <div style={{ ...PENUH, overflow: "hidden" }}>
        <div style={{ ...PENUH, transform: `scale(${1.03 - 0.03 * q})` }}>{b}</div>
        {env > 0 ? <div style={{ ...PENUH, background: warna, opacity: env }} /> : null}
      </div>
    );
  }
  const t = tandaArah(arah);
  const off = (1 - q) * geser;
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: warna }}>
      <div style={{ ...PENUH, transform: `translate(${-t.x * off}px, ${-t.y * off}px) scale(${0.97 + 0.03 * q})` }}>{b}</div>
    </div>
  );
};
