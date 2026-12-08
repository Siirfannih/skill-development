// ShellKanvas · shell v16 (tab Canvas, Claude MCP tersambung) + papan Canvas: empat artboard berisi frame video ini sendiri
// (01 Hook / 02 Problem / 03 Connect / 04 CTA, STORYBOARD §6), kartu "Artboard Rules" dengan pil status asli komponen.
// Cek → perbaiki (GAP 2b.1): garis pindai violet lewat artboard, artboard 03 ditandai amber "Needs review · headline clipped"
// (baris "plugs into [ikon]" tergeser sehingga ubin ChatGPT terpotong tepi), kursor Claude menyeret baris ke tengah,
// kotak berubah hijau "Passed ✓" dan pil kartu "Check & Recheck Passed ✓".
import React from "react";
import { useVideoConfig } from "remotion";
import { move, react } from "../toolkit/gerak/curves";
import { CanvasBoardView } from "../ui/CanvasBoardView";
import { TuntunlyBuddy } from "../ui/TuntunlyBuddy";
import { TuntunlyUnifiedShell } from "../ui/TuntunlyUnifiedShell";
import { TOKENS } from "../ui/tokens";
import { GridPutih } from "../style/shared";
import { BlokAkar, Kamera2D, type KunciKamera, Mini, lerp, pop, useF } from "./dasar";
import { KTBaris, type TokenKT } from "./KTBaris";
import { KursorKolab } from "./KursorKolab";
import { JendelaChat } from "./ChatGelap";
import { EndCard } from "./EndCard";

/** Artboard di dunia (px, ruang papan setelah rail 56 px dan top bar 52 px). */
export const ARTBOARD = { w: 560, gap: 44, x0: 110, y0: 120 };
export const artboardPos = (i: number) => ({
  x: ARTBOARD.x0 + (i % 2) * (ARTBOARD.w + ARTBOARD.gap),
  y: ARTBOARD.y0 + Math.floor(i / 2) * ((ARTBOARD.w * 9) / 16 + 92),
});
/** Titik tengah artboard i di dunia penuh 1920×1080 (untuk kunci kamera). */
export const tengahArtboard = (i: number) => {
  const p = artboardPos(i);
  return { x: 56 + p.x + ARTBOARD.w / 2, y: 52 + p.y + (ARTBOARD.w * 9) / 32 };
};

const JUDUL = ["01 Hook", "02 Problem", "03 Connect", "04 CTA"];
const GESER_03 = 480; // menggeser headline kanan sehingga ikon ChatGPT benar-benar terpotong tepi kanan sebelum diperbaiki

const T_HOOK: TokenKT[] = [
  { teks: "Your", at: 0 },
  { ikon: ["claude", "chatgpt"], at: 0 },
  { teks: "AI", at: 0 },
  { teks: "can", at: 0 },
  { teks: "edit", at: 0, aksen: true },
  { teks: "video", at: 0, aksen: true },
  { teks: "now", at: 0 },
];
const T_CONNECT: TokenKT[] = [
  { teks: "It", at: 0 },
  { teks: "plugs", at: 0, aksen: true },
  { teks: "into", at: 0 },
  { ikon: ["claude", "chatgpt"], at: 0 },
];

export type ShellKanvasProps = {
  /** isi frame artboard (node 1920×1080 per artboard); default = KT hook, chat gelap, connect, end card dari pemanggil */
  isiArtboard?: (React.ReactNode | undefined)[];
  /** frame artboard muncul satu per satu (react) */
  artboardMasuk?: number;
  /** frame kartu Artboard Rules masuk + mulai pindai */
  cekMulai?: number;
  /** frame artboard 03 ditandai amber */
  tandaiDi?: number;
  /** frame kursor Claude mulai menyeret baris (12 f, land) */
  seretDi?: number;
  /** frame lulus (hijau) */
  lulusDi?: number;
  /** frame pil kartu Artboard Rules menjadi "Check & Recheck Passed ✓" (bawaan = lulusDi) */
  kartuLulusDi?: number;
  kamera?: KunciKamera[];
  f?: number;
};

const ChipStatus: React.FC<{ lulus: number; teksAmber: string; teksLulus: string; s?: number }> = ({ lulus, teksAmber, teksLulus, s = 1 }) => (
  <div
    style={{
      display: "inline-flex",
      alignItems: "center",
      padding: `${4 * s}px ${12 * s}px`,
      borderRadius: TOKENS.radii.pill,
      backgroundColor: lulus ? TOKENS.colors.tracks.audioBg : TOKENS.colors.tracks.amberBg,
      color: lulus ? TOKENS.colors.tracks.audioAccent : TOKENS.colors.tracks.amberAccent,
      fontSize: 12 * s,
      fontWeight: 600,
      whiteSpace: "nowrap",
      border: `1px solid ${lulus ? TOKENS.colors.tracks.audioAccent : TOKENS.colors.tracks.amberAccent}44`,
    }}
  >
    {lulus ? teksLulus : teksAmber}
  </div>
);

export const ShellKanvas: React.FC<ShellKanvasProps> = ({
  isiArtboard = [],
  artboardMasuk = 0,
  cekMulai,
  tandaiDi,
  seretDi,
  lulusDi,
  kartuLulusDi,
  kamera = [],
  f: fProp,
}) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const tinggi = (ARTBOARD.w * 9) / 16;
  const geser = seretDi === undefined ? 1 : 1 - move(f, seretDi, 12, "land");
  const salah = tandaiDi !== undefined && f >= tandaiDi;
  const lulus = lulusDi !== undefined && f >= lulusDi;
  const kartuLulus = (kartuLulusDi ?? lulusDi) !== undefined && f >= (kartuLulusDi ?? lulusDi)!;
  const tanda = salah ? pop(f, tandaiDi!, 8, 1.06) : 0;

  // kursor Claude: tiba di ubin terpotong, tekan, seret ke tengah bersama baris
  const p3 = artboardPos(2);
  const sk = ARTBOARD.w / 1920;
  const tepiKanan = { x: p3.x + ARTBOARD.w - 22, y: p3.y + 38 + tinggi / 2 + 14 };
  const jalurClaude =
    seretDi !== undefined
      ? [
          { x: tepiKanan.x + 260, y: tepiKanan.y + 200, at: 0 },
          { x: tepiKanan.x, y: tepiKanan.y, at: seretDi - 14, dur: 11 },
          { x: tepiKanan.x - GESER_03 * sk, y: tepiKanan.y, at: seretDi, dur: 12 },
          { x: tepiKanan.x - GESER_03 * sk + 120, y: tepiKanan.y + 150, at: (lulusDi ?? seretDi + 20) + 6, dur: 14 },
        ]
      : [];

  const isiBawaan = (i: number): React.ReactNode => {
    if (isiArtboard[i]) return isiArtboard[i];
    if (i === 0)
      return (
        <>
          <GridPutih sel={60} />
          <KTBaris akar={false} f={999} token={T_HOOK} ukuran={104} pilih={{ dari: 4, sampai: 5, di: 0 }} />
        </>
      );
    if (i === 1) return <JendelaChat f={0} mode="balasan" />;
    if (i === 3) return <EndCard gambar={[]} f={300} pilDi={0} kursorDi={9999} klikDi={9999} />;
    if (i === 2)
      return (
        <>
          <div style={{ position: "absolute", inset: 0, background: TOKENS.colors.canvasBg, backgroundImage: `radial-gradient(${TOKENS.colors.borderStrong} 2px, transparent 2px)`, backgroundSize: "48px 48px" }} />
          <div style={{ position: "absolute", inset: 0, transform: `translateX(${GESER_03 * geser}px)` }}>
            <div style={{ position: "absolute", inset: 0, transform: "translateY(-54px)" }}>
              <KTBaris akar={false} f={999} token={T_CONNECT} ukuran={144} />
            </div>
            <div style={{ position: "absolute", left: 0, right: 0, top: "59%", textAlign: "center", fontFamily: TOKENS.fonts.sans, fontSize: 82, fontWeight: 500, letterSpacing: "-0.03em", color: TOKENS.colors.ink2 }}>
              the <span style={{ color: TOKENS.colors.accent, fontWeight: 700 }}>AI</span> you already use
            </div>
          </div>
        </>
      );
    return null;
  };

  const papan = (
    <div style={{ position: "absolute", inset: 0 }}>
      {JUDUL.map((j, i) => {
        const p = artboardPos(i);
        const at = artboardMasuk + react(i, fps);
        const m = move(f, at, 10, "land");
        const ini03 = i === 2;
        const warnaKotak = ini03 && salah ? (lulus ? TOKENS.colors.tracks.audioAccent : TOKENS.colors.tracks.amberAccent) : TOKENS.colors.border;
        return (
          <div key={j} style={{ position: "absolute", left: p.x, top: p.y, opacity: f >= at ? 1 : 0, transform: `translateY(${(1 - m) * 24}px)` }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10, height: 30, marginBottom: 8 }}>
              <span style={{ fontSize: 18, fontWeight: 600, color: TOKENS.colors.ink2 }}>{j}</span>
              {ini03 && salah && (
                <span style={{ transform: `scale(${tanda})`, transformOrigin: "0 50%" }}>
                  <ChipStatus lulus={lulus ? 1 : 0} teksAmber="Needs review · headline clipped" teksLulus="Passed ✓" s={1.4} />
                </span>
              )}
            </div>
            <div
              style={{
                position: "relative",
                borderRadius: 10,
                boxShadow: TOKENS.shadows.s1,
                outline: ini03 && salah ? `${3 * tanda}px solid ${warnaKotak}` : `1px solid ${TOKENS.colors.border}`,
                outlineOffset: ini03 && salah ? 4 : 0,
              }}
            >
              <Mini w={ARTBOARD.w} radius={10}>
                {isiBawaan(i)}
              </Mini>
            </div>
          </div>
        );
      })}

      {/* garis pindai violet: 4 f per artboard */}
      {cekMulai !== undefined &&
        JUDUL.map((_, i) => {
          const at = cekMulai + 6 + i * 4; // motion-ok: pindai berurutan berirama tetap (mesin), bukan reaksi organik
          const t = move(f, at, 4, "whip");
          if (f < at || f > at + 5) return null;
          const p = artboardPos(i);
          return (
            <div key={i} style={{ position: "absolute", left: p.x + lerp(0, ARTBOARD.w, t), top: p.y + 38, width: 3, height: tinggi, background: TOKENS.colors.accent }} />
          );
        })}

      {/* kartu Artboard Rules (isi dari CanvasBoardView bawaan, status dari komponen asli) */}
      {cekMulai !== undefined && (
        <div
          style={{
            position: "absolute",
            left: 1300,
            top: 150,
            width: 380,
            background: TOKENS.colors.surface,
            border: `1px solid ${TOKENS.colors.border}`,
            borderRadius: TOKENS.radii.card,
            boxShadow: TOKENS.shadows.s2,
            padding: 22,
            opacity: f >= cekMulai ? 1 : 0,
            transform: `translateX(${(1 - move(f, cekMulai, 10, "land")) * 60}px)`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 14 }}>
            <TuntunlyBuddy role="plan" expression={kartuLulus ? "proud" : "checking"} size={48} frame={f} badge />
            <div>
              <div style={{ fontSize: 13, fontFamily: TOKENS.fonts.mono, color: TOKENS.colors.accentInk }}>skill-development</div>
              <div style={{ fontSize: 20, fontWeight: 600 }}>Artboard Rules</div>
            </div>
          </div>
          {["One focus per beat", "Cut on the beat", "No empty boxes"].map((r) => (
            <div key={r} style={{ display: "flex", justifyContent: "space-between", fontSize: 16, color: TOKENS.colors.ink2, height: 30, alignItems: "center" }}>
              <span>{r}</span>
              <span style={{ color: TOKENS.colors.tracks.audioAccent, fontWeight: 700 }}>✓</span>
            </div>
          ))}
          <div style={{ marginTop: 10, display: "flex", justifyContent: "center" }}>
            <ChipStatus lulus={kartuLulus ? 1 : 0} teksAmber="Checking Frames..." teksLulus="Check & Recheck Passed ✓" s={1.7} />
          </div>
        </div>
      )}

      {seretDi !== undefined && (
        <KursorKolab akar={false} f={f} nama="Claude" jalur={jalurClaude} klik={[]} tahan={[{ dari: seretDi, sampai: seretDi + 12 }]} skala={1.6} muncul={seretDi - 16} />
      )}
    </div>
  );

  return (
    <BlokAkar latar={TOKENS.colors.canvasBg}>
      <Kamera2D f={f} keys={kamera}>
        <div style={{ position: "absolute", inset: 0 }}>
          <TuntunlyUnifiedShell activeTab="Canvas" mcpConnected style={{ borderRadius: 0, border: "none" }}>
            <CanvasBoardView frame={f} isi={papan} />
          </TuntunlyUnifiedShell>
        </div>
      </Kamera2D>
    </BlokAkar>
  );
};
