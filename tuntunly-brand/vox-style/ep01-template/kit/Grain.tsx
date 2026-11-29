// Grain.tsx — lapis kertas di atas SEMUA adegan (medan warna ikut bertekstur, seperti referensi).
// Tile nyata (alat/buat_grain.py), multiply, diam: tidak ada noise acak per frame yang berkedip.
import React from "react";
import { AbsoluteFill, staticFile } from "remotion";
import { GRAIN } from "./tokens";

export const Grain: React.FC<{ opasitas?: number }> = ({ opasitas = GRAIN.opasitas }) => (
  <AbsoluteFill
    style={{
      backgroundImage: `url(${staticFile(GRAIN.file)})`,
      backgroundSize: `${GRAIN.tile}px ${GRAIN.tile}px`,
      backgroundRepeat: "repeat",
      mixBlendMode: GRAIN.blend,
      opacity: opasitas,
      pointerEvents: "none",
    }}
  />
);
