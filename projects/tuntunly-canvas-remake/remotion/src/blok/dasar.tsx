// dasar.tsx · bagian bersama pustaka blok (lego). Semua gerak dari toolkit/gerak/curves (motion_lint), semua murni dari frame.
// Prinsip blok: komposisi transparan, digerakkan props (isi, state, frame lokal). Waktu absolut video dan letak di frame
// master TIDAK ada di sini; itu urusan lego.json/storyboard. Prop `f` (opsional) menimpa useCurrentFrame supaya blok bisa
// dipakai statis (thumbnail, artboard) atau dikendalikan progres dari luar.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { CURVE, type CurveName, clamp01, drift, lerp, move } from "../toolkit/gerak/curves";
import { CanvasFonts } from "../style/fonts";

export { CURVE, clamp01, lerp, move };
export type { CurveName };

/** Frame lokal blok: prop `f` bila diberikan, selain itu frame Sequence. */
export const useF = (f?: number) => {
  const cur = useCurrentFrame();
  return f ?? cur;
};

/** Pop berlebih 0 → puncak → 1 (ikon, pil): naik dengan `land`, mengendap dengan `heavy`. */
export const pop = (f: number, start: number, frames = 10, puncak = 1.1) => {
  const a = Math.max(2, Math.round(frames * 0.6));
  const naik = move(f, start, a, "land");
  const turun = move(f, start + a, Math.max(2, frames - a), "heavy");
  return puncak * naik - (puncak - 1) * turun;
};

/** Tekan klik 1 → 0,85 → 1 dalam 4 f (T06). */
export const tekan = (f: number, at: number, dalam = 0.85) =>
  1 - (1 - dalam) * (move(f, at, 2, "whip") - move(f, at + 2, 2, "land"));

/** Akar blok: muat huruf eksplisit (Geist, JetBrains Mono, Manrope) lalu kanvas transparan seukuran komposisi. */
export const BlokAkar: React.FC<{ children: React.ReactNode; latar?: string; style?: React.CSSProperties }> = ({
  children,
  latar,
  style,
}) => (
  <CanvasFonts>
    <AbsoluteFill style={{ backgroundColor: latar, overflow: "hidden", ...style }}>{children}</AbsoluteFill>
  </CanvasFonts>
);

// ---------- Kamera 2D (pola Papan / style c03: satu transform pada dunia) ----------

/** Satu kunci kamera: mulai pindah di `at` (frame lokal) selama `dur` f menuju titik dunia (x, y) dengan skala s.
 *  `mode: "alir"` menjalankan pegas teredam kritis yang membawa posisi dan kecepatan antar kunci (sinambung C¹, tanpa henti-mulai);
 *  `mode: "keluar"` mempercepat keluar ke kunci akhir (biasanya kurva `leave`) untuk menyatu dengan cut/transisi. */
export type KunciKamera = {
  at: number;
  dur?: number;
  x: number;
  y: number;
  s: number;
  kurva?: CurveName;
  mode?: "alir" | "keluar";
  respons?: number;
};

const stepSpring = (d: number, vel: number, dt: number, resp: number): [number, number] => {
  if (dt <= 0) return [d, vel];
  const w = (2 * Math.PI) / Math.max(0.05, resp);
  const e = Math.exp(-w * dt);
  const b = vel + w * d;
  return [e * (d + b * dt), e * (vel - b * w * dt)];
};

/** Keadaan kamera di frame f. Skala diinterpolasi di ruang log (zoom terasa rata).
 *  Bila ada kunci bermode `"alir"`/`"keluar"`, dipakai pegas pembawa kecepatan + akselerasi keluar; selain itu lerp per kunci. */
export const kameraDi = (keys: KunciKamera[], f: number, fps = 30) => {
  if (keys.length === 0) return { x: 960, y: 540, s: 1 };
  const pakaiAlir = keys.some((k) => k.mode === "alir" || k.mode === "keluar");
  if (!pakaiAlir) {
    let x = keys[0].x, y = keys[0].y, ls = Math.log(keys[0].s);
    for (let i = 1; i < keys.length; i++) {
      const k = keys[i];
      const p = move(f, k.at, k.dur ?? 24, k.kurva ?? "heavy");
      x = lerp(x, k.x, p);
      y = lerp(y, k.y, p);
      ls = lerp(ls, Math.log(k.s), p);
    }
    return { x, y, s: Math.exp(ls) };
  }

  let x = keys[0].x, y = keys[0].y, ls = Math.log(keys[0].s);
  let vx = 0, vy = 0, vls = 0;
  const alir = keys.filter((k) => k.mode !== "keluar");
  for (let i = 0; i < alir.length && f >= alir[i].at; i++) {
    const k = alir[i];
    const end = Math.min(f, alir[i + 1]?.at ?? f);
    const dt = Math.max(0, end - k.at) / fps;
    const resp = k.respons ?? 0.45;
    const [dx, nvx] = stepSpring(x - k.x, vx, dt, resp);
    const [dy, nvy] = stepSpring(y - k.y, vy, dt, resp);
    const [dl, nvls] = stepSpring(ls - Math.log(k.s), vls, dt, resp);
    x = k.x + dx; vx = nvx;
    y = k.y + dy; vy = nvy;
    ls = Math.log(k.s) + dl; vls = nvls;
  }
  for (const k of keys) {
    if (k.mode !== "keluar" || f <= k.at) continue;
    const p = move(f, k.at, k.dur ?? 10, k.kurva ?? "leave");
    x = lerp(x, k.x, p);
    y = lerp(y, k.y, p);
    ls = lerp(ls, Math.log(k.s), p);
  }
  return { x, y, s: Math.exp(ls) };
};

/** Dunia W×H dilihat kamera: titik (x, y) dunia di tengah layar, skala s. `napas` = drift px saat hold (C19). */
export const Kamera2D: React.FC<{
  keys?: KunciKamera[];
  f: number;
  dunia?: { w: number; h: number };
  layar?: { w: number; h: number };
  napas?: number;
  children: React.ReactNode;
}> = ({ keys = [], f, dunia = { w: 1920, h: 1080 }, layar = { w: 1920, h: 1080 }, napas = 0, children }) => {
  const { fps } = useVideoConfig();
  const c = keys.length ? kameraDi(keys, f, fps) : { x: dunia.w / 2, y: dunia.h / 2, s: 1 };
  const d = napas ? drift(f, fps, napas, 3) : { x: 0, y: 0 };
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: dunia.w,
        height: dunia.h,
        transformOrigin: "0 0",
        transform: `translate(${layar.w / 2 + d.x}px, ${layar.h / 2 + d.y}px) scale(${c.s}) translate(${-c.x}px, ${-c.y}px)`,
      }}
    >
      {children}
    </div>
  );
};

/** Bingkai mini: tampilkan blok 1920×1080 lain sebagai thumbnail berisi frame nyata (artboard, preview, kartu wall). */
export const Mini: React.FC<{ w: number; children: React.ReactNode; latar?: string; radius?: number; style?: React.CSSProperties }> = ({
  w,
  children,
  latar = "#FFFFFF",
  radius = 0,
  style,
}) => {
  const s = w / 1920;
  return (
    <div style={{ position: "relative", width: w, height: (w * 9) / 16, overflow: "hidden", background: latar, borderRadius: radius, ...style }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${s})` }}>
        {children}
      </div>
    </div>
  );
};

/** Ketik deterministik: jumlah karakter terlihat (1–2 karakter/f, T11). */
export const ketik = (f: number, mulai: number, teks: string, cpf = 1.5) =>
  teks.slice(0, Math.max(0, Math.min(teks.length, Math.floor((f - mulai) * cpf))));

export const kedip = (f: number, periode = 16) => Math.floor(f / periode) % 2 === 0;
