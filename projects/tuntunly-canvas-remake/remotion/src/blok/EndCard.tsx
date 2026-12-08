// EndCard · c07 (rupa = style frame c07 yang lolos): grid portfolio buram naik + cuci putih + kabut putih dari bawah,
// lockup masuk (LockupAnim), pil "Comment CANVAS" pop, kursor You masuk melengkung dan klik di hit, pil berubah bentuk (X01)
// jadi KolomKomentar generik (K8: tanpa logo/merek platform) dan "Canvas" diketik (T11).
import React from "react";
import { Img, staticFile, useVideoConfig } from "remotion";
import { move } from "../toolkit/gerak/curves";
import { TOKENS } from "../ui/tokens";
import { HERO } from "../style/shared";
import { BlokAkar, kedip, ketik, lerp, pop, useF } from "./dasar";
import { KursorKolab } from "./KursorKolab";
import { Lockup } from "./LockupAnim";

const IkonKomentar: React.FC<{ s: number; warna?: string }> = ({ s, warna = "#FFFFFF" }) => (
  <svg width={s} height={s} viewBox="0 0 24 24" fill="none">
    <path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-4.5 4v-4H6.5A2.5 2.5 0 0 1 4 13.5v-8Z" fill={warna} />
  </svg>
);

/** Grid frame buram (latar end card). Gambar = frame video ini sendiri (K5). */
export const GridPortfolio: React.FC<{ gambar: string[]; naik?: number; blur?: number }> = ({ gambar, naik = 1, blur = 14 }) => {
  const TW = 520, GAP = 28;
  if (gambar.length === 0) return null;
  const sel = Array.from({ length: 12 }, (_, k) => gambar[k % gambar.length]);
  return (
    <div
      style={{
        position: "absolute",
        left: "50%",
        top: "50%",
        display: "grid",
        gridTemplateColumns: `repeat(4, ${TW}px)`,
        gap: GAP,
        transform: `translate(-50%, calc(-50% + ${(1 - naik) * 140}px)) scale(1.06)`,
        filter: `blur(${blur}px)`,
      }}
    >
      {sel.map((g, k) => (
        <div key={k} style={{ width: TW, height: (TW * 9) / 16, borderRadius: 14, overflow: "hidden", boxShadow: TOKENS.shadows.s2 }}>
          <Img src={staticFile(g)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
      ))}
    </div>
  );
};

/** Kolom komentar generik: avatar polos, teks diketik, tombol Post (warna merek, bukan warna platform). */
export const KolomKomentar: React.FC<{ f: number; ketikDi: number; teks?: string; s?: number }> = ({ f, ketikDi, teks = "Canvas", s = 1 }) => {
  const isi = ketik(f, ketikDi, teks, 1);
  const siap = isi.length === teks.length;
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 22 * s,
        width: 760 * s,
        height: 112 * s,
        padding: `0 ${30 * s}px 0 ${22 * s}px`,
        borderRadius: 999,
        background: "#FFFFFF",
        border: `2px solid ${TOKENS.colors.border}`,
        boxShadow: TOKENS.shadows.s2,
        fontFamily: HERO.sans,
        boxSizing: "border-box",
      }}
    >
      <div style={{ width: 68 * s, height: 68 * s, borderRadius: "50%", background: "#E4E2DD", display: "flex", alignItems: "flex-end", justifyContent: "center", overflow: "hidden", flexShrink: 0 }}>
        <div style={{ width: 30 * s, height: 30 * s, borderRadius: "50%", background: "#C9C6BF", marginBottom: 8 * s, boxShadow: `0 ${34 * s}px 0 ${12 * s}px #C9C6BF` }} />
      </div>
      <div style={{ flex: 1, fontSize: 44 * s, fontWeight: 500, letterSpacing: "-0.02em", color: HERO.tinta, whiteSpace: "nowrap" }}>
        {isi ? isi : <span style={{ color: TOKENS.colors.ink3 }}>Add a comment…</span>}
        {kedip(f, 14) && <span style={{ display: "inline-block", width: 3 * s, height: 46 * s, marginLeft: 3 * s, verticalAlign: "text-bottom", background: HERO.aksen }} />}
      </div>
      <span style={{ fontSize: 40 * s, fontWeight: 700, color: siap ? HERO.aksen : "#BDB3EE" }}>Post</span>
    </div>
  );
};

export type EndCardProps = {
  gambar: string[];
  /** frame grid naik + lockup masuk */
  mulai?: number;
  /** frame pil muncul */
  pilDi?: number;
  /** frame kursor You mulai masuk */
  kursorDi?: number;
  /** frame klik pil (hit musik) → morph ke kolom komentar */
  klikDi?: number;
  /** lapisan di antara grid buram dan cuci putih (mis. frame adegan sebelumnya yang mundur jadi sel grid) */
  sisip?: React.ReactNode;
  f?: number;
};

export const EndCard: React.FC<EndCardProps> = ({ gambar, mulai = 0, pilDi = 20, kursorDi = 40, klikDi = 70, sisip, f: fProp }) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const naik = move(f, mulai, 24, "heavy");
  const pil = f >= pilDi ? Math.max(0, pop(f, pilDi, 10, 1.06)) : 0;
  const morph = move(f, klikDi + 2, 8, "whip");
  // pertukaran isi hanya ±3 f di puncak morph (micro-blend X01), bukan crossfade
  const tukar = Math.min(1, Math.max(0, (morph - 0.4) * 3));
  const titikPil = { x: 1224, y: 694 };
  const jalur = [
    { x: 1700, y: 1000, at: 0 },
    { x: titikPil.x, y: titikPil.y, at: kursorDi, dur: 16 },
    { x: titikPil.x + 150, y: titikPil.y + 60, at: klikDi + 12, dur: 12 },
  ];
  return (
    <BlokAkar latar="#FFFFFF">
      <GridPortfolio gambar={gambar} naik={naik} />
      {sisip}
      <div style={{ position: "absolute", inset: 0, background: "rgba(255,255,255,0.26)" }} />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(to top, #FFFFFF 0%, #FFFFFF 30%, rgba(255,255,255,0.86) 52%, rgba(255,255,255,0.35) 74%, rgba(255,255,255,0) 100%)",
        }}
      />
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 64, paddingTop: 60 }}>
        <Lockup skala={2.3} mulai={mulai + 6} f={f} />
        <div style={{ position: "relative", height: 113, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${pil})` }}>
          {morph < 1 && (
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 20,
                padding: "26px 46px 26px 38px",
                borderRadius: 999,
                background: HERO.aksen,
                color: "#FFFFFF",
                fontFamily: HERO.sans,
                fontSize: 50,
                fontWeight: 500,
                letterSpacing: "-0.02em",
                boxShadow: TOKENS.shadows.s2,
                whiteSpace: "nowrap",
                transform: `scaleX(${lerp(1, 1.3, morph)}) scaleY(${lerp(1, 0.98, morph)})`,
                opacity: 1 - tukar,
              }}
            >
              <IkonKomentar s={50} />
              <span>
                Comment <span style={{ fontWeight: 800, letterSpacing: "0.01em" }}>CANVAS</span>
              </span>
            </div>
          )}
          {morph > 0 && (
            <div style={{ position: "absolute", transform: `scaleX(${lerp(0.78, 1, morph)})`, opacity: tukar }}>
              <KolomKomentar f={f} ketikDi={klikDi + 4} />
            </div>
          )}
        </div>
      </div>
      <KursorKolab akar={false} f={f} nama="You" jalur={jalur} klik={[klikDi]} skala={2.2} muncul={kursorDi - 1} />
    </BlokAkar>
  );
};
