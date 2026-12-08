// StyleFrames.tsx · tiga style frame uji reference-free (W5). Gaya datang dari preset (tema) + komponen library;
// komposisi hanya menyusun teks, aset ID, dan posisi. Warna hanya token tema; aset hanya lewat asset-manifest.json.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import manifest from "../asset-manifest.json";
import { ArcCursor, buatResolverAset, ContinuousCameraDrift, FaceAwareSplit, FloatingCard, GradeFootage, JudulEditorial, KolaseKartu, MediaSlot, PermukaanTaktil, TalkingHeadProgressTrack, type ManifestAset } from "../../../scripts/remotion/ae-primitives";
import { TEMA_EDITORIAL as TE, TEMA_EDUKATOR as TC } from "./tema";

const aset = buatResolverAset(manifest as ManifestAset);

/** kotak wajah (kepala + rambut + telinga) pada frame foto talking-head, diukur dengan grid 5 % */
const WAJAH = { x0: 0.4, y0: 0.15, x1: 0.63, y1: 0.64 };

const Label: React.FC<{ warna: string; children: React.ReactNode; style?: React.CSSProperties }> = ({ warna, children, style }) => (
  <div style={{ fontFamily: TE.tipografi.body, fontSize: 24, fontWeight: 500, letterSpacing: "0.08em", textTransform: "uppercase", color: warna, ...style }}>{children}</div>
);

// 1 · TYPO_HERO — EDITORIAL_SAAS. Kiri: judul. Kanan: kolase capture ASLI (bukan gumpalan warna) sebagai bukti.
// Tanpa logo (logo resmi belum ada di vault).
export const TypoHero: React.FC = () => {
  const { width: W, height: H } = useVideoConfig();
  const px = TE.ruangAman.x * W * 1.6, py = TE.ruangAman.y * H * 1.5;
  return (
    <PermukaanTaktil tema={TE} washDi={{ x: 0.76, y: 0.5 }} halftoneSisi="kanan">
      <ContinuousCameraDrift mode="pushIn" ke={TE.gerak?.drift.skalaAkhir}>
        <KolaseKartu
          tema={TE}
          from={10}
          kartu={[
            { isi: <MediaSlot id="capture/canvas-home-live" resolve={aset} fokus={{ x: 0, y: 0 }} />, x: 0.53, y: 0.22, lebar: 0.41, rasioIsi: 1.6, rotasi: -1.2, z: 0.3 },
            { isi: <MediaSlot id="capture/canvas-doc-shot-plan" resolve={aset} fokus={{ x: 1, y: 0 }} zoom={2.62} />, x: 0.79, y: 0.15, lebar: 0.18, tinggi: 0.34, rotasi: 2.2, z: 0.7 },
            { isi: <MediaSlot id="capture/canvas-storyboard-review-ai" resolve={aset} fokus={{ x: 1, y: 0.17 }} zoom={2.75} />, x: 0.69, y: 0.5, lebar: 0.2, tinggi: 0.3, rotasi: -2.4, z: 1 },
          ]}
        />
        <AbsoluteFill style={{ padding: `${py}px ${px}px`, boxSizing: "border-box", display: "flex", flexDirection: "column", justifyContent: "space-between", pointerEvents: "none" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", borderBottom: `1px solid ${TE.line}`, paddingBottom: 22 }}>
            <Label warna={TE.ink}>Tuntunly Canvas</Label>
            <Label warna={TE.inkMuted}>Docs · Canvas · Storyboard · Sketch</Label>
          </div>
          <JudulEditorial
            tema={TE}
            skala={1.38}
            from={4}
            baris={[[{ t: "Dari coretan" }], [{ t: "jadi " }, { t: "cerita", aksen: true }], [{ t: "yang siap direkam." }]]}
          />
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", borderTop: `1px solid ${TE.line}`, paddingTop: 26 }}>
            <div style={{ fontFamily: TE.tipografi.body, fontSize: 30, lineHeight: 1.4, color: TE.inkMuted, maxWidth: 760 }}>
              Tulis, sketsa, dan susun storyboard di satu kanvas, bersama AI milikmu sendiri.
            </div>
            <Label warna={TE.accentPrimary}>Storyboard ke video</Label>
          </div>
        </AbsoluteFill>
      </ContinuousCameraDrift>
    </PermukaanTaktil>
  );
};

/** nilai awal dari `scripts/grade/ukur_grade.py` (luma 0,265, dinding kebiruan), lalu disetel dengan mata */
const GRADE_TH = { koreksi: { gamma: 0.72, suhu: 0.9, tint: 0.2, saturasi: 0.88, kontras: 1.05 }, sorot: { x: 0.515, y: 0.36, r: 0.42, kekuatan: 0.65 }, vinyet: 0.32 };

// 2 · MIXED_MEDIA — CLEAN_EDUCATOR: talking-head (di-grade dulu) + kartu mengambang berisi capture asli + rel progres
export const MixedMedia: React.FC = () => {
  const rel = TC.tataLetakTH?.progressTrack;
  return (
    <AbsoluteFill>
      <FloatingCard
        tema={TC}
        wajah={WAJAH}
        lebar={0.34}
        tinggi={0.62}
        masuk={TC.gerak?.masuk30}
        keluar={TC.gerak?.keluar30}
        latar={
          <GradeFootage {...GRADE_TH} warnaVinyet={TC.ink} id="grade-mm">
            <MediaSlot id="photo/irfan-talking-head-01" resolve={aset} />
          </GradeFootage>
        }
      >
        <div style={{ display: "flex", flexDirection: "column", gap: 22, height: "100%" }}>
          <div style={{ fontFamily: TC.tipografi.body, fontSize: 22, fontWeight: 600, letterSpacing: "0.06em", textTransform: "uppercase", color: TC.inkMuted }}>Langkah 3</div>
          <JudulEditorial tema={TC} ukuranPx={50} baris={[[{ t: "Susun ide jadi" }], [{ t: "storyboard", aksen: true }, { t: "." }]]} />
          <div style={{ flex: 1, minHeight: 0, borderRadius: TC.radius.tombol, border: `1px solid ${TC.line}`, overflow: "hidden", position: "relative", background: TC.surfaceAlt }}>
            <ContinuousCameraDrift mode="pushIn" ke={TC.gerak?.drift.skalaAkhir}>
              <MediaSlot id="capture/canvas-home-live" resolve={aset} fokus={{ x: 0.33, y: 0.13 }} zoom={2.2} />
            </ContinuousCameraDrift>
          </div>
          <div style={{ fontFamily: TC.tipografi.body, fontSize: 24, lineHeight: 1.35, color: TC.inkMuted }}>Dokumen, papan, dan storyboard ada di satu Home.</div>
        </div>
      </FloatingCard>
      <TalkingHeadProgressTrack
        tema={TC}
        footage="gelap"
        scrim
        hurufLabel={rel?.labelPctTinggi}
        bawah={0.07}
        langkah={[{ label: "Tulis", dari: 0 }, { label: "Sketsa", dari: 20 }, { label: "Storyboard", dari: 60 }, { label: "Video", dari: 140 }]}
      />
    </AbsoluteFill>
  );
};

// 4 · SPLIT_SFX — FaceAwareSplit dengan tema brand + preset (bukan brand uji), pembicara di-grade, panel terangkat,
// panel berisi bukti langkah (bukan teks melayang di tengah ruang kosong).
const LANGKAH_SFX = ["Cari efek di situs bebas lisensi", "Unduh, dengarkan, pilih", "Pasang di timeline satu per satu"];
const Gelombang: React.FC<{ n: number; warna: string; tinggi: number }> = ({ n, warna, tinggi }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 5, height: tinggi }}>
      {Array.from({ length: n }, (_, i) => {
        const dasar = 0.25 + 0.75 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.45));
        const hidup = 0.85 + 0.15 * Math.sin(frame / 6 + i);
        return <div key={i} style={{ width: 5, borderRadius: 3, height: tinggi * dasar * hidup, background: warna, opacity: 0.35 + 0.65 * dasar }} />;
      })}
    </div>
  );
};

export const SplitSfx: React.FC = () => {
  const foto = aset("photo/irfan-talking-head-01");
  return (
    <FaceAwareSplit
      tema={TE}
      src={foto.src}
      sumberLebar={foto.width}
      sumberTinggi={foto.height}
      wajah={WAJAH}
      tepi="bayangan"
      bungkusPembicara={(media) => (
        <GradeFootage {...GRADE_TH} warnaVinyet={TE.ink} id="grade-split">
          {media}
        </GradeFootage>
      )}
    >
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 40 }}>
        <Label warna={TE.inkMuted}>Masalah 2 dari 3</Label>
        <JudulEditorial tema={TE} ukuranPx={92} baris={[[{ t: "Claude tidak punya" }], [{ t: "pustaka " }, { t: "SFX.", aksen: true }]]} />
        <div style={{ display: "flex", flexDirection: "column", borderTop: `1px solid ${TE.line}` }}>
          {LANGKAH_SFX.map((t, i) => (
            <div key={t} style={{ display: "flex", alignItems: "center", gap: 24, padding: "20px 0", borderBottom: `1px solid ${TE.line}` }}>
              <div style={{ fontFamily: TE.tipografi.display, fontSize: 40, color: TE.accentPrimary, width: 36 }}>{i + 1}</div>
              <div style={{ fontFamily: TE.tipografi.body, fontSize: 30, color: TE.ink, flex: 1 }}>{t}</div>
              {i === 2 ? <Gelombang n={14} warna={TE.accentPrimary} tinggi={34} /> : null}
            </div>
          ))}
        </div>
        <div style={{ fontFamily: TE.tipografi.body, fontSize: 26, lineHeight: 1.4, color: TE.inkMuted, maxWidth: 760 }}>
          Tidak ada pustaka bawaan yang bisa dipanggil, jadi tiap efek dikerjakan manual.
        </div>
      </div>
    </FaceAwareSplit>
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
