// HoverLift · kartu terangkat saat kursor menyentuh (hover-lift): naik `angkat` px + skala kecil, bayangan s1 → s2
// (satu sistem bayangan REF-SPEC §4), turun lagi di `lepas` (leave, ±0,65× naik). Pakai bersama KursorKolab/JejakKursor.
import React from "react";
import { TOKENS } from "../../ui/tokens";
import { useF } from "../dasar";
import { angkat as angkatQ } from "./dasar";

export type HoverLiftProps = {
  /** frame kursor masuk */
  di: number;
  /** frame kursor keluar */
  lepas?: number;
  /** naik (px) */
  angkat?: number;
  skala?: number;
  radius?: number;
  naik?: number;
  f?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
};

export const HoverLift: React.FC<HoverLiftProps> = ({
  di, lepas, angkat = 8, skala = 1.02, radius = TOKENS.radii.card, naik = 8, f: fProp, style, children,
}) => {
  const f = useF(fProp);
  const q = angkatQ(f, di, lepas ?? Infinity, naik, Math.max(2, Math.round(naik * 0.65)));
  return (
    <div style={{ position: "relative", display: "inline-block", transform: `translateY(${(-angkat * q).toFixed(2)}px) scale(${(1 + (skala - 1) * q).toFixed(4)})`, ...style }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: radius, boxShadow: TOKENS.shadows.s1 }} />
      {q > 0.01 ? <div style={{ position: "absolute", inset: 0, borderRadius: radius, boxShadow: TOKENS.shadows.s2, opacity: q }} /> : null}
      <div style={{ position: "relative" }}>{children}</div>
    </div>
  );
};
