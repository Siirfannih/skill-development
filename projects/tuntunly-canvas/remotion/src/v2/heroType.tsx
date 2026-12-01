// heroType.tsx — sistem huruf HERO (R5, permintaan Irfan, acuan kilau "Workflow" faisalintech 5,5–8,5 s).
// Dipakai HANYA untuk momen hero: pembuka "EVERY STRONG IDEA", "AI slop", CTA penutup.
// Kalimat narasi lain tetap 1 baris Geist (gaya Grok/addx), bukan komponen ini.
//
// Satu glyph = 4 lapis bertumpuk (semua dari bentuk huruf yang sama, tanpa kotak/halo di belakang teks):
//  1. dasar   : isi warna + stroke ink + bayangan offset datar ink (+x,+y, searah bayangan awan)
//  2. rim     : siluet putih (cahaya dari kiri-atas)
//  3. isi     : isi warna digeser (+rim,+rim) → yang tersisa dari lapis 2 hanya sabit tipis di tepi kiri-atas
//  4. kilau   : garis tepi putih + bloom lembut (drop-shadow berlapis, halus untuk flash),
//               terlihat hanya di pita miring yang MENYAPU kiri→kanan (mask gradien), intensitas per huruf
import React from 'react';
import { interpolate } from 'remotion';
import { COLORS, FONTS } from '../components/tokens';

// Pilihan font hero (satu keluarga, dua bobot). Ganti HERO_FONT_KEY untuk banding.
export const HERO_FONTS = {
  londrina: { family: FONTS.whimsical, light: 400, heavy: 900 },
  bricolage: { family: "'Bricolage Grotesque', 'Geist', sans-serif", light: 500, heavy: 800 },
  fredoka: { family: "'Fredoka', 'Geist', sans-serif", light: 500, heavy: 700 },
  baloo: { family: "'Baloo 2', 'Geist', sans-serif", light: 500, heavy: 800 },
} as const;
export const HERO_FONT_KEY: keyof typeof HERO_FONTS = 'baloo';
export const HERO_FONT = HERO_FONTS[HERO_FONT_KEY];

export const HERO_TYPE = {
  family: HERO_FONT.family,
  stroke: 12, // stroke ink; separuh tertutup isi → ~6 px terlihat
  rim: 0.022, // offset rim relatif ukuran font
  rimColor: 'rgba(255, 255, 255, 0.92)',
  glintColor: '#FFFFFF',
} as const;

const shadowCss = (d: number) => `${Math.round(d * 0.7)}px ${d}px 0 ${COLORS.ink}`;

/** Kilau menyapu sebuah kata: progres global 0..1 → intensitas & posisi pita untuk glyph ke-i dari n. */
export const heroGlint = (frame: number, start: number, frames: number, i: number, n: number) => {
  const p = interpolate(frame, [start, start + frames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // pita bergerak dari -1 (sebelum huruf pertama) ke n (sesudah huruf terakhir), lebar ~1,6 huruf
  const head = -1 + p * (n + 1.6);
  const local = head - i; // <0 belum sampai, 0..1 sedang melintas huruf ini
  const intensity = Math.exp(-Math.pow((local - 0.5) / 0.75, 2));
  return { intensity: p <= 0 || p >= 1 ? 0 : intensity, pos: local };
};

export const HeroGlyph: React.FC<{
  ch: string;
  fontSize: number;
  weight: number;
  fill: string;
  shadow?: number;
  glint?: { intensity: number; pos: number };
  style?: React.CSSProperties;
}> = ({ ch, fontSize, weight, fill, shadow = 10, glint, style }) => {
  const base: React.CSSProperties = {
    fontFamily: HERO_TYPE.family,
    fontWeight: weight,
    fontSize,
    lineHeight: 1,
    whiteSpace: 'pre',
  };
  const rim = Math.max(2, Math.round(fontSize * HERO_TYPE.rim));
  const layer: React.CSSProperties = { ...base, position: 'absolute', left: 0, top: 0 };
  const g = glint ?? { intensity: 0, pos: 0 };
  // pita miring: pusatnya bergerak menyeberangi glyph sesuai pos (0 → kiri, 1 → kanan)
  const c = interpolate(g.pos, [-0.2, 1.2], [-30, 130]);
  const mask = `linear-gradient(105deg, transparent ${c - 34}%, #000 ${c - 6}%, #000 ${c + 6}%, transparent ${c + 34}%)`;
  return (
    <span style={{ position: 'relative', display: 'inline-block', ...style }}>
      {/* 1 dasar */}
      <span
        style={{
          ...base,
          display: 'inline-block',
          color: fill,
          WebkitTextStroke: `${HERO_TYPE.stroke}px ${COLORS.ink}`,
          paintOrder: 'stroke fill',
          textShadow: shadowCss(shadow),
        }}
      >
        {ch}
      </span>
      {/* 2 rim + 3 isi tergeser */}
      <span style={{ ...layer, color: HERO_TYPE.rimColor }}>{ch}</span>
      <span style={{ ...layer, color: fill, transform: `translate(${rim}px, ${rim}px)` }}>{ch}</span>
      {/* 4 kilau menyapu */}
      {g.intensity > 0.01 && (
        <span
          style={{
            ...layer,
            color: `rgba(255, 255, 255, ${0.65 * g.intensity})`,
            WebkitTextStroke: `${Math.max(4, Math.round(fontSize * 0.03))}px ${HERO_TYPE.glintColor}`,
            opacity: g.intensity,
            WebkitMaskImage: mask,
            maskImage: mask,
            filter: `drop-shadow(0 0 ${Math.round(fontSize * 0.035)}px rgba(255,255,255,1)) drop-shadow(0 0 ${Math.round(
              fontSize * 0.11,
            )}px rgba(255,246,214,0.75))`,
          }}
        >
          {ch}
        </span>
      )}
    </span>
  );
};
