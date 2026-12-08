// Kedip · kedip keras on/off (caret, indikator rekam), tanpa naik/turun. TitikHidup · titik status "live/connected"
// dengan cincin ping yang membesar dan menipis tiap periode (tanpa opacity fade: ketebalan cincin → 0).
import React from "react";
import { move } from "../../toolkit/gerak/curves";
import { TOKENS } from "../../ui/tokens";
import { kedip, useF } from "../dasar";

export type KedipProps = {
  /** frame per fase nyala/padam */
  periode?: number;
  mulai?: number;
  /** frame berhenti berkedip (tetap menyala sesudahnya) */
  selesai?: number;
  f?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
};

export const Kedip: React.FC<KedipProps> = ({ periode = 16, mulai = 0, selesai = Infinity, f: fProp, style, children }) => {
  const f = useF(fProp);
  const nyala = f < mulai || f >= selesai ? true : kedip(f - mulai, periode);
  return <span style={{ display: "inline-block", visibility: nyala ? "visible" : "hidden", ...style }}>{children}</span>;
};

export type TitikHidupProps = {
  warna?: string;
  /** diameter titik (px) */
  ukuran?: number;
  /** frame per ping */
  periode?: number;
  mulai?: number;
  /** skala cincin maksimum */
  lebar?: number;
  f?: number;
  style?: React.CSSProperties;
};

export const TitikHidup: React.FC<TitikHidupProps> = ({
  warna = TOKENS.colors.tracks.audioAccent, ukuran = 14, periode = 30, mulai = 0, lebar = 2.8, f: fProp, style,
}) => {
  const f = useF(fProp);
  const lokal = f - mulai;
  const fase = lokal < 0 ? -1 : lokal % periode;
  const q = fase < 0 ? 0 : move(fase, 0, Math.round(periode * 0.8), "reveal");
  const r = (ukuran / 2) * (1 + (lebar - 1) * q);
  const tebalCincin = fase < 0 ? 0 : (ukuran * 0.28) * (1 - q);
  return (
    <span style={{ position: "relative", display: "inline-block", width: ukuran, height: ukuran, ...style }}>
      {tebalCincin > 0.2 ? (
        <span style={{
          position: "absolute", left: ukuran / 2 - r, top: ukuran / 2 - r, width: 2 * r, height: 2 * r, borderRadius: "50%",
          boxShadow: `inset 0 0 0 ${tebalCincin.toFixed(2)}px ${warna}`,
        }} />
      ) : null}
      <span style={{ position: "absolute", inset: 0, borderRadius: "50%", background: warna }} />
    </span>
  );
};
