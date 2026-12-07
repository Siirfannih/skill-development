// FullStageCutaway.tsx — konten memenuhi seluruh panggung (pembicara keluar dari frame sebentar), kamera bergerak pelan.
// Alternatif split (Kasus B bug 1) dan penangkal "slide beku" (bug 3): `drift` menaikkan skala sangat pelan sepanjang
// lapisan, jadi layar penuh tidak pernah statis. Safe padding dari `tema.ruangAman`. Warna/huruf hanya dari `tema`.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { CURVE } from "../presets";
import { move } from "../../curves";
import { rapatkanKeluar } from "./rentangFrame";
import type { TokenTata } from "./token";

export type FullStageCutawayProps = {
  tema: TokenTata;
  children: React.ReactNode;
  /** PiP pembicara kecil (opsional) di pojok bawah, di dalam area aman */
  pip?: React.ReactNode;
  pipLebar?: number;
  durasi?: number;
  masuk?: number;
  keluar?: number;
  batasKlipDasar?: number;
  /** tambahan skala total sepanjang lapisan (0,03 = 3 %); 0 = diam */
  drift?: number;
};

export const FullStageCutaway: React.FC<FullStageCutawayProps> = ({
  tema, children, pip, pipLebar = 0.16, durasi, masuk = 10, keluar = 8, batasKlipDasar, drift = 0.03,
}) => {
  const frame = useCurrentFrame();
  const cfg = useVideoConfig();
  const total = durasi ?? cfg.durationInFrames;
  const W = cfg.width, H = cfg.height;
  const k = rapatkanKeluar(total, keluar, batasKlipDasar);
  const pm = move(frame, 0, masuk, "land");
  const pk = move(frame, k.mulai, Math.max(1, k.selesai - k.mulai), "leave");
  const hadir = pm * (1 - pk);
  const pDrift = CURVE.drift(Math.min(1, Math.max(0, frame / Math.max(1, total))));
  const skala = (0.975 + 0.025 * pm) * (1 + drift * pDrift);
  const px = Math.round(tema.ruangAman.x * W), py = Math.round(tema.ruangAman.y * H);
  return (
    <AbsoluteFill style={{ background: tema.surface, color: tema.ink, fontFamily: tema.tipografi.body, opacity: hadir, overflow: "hidden" }}>
      <AbsoluteFill style={{ boxSizing: "border-box", padding: `${py}px ${px}px`, transform: `scale(${skala})`, transformOrigin: "50% 50%" }}>{children}</AbsoluteFill>
      {pip ? (
        <div style={{ position: "absolute", zIndex: 3, right: px, bottom: py, width: Math.round(pipLebar * W), overflow: "hidden", borderRadius: tema.radius.kartu, border: `1px solid ${tema.line}`, boxShadow: tema.bayangan.kartu }}>{pip}</div>
      ) : null}
    </AbsoluteFill>
  );
};
