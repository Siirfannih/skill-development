// MediaSlot.tsx — tampilkan aset TERDAFTAR di asset-manifest.json lewat ID buram (Protokol 0/1). Komposisi tidak
// menulis path, tidak menggambar ulang logo/UI. ID tidak ada / verified:false -> melempar MISSING_ASSET_REQUEST
// (render berhenti), tanpa fallback SVG/CSS; gerbang yang sama di sumber: `scripts/gate/dosa.py aset <proyek>`.
// Titik fokus manifes (`focalPoint`) menjadi object-position, jadi crop "cover" menjaga bagian penting.
import React from "react";
import { Img, OffthreadVideo, staticFile, useVideoConfig } from "remotion";

export type EntriAset = {
  id: string;
  category: string;
  type: string;
  /** relatif folder proyek, di bawah assets/verified/ */
  path: string;
  width?: number;
  height?: number;
  focalPoint?: { x: number; y: number };
  verified: boolean;
  source: { origin: string };
};
export type ManifestAset = { version: number; assets: EntriAset[] };
export type AsetSiap = { id: string; src: string; width: number; height: number; fokus: { x: number; y: number }; video: boolean };
export type ResolverAset = (id: string) => AsetSiap;

/** Resolver dari manifes. `keSrc` bawaan `staticFile` (public-dir proyek memuat assets/verified/). Melempar bila aset bolong. */
export const buatResolverAset = (manifest: ManifestAset, keSrc: (path: string) => string = staticFile): ResolverAset => (id) => {
  const e = manifest.assets.find((a) => a.id === id);
  if (!e || e.verified !== true) {
    throw new Error(
      `MISSING_ASSET_REQUEST: "${id}" ${e ? "verified:false" : "tidak ada di asset-manifest.json"}. Jalankan scripts/gate/dosa.py aset <proyek> untuk JSON permintaan; jangan menggambar pengganti.`,
    );
  }
  return {
    id, src: keSrc(e.path), width: e.width ?? 0, height: e.height ?? 0,
    fokus: e.focalPoint ?? { x: 0.5, y: 0.5 }, video: e.type === "video",
  };
};

export type MediaSlotProps = {
  id: string;
  resolve: ResolverAset;
  fit?: "cover" | "contain";
  /** timpa titik fokus manifes (0..1) */
  fokus?: { x: number; y: number };
  /** detik awal (aset video) */
  mulaiDetik?: number;
  /** perbesaran di sekitar titik fokus (1 = utuh); untuk kartu UI mini agar teks capture terbaca */
  zoom?: number;
  style?: React.CSSProperties;
};

export const MediaSlot: React.FC<MediaSlotProps> = ({ id, resolve, fit = "cover", fokus, mulaiDetik = 0, zoom = 1, style }) => {
  const { fps } = useVideoConfig();
  const a = resolve(id);
  const f = fokus ?? a.fokus;
  const gaya: React.CSSProperties = { width: "100%", height: "100%", objectFit: fit, objectPosition: `${f.x * 100}% ${f.y * 100}%`, display: "block",
    ...(zoom !== 1 ? { transform: `scale(${zoom})`, transformOrigin: `${f.x * 100}% ${f.y * 100}%` } : {}), ...style };
  return a.video
    ? <OffthreadVideo src={a.src} startFrom={Math.round(mulaiDetik * fps)} muted style={gaya} />
    : <Img src={a.src} style={gaya} />;
};
