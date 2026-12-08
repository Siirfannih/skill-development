// Komposisi uji per blok (QC pustaka blok, qc/blok/). Bukan adegan video: waktu di sini hanya contoh props.
// Kata KT diambil dari file jangkar VO yang dipilih di waktu/jangkar.ts (dibaca saja).
import React from "react";
import { AbsoluteFill, Composition } from "remotion";
import { KATA as KATA_VO } from "../../waktu/jangkar";
import { GridPutih } from "../../style/shared";
import { TOKENS } from "../../ui/tokens";
import {
  ChatGelap,
  DesktopMinimize,
  DockMac,
  EndCard,
  KartuRataRataBlok,
  KTBaris,
  KursorKolab,
  LockupAnim,
  MontaseKilasan,
  PanelClaude,
  ShellKanvas,
  StoryboardTimeline,
  TOMBOL_CONNECT,
  UbinMakro,
  WallMiring,
  WipeViolet,
  cariKata,
  frasaVO,
  tengahArtboard,
  type KataVO,
} from "..";

const KATA: KataVO[] = KATA_VO;
/** Frame sementara untuk wall/portfolio/montase: style frame + still blok proyek ini sendiri (K5, K7). */
export const FRAME_UJI = [
  "uji/c01.png",
  "uji/b-panel.png",
  "uji/b-chat.png",
  "uji/c03.png",
  "uji/b-kanvas.png",
  "uji/b-dock.png",
  "uji/b-storyboard.png",
  "uji/c07.png",
  "uji/b-wipe.png",
  "uji/b-kartu.png",
];

const W = 1920, H = 1080, FPS = 30;

// c01: "Your AI can edit video now" (ikon Claude+ChatGPT sebelum "AI", aksen + seleksi "edit video" di "now")
const iYour = cariKata(KATA, "c01", "Your");
const T_C01 = frasaVO(KATA, iYour, 6, { aksen: [3, 4], ikonSebelum: [{ i: 1, ikon: ["claude", "chatgpt"] }] });
const atNow = T_C01[T_C01.length - 1].at;
// c03: "It plugs into the AI [ikon] you already use"
const iIt = cariKata(KATA, "c03", "It");
const T_C03 = frasaVO(KATA, iIt, 8, { ikonSebelum: [{ i: 5, ikon: ["claude", "chatgpt"], majuF: 4 }] });
// c05d: "Canvas is built for people with taste" putih di atas wipe
const iCanvas = cariKata(KATA, "c05", "Canvas");
const T_C05 = frasaVO(KATA, iCanvas, 7, { aksen: [6] });

const KTc01: React.FC = () => (
  <AbsoluteFill>
    <GridPutih sel={60} />
    <KTBaris token={T_C01} ukuran={104} pilih={{ dari: 4, sampai: 5, di: atNow + 4 }} />
    <KursorKolab nama="You" jalur={[{ x: 1800, y: 900, at: 0 }, { x: 1330, y: 588, at: atNow - 6, dur: 10 }]} klik={[atNow + 2]} muncul={atNow - 8} />
  </AbsoluteFill>
);
const KTc03: React.FC = () => (
  <AbsoluteFill style={{ background: TOKENS.colors.canvasBg }}>
    <KTBaris token={T_C03} ukuran={96} keluar={T_C03[T_C03.length - 1].at + 24} />
  </AbsoluteFill>
);
const Wipe: React.FC = () => (
  <AbsoluteFill style={{ background: "#FFFFFF" }}>
    <WipeViolet mulai={4}>
      <KTBaris akar={false} token={T_C05.map((t) => ({ ...t, at: t.at + 16 }))} ukuran={96} warnaTinta="#FFFFFF" warnaAksen="#FFFFFF" />
    </WipeViolet>
  </AbsoluteFill>
);
const Kursor: React.FC = () => (
  <AbsoluteFill>
    <GridPutih sel={60} />
    <KursorKolab
      nama="Claude"
      jalur={[
        { x: 300, y: 260, at: 0 },
        { x: 900, y: 520, at: 6 },
        { x: 1300, y: 520, at: 30, dur: 12 },
      ]}
      klik={[24]}
      tahan={[{ dari: 30, sampai: 42 }]}
    />
    <KursorKolab nama="You" jalur={[{ x: 1700, y: 900, at: 0 }, { x: 1100, y: 760, at: 10 }]} klik={[40]} />
  </AbsoluteFill>
);
const Minimize: React.FC = () => <DesktopMinimize mulai={8} jendela={<StoryboardTimeline f={60} kamera={[]} />} />;

const MAKRO = { x: TOMBOL_CONNECT.x, y: TOMBOL_CONNECT.y + 10, s: 3.6 };
const a03 = tengahArtboard(2);

type Uji = { id: string; c: React.FC<Record<string, unknown>>; d: number };
const DAFTAR: Uji[] = [
  { id: "blok-lockup", c: () => <AbsoluteFill style={{ background: "#FFFFFF" }}><LockupAnim skala={2.3} mulai={2} /></AbsoluteFill>, d: 40 },
  { id: "blok-kt-c01", c: KTc01, d: atNow + 30 },
  { id: "blok-kt-c03", c: KTc03, d: T_C03[T_C03.length - 1].at + 34 },
  { id: "blok-kursor", c: Kursor, d: 60 },
  {
    id: "blok-panel-connect",
    c: () => (
      <PanelClaude
        klikConnect={20}
        langkah={[62, 92, 100, 108]}
        aturanMulai={66}
        kamera={[
          { at: 0, ...MAKRO },
          { at: 54, dur: 14, x: 962, y: 330, s: 2.1, kurva: "land" },
        ]}
      />
    ),
    d: 120,
  },
  {
    id: "blok-panel-ketik",
    c: () => <PanelClaude ketikMulai={4} kamera={[{ at: 0, x: 962, y: 190, s: 2.6 }]} />,
    d: 60,
  },
  {
    id: "blok-kanvas",
    c: () => (
      <ShellKanvas
        artboardMasuk={0}
        cekMulai={20}
        tandaiDi={42}
        seretDi={62}
        lulusDi={78}
        kamera={[
          { at: 0, x: 960, y: 540, s: 1 },
          { at: 44, dur: 14, x: a03.x + 60, y: a03.y - 10, s: 1.8 },
        ]}
      />
    ),
    d: 100,
  },
  {
    id: "blok-storyboard",
    c: () => (
      <StoryboardTimeline
        playhead={{ dari: 0.1, ke: 0.32, mulai: 0, durasi: 60 }}
        seret={{ i: 2, dx: 4, mulai: 28, label: "+00:00:02:00" }}
        kamera={[{ at: 0, x: 640, y: 360, s: 1.5 }, { at: 8, dur: 18, x: 560, y: 560, s: 2.4 }]}
      />
    ),
    d: 60,
  },
  { id: "blok-chat-1", c: () => <ChatGelap jendela={1} newChatDi={26} ketikDi={40} kartuDi={0} />, d: 70 },
  {
    id: "blok-chat-3",
    c: () => <ChatGelap jendela={3} sorotDi={30} kamera={[{ at: 0, x: 960, y: 540, s: 3.1 }, { at: 2, dur: 24, x: 960, y: 540, s: 1, kurva: "heavy" }]} />,
    d: 50,
  },
  { id: "blok-kartu-rata", c: () => <AbsoluteFill style={{ background: "#FFFFFF" }}><GridPutih /><KartuRataRataBlok masuk={0} salinan={12} jumlah={4} /></AbsoluteFill>, d: 40 },
  { id: "blok-dock", c: () => <DockMac naik={0} popMulai={4} klikPr={60} panelMulai={66} />, d: 100 },
  { id: "blok-minimize", c: Minimize, d: 30 },
  { id: "blok-wipe", c: Wipe, d: 60 },
  { id: "blok-wall", c: () => <WallMiring gambar={FRAME_UJI} masuk={0} maju={{ i: 0, di: 50 }} />, d: 80 },
  { id: "blok-endcard", c: () => <EndCard gambar={FRAME_UJI} mulai={0} pilDi={22} kursorDi={34} klikDi={62} />, d: 90 },
  { id: "blok-montase", c: () => <MontaseKilasan gambar={FRAME_UJI.slice(0, 6)} perGambar={3} />, d: 18 },
  { id: "blok-ubin", c: () => <UbinMakro ikon="claude" pendamping="chatgpt" masuk={0} diveDi={22} />, d: 40 },
];

export const BlokUji: React.FC = () => (
  <>
    {DAFTAR.map((u) => (
      <Composition key={u.id} id={u.id} component={u.c} width={W} height={H} fps={FPS} durationInFrames={u.d} />
    ))}
  </>
);
