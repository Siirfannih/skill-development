// DirectionalBlurPulse.tsx — pemicu DirectionalBlur 3–4 frame saat whip / zoom / punch. DirectionalBlur lama tidak diubah:
// file ini hanya menambah (a) fungsi murni `denyutBlur` yang memberi {angle, amount, chroma} per frame,
// (b) pembungkus `DirectionalBlurPulse` yang memasangnya pada anak.
//
// Amplop: naik cepat, puncak di sekitar sepertiga awal, turun; nol di luar [at, at+frames). DEFAULT 4 frame, puncak 28 px.
import React from "react";
import { useCurrentFrame } from "remotion";
import { DirectionalBlur } from "./DirectionalBlur";

export type DenyutBlurOpsi = {
  /** frame mulai denyut (relatif komposisi/Sequence) */
  at: number;
  /** panjang denyut dalam frame; bawaan 4, disarankan 3–4 */
  frames?: number;
  /** arah gerak, derajat (0 = kanan, 90 = bawah) */
  angle?: number;
  /** blur puncak (σ px) dan geser kanal RGB puncak (px) */
  puncak?: number;
  chroma?: number;
};

export const DENYUT_BAWAAN = { frames: 4, angle: 0, puncak: 28, chroma: 3 } as const;

/** Amplop 0..1 untuk frame ke-k dari n (k = 0..n-1). Puncak di sepertiga awal. */
export const amplopDenyut = (k: number, n: number) => {
  if (k < 0 || k >= n) return 0;
  const x = (k + 0.5) / n;
  // x^0.6 menggeser puncak ke awal; sin membuat ujung turun
  const v = Math.sin(Math.PI * Math.pow(x, 0.6));
  // normalisasi: puncak diskrit = 1
  let maks = 0;
  for (let i = 0; i < n; i++) maks = Math.max(maks, Math.sin(Math.PI * Math.pow((i + 0.5) / n, 0.6)));
  return v / maks;
};

export const denyutBlur = (frame: number, o: DenyutBlurOpsi) => {
  const n = Math.max(1, Math.round(o.frames ?? DENYUT_BAWAAN.frames));
  const e = amplopDenyut(Math.floor(frame - o.at), n);
  return {
    aktif: e > 0, amplop: e,
    angle: o.angle ?? DENYUT_BAWAAN.angle,
    amount: (o.puncak ?? DENYUT_BAWAAN.puncak) * e,
    chroma: (o.chroma ?? DENYUT_BAWAAN.chroma) * e,
  };
};

export type DirectionalBlurPulseProps = DenyutBlurOpsi & {
  /** isi dianggap buram penuh (adegan/foto) */
  opaque?: boolean;
  children: React.ReactNode;
};

export const DirectionalBlurPulse: React.FC<DirectionalBlurPulseProps> = ({ children, opaque = true, ...o }) => {
  const frame = useCurrentFrame();
  const d = denyutBlur(frame, o);
  if (!d.aktif) return <div style={{ position: "absolute", inset: 0 }}>{children}</div>;
  return <DirectionalBlur angle={d.angle} amount={d.amount} chroma={d.chroma} opaque={opaque}>{children}</DirectionalBlur>;
};
