// ContinuousCameraDrift.tsx — pembungkus yang menjaga frame yang "ditahan" tetap bergerak: slow push-in atau
// parallax drift halus. Tidak ada frame berkecepatan nol (zero-velocity dead frame) di sepanjang durasi.
//
// Mengapa bisa nol-kecepatan-bebas: push-in memakai laju linear (kecepatan konstan > 0, tanpa ease di ujung), dan
// drift memakai gerak elips (|v| = ω·√(A²sin²+B²cos²) >= ω·min(A,B) > 0), bukan dua sinus lepas yang bisa
// berhenti serentak. `reduce` mematikan semuanya untuk adegan yang memang diam (aksesibilitas / pilihan editorial).
//
// DEFAULT, bukan aturan: push 1.00→1.025, amplitudo drift 0,6 % lebar. Semua bisa diubah.
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";

export type DriftMode = "pushIn" | "parallax" | "keduanya";

export type DriftOpsi = {
  mode?: DriftMode;
  /** skala awal dan akhir untuk push-in (>1 = mendekat; <1 = menjauh/pull-out) */
  dari?: number;
  ke?: number;
  /** amplitudo drift sebagai rasio lebar frame (x) dan tinggi frame (y) */
  amplitudoX?: number;
  amplitudoY?: number;
  /** periode satu putaran drift, detik */
  periode?: number;
  /** biji untuk fase awal drift (deterministik) */
  seed?: number;
  /** true: tanpa gerak sama sekali (adegan yang sengaja diam) */
  reduce?: boolean;
};

export const DRIFT_BAWAAN = {
  mode: "pushIn" as DriftMode, dari: 1, ke: 1.025, amplitudoX: 0.006, amplitudoY: 0.0035, periode: 9, seed: 1, reduce: false,
};

export type PoseDrift = { scale: number; x: number; y: number };

/** Pose pada `frame` (0..total) dalam px. Murni; dipakai komponen dan uji. */
export const hitungDrift = (frame: number, total: number, fps: number, W: number, H: number, o: DriftOpsi = {}): PoseDrift => {
  const c = { ...DRIFT_BAWAAN, ...o };
  if (c.reduce) return { scale: 1, x: 0, y: 0 };
  const t = total > 0 ? frame / total : 0;
  const pakaiPush = c.mode === "pushIn" || c.mode === "keduanya";
  const pakaiGeser = c.mode === "parallax" || c.mode === "keduanya";
  // parallax diberi lebihan skala (2 × amplitudo) supaya tepi frame tidak terbuka saat bergeser
  const lebihan = pakaiGeser ? 2 * Math.max(c.amplitudoX, c.amplitudoY) : 0;
  const scale = (pakaiPush ? c.dari + (c.ke - c.dari) * t : 1) + lebihan;
  const w = (2 * Math.PI) / (c.periode * fps);
  const fase = c.seed * 1.7;
  const x = pakaiGeser ? c.amplitudoX * W * Math.cos(w * frame + fase) : 0;
  const y = pakaiGeser ? c.amplitudoY * H * Math.sin(w * frame + fase) : 0;
  return { scale, x, y };
};

/** Kecepatan titik sudut frame (px/frame) antara `frame` dan `frame+1`: ukuran gerak yang benar-benar terlihat. */
export const kecepatanDrift = (frame: number, total: number, fps: number, W: number, H: number, o: DriftOpsi = {}) => {
  const a = hitungDrift(frame, total, fps, W, H, o), b = hitungDrift(frame + 1, total, fps, W, H, o);
  // sudut kanan-atas relatif pusat; posisi = (±W/2, ±H/2)·scale + (x,y)
  const px = (p: PoseDrift) => ({ x: (W / 2) * p.scale + p.x, y: (-H / 2) * p.scale + p.y });
  const pa = px(a), pb = px(b);
  return Math.hypot(pb.x - pa.x, pb.y - pa.y);
};

export type ContinuousCameraDriftProps = DriftOpsi & {
  /** durasi total adegan dalam frame; kosong = durasi komposisi */
  durasi?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
};

export const ContinuousCameraDrift: React.FC<ContinuousCameraDriftProps> = ({ durasi, children, style, ...o }) => {
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const p = hitungDrift(frame, durasi ?? durationInFrames, fps, width, height, o);
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", ...style }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 50%", transform: `translate(${p.x}px, ${p.y}px) scale(${p.scale})`, willChange: "transform" }}>
        {children}
      </div>
    </div>
  );
};
