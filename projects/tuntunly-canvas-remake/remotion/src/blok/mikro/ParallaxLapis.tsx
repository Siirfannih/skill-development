// ParallaxLapis · parallax antarlapisan untuk satu kartu/komposisi UI: membungkus kamera 2,5D toolkit (Camera25D +
// Layer25D, faktor lubang-jarum D / (D − z − push)). Kamera bergeser dari `dari` ke `ke` dengan kurva lalu bernapas;
// lapis dekat (z > 0) bergeser lebih jauh dari lapis jauh (z < 0). Anak diletakkan di <Lapis z>.
import React from "react";
import { Camera25D, Layer25D, type Camera25DProps } from "../../toolkit/kamera/Camera25D";
import type { CurveName } from "../../toolkit/gerak/curves";

export type PoseParallax = { x?: number; y?: number; push?: number; rotate?: number };

export type ParallaxLapisProps = {
  dari?: PoseParallax;
  ke?: PoseParallax;
  mulai?: number;
  durasi?: number;
  kurva?: CurveName;
  /** napas kamera saat tahan (px) */
  napas?: number;
  background?: string;
  style?: React.CSSProperties;
  children: React.ReactNode;
};

export const ParallaxLapis: React.FC<ParallaxLapisProps> = ({
  dari = { x: -60 }, ke = { x: 60 }, mulai = 0, durasi = 60, kurva = "heavy", napas = 0, background, style, children,
}) => {
  const keys: Camera25DProps["keys"] = [{ at: mulai, ...dari }, { at: mulai + durasi, ...ke, curve: kurva }];
  return (
    <Camera25D keys={keys} drift={napas ? { amp: napas, seed: 7 } : undefined} background={background} style={style}>
      {children}
    </Camera25D>
  );
};

/** Satu lapis: z negatif = jauh, 0 = bidang utama, positif = dekat. */
export const Lapis = Layer25D;
