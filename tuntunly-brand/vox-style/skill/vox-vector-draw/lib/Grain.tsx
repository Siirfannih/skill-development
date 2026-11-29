// Grain.tsx: static paper grain over the whole frame (SVG feTurbulence, fixed seed = no flicker).
// Put it as the LAST child of the root <svg>. Multiply darkens fibres; a second screen layer adds pale specks.
import React from "react";
import { useTheme } from "./theme";
import { safeId } from "./geom";

export const Grain: React.FC<{ width: number; height: number; opacity?: number; scale?: number; seed?: number }> = ({
  width, height, opacity = 0.14, scale = 1, seed = 7,
}) => {
  const t = useTheme();
  const id = safeId(React.useId());
  return (
    <g style={{ pointerEvents: "none" }}>
      <filter id={`${id}-f`} x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse">
        <feTurbulence type="fractalNoise" baseFrequency={0.9 / scale} numOctaves={3} seed={seed} result="n" />
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.2 1.35" />
      </filter>
      <filter id={`${id}-g`} x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse">
        <feTurbulence type="fractalNoise" baseFrequency={0.55 / scale} numOctaves={2} seed={seed + 11} result="n" />
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 -2.6 1.45" />
      </filter>
      <rect width={width} height={height} fill={t.ink} filter={`url(#${id}-f)`} opacity={opacity} style={{ mixBlendMode: "multiply" }} />
      <rect width={width} height={height} fill={t.white} filter={`url(#${id}-g)`} opacity={opacity * 0.8} style={{ mixBlendMode: "screen" }} />
    </g>
  );
};
