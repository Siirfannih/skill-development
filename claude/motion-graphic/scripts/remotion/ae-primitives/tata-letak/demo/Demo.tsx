// Demo.tsx — komposisi contoh tata-letak (bukti still W1b). Brand di bawah adalah CONTOH UJI, bukan bawaan library:
// seluruh komponen membaca token lewat buatTema(); tidak ada warna di komponen.
// Gambar pembicara: staticFile("th1.jpg") (--public-dir diarahkan ke folder uji; bukan bagian repo).
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { buatTema } from "../../../../../pabrik/tema";
import { FaceAwareSplit } from "../FaceAwareSplit";
import { FloatingCard } from "../FloatingCard";
import { FullStageCutaway } from "../FullStageCutaway";
import { SequenceSwap } from "../SequenceSwap";

export const TEMA_UJI = buatTema({
  sumber: "brand contoh uji (demo tata letak)",
  // dosa-ok: warna brand contoh uji, bukan bawaan library
  warna: { aksen: "#1F7A5C", latar: "#F3F1EC", teks: "#16181D" },
  huruf: { judul: { keluarga: "Georgia, 'Times New Roman', serif" }, isi: { keluarga: "Helvetica, Arial, sans-serif" } },
});
const T = TEMA_UJI;
export const WAJAH = { x0: 0.388, y0: 0.125, x1: 0.62, y1: 0.64 }; // kepala termasuk rambut/telinga, 0..1 dari frame sumber

const Penuh: React.FC = () => <Img src={staticFile("th1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />;

const Judul: React.FC<{ teks: string; sub?: string; ukuran?: number }> = ({ teks, sub, ukuran = 76 }) => (
  <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 28 }}>
    <div style={{ width: 72, height: 8, borderRadius: 4, background: T.accentPrimary }} />
    <div style={{ fontFamily: T.tipografi.display, fontSize: ukuran, lineHeight: 1.08, fontWeight: 700, color: T.ink, overflowWrap: "anywhere" }}>{teks}</div>
    {sub ? <div style={{ fontSize: Math.round(ukuran * 0.45), lineHeight: 1.35, color: T.inkMuted }}>{sub}</div> : null}
  </div>
);

export const SplitDemo: React.FC<{ judul?: string }> = ({ judul = "Claude tidak punya pustaka SFX" }) => (
  <FaceAwareSplit tema={T} src={staticFile("th1.jpg")} sumberLebar={1920} sumberTinggi={1080} wajah={WAJAH} latar={<Penuh />} durasi={150} batasKlipDasar={150}>
    <Judul teks={judul} sub="Efek suara dicari dan dipasang satu per satu, bukan dipanggil dari pustaka bawaan." />
  </FaceAwareSplit>
);

export const SplitDemo2: React.FC = () => <SplitDemo judul="Keseimbangan suara dan musik" />;

export const KartuDemo: React.FC = () => (
  <FloatingCard tema={T} latar={<Penuh />} wajah={WAJAH} durasi={150}>
    <Judul ukuran={52} teks="Claude tidak punya pustaka SFX" sub="Wajah tetap utuh di layar penuh." />
  </FloatingCard>
);

export const PanggungDemo: React.FC = () => (
  <FullStageCutaway tema={T} durasi={150} pip={<Img src={staticFile("th1.jpg")} style={{ width: "100%", display: "block" }} />}>
    <Judul teks="Keseimbangan suara dan musik" sub="Konten memenuhi panggung; kamera bergerak pelan, tidak beku." />
  </FullStageCutaway>
);

const Blok: React.FC<{ teks: string; sub: string; warna: string }> = ({ teks, sub, warna }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", background: T.surface }}>
    <div style={{ padding: "48px 64px", borderRadius: T.radius.kartu, background: T.surfaceAlt, border: `3px solid ${warna}`, color: T.ink, fontFamily: T.tipografi.body, textAlign: "center" }}>
      <div style={{ fontFamily: T.tipografi.display, fontSize: 84, fontWeight: 700 }}>{teks}</div>
      <div style={{ fontSize: 34, color: T.inkMuted }}>{sub}</div>
    </div>
  </AbsoluteFill>
);

export const SwapDemo: React.FC = () => (
  <SequenceSwap
    keluar={10} masuk={12} jeda={0}
    tahap={[
      { kunci: "salah", dari: 0, node: <Blok teks="Feedback acak" sub="Salah" warna={T.line} /> },
      { kunci: "benar", dari: 40, node: <Blok teks="Feedback terarah" sub="Benar" warna={T.accentPrimary} /> },
    ]}
  />
);
