// JudulEditorial.tsx — judul display + kata aksen menurut TOKEN preset (pabrik/tema.ts, Protokol 3): huruf display,
// peran aksen (italic / bobot / tulisan-tangan dengan fallback), rasio em, line-height, ukuran display, dan gerak masuk
// (kurva + durasi + stagger @30 fps) dibaca dari tema. Komposisi hanya memberi teks dan penanda aksen.
// Tiap kata naik dari dalam masker baris (tanpa clip-wipe yang memotong huruf di posisi akhir: masker diberi ruang
// atas/bawah untuk ascender/descender italic). Warna dari tema saja. DEFAULT, bukan aturan.
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { move, type CurveName } from "../../curves";

export type SegmenJudul = { t: string; aksen?: boolean };

export type TokenJudul = {
  accentPrimary: string;
  ink: string;
  surface: string;
  tipografi: { display: string; body: string; accentFont?: string };
  aksenTipe?: { peran: "italic" | "tulisan-tangan" | "bobot"; rasioEm: number; belumDitentukan?: boolean; fallback?: { font: string; gaya: "italic" | "normal" } };
  ukuranTipe?: { displayPctLebar?: number; lineHeight?: number };
  gerak?: { kurvaMasuk: CurveName; masuk30: number; stagger30: number };
};

export type JudulEditorialProps = {
  tema: TokenJudul;
  /** baris -> segmen; segmen `aksen` memakai peran aksen preset */
  baris: SegmenJudul[][];
  /** pengali ukuran display preset (hero > 1) */
  skala?: number;
  /** ukuran px eksplisit (menimpa preset) */
  ukuranPx?: number;
  /** di atas ground gelap: teks memakai surface */
  gelap?: boolean;
  /** kata aksen berwarna accentPrimary (bawaan) atau sama dengan teks */
  aksenBerwarna?: boolean;
  rata?: "kiri" | "tengah";
  from?: number;
  style?: React.CSSProperties;
};

const fr30 = (n: number, fps: number) => (n === 0 ? 0 : Math.max(1, Math.round((n * fps) / 30)));

export const JudulEditorial: React.FC<JudulEditorialProps> = ({
  tema, baris, skala = 1, ukuranPx, gelap = false, aksenBerwarna = true, rata = "kiri", from = 0, style,
}) => {
  const frame = useCurrentFrame() - from;
  const { width: W, fps } = useVideoConfig();
  const ukuran = ukuranPx ?? Math.round((tema.ukuranTipe?.displayPctLebar ?? 0.05) * W * skala);
  const lh = tema.ukuranTipe?.lineHeight ?? 1.08;
  const g = tema.gerak ?? { kurvaMasuk: "reveal" as CurveName, masuk30: 18, stagger30: 6 };
  const masuk = fr30(g.masuk30, fps), stagger = fr30(g.stagger30, fps);
  const a = tema.aksenTipe;
  const pakaiFallback = a?.peran === "tulisan-tangan" && (a.belumDitentukan || !tema.tipografi.accentFont);
  const hurufAksen = pakaiFallback ? a?.fallback?.font ?? tema.tipografi.display : tema.tipografi.accentFont ?? tema.tipografi.display;
  const gayaAksen: React.CSSProperties = {
    fontFamily: a?.peran === "bobot" ? tema.tipografi.display : hurufAksen,
    fontStyle: a?.peran === "italic" || (pakaiFallback && a?.fallback?.gaya === "italic") ? "italic" : "normal",
    fontWeight: a?.peran === "bobot" ? 700 : undefined,
    fontSize: `${a?.rasioEm ?? 1}em`,
    color: aksenBerwarna ? tema.accentPrimary : undefined,
  };
  const teks = gelap ? tema.surface : tema.ink;
  let i = 0;
  return (
    <div style={{ fontFamily: tema.tipografi.display, fontSize: ukuran, lineHeight: lh, color: teks, letterSpacing: "-0.01em", textAlign: rata === "tengah" ? "center" : "left", ...style }}>
      {baris.map((segmen, b) => (
        <div key={b} style={{ overflow: "hidden", padding: "0.12em 0.06em 0.16em", margin: "-0.12em -0.06em -0.16em" }}>
          {segmen.flatMap((s, k) => s.t.split(/(\s+)/).filter(Boolean).map((kata, j) => {
            if (/^\s+$/.test(kata)) return <span key={`${k}-${j}`}>{" "}</span>;
            const p = move(frame, (i++) * stagger, masuk, g.kurvaMasuk);
            return (
              <span key={`${k}-${j}`} style={{ display: "inline-block", transform: `translateY(${(1 - p) * 0.9}em)`, opacity: Math.min(1, p * 1.6), ...(s.aksen ? gayaAksen : {}) }}>
                {kata}
              </span>
            );
          }))}
        </div>
      ))}
    </div>
  );
};
