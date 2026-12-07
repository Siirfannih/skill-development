// TalkingHeadProgressTrack.tsx — rel progres horizontal tipis di area aman bawah talking-head: garis tipis, titik langkah,
// label bersih. Pengganti pill bar 30 px (`Rel` proyek siirfan: pil kecil di bawah, aktif = biru token proyek).
// Tidak ada pil, tidak ada kotak latar: garis 3 px + titik 14 px + label teks dengan bayangan lembut dari token.
// Semua warna dari `tema` (accentPrimary = bagian terisi dan titik lewat; label/rel kosong memakai surface/ink menurut `footage` gelap/terang, dengan halo dan scrim tipis agar terbaca di atas footage ramai).
//
// Dikunci ke frame lewat props: `langkah[i].dari` = frame saat langkah i menjadi aktif. Tidak membaca audio.
// Titik aktif berdenyut halus terus-menerus (tidak beku selama langkah ditahan). DEFAULT, bukan aturan.
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { speedMove } from "../inti/SpeedGraphEase";
import type { TokenTata } from "../tata-letak/token";

export type LangkahRel = { label: string; dari: number };

export type RelProgres = {
  /** indeks langkah aktif (pecahan saat berpindah) */
  posisi: number;
  /** 0..1 fraksi isi rel menuju langkah aktif */
  isi: number;
  aktif: number;
};

/** Posisi rel pada `frame`: berpindah dari langkah i-1 ke i dalam `geser` frame dengan snappyOut. Murni. */
export const posisiRel = (frame: number, langkah: LangkahRel[], geser = 14): RelProgres => {
  if (!langkah.length) return { posisi: 0, isi: 0, aktif: -1 };
  let a = -1;
  for (let i = 0; i < langkah.length; i++) if (frame >= langkah[i].dari) a = i;
  if (a < 0) return { posisi: 0, isi: 0, aktif: -1 };
  const dari = Math.max(0, a - 1);
  const t = a === 0 ? 1 : speedMove(frame, langkah[a].dari, geser, "snappyOut");
  const posisi = dari + (a - dari) * t;
  return { posisi, isi: langkah.length > 1 ? posisi / (langkah.length - 1) : 1, aktif: a };
};

export type TalkingHeadProgressTrackProps = {
  tema: TokenTata;
  langkah: LangkahRel[];
  /** lebar rel sebagai rasio lebar frame */
  lebar?: number;
  /** jarak dari tepi bawah frame sebagai rasio tinggi; kosong = tema.ruangAman.y + 0,02 */
  bawah?: number;
  /** lama fade-in rel (frame) */
  masuk?: number;
  /** frame mulai tampil */
  from?: number;
  /** ukuran huruf label sebagai rasio tinggi frame (bawaan 0,024 ≈ 26 px @1080) */
  hurufLabel?: number;
  /** label hanya untuk langkah aktif + yang sudah lewat */
  labelSemua?: boolean;
  /**
   * Kecerahan footage di belakang rel. "gelap" (bawaan): label memakai `surface`, halo `ink`; "terang": kebalikannya.
   * Footage talking-head hampir selalu ramai di bawah (tangan, baju), jadi label selalu diberi halo.
   */
  footage?: "gelap" | "terang";
  /** gradien tipis dari tepi bawah (token `ink`/`surface` sesuai `footage`) agar rel terbaca; false = tanpa */
  scrim?: boolean;
};

export const TalkingHeadProgressTrack: React.FC<TalkingHeadProgressTrackProps> = ({
  tema, langkah, lebar = 0.58, bawah, masuk = 14, from = 0, hurufLabel = 0.024, labelSemua = true, footage = "gelap", scrim = true,
}) => {
  const frame = useCurrentFrame() - from;
  const { width: W, height: H, fps } = useVideoConfig();
  if (frame < 0 || langkah.length === 0) return null;
  const r = posisiRel(frame, langkah);
  const hadir = speedMove(frame, 0, masuk, "snappyOut");
  const lebarPx = Math.round(lebar * W);
  const titik = Math.max(10, Math.round(H * 0.013)), garis = Math.max(3, Math.round(H * 0.0038));
  const fs = Math.round(hurufLabel * H);
  const bawahPx = Math.round((bawah ?? tema.ruangAman.y + 0.02) * H);
  const n = langkah.length;
  const teks = footage === "gelap" ? tema.surface : tema.ink, halo = footage === "gelap" ? tema.ink : tema.surface;
  const teksRedup = footage === "gelap" ? tema.surfaceAlt : tema.inkMuted;
  const xDi = (i: number) => (n === 1 ? lebarPx / 2 : (i / (n - 1)) * lebarPx);
  const denyut = 0.5 + 0.5 * Math.sin((frame / fps) * 2 * Math.PI * 0.8);
  return (
    <>
    {scrim ? <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: Math.round(H * 0.24), opacity: hadir, pointerEvents: "none", background: `linear-gradient(to top, color-mix(in srgb, ${halo} 62%, transparent), transparent)` }} /> : null}
    <div style={{ position: "absolute", left: "50%", bottom: bawahPx, width: lebarPx, marginLeft: -lebarPx / 2, height: titik * 2 + fs * 2.2, opacity: hadir, transform: `translateY(${(1 - hadir) * 14}px)`, pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: titik - garis / 2, height: garis, borderRadius: garis, background: teksRedup, opacity: 0.55 }} />
      <div style={{ position: "absolute", left: 0, top: titik - garis / 2, width: Math.max(0, r.isi) * lebarPx, height: garis, borderRadius: garis, background: tema.accentPrimary }} />
      {langkah.map((l, i) => {
        const lewat = i <= r.posisi + 1e-6, aktif = i === r.aktif;
        const tampilLabel = labelSemua || lewat;
        return (
          <React.Fragment key={i}>
            <div style={{
              position: "absolute", left: xDi(i) - titik / 2, top: titik - titik / 2, width: titik, height: titik, borderRadius: "50%", boxSizing: "border-box",
              background: lewat ? tema.accentPrimary : halo, border: `${garis}px solid ${lewat ? teks : teksRedup}`,
              boxShadow: aktif ? `0 0 0 ${Math.round(titik * (0.35 + 0.35 * denyut))}px color-mix(in srgb, ${teksRedup} 45%, transparent)` : "none",
            }} />
            {tampilLabel ? (
              <div style={{
                position: "absolute", left: xDi(i) - lebarPx / (2 * Math.max(1, n)), width: lebarPx / Math.max(1, n), top: titik * 2 + fs * 0.35, textAlign: "center",
                fontFamily: tema.tipografi.body, fontSize: fs, lineHeight: 1.15, fontWeight: aktif ? 700 : 500, color: aktif ? teks : teksRedup,
                textShadow: `0 0 ${Math.round(fs * 0.5)}px ${halo}, 0 0 ${Math.round(fs * 0.25)}px ${halo}`, overflowWrap: "anywhere",
              }}>{l.label}</div>
            ) : null}
          </React.Fragment>
        );
      })}
    </div>
    </>
  );
};
