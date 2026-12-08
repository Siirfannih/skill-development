// Goyang · goyang kecil yang meredam (C14 ≤ 12 px, 6–8 f; atau putar ±3° untuk "perhatian" pada ikon/notifikasi).
// Dipicu di frame `di` (bisa beberapa); tidak pernah goyang tanpa akhir. Fase osilasi berbiji (acakIndeks toolkit).
import React from "react";
import { acakIndeks } from "../../toolkit/inti/ae-primitives/inti/acak";
import { useF } from "../dasar";
import { redam } from "./dasar";

export type GoyangProps = {
  di: number | number[];
  /** "x" | "y" geser, "putar" rotasi */
  sumbu?: "x" | "y" | "putar";
  /** px untuk geser, derajat untuk putar */
  amp?: number;
  durasi?: number;
  /** periode satu ayunan (f) */
  periode?: number;
  seed?: number;
  asal?: string;
  f?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
};

export const Goyang: React.FC<GoyangProps> = ({
  di, sumbu = "putar", amp, durasi = 8, periode = 4, seed = 1, asal = "50% 80%", f: fProp, style, children,
}) => {
  const f = useF(fProp);
  const A = amp ?? (sumbu === "putar" ? 3 : 8);
  const daftar = Array.isArray(di) ? di : [di];
  let nilai = 0;
  daftar.forEach((at, i) => {
    if (f < at || f > at + durasi) return;
    const fase = acakIndeks(seed, i) * 0.5;
    nilai += A * redam(f, at, durasi) * Math.sin(2 * Math.PI * ((f - at) / periode + fase));
  });
  const transform = sumbu === "putar" ? `rotate(${nilai.toFixed(3)}deg)` : sumbu === "x" ? `translateX(${nilai.toFixed(2)}px)` : `translateY(${nilai.toFixed(2)}px)`;
  return <div style={{ display: "inline-block", transformOrigin: asal, transform, ...style }}>{children}</div>;
};
