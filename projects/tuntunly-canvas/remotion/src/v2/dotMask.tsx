import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { CURVE } from '../lib/curves';

// R8 · X02 mask dari bentuk: titik "messy." di V02 menjadi jendela yang membuka V03 (sketsa pertama).
// Lingkaran tumbuh dari pusat titik, makin cepat (ease-in), penuh dalam FRAMES f. Tidak ada crossfade.
export const DOT_CX = 1573;
export const DOT_CY = 603;
export const DOT_R0 = 30;
const FRAMES = 10;

export const DotMaskIn: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  if (f >= FRAMES) return <>{children}</>;
  const r = interpolate(f, [0, FRAMES], [DOT_R0, 2300], { easing: CURVE.leave, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ clipPath: `circle(${r.toFixed(1)}px at ${DOT_CX}px ${DOT_CY}px)` }}>{children}</AbsoluteFill>
  );
};
