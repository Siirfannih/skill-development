// PermukaanTaktil.tsx — penerap token `tema.permukaan` (preset opsional di pabrik/tema.ts, Protokol 2): ground terang
// atau gelap, ambient wash dari AKSEN brand, grid titik/kotak, halftone, garis konstruksi, film grain (toolkit/latar/Grain).
// Komponen tidak punya warna sendiri: semua dari tema; tanpa `tema.permukaan` (tanpa preset) hanya ground `surface`.
// Wash bergeser sangat pelan (elips) supaya latar tidak beku. DEFAULT, bukan aturan.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Grain } from "../../../../toolkit/latar/Grain";

export type TokenPermukaan = {
  surface: string;
  ink: string;
  permukaan?: {
    ground: string;
    groundGelap: string;
    grain: number;
    halftoneOpacity: number;
    gridOpacity: number;
    gridJenis: "titik" | "kotak" | "tidak";
    wash: { warna: string; opacity: number; luasPct: number };
    garisKonstruksi?: { inset: number; opacity: number };
  };
};

export type PermukaanTaktilProps = {
  tema: TokenPermukaan;
  /** pakai groundGelap (teks di atasnya harus memakai warna terang dari tema) */
  gelap?: boolean;
  /** pusat wash (0..1) */
  washDi?: { x: number; y: number };
  /** halftone hanya di sisi ini (gradasi ke transparan) */
  halftoneSisi?: "kiri" | "kanan" | "bawah" | "atas";
  /** pengali opacity grain: token preset (0,02–0,04) adalah takaran persepsi; Grain overlay butuh ±3x agar terlihat */
  kekuatanGrain?: number;
  seed?: number;
  children?: React.ReactNode;
};

export const PermukaanTaktil: React.FC<PermukaanTaktilProps> = ({
  tema, gelap = false, washDi = { x: 0.8, y: 0.22 }, halftoneSisi = "kanan", kekuatanGrain = 3, seed = 3, children,
}) => {
  const frame = useCurrentFrame();
  const { fps, width: W } = useVideoConfig();
  const p = tema.permukaan;
  const ground = p ? (gelap ? p.groundGelap : p.ground) : tema.surface;
  const garis = gelap ? tema.surface : tema.ink;
  if (!p) return <AbsoluteFill style={{ background: ground }}>{children}</AbsoluteFill>;
  const w = (2 * Math.PI * frame) / (fps * 14);
  const wx = (washDi.x + 0.02 * Math.cos(w + seed)) * 100, wy = (washDi.y + 0.015 * Math.sin(w + seed)) * 100;
  const r = Math.sqrt(Math.max(0, p.wash.luasPct)) * 100 * 1.25;
  const pitchTitik = Math.round(W * 0.0125), pitchKotak = Math.round(W * 0.025), ht = Math.round(W * 0.0042);
  const arahMask = { kiri: "to left", kanan: "to right", bawah: "to bottom", atas: "to top" }[halftoneSisi];
  const gk = p.garisKonstruksi;
  return (
    <AbsoluteFill style={{ background: ground, overflow: "hidden" }}>
      {p.wash.opacity > 0 ? <AbsoluteFill style={{ background: `radial-gradient(ellipse ${r}% ${r * 1.2}% at ${wx}% ${wy}%, ${p.wash.warna}, transparent 72%)` }} /> : null}
      {p.gridOpacity > 0 && p.gridJenis !== "tidak" ? (
        <AbsoluteFill style={{
          opacity: p.gridOpacity,
          backgroundImage: p.gridJenis === "titik"
            ? `radial-gradient(circle, ${garis} 1.4px, transparent 1.6px)`
            : `linear-gradient(${garis} 1px, transparent 1px), linear-gradient(90deg, ${garis} 1px, transparent 1px)`,
          backgroundSize: p.gridJenis === "titik" ? `${pitchTitik}px ${pitchTitik}px` : `${pitchKotak}px ${pitchKotak}px`,
        }} />
      ) : null}
      {p.halftoneOpacity > 0 ? (
        <AbsoluteFill style={{
          opacity: p.halftoneOpacity,
          backgroundImage: `radial-gradient(circle, ${garis} ${ht * 0.32}px, transparent ${ht * 0.36}px)`,
          backgroundSize: `${ht}px ${ht}px`,
          maskImage: `linear-gradient(${arahMask}, transparent 35%, black 100%)`,
          WebkitMaskImage: `linear-gradient(${arahMask}, transparent 35%, black 100%)`,
        }} />
      ) : null}
      {gk ? (
        <AbsoluteFill style={{ inset: `${gk.inset * 100}%`, width: "auto", height: "auto", border: `1px solid ${garis}`, opacity: gk.opacity, pointerEvents: "none" }} />
      ) : null}
      {children}
      <Grain opacity={Math.min(0.2, p.grain * kekuatanGrain)} seed={seed} blend="overlay" />
    </AbsoluteFill>
  );
};
