import React from 'react';
import { Sequence, useCurrentFrame } from 'remotion';

// TimeMap (R7b sinkron jangkar VO): adegan asli diputar ulang dengan peta waktu piecewise linear.
// anchors: [[keluar, masuk], ...] naik monoton (frame lokal). Kemiringan >= 1 = dipercepat (frame dilompati);
// kemiringan 0 = tahan statis. Jangan 0 < k < 1: frame berulang = gerak patah.
// Catatan: <Freeze> di Remotion 4.0.380 memakai frame absolut, jadi pakai <Sequence from={frame - target}>:
// anak melihat useCurrentFrame() === target.
export type TimeAnchor = readonly [out: number, src: number];

export const mapTime = (f: number, anchors: readonly TimeAnchor[]) => {
  if (f <= anchors[0][0]) return anchors[0][1];
  for (let i = 1; i < anchors.length; i++) {
    const [o0, s0] = anchors[i - 1];
    const [o1, s1] = anchors[i];
    if (f <= o1) return s0 + ((f - o0) / (o1 - o0)) * (s1 - s0);
  }
  return anchors[anchors.length - 1][1];
};

export const TimeMap: React.FC<{ anchors: readonly TimeAnchor[]; children: React.ReactNode }> = ({ anchors, children }) => {
  const frame = useCurrentFrame();
  const target = Math.round(mapTime(frame, anchors));
  return (
    <Sequence from={frame - target} layout="none">
      {children}
    </Sequence>
  );
};
