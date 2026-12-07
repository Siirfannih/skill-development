// ArcCursor.tsx — kursor dengan gerak manusiawi: busur Bézier, overshoot 2–3 px, micro-hesitation 3–5 frame sebelum klik,
// click compression 1.0→0.88→1.0. Fisika ada di `lintasanKursor.ts` (murni, teruji); file ini hanya merender.
//
// Aset kursor: (1) `src`/`assetId` + `resolveAsset` bila proyek punya gambar kursor sendiri di asset-manifest
// (disarankan; kategori `media/…`, jangan menggambar ulang kursor macOS/Windows), atau (2) kursor NETRAL bawaan: panah
// geometris sederhana (bukan ikon OS bermerek), warna dari token (`ink` isi, `surface` garis tepi).
// Kursor netral dibuat dari clip-path CSS, bukan <svg>, supaya tidak dibaca sebagai SVG tiruan.
import React from "react";
import { Img, useCurrentFrame, useVideoConfig } from "remotion";
import type { TokenTata } from "../tata-letak/token";
import { poseKursor, rencanaKursor, type LangkahKursor, type OpsiKursor, type Titik } from "./lintasanKursor";

export type ArcCursorProps = OpsiKursor & {
  tema: TokenTata;
  /** posisi awal, 0..1 dari frame */
  dari: Titik;
  langkah: LangkahKursor[];
  /** tinggi kursor sebagai rasio tinggi frame (bawaan 0,034 ≈ 37 px @1080) */
  ukuran?: number;
  /** gambar kursor milik proyek; ujung penunjuk di titik (hotspotX, hotspotY) 0..1 dari gambar */
  src?: string;
  assetId?: string;
  resolveAsset?: (id: string) => string | undefined;
  hotspot?: Titik;
  onPeringatan?: (pesan: string) => void;
  /** cincin klik (token accentPrimary) yang memudar setelah tekan */
  cincin?: boolean;
  style?: React.CSSProperties;
};

// Panah netral: segitiga ramping + ekor, 0..100 koordinat poligon (ujung di 0,0)
const PANAH = "polygon(0% 0%, 0% 82%, 22% 63%, 38% 100%, 54% 93%, 38% 57%, 68% 57%)";

export const ArcCursor: React.FC<ArcCursorProps> = ({
  tema, dari, langkah, ukuran = 0.034, src, assetId, resolveAsset, hotspot = { x: 0, y: 0 }, onPeringatan, cincin = true, style, ...o
}) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const rencana = React.useMemo(() => rencanaKursor(dari, langkah, W, H, o), [dari, langkah, W, H, o.seed, o.mulai, o.lengkung, o.jedaSetelahKlik]);
  React.useEffect(() => {
    rencana.filter((r) => r.terpaksaPendek).forEach((r) => onPeringatan?.(`ArcCursor langkah ${r.indeks}: gerak dipadatkan (at terlalu dekat dari klik/mulai sebelumnya)`));
  }, [rencana, onPeringatan]);
  const p = poseKursor(frame, dari, rencana, W, H, o);
  const tinggi = Math.round(ukuran * H);
  const gambar = src ?? (assetId ? resolveAsset?.(assetId) : undefined);
  React.useEffect(() => {
    if (assetId && !src && !resolveAsset?.(assetId)) onPeringatan?.(`ArcCursor: aset "${assetId}" tidak ditemukan di asset-manifest; memakai kursor netral bawaan`);
  }, [assetId, src, resolveAsset, onPeringatan]);
  const lebar = Math.round(tinggi * 0.72);
  const ring = cincin && p.sejakKlik !== null && p.sejakKlik >= 0 && p.sejakKlik < 14 ? p.sejakKlik / 14 : null;
  const cx = p.x * W, cy = p.y * H;
  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", ...style }}>
      {ring !== null ? (
        <div style={{
          position: "absolute", left: cx, top: cy, width: tinggi * (0.6 + 1.4 * ring), height: tinggi * (0.6 + 1.4 * ring), borderRadius: "50%",
          transform: "translate(-50%, -50%)", border: `${Math.max(2, Math.round(tinggi * 0.07))}px solid ${tema.accentPrimary}`, opacity: 0.7 * (1 - ring), boxSizing: "border-box",
        }} />
      ) : null}
      <div style={{
        position: "absolute", left: cx, top: cy, width: lebar, height: tinggi,
        transform: `translate(${-hotspot.x * lebar}px, ${-hotspot.y * tinggi}px) scale(${p.skala})`,
        transformOrigin: `${hotspot.x * 100}% ${hotspot.y * 100}%`, filter: `drop-shadow(0 ${Math.round(tinggi * 0.08)}px ${Math.round(tinggi * 0.12)}px ${tema.line})`,
      }}>
        {gambar ? (
          <Img src={gambar} style={{ width: "100%", height: "100%", objectFit: "contain" }} />
        ) : (
          <>
            <div style={{ position: "absolute", inset: 0, background: tema.surface, clipPath: PANAH }} />
            <div style={{ position: "absolute", left: "9%", top: "7%", width: "82%", height: "86%", background: tema.ink, clipPath: PANAH }} />
          </>
        )}
      </div>
    </div>
  );
};
