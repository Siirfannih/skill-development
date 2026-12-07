// Demo.tsx — komposisi contoh AE-Primitives v2 (bukti still W2b). Brand di bawah adalah CONTOH UJI, bukan bawaan library:
// komponen membaca token dari `tema`; tidak ada warna di komponen. Gambar pembicara: staticFile("th1.jpg")
// (--public-dir diarahkan ke folder uji; bukan bagian repo).
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { buatTema } from "../../../../pabrik/tema";
import { ContinuousCameraDrift } from "../kamera/ContinuousCameraDrift";
import { ArcCursor } from "../kursor/ArcCursor";
import { DirectionalBlurPulse } from "../inti/DirectionalBlurPulse";
import { MosaicBlockReveal } from "../transisi/MosaicBlockReveal";
import { TalkingHeadProgressTrack } from "../talking-head/TalkingHeadProgressTrack";
import { TalkingHeadPunchIn } from "../talking-head/TalkingHeadPunchIn";
import { FloatingCallout } from "../talking-head/FloatingCallout";

export const TEMA_UJI = buatTema({
  sumber: "brand contoh uji (demo v2)",
  // dosa-ok: warna brand contoh uji, bukan bawaan library
  warna: { aksen: "#1F7A5C", latar: "#F3F1EC", teks: "#16181D" },
  huruf: { judul: { keluarga: "Georgia, 'Times New Roman', serif" }, isi: { keluarga: "Helvetica, Arial, sans-serif" } },
});
const T = TEMA_UJI;
export const WAJAH = { x0: 0.388, y0: 0.125, x1: 0.62, y1: 0.64 };

const Penuh: React.FC = () => <Img src={staticFile("th1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />;

/** UI tiruan netral (kartu + tombol) sebagai sasaran kursor; bukan UI software bermerek. */
const PanelUI: React.FC<{ tombolDitekan?: boolean }> = ({ tombolDitekan }) => (
  <AbsoluteFill style={{ background: T.surface, fontFamily: T.tipografi.body, color: T.ink }}>
    <div style={{ position: "absolute", left: "12%", top: "16%", width: "76%", height: "68%", background: T.surfaceAlt, border: `2px solid ${T.line}`, borderRadius: T.radius.kartu, padding: 56, boxSizing: "border-box" }}>
      <div style={{ fontFamily: T.tipografi.display, fontSize: 64, fontWeight: 700 }}>Pilih format ekspor</div>
      <div style={{ fontSize: 30, color: T.inkMuted, marginTop: 16 }}>Satu klik, hasilnya langsung siap dipakai.</div>
    </div>
    <div style={{ position: "absolute", left: "62%", top: "62%", width: 330, height: 96, borderRadius: T.radius.tombol, background: tombolDitekan ? T.ink : T.accentPrimary, color: T.surface, fontSize: 36, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", transform: "translate(-50%, -50%)" }}>
      Ekspor
    </div>
  </AbsoluteFill>
);

export const KursorDemo: React.FC = () => {
  const f = useCurrentFrame();
  // kursor di DALAM pembungkus drift: tetap terkunci ke UI yang ikut push-in
  return (
    <ContinuousCameraDrift mode="pushIn">
      <PanelUI tombolDitekan={f >= 62 && f < 74} />
      <ArcCursor tema={T} dari={{ x: 0.16, y: 0.2 }} mulai={6} seed={5} langkah={[{ ke: { x: 0.62, y: 0.62 }, at: 60 }]} />
    </ContinuousCameraDrift>
  );
};

export const DriftDemo: React.FC = () => (
  <ContinuousCameraDrift mode="keduanya" durasi={150}><PanelUI /></ContinuousCameraDrift>
);

const Lama: React.FC = () => (
  <AbsoluteFill style={{ background: T.surfaceAlt, justifyContent: "center", alignItems: "center", fontFamily: T.tipografi.display, fontSize: 120, fontWeight: 700, color: T.inkMuted }}>Sebelum</AbsoluteFill>
);
const Baru: React.FC = () => (
  <AbsoluteFill style={{ background: T.surface, justifyContent: "center", alignItems: "center", fontFamily: T.tipografi.display, fontSize: 120, fontWeight: 700, color: T.ink }}>Sesudah</AbsoluteFill>
);

export const MosaikDemo: React.FC = () => (
  <AbsoluteFill>
    <Lama />
    <MosaicBlockReveal tema={T} from={20} durasi={8} seed={11}><Baru /></MosaicBlockReveal>
  </AbsoluteFill>
);

export const BlurDemo: React.FC = () => (
  <DirectionalBlurPulse at={20} frames={4} angle={0} puncak={34}><PanelUI /></DirectionalBlurPulse>
);

export const TalkingHeadDemo: React.FC = () => (
  <AbsoluteFill>
    <TalkingHeadPunchIn beat={[18, 60, 100]} tumpu={{ x: 0.5, y: 0.35 }}><Penuh /></TalkingHeadPunchIn>
    <FloatingCallout tema={T} wajah={WAJAH} judul="Tanpa pustaka SFX" isi="Efek dicari dan dipasang satu per satu." durasi={150} />
    <TalkingHeadProgressTrack tema={T} langkah={[{ label: "Masalah", dari: 0 }, { label: "Cara kerja", dari: 50 }, { label: "Hasil", dari: 100 }, { label: "Coba sendiri", dari: 140 }]} />
  </AbsoluteFill>
);

/** Foto ditahan 5 dtk: dengan drift (bukti gerbang video-statis) dan kontrol tanpa drift (reduce). */
export const FotoDrift: React.FC<{ mode?: "pushIn" | "parallax" | "keduanya"; ke?: number }> = ({ mode = "pushIn", ke }) => (
  <ContinuousCameraDrift mode={mode} ke={ke}><Penuh /></ContinuousCameraDrift>
);
export const FotoDiam: React.FC = () => (
  <ContinuousCameraDrift reduce><Penuh /></ContinuousCameraDrift>
);
