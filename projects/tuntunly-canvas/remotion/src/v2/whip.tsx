import React from 'react';
import { DirectionalBlur } from '../lib/ae-primitives/inti/DirectionalBlur';
import { useCurrentFrame } from 'remotion';
import { move } from '../lib/curves';

// R8 · Whip pan (kamera-gerak.md C07/X06): ±1,2× lebar frame dalam 3–10 f, blur searah gerak memuncak di sekitar
// potongan, rotasi kecil mengendap, pendaratan tegas. Dipakai berpasangan: WhipOut di adegan A, WhipIn di adegan B.
// dir = -1: dunia bergerak ke kiri (maju, arah baca).

export const WhipOut: React.FC<{
  frame: number;
  start: number;
  frames?: number;
  dir?: 1 | -1;
  children: React.ReactNode;
}> = ({ frame, start, frames = 7, dir = -1, children }) => {
  const p = move(frame, start, frames, 'leave');
  if (p <= 0) return <>{children}</>;
  const x = dir * 2300 * p;
  const blur = Math.min(80, 90 * p * p + 6 * p);
  return (
    <div style={{ position: 'absolute', inset: 0, transform: `translateX(${x}px) rotate(${dir * -2.5 * p}deg)` }}>
      <DirectionalBlur angle={180} amount={blur} chroma={Math.min(6, blur * 0.08)} opaque>
        {children}
      </DirectionalBlur>
    </div>
  );
};

export const WhipIn: React.FC<{
  frame: number;
  start?: number;
  frames?: number;
  dir?: 1 | -1;
  children: React.ReactNode;
}> = ({ frame, start = 0, frames = 9, dir = -1, children }) => {
  const p = move(frame, start, frames, 'land');
  if (p >= 1) return <>{children}</>;
  const q = 1 - p;
  const x = -dir * 1500 * q;
  const blur = Math.min(70, 70 * q * q);
  return (
    <div style={{ position: 'absolute', inset: 0, transform: `translateX(${x}px) rotate(${dir * 4 * q}deg)` }}>
      <DirectionalBlur angle={180} amount={blur} chroma={Math.min(6, blur * 0.08)} opaque>
        {children}
      </DirectionalBlur>
    </div>
  );
};

// Pembungkus tingkat komposisi: membaca frame lokal Sequence.
export const SeqWhipOut: React.FC<{ start: number; frames?: number; bg?: string; children: React.ReactNode }> = ({ start, frames = 7, bg, children }) => {
  const f = useCurrentFrame();
  // bg = warna latar adegan berikut, supaya ruang yang terbuka saat whip bukan hitam kosong
  return (
    <div style={{ position: 'absolute', inset: 0, background: f >= start ? bg : undefined }}>
      <WhipOut frame={f} start={start} frames={frames}>{children}</WhipOut>
    </div>
  );
};
export const SeqWhipIn: React.FC<{ frames?: number; bg?: string; children: React.ReactNode }> = ({ frames = 9, bg, children }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: 'absolute', inset: 0, background: f < frames ? bg : undefined }}>
      <WhipIn frame={f} frames={frames}>{children}</WhipIn>
    </div>
  );
};
