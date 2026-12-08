// Butir · grain opsional, MATI bawaan. Membungkus Grain toolkit (latar/Grain, deterministik per frame).
// Nyalakan hanya bila REF-SPEC/brief memintanya (tema.ts GRAIN); REF-SPEC proyek ini saat ini tidak meminta grain.
import React from "react";
import { Grain } from "../../../toolkit/latar/Grain";
import { GRAIN } from "../../../tema";

export type ButirProps = {
  /** false (bawaan) = tidak menggambar apa pun */
  aktif?: boolean;
  /** opasitas saat aktif; bawaan dari tema.ts bila > 0, selain itu 0,06 */
  opacity?: number;
  seed?: number;
  blend?: string;
};

export const Butir: React.FC<ButirProps> = ({ aktif = false, opacity, seed, blend }) => {
  if (!aktif) return null;
  return <Grain opacity={opacity ?? (GRAIN.opacity > 0 ? GRAIN.opacity : 0.06)} seed={seed ?? GRAIN.seed} blend={blend} />;
};
