// FrameNegatif · negative-space frame: adegan penuh menyusut menjadi satu bingkai (artboard) di ruang kosong yang luas
// (X13 frame-in-frame, "premium = ruang kosong, satu fokus"). Masuk dari frame penuh → bingkai (kurva `heavy`), lalu
// dorong pelan (C02) selama tahan. Label artboard opsional (mono, seperti nama artboard di Canvas) — teks UI nyata.
import React from "react";
import { useVideoConfig } from "remotion";
import { lerp, move, type CurveName } from "../../../toolkit/gerak/curves";
import { TOKENS } from "../../../ui/tokens";
import { useF } from "../../dasar";

export type FrameNegatifProps = {
  /** lebar bingkai sebagai pecahan lebar frame (0,3–0,6) */
  skala?: number;
  /** pusat bingkai (pecahan frame 0..1); bawaan sepertiga kiri-tengah supaya ruang kosong punya arah */
  pusat?: { x: number; y: number };
  /** frame mulai menyusut; sebelum itu adegan penuh */
  mulai?: number;
  durasi?: number;
  kurva?: CurveName;
  /** dorong pelan setelah mendarat (%/dtk) */
  dorong?: number;
  latar?: string;
  radius?: number;
  /** label artboard di atas bingkai (mis. "02 · Problem") */
  label?: string;
  warnaLabel?: string;
  f?: number;
  children: React.ReactNode;
};

export const FrameNegatif: React.FC<FrameNegatifProps> = ({
  skala = 0.44, pusat = { x: 0.38, y: 0.5 }, mulai = 0, durasi = 22, kurva = "heavy", dorong = 1.2, latar = TOKENS.colors.paper,
  radius = 14, label, warnaLabel = TOKENS.colors.ink3, f: fProp, children,
}) => {
  const f = useF(fProp);
  const { width: W, height: H, fps } = useVideoConfig();
  const q = move(f, mulai, durasi, kurva);
  const sBingkai = lerp(1, skala, q);
  // dorong pelan setelah mendarat, linear (drift kamera C19)
  const s = sBingkai * (1 + (dorong / 100) * Math.max(0, f - mulai - durasi) / fps);
  const cx = lerp(W / 2, W * pusat.x, q), cy = lerp(H / 2, H * pusat.y, q);
  const w = W * s, h = H * s;
  return (
    <div style={{ position: "absolute", inset: 0, background: latar, overflow: "hidden" }}>
      {label && q > 0.6 ? (
        <div style={{
          position: "absolute", left: cx - w / 2, top: cy - h / 2 - 40, fontFamily: TOKENS.fonts.mono, fontSize: 24,
          fontWeight: 500, color: warnaLabel, letterSpacing: "-0.01em", whiteSpace: "nowrap",
          clipPath: `inset(0 ${(100 - 100 * move(f, mulai + Math.round(durasi * 0.6), 10, "reveal")).toFixed(1)}% 0 0)`,
        }}>
          {label}
        </div>
      ) : null}
      <div style={{
        position: "absolute", left: cx - w / 2, top: cy - h / 2, width: w, height: h, overflow: "hidden",
        borderRadius: radius * q, boxShadow: q > 0.02 ? TOKENS.shadows.s2 : undefined,
      }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: `scale(${s})` }}>{children}</div>
      </div>
    </div>
  );
};
