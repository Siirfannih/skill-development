// StoryboardTimeline · shell v16 tab Storyboard + StoryboardEditorView: preview berisi frame nyata (bukan kotak kosong,
// NEGATIF 4), timeline 3 track (Scene violet / Text sky / Audio mint), playhead berjalan, kursor You menyeret satu blok
// Text (12 f, land) dengan bayangan posisi asal 40 % dan label mono, lalu snap (STORYBOARD c04e–f).
import React from "react";
import { move } from "../toolkit/gerak/curves";
import { StoryboardEditorView } from "../ui/StoryboardEditorView";
import { TuntunlyUnifiedShell } from "../ui/TuntunlyUnifiedShell";
import { TOKENS } from "../ui/tokens";
import { GridPutih } from "../style/shared";
import { BlokAkar, Kamera2D, type KunciKamera, Mini, lerp, useF } from "./dasar";
import { KTBaris, type TokenKT } from "./KTBaris";
import { KursorKolab } from "./KursorKolab";

/** Dunia editor 1280×720 (kepadatan UI asli PRD v16; dilihat kamera ≥ 1,5×). Top bar 52, timeline 156 di bawah, kolom label 90 px. */
export const DUNIA_SB = { w: 1280, h: 720 };
export const TRACK = { x0: 90, w: 1176, yScene: 621, yText: 656, yAudio: 690 };
export const xTrack = (pct: number) => TRACK.x0 + (pct / 100) * TRACK.w;

const T_PREVIEW: TokenKT[] = [
  { teks: "Your", at: 0 },
  { ikon: ["claude", "chatgpt"], at: 0 },
  { teks: "AI", at: 0 },
  { teks: "can", at: 0 },
  { teks: "edit", at: 0, aksen: true },
  { teks: "video", at: 0, aksen: true },
  { teks: "now", at: 0 },
];

const TEKS = [
  { label: "edit video now", left: 3, width: 10 },
  { label: "same average video", left: 17, width: 13 },
  { label: "head start", left: 33, width: 8 },
  { label: "taste and no time", left: 63, width: 13 },
  { label: "Comment Canvas", left: 84, width: 11 },
];

export type StoryboardTimelineProps = {
  /** playhead: progres 0..1 dari `dari` ke `ke` selama frame [mulai, mulai+durasi] (linear, seperti pemutar) */
  playhead?: { dari: number; ke: number; mulai?: number; durasi: number };
  /** isi preview (node 1920×1080); default frame hook video ini */
  preview?: React.ReactNode;
  /** blok Track 1 (bisa berisi thumbnail) */
  scenes?: { label: string; flex: number; thumb?: React.ReactNode }[];
  /** seret blok Text ke-i sejauh dx % mulai frame `mulai` (12 f, land) oleh kursor You */
  /** null = tanpa seret dan tanpa kursor You */
  seret?: { i: number; dx: number; mulai: number; label?: string; tiba?: number } | null;
  /** label file VO di track Audio dan durasi video (dtk) di timecode */
  audioLabel?: string;
  durasiDtk?: number;
  /** skala kursor You di dunia 1280×720 (kamera dekat butuh lebih kecil) */
  skalaKursor?: number;
  kamera?: KunciKamera[];
  f?: number;
};

export const StoryboardTimeline: React.FC<StoryboardTimelineProps> = ({
  playhead = { dari: 0.1, ke: 0.3, mulai: 0, durasi: 90 },
  preview,
  scenes,
  seret = { i: 2, dx: 4, mulai: 30, label: "+00:00:02:00" },
  kamera = [{ at: 0, x: DUNIA_SB.w / 2, y: DUNIA_SB.h / 2, s: 1.5 }],
  audioLabel,
  durasiDtk,
  skalaKursor = 1.2,
  f: fProp,
}) => {
  const f = useF(fProp);
  const t = Math.min(1, Math.max(0, (f - (playhead.mulai ?? 0)) / Math.max(1, playhead.durasi)));
  const ph = lerp(playhead.dari, playhead.ke, t);
  const ps = seret ? move(f, seret.mulai, 12, "land") : 0;
  const blk = seret ? TEKS[seret.i] : undefined;
  const xBlok = blk ? xTrack(blk.left + blk.width / 2) : 0;
  const jalur =
    seret && blk
      ? [
          { x: xBlok + 220, y: TRACK.yText - 170, at: 0 },
          { x: xBlok, y: TRACK.yText + 4, at: seret.tiba ?? seret.mulai - 14, dur: 11 },
          { x: xBlok + (seret.dx / 100) * TRACK.w, y: TRACK.yText + 4, at: seret.mulai, dur: 12 },
        ]
      : [];
  const isiPreview = preview ?? (
    <Mini w={540}>
      <GridPutih sel={60} />
      <KTBaris akar={false} f={999} token={T_PREVIEW} ukuran={104} pilih={{ dari: 4, sampai: 5, di: 0 }} />
    </Mini>
  );
  return (
    <BlokAkar latar={TOKENS.colors.canvasBg}>
      <Kamera2D f={f} keys={kamera} dunia={DUNIA_SB}>
        <div style={{ position: "absolute", inset: 0 }}>
          <TuntunlyUnifiedShell activeTab="Storyboard" mcpConnected style={{ borderRadius: 0, border: "none" }}>
            <StoryboardEditorView
              frame={f}
              playheadProgress={ph}
              preview={isiPreview}
              scenes={scenes}
              teksBlok={TEKS}
              seret={seret ? { i: seret.i, dx: seret.dx, p: ps, label: seret.label } : undefined}
              sembunyikanKursor
              {...(audioLabel ? { audioLabel } : {})}
              {...(durasiDtk ? { durasiDtk } : {})}
            />
          </TuntunlyUnifiedShell>
        </div>
        {seret && (
          <KursorKolab
            akar={false}
            f={f}
            nama="You"
            jalur={jalur}
            tahan={[{ dari: seret.mulai, sampai: seret.mulai + 12 }]}
            skala={skalaKursor}
            muncul={(seret.tiba ?? seret.mulai - 14) - 2}
          />
        )}
      </Kamera2D>
    </BlokAkar>
  );
};
