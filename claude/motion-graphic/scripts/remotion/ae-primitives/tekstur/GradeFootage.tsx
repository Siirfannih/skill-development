// GradeFootage.tsx — koreksi footage sebelum grafis ditempel di atasnya: eksposur, white balance, kontras, saturasi,
// sorot lembut di wajah, dan vinyet. Masalah yang diperbaiki: footage kamar gelap dan kebiruan (rata-rata luma ~0,26)
// tampil apa adanya di bawah kartu terang, sehingga grafis terlihat seperti stiker.
//
// Semua angka di sini DEFAULT yang bisa diubah per proyek, bukan aturan. Nilai awal per footage bisa diukur dengan
// `scripts/grade/ukur_grade.py <gambar>` (mengeluarkan JSON `koreksi` + `sorot`). Warna vinyet diturunkan dari tema.
import React from "react";
import { AbsoluteFill } from "remotion";

export type KoreksiFootage = {
  /** penguat cahaya linear (1 = tetap) */
  eksposur?: number;
  /** eksponen gamma; < 1 mengangkat bayangan dan tengah (1 = tetap) */
  gamma?: number;
  /** -1..1; positif = lebih hangat (R naik, B turun) */
  suhu?: number;
  /** -1..1; positif = lebih magenta (G turun) */
  tint?: number;
  saturasi?: number;
  kontras?: number;
};

export type SorotWajah = {
  /** pusat 0..1 dalam bingkai yang dibungkus */
  x: number;
  y: number;
  /** jari-jari 0..1 terhadap sisi terpanjang */
  r: number;
  /** 0..1 */
  kekuatan?: number;
};

export type GradeFootageProps = {
  children: React.ReactNode;
  koreksi?: KoreksiFootage;
  sorot?: SorotWajah;
  /** 0..1 gelap di tepi; 0 = tanpa vinyet */
  vinyet?: number;
  /** warna gelap vinyet, hex (biasanya tema.ink); kosong = hitam */
  warnaVinyet?: string;
  /** id unik bila ada lebih dari satu GradeFootage di frame yang sama */
  id?: string;
};

export const KOREKSI_NETRAL: Required<KoreksiFootage> = { eksposur: 1, gamma: 1, suhu: 0, tint: 0, saturasi: 1, kontras: 1 };

const rgbaDariHex = (hex: string, a: number) => {
  const h = hex.replace("#", "");
  const n = h.length === 3 ? h.split("").map((c) => c + c).join("") : h.slice(0, 6);
  const v = parseInt(n, 16);
  return `rgba(${(v >> 16) & 255}, ${(v >> 8) & 255}, ${v & 255}, ${a})`;
};

export const GradeFootage: React.FC<GradeFootageProps> = ({ children, koreksi, sorot, vinyet = 0, warnaVinyet, id = "grade-footage" }) => {
  const k = { ...KOREKSI_NETRAL, ...koreksi };
  const r = k.eksposur * (1 + 0.08 * k.suhu);
  const g = k.eksposur * (1 - 0.06 * k.tint);
  const b = k.eksposur * (1 - 0.08 * k.suhu);
  const filterId = `${id}-wb`;
  return (
    <AbsoluteFill>
      <svg width={0} height={0} style={{ position: "absolute" }} aria-hidden>
        <filter id={filterId} colorInterpolationFilters="sRGB">
          <feComponentTransfer>
            <feFuncR type="gamma" amplitude={r} exponent={k.gamma} offset={0} />
            <feFuncG type="gamma" amplitude={g} exponent={k.gamma} offset={0} />
            <feFuncB type="gamma" amplitude={b} exponent={k.gamma} offset={0} />
          </feComponentTransfer>
        </filter>
      </svg>
      <AbsoluteFill style={{ filter: `url(#${filterId}) contrast(${k.kontras}) saturate(${k.saturasi})` }}>{children}</AbsoluteFill>
      {sorot ? (
        <AbsoluteFill
          style={{
            mixBlendMode: "soft-light",
            background: `radial-gradient(circle at ${sorot.x * 100}% ${sorot.y * 100}%, rgba(255,255,255,${0.55 * (sorot.kekuatan ?? 0.5)}) 0%, rgba(255,255,255,0) ${sorot.r * 100}%)`,
          }}
        />
      ) : null}
      {vinyet > 0 ? (
        <AbsoluteFill
          style={{ background: `radial-gradient(ellipse at ${sorot ? sorot.x * 100 : 50}% ${sorot ? sorot.y * 100 : 50}%, rgba(0,0,0,0) 45%, ${warnaVinyet ? rgbaDariHex(warnaVinyet, 0.75 * vinyet) : `rgba(0, 0, 0, ${0.75 * vinyet})`} 100%)` }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
