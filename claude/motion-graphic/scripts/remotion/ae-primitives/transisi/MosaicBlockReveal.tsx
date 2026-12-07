// MosaicBlockReveal.tsx — adegan baru terbuka lewat blok mosaik ASIMETRIS (lebar kolom dan tinggi baris tidak sama),
// 6–10 frame. Tiap blok terbuka seketika pada frame acaknya (deterministik per `seed`) dan menyala sesaat dengan warna
// token. Adegan lama tetap di bawah (dirender pemanggil), seperti `GridFlashReveal`.
//
// Beda dengan GridFlashReveal: petak sama besar + kilat putih vs blok tak sama besar yang meletup acak, lebih patah dan kasar.
// DEFAULT, bukan aturan: 8 frame, 6 kolom × 4 baris, nyala 2 frame. Durasi dijepit ke [6, 10] hanya oleh `jepit` (bawaan true).
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { acakBerbiji } from "../inti/acak";
import type { TokenTata } from "../tata-letak/token";

export type BlokMosaik = { x: number; y: number; w: number; h: number; mulai: number };

export type SusunMosaikOpsi = {
  lebar: number; tinggi: number;
  kolom?: number; baris?: number;
  seed?: number;
  /** durasi total dalam frame (blok terakhir selesai persis di sini) */
  durasi?: number;
  /** frame sebuah blok "menyala" setelah terbuka; blok terakhir mulai paling lambat durasi - nyala */
  nyala?: number;
  /** 0..1: seberapa tak rata ukuran blok (0 = grid sama rata) */
  asimetri?: number;
};

export const MOSAIK_BAWAAN = { kolom: 6, baris: 4, durasi: 8, nyala: 2, asimetri: 0.8, minFrame: 6, maksFrame: 10 } as const;

const potong = (total: number, n: number, asimetri: number, rnd: () => number) => {
  const bobot = Array.from({ length: n }, () => 1 + asimetri * (rnd() * 2 - 1) * 0.9 + (rnd() < 0.2 ? asimetri * 0.8 : 0));
  const jum = bobot.reduce((a, b) => a + b, 0);
  let acc = 0;
  return bobot.map((b) => { const a = acc; acc += (b / jum) * total; return [a, (b / jum) * total] as const; });
};

/** Susunan blok + frame mulai tiap blok. Murni dan deterministik per seed. */
export const susunMosaik = (o: SusunMosaikOpsi): BlokMosaik[] => {
  const C = o.kolom ?? MOSAIK_BAWAAN.kolom, R = o.baris ?? MOSAIK_BAWAAN.baris;
  const D = Math.max(1, Math.round(o.durasi ?? MOSAIK_BAWAAN.durasi));
  const nyala = Math.min(o.nyala ?? MOSAIK_BAWAAN.nyala, D);
  const asim = Math.min(1, Math.max(0, o.asimetri ?? MOSAIK_BAWAAN.asimetri));
  const rnd = acakBerbiji((o.seed ?? 1) * 2654435761);
  const kol = potong(o.lebar, C, asim, rnd), bar = potong(o.tinggi, R, asim, rnd);
  const blok: BlokMosaik[] = [];
  for (let i = 0; i < C; i++) for (let j = 0; j < R; j++) {
    const mulai = Math.floor(rnd() * (D - nyala + 1));
    blok.push({ x: kol[i][0], y: bar[j][0], w: kol[i][1], h: bar[j][1], mulai });
  }
  // jaminan: ada blok yang mulai di frame terakhir yang diizinkan, dan satu di frame 0 (transisi tidak "menggantung")
  const idxAkhir = Math.floor(rnd() * blok.length);
  blok[idxAkhir].mulai = D - nyala;
  const idxAwal = (idxAkhir + 1 + Math.floor(rnd() * (blok.length - 1))) % blok.length;
  blok[idxAwal].mulai = 0;
  return blok;
};

/** Frame lokal pertama di mana SEMUA blok sudah terbuka (= durasi efektif transisi). */
export const durasiEfektifMosaik = (b: BlokMosaik[], nyala = MOSAIK_BAWAAN.nyala) => Math.max(...b.map((x) => x.mulai)) + nyala;

/** Jepit durasi ke 6–10 frame (rentang yang diminta mandat); fps lain: skala dari @30. */
export const jepitDurasiMosaik = (d: number) => Math.min(MOSAIK_BAWAAN.maksFrame, Math.max(MOSAIK_BAWAAN.minFrame, Math.round(d)));

export type MosaicBlockRevealProps = {
  /** token proyek; warna nyala diambil dari sini (tidak ada warna bawaan) */
  tema: TokenTata;
  /** frame lokal mulai */
  from?: number;
  durasi?: number;
  kolom?: number;
  baris?: number;
  seed?: number;
  nyala?: number;
  asimetri?: number;
  /** token mana yang dipakai untuk nyala blok; "none" = tanpa nyala */
  warnaNyala?: "accentPrimary" | "ink" | "surfaceAlt" | "none";
  /** true (bawaan): durasi dijepit 6–10 frame */
  jepit?: boolean;
  children: React.ReactNode;
};

export const MosaicBlockReveal: React.FC<MosaicBlockRevealProps> = ({
  tema, from = 0, durasi = MOSAIK_BAWAAN.durasi, kolom, baris, seed = 1, nyala = MOSAIK_BAWAAN.nyala, asimetri, warnaNyala = "accentPrimary", jepit = true, children,
}) => {
  const frame = useCurrentFrame() - from;
  const { width: W, height: H } = useVideoConfig();
  const full: React.CSSProperties = { position: "absolute", inset: 0 };
  const D = jepit ? jepitDurasiMosaik(durasi) : Math.round(durasi);
  if (frame < 0) return null;
  if (frame >= D) return <div style={full}>{children}</div>;
  const blok = susunMosaik({ lebar: W, tinggi: H, kolom, baris, seed, durasi: D, nyala, asimetri });
  let path = "";
  const kilat: React.ReactNode[] = [];
  blok.forEach((b, i) => {
    if (frame >= b.mulai) {
      path += `M${b.x.toFixed(1)} ${b.y.toFixed(1)}h${(b.w + 1).toFixed(1)}v${(b.h + 1).toFixed(1)}h${(-(b.w + 1)).toFixed(1)}Z`;
      const umur = frame - b.mulai;
      if (warnaNyala !== "none" && umur < nyala) {
        kilat.push(<rect key={i} x={b.x} y={b.y} width={b.w + 0.5} height={b.h + 0.5} fill={tema[warnaNyala]} opacity={0.55 * (1 - umur / nyala)} />);
      }
    }
  });
  return (
    <div style={full}>
      {path ? <div style={{ ...full, clipPath: `path('${path}')` }}>{children}</div> : null}
      {kilat.length ? <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={full} aria-hidden>{kilat}</svg> : null}
    </div>
  );
};
