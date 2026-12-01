// narrationLine.tsx — kalimat narasi R7 (koreksi Irfan: teknik Grokbot, kamera/gerak adaptasi addx).
// SATU baris di tengah, Geist bersih ukuran sedang, dibangun kata per kata mengikuti VO.
// Baris selalu ter-center: tiap kata menempati slot yang lebarnya tumbuh 0→lebar kata,
// jadi baris bergeser halus ke kiri saat kata baru masuk ("Introducing" → "Introducing Grok Bot").
// Lebar slot TIDAK diukur manual: slot = grid satu kolom `k fr` (0<k≤1). Pada ukuran max-content,
// lebar kolom fr = lebar konten × k, jadi lebar akhir (k=1) persis lebar kata yang dirender browser
// (kerning + letter-spacing ikut). Aksen paling banyak 1 kata (bobot + warna), bukan baris kedua.
import React from 'react';
import { COLORS, FONTS } from '../components/tokens';
import { move } from '../lib/curves';

export type NarrWord = { text: string; at: number; accent?: boolean };

export const NarrationLine: React.FC<{
  frame: number;
  words: NarrWord[];
  fontSize?: number;
  color?: string;
  accentColor?: string;
  weight?: number;
  accentWeight?: number;
  tracking?: number; // em
  enter?: number; // frame per kata
}> = ({
  frame,
  words,
  fontSize = 64,
  color = COLORS.paper,
  accentColor = COLORS.lavenderText,
  weight = 500,
  accentWeight = 700,
  tracking = -0.025,
  enter = 9,
}) => {
  const space = Math.round(fontSize * 0.26);
  const lineH = Math.round(fontSize * 1.25);
  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'row',
        justifyContent: 'center',
        alignItems: 'flex-start',
        whiteSpace: 'nowrap',
        height: lineH,
      }}
    >
      {words.map((wd, i) => {
        const p = move(frame, wd.at, enter, 'reveal');
        if (p <= 0) return null;
        const k = Math.max(0.0001, Math.min(1, p * 1.15));
        const wWeight = wd.accent ? accentWeight : weight;
        return (
          <span
            key={i}
            style={{
              display: 'inline-grid',
              gridTemplateColumns: k >= 1 ? 'auto' : `${k}fr`,
              height: lineH,
              flex: '0 0 auto',
            }}
          >
            <span
              style={{
                minWidth: 0,
                paddingLeft: i > 0 ? space : 0,
                fontFamily: FONTS.sans,
                fontSize,
                fontWeight: wWeight,
                letterSpacing: `${tracking}em`,
                lineHeight: `${lineH}px`,
                color: wd.accent ? accentColor : color,
                opacity: Math.min(1, p * 1.6),
                transform: `translateY(${(1 - p) * fontSize * 0.32}px)`,
                whiteSpace: 'pre',
              }}
            >
              {wd.text}
            </span>
          </span>
        );
      })}
    </div>
  );
};
