// Adegan contoh untuk komposisi uji pustaka transisi (qc/transisi). Bukan adegan video: isi diambil dari naskah/UI
// proyek ini supaya uji terbaca di dunia yang sama (hero putih bergrid, UI Canvas terang, satu momen gelap).
import React from "react";
import { TOKENS } from "../../../ui/tokens";
import { GridPutih, TuntunlyLockup } from "../../../style/shared";
import type { Kotak } from "../waktu";

const C = TOKENS.colors;
const sans = TOKENS.fonts.sans;
const mono = TOKENS.fonts.mono;

/** Kotak prompt di adegan A dan artboard 02 di adegan B (padanan untuk MorphKotak). */
export const KOTAK_A: Kotak = { x: 560, y: 640, w: 800, h: 104 };
export const KOTAK_B: Kotak = { x: 760, y: 250, w: 400, h: 250 };
/** artboard 01–03 dan track timeline di adegan B (target KameraFokus). */
export const ARTBOARD_B: Kotak[] = [
  { x: 260, y: 250, w: 400, h: 250 },
  KOTAK_B,
  { x: 1260, y: 250, w: 400, h: 250 },
];
export const TRACK_B: Kotak = { x: 260, y: 640, w: 1400, h: 220 };

export const AdeganA: React.FC = () => (
  <div style={{ position: "absolute", inset: 0 }}>
    <GridPutih sel={60} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 420, textAlign: "center", fontFamily: sans, fontSize: 104, fontWeight: 600, letterSpacing: "-0.02em", color: C.ink }}>
      Your AI can <span style={{ color: C.accent }}>edit video</span> now
    </div>
    <div style={{
      position: "absolute", left: KOTAK_A.x, top: KOTAK_A.y, width: KOTAK_A.w, height: KOTAK_A.h, borderRadius: TOKENS.radii.card,
      background: C.surface, boxShadow: TOKENS.shadows.s2, display: "flex", alignItems: "center", padding: "0 36px", boxSizing: "border-box",
      fontFamily: sans, fontSize: 34, color: C.ink2,
    }}>
      Turn this brief into a launch video
    </div>
  </div>
);

const Artboard: React.FC<{ k: Kotak; no: string; judul: string; isi: string; aksen: string }> = ({ k, no, judul, isi, aksen }) => (
  <div style={{ position: "absolute", left: k.x, top: k.y - 44, width: k.w }}>
    <div style={{ fontFamily: mono, fontSize: 22, color: C.ink3, height: 44 }}>{no} · {judul}</div>
    <div style={{
      width: k.w, height: k.h, borderRadius: TOKENS.radii.card, background: C.surface, boxShadow: TOKENS.shadows.s1,
      display: "flex", flexDirection: "column", justifyContent: "flex-end", padding: 28, boxSizing: "border-box",
    }}>
      <div style={{ width: 56, height: 8, borderRadius: 4, background: aksen, marginBottom: 18 }} />
      <div style={{ fontFamily: sans, fontSize: 32, fontWeight: 600, color: C.ink, letterSpacing: "-0.02em", lineHeight: 1.15 }}>{isi}</div>
    </div>
  </div>
);

const Track: React.FC<{ y: number; label: string; bg: string; aksen: string; blok: [number, number][] }> = ({ y, label, bg, aksen, blok }) => (
  <div style={{ position: "absolute", left: TRACK_B.x, top: y, width: TRACK_B.w, height: 56 }}>
    <div style={{ position: "absolute", left: 0, top: 14, fontFamily: mono, fontSize: 20, color: C.ink2 }}>{label}</div>
    {blok.map(([x, w], i) => (
      <div key={i} style={{ position: "absolute", left: 140 + x, top: 4, width: w, height: 48, borderRadius: 8, background: bg, boxShadow: `inset 0 0 0 2px ${aksen}` }} />
    ))}
  </div>
);

export const AdeganB: React.FC = () => (
  <div style={{ position: "absolute", inset: 0, backgroundColor: C.canvasBg, backgroundImage: `radial-gradient(${C.borderStrong} 1.5px, transparent 1.5px)`, backgroundSize: "32px 32px" }}>
    <Artboard k={ARTBOARD_B[0]} no="01" judul="Hook" isi="Your AI can edit video now" aksen={C.tracks.sceneAccent} />
    <Artboard k={ARTBOARD_B[1]} no="02" judul="Problem" isi="Starts from zero, every time" aksen={C.cursors.claude} />
    <Artboard k={ARTBOARD_B[2]} no="03" judul="Connect" isi="Plugs into the AI you use" aksen={C.tracks.audioAccent} />
    <div style={{ position: "absolute", left: TRACK_B.x, top: TRACK_B.y, width: TRACK_B.w, height: TRACK_B.h, borderRadius: TOKENS.radii.card, background: C.surface, boxShadow: TOKENS.shadows.s1 }} />
    <Track y={TRACK_B.y + 18} label="Scene" bg={C.tracks.sceneBg} aksen={C.tracks.sceneAccent} blok={[[0, 380], [392, 300], [704, 520]]} />
    <Track y={TRACK_B.y + 82} label="Text" bg={C.tracks.textBg} aksen={C.tracks.textAccent} blok={[[40, 260], [420, 360], [860, 280]]} />
    <Track y={TRACK_B.y + 146} label="Audio" bg={C.tracks.audioBg} aksen={C.tracks.audioAccent} blok={[[0, 1220]]} />
  </div>
);

export const AdeganC: React.FC = () => (
  <div style={{ position: "absolute", inset: 0, background: C.claudeDark }}>
    <div style={{ position: "absolute", left: 0, right: 0, top: 400, textAlign: "center", fontFamily: sans, fontSize: 96, fontWeight: 600, letterSpacing: "-0.02em", color: C.canvasBg }}>
      Starts from <span style={{ color: C.claudeOrange }}>zero</span>. Every time.
    </div>
    <div style={{ position: "absolute", left: 760, top: 600, width: 400, height: 84, borderRadius: TOKENS.radii.pill, background: C.claudeDarkSurface, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: sans, fontSize: 32, color: C.canvasBg }}>
      New chat
    </div>
  </div>
);

export const AdeganLockup: React.FC = () => (
  <div style={{ position: "absolute", inset: 0, background: C.surface, display: "flex", alignItems: "center", justifyContent: "center" }}>
    <TuntunlyLockup scale={2.6} />
  </div>
);
