// Napas · elemen statis hidup: denyut di ketukan (skala 1 → 1 + amp → 1, land/heavy) + napas idle sangat kecil (sinus
// pelan, setara drift C19). Untuk logo, ikon, tombol yang menunggu, titik status. Napas idle dimatikan dengan napas={0}.
import React from "react";
import { useVideoConfig } from "remotion";
import { useF } from "../dasar";
import { denyut } from "./dasar";

export type NapasProps = {
  /** frame ketukan (dari waktu/ketuk.ts HIT/KETUKAN) */
  ketukan?: number[];
  /** puncak denyut (0,03–0,08) */
  amp?: number;
  /** amplitudo napas idle (0,005–0,015); 0 = mati */
  napas?: number;
  /** periode napas (detik) */
  periode?: number;
  /** frame naik/turun denyut */
  naik?: number;
  turun?: number;
  asal?: string;
  f?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
};

export const Napas: React.FC<NapasProps> = ({
  ketukan = [], amp = 0.05, napas = 0.008, periode = 2.6, naik = 3, turun = 9, asal = "50% 50%", f: fProp, style, children,
}) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  let s = 1 + napas * Math.sin((2 * Math.PI * f) / (periode * fps));
  for (const k of ketukan) if (f >= k && f < k + naik + turun + 1) s += amp * denyut(f, k, naik, turun);
  return <div style={{ display: "inline-block", transformOrigin: asal, transform: `scale(${s.toFixed(5)})`, ...style }}>{children}</div>;
};
