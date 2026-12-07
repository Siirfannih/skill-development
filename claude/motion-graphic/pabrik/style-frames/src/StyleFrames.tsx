// StyleFrames.tsx · tiga style frame uji reference-free (W5). Gaya datang dari preset (tema) + komponen library;
// komposisi hanya menyusun teks, aset ID, dan posisi. Warna hanya token tema; aset hanya lewat asset-manifest.json.
import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import manifest from "../asset-manifest.json";
import { ArcCursor, buatResolverAset, ContinuousCameraDrift, FloatingCard, JudulEditorial, MediaSlot, PermukaanTaktil, TalkingHeadProgressTrack, type ManifestAset } from "../../../scripts/remotion/ae-primitives";
import { TEMA_EDITORIAL as TE, TEMA_EDUKATOR as TC } from "./tema";

const aset = buatResolverAset(manifest as ManifestAset);

/** kotak wajah (kepala + rambut + telinga) pada frame foto talking-head, diukur dengan grid 5 % */
const WAJAH = { x0: 0.4, y0: 0.15, x1: 0.63, y1: 0.64 };

const Label: React.FC<{ warna: string; children: React.ReactNode; style?: React.CSSProperties }> = ({ warna, children, style }) => (
  <div style={{ fontFamily: TE.tipografi.body, fontSize: 24, fontWeight: 500, letterSpacing: "0.08em", textTransform: "uppercase", color: warna, ...style }}>{children}</div>
);

// 1 · TYPO_HERO — EDITORIAL_SAAS, tanpa aset luar, tanpa logo (logo resmi belum ada di vault)
export const TypoHero: React.FC = () => {
  const { width: W, height: H } = useVideoConfig();
  const px = TE.ruangAman.x * W * 1.6, py = TE.ruangAman.y * H * 1.5;
  return (
    <PermukaanTaktil tema={TE} washDi={{ x: 0.8, y: 0.26 }} halftoneSisi="kanan">
      <ContinuousCameraDrift mode="pushIn" ke={TE.gerak?.drift.skalaAkhir}>
        <AbsoluteFill style={{ padding: `${py}px ${px}px`, boxSizing: "border-box", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: `1px solid ${TE.line}`, paddingBottom: 22 }}>
            <Label warna={TE.ink}>Tuntunly Canvas</Label>
            <Label warna={TE.inkMuted}>Docs · Canvas · Storyboard · Sketch</Label>
          </div>
          <JudulEditorial
            tema={TE}
            skala={2.15}
            from={4}
            baris={[[{ t: "Dari coretan" }], [{ t: "jadi " }, { t: "cerita", aksen: true }, { t: " yang" }], [{ t: "siap direkam." }]]}
          />
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", borderTop: `1px solid ${TE.line}`, paddingTop: 26 }}>
            <div style={{ fontFamily: TE.tipografi.body, fontSize: 32, lineHeight: 1.4, color: TE.inkMuted, maxWidth: 820 }}>
              Tulis, sketsa, dan susun storyboard di satu kanvas, bersama AI milikmu sendiri.
            </div>
            <Label warna={TE.accentPrimary}>Storyboard ke video</Label>
          </div>
        </AbsoluteFill>
      </ContinuousCameraDrift>
    </PermukaanTaktil>
  );
};

// 2 · MIXED_MEDIA — CLEAN_EDUCATOR: talking-head asli + kartu mengambang berisi kartu UI mini (capture asli) + rel progres
export const MixedMedia: React.FC = () => {
  const { height: H } = useVideoConfig();
  const rel = TC.tataLetakTH?.progressTrack;
  const tinggiRel = (2 * Math.max(10, Math.round(H * 0.013)) + (rel?.labelPctTinggi ?? 0.024) * H * 2.2) / H;
  return (
    <AbsoluteFill>
      <FloatingCard
        tema={TC}
        wajah={WAJAH}
        lebar={0.34}
        tinggi={0.6}
        masuk={TC.gerak?.masuk30}
        keluar={TC.gerak?.keluar30}
        latar={<MediaSlot id="photo/irfan-talking-head-01" resolve={aset} />}
      >
        <div style={{ display: "flex", flexDirection: "column", gap: 22, height: "100%" }}>
          <div style={{ fontFamily: TC.tipografi.body, fontSize: 22, fontWeight: 600, letterSpacing: "0.06em", textTransform: "uppercase", color: TC.inkMuted }}>Langkah 3</div>
          <JudulEditorial tema={TC} ukuranPx={50} baris={[[{ t: "Susun ide jadi" }], [{ t: "storyboard", aksen: true }, { t: "." }]]} />
          <div style={{ flex: 1, minHeight: 0, borderRadius: TC.radius.tombol, border: `1px solid ${TC.line}`, overflow: "hidden", position: "relative", background: TC.surfaceAlt }}>
            <ContinuousCameraDrift mode="pushIn" ke={TC.gerak?.drift.skalaAkhir}>
              <MediaSlot id="capture/canvas-home-live" resolve={aset} fokus={{ x: 0.24, y: 0.12 }} zoom={1.9} />
            </ContinuousCameraDrift>
          </div>
          <div style={{ fontFamily: TC.tipografi.body, fontSize: 24, lineHeight: 1.35, color: TC.inkMuted }}>Dokumen, papan, dan storyboard ada di satu Home.</div>
        </div>
      </FloatingCard>
      <TalkingHeadProgressTrack
        tema={TC}
        footage="gelap"
        hurufLabel={rel?.labelPctTinggi}
        bawah={rel ? 1 - rel.yPctTinggi - tinggiRel : undefined}
        langkah={[{ label: "Tulis", dari: 0 }, { label: "Sketsa", dari: 20 }, { label: "Storyboard", dari: 60 }, { label: "Video", dari: 140 }]}
      />
    </AbsoluteFill>
  );
};

// 3 · UI_PROOF — EDITORIAL_SAAS ground gelap: capture ASLI Home Tuntunly Canvas lewat MediaSlot + kursor busur
const CAP = { x: 0.4, y: 0.19, lebar: 0.56 };
const CAP_ASLI = { w: 1440, h: 900, tombolNew: { x: 1290, y: 64 } };

export const UiProof: React.FC = () => {
  const { width: W, height: H } = useVideoConfig();
  const lebarPx = CAP.lebar * W, s = lebarPx / CAP_ASLI.w;
  const tinggiPx = CAP_ASLI.h * s;
  const top = (H - tinggiPx) / 2;
  const tujuan = { x: (CAP.x * W + CAP_ASLI.tombolNew.x * s) / W, y: (top + CAP_ASLI.tombolNew.y * s) / H };
  return (
    <PermukaanTaktil tema={TE} gelap washDi={{ x: 0.7, y: 0.5 }} halftoneSisi="kiri">
      <ContinuousCameraDrift mode="pushIn" ke={TE.gerak?.drift.skalaAkhir}>
        <AbsoluteFill style={{ left: TE.ruangAman.x * W * 1.2, top: 0, width: 0.32 * W, display: "flex", flexDirection: "column", justifyContent: "center", gap: 34 }}>
          <Label warna={TE.surfaceAlt} style={{ opacity: 0.7 }}>Aplikasi asli, bukan gambar ulang</Label>
          <JudulEditorial tema={TE} gelap skala={1.15} from={2} baris={[[{ t: "Semua ide," }], [{ t: "satu", aksen: true }, { t: " ruang kerja." }]]} />
          <div style={{ fontFamily: TE.tipografi.body, fontSize: 28, lineHeight: 1.45, color: TE.surfaceAlt, opacity: 0.75, maxWidth: 520 }}>
            Dokumen, papan, dan storyboard tersimpan di satu Home. Klik New untuk mulai.
          </div>
        </AbsoluteFill>
        <div style={{ position: "absolute", left: CAP.x * W, top, width: lebarPx, height: tinggiPx, borderRadius: TE.radius.kartu, overflow: "hidden", boxShadow: TE.bayangan.kartu, outline: `1px solid ${TE.line}` }}>
          <MediaSlot id="capture/canvas-home-live" resolve={aset} fit="contain" />
        </div>
        <ArcCursor tema={TE} dari={{ x: 0.62, y: 0.7 }} mulai={10} seed={4} ukuran={0.042} langkah={[{ ke: tujuan, at: 70 }]} />
      </ContinuousCameraDrift>
    </PermukaanTaktil>
  );
};
