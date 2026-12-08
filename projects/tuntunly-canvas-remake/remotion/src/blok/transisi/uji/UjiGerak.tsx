// Komposisi uji pustaka transisi, efek ruang, UI micro-animation, dan kamera fokus (qc/transisi/). Bukan adegan video.
// Uji transisi `tr-*`: 21 frame, progres p = frame / 20 (mode `p`), jadi still f4/f10/f16 = p 0,2 / 0,5 / 0,8.
// `tr-rantai`: semua jenis berurutan dengan durasi bawaannya (mode frame, RantaiTransisi) untuk melihat tempo nyata.
import React from "react";
import { AbsoluteFill, Composition, useCurrentFrame } from "remotion";
import { TOKENS } from "../../../ui/tokens";
import { GridPutih, TuntunlyLockup } from "../../../style/shared";
import { BlokAkar } from "../../dasar";
import { KursorKolab } from "../../KursorKolab";
import { LockupAnim } from "../../LockupAnim";
import { MontaseKilasan } from "../../Montase";
import {
  Butir, DorongMasuk, FrameNegatif, GridHidup, GridTransisi, KameraFokus, KilatPutih, MaskWipe, MorphKotak, PotongKilat,
  PutarRingan, RantaiTransisi, RuangNegatif, SapuanCahaya, TumpukKartu, WhipArah, type AdeganRantai,
  ZoomThrough, Iris, BawaObjek, GridGaris,
} from "..";
import {
  AngkaBerjalan, GarisTergambar, Goyang, HoverLift, JejakKursor, Kedip, Lapis, MeluncurBertingkat, Napas, ParallaxLapis,
  PantulMasuk, TitikHidup, AngkaJalan, timecode, jalurElips, jalurCentang, jalurGarisBawah,
} from "../../mikro";
import { ARTBOARD_B, AdeganA, AdeganB, AdeganC, AdeganLockup, KOTAK_A, KOTAK_B, TRACK_B } from "./contoh";

const W = 1920, H = 1080, FPS = 30;
const C = TOKENS.colors;
const sans = TOKENS.fonts.sans;

const A = <AdeganA />, B = <AdeganB />, Cg = <AdeganC />;

/** Uji transisi berbasis progres: p = frame / 20. */
const uji = (isi: (p: number) => React.ReactNode): React.FC => () => {
  const f = useCurrentFrame();
  return <BlokAkar latar={C.surface}>{isi(f / 20)}</BlokAkar>;
};

const Pill: React.FC<{ teks: string; warna: string; isi?: boolean }> = ({ teks, warna, isi }) => (
  <div style={{
    display: "inline-flex", alignItems: "center", gap: 14, padding: "18px 30px", borderRadius: TOKENS.radii.pill,
    background: isi ? warna : C.surface, boxShadow: isi ? undefined : `inset 0 0 0 2px ${warna}`, fontFamily: sans, fontSize: 36,
    fontWeight: 600, color: isi ? C.surface : C.ink,
  }}>
    <span style={{ width: 14, height: 14, borderRadius: 7, background: isi ? C.surface : warna }} />
    {teks}
  </div>
);

const Tengah: React.FC<{ children: React.ReactNode; latar?: React.ReactNode }> = ({ children, latar = <GridPutih sel={60} /> }) => (
  <AbsoluteFill>
    {latar}
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>{children}</AbsoluteFill>
  </AbsoluteFill>
);

const Kartu: React.FC<{ w: number; h: number; children?: React.ReactNode; style?: React.CSSProperties }> = ({ w, h, children, style }) => (
  <div style={{ width: w, height: h, borderRadius: TOKENS.radii.card, background: C.surface, boxShadow: TOKENS.shadows.s1, boxSizing: "border-box", padding: 36, ...style }}>{children}</div>
);

const RANTAI: AdeganRantai[] = [
  { id: "r-a1", durasi: 24, isi: A },
  { id: "r-b1", durasi: 30, isi: B, masuk: { jenis: "whip", arah: "kiri" } },
  { id: "r-c1", durasi: 30, isi: Cg, masuk: { jenis: "potong", arah: "atas", warna: C.surface } },
  { id: "r-a2", durasi: 30, isi: A, masuk: { jenis: "mask", bentuk: "lurus", arah: "kanan-bawah", pendamping: C.accent } },
  { id: "r-b2", durasi: 30, isi: B, masuk: { jenis: "morph", dari: KOTAK_A, ke: KOTAK_B } },
  { id: "r-c2", durasi: 30, isi: Cg, masuk: { jenis: "grid", mode: "kilat", arah: "kiri-atas" } },
  { id: "r-l1", durasi: 30, isi: <AdeganLockup />, masuk: { jenis: "ruang-negatif" } },
  { id: "r-b3", durasi: 30, isi: B, masuk: { jenis: "tumpuk", arah: "atas" } },
  { id: "r-a3", durasi: 30, isi: A, masuk: { jenis: "putar", arah: "kanan" } },
  { id: "r-b4", durasi: 30, isi: B, masuk: { jenis: "dorong", target: KOTAK_A } },
  { id: "r-c3", durasi: 30, isi: Cg, masuk: { jenis: "grid", mode: "balik", arah: "bawah", warna: C.accentInk } },
  { id: "r-a4", durasi: 30, isi: A, masuk: { jenis: "kilat", mode: "kilat" } },
  { id: "r-b5", durasi: 30, isi: B, masuk: { jenis: "mask", bentuk: "iris", titik: { x: 1360, y: 692 }, pendamping: C.accentTint } },
  { id: "r-a5", durasi: 30, isi: A, masuk: { jenis: "whip", arah: "kiri-bawah", kurva: "whip" } },
  { id: "r-b6", durasi: 30, isi: B, masuk: { jenis: "mask", bentuk: "kartu", arah: "kiri" } },
  { id: "r-c4", durasi: 30, isi: Cg, masuk: { jenis: "mask", bentuk: "pill" } },
  { id: "r-a6", durasi: 26, isi: A, masuk: { jenis: "kilat", mode: "kosong", arah: "atas", warna: C.paper } },
];
const PANJANG_RANTAI = RANTAI.reduce((s, x) => s + x.durasi, 0);

type Uji = { id: string; c: React.FC; d: number };
const DAFTAR: Uji[] = [
  // ---------- transisi (p = frame / 20) ----------
  { id: "tr-potong", c: uji((p) => <PotongKilat a={A} b={B} p={p} arah="atas" warna={C.ink} />), d: 21 },
  { id: "tr-whip", c: uji((p) => <WhipArah a={A} b={B} p={p} arah="kiri" />), d: 21 },
  { id: "tr-whip-diagonal", c: uji((p) => <WhipArah a={B} b={Cg} p={p} arah="kanan-bawah" kurva="whip" intensitas="keras" />), d: 21 },
  { id: "tr-dorong", c: uji((p) => <DorongMasuk a={A} b={B} p={p} target={KOTAK_A} />), d: 21 },
  { id: "tr-mask-lurus", c: uji((p) => <MaskWipe a={A} b={B} p={p} bentuk="lurus" arah="kiri-atas" pendamping={C.accent} />), d: 21 },
  { id: "tr-mask-iris", c: uji((p) => <MaskWipe a={B} b={Cg} p={p} bentuk="iris" titik={{ x: 1460, y: 375 }} pendamping={C.claudeOrange} />), d: 21 },
  { id: "tr-mask-pill", c: uji((p) => <MaskWipe a={Cg} b={A} p={p} bentuk="pill" pendamping={C.accent} />), d: 21 },
  { id: "tr-mask-kartu", c: uji((p) => <MaskWipe a={A} b={B} p={p} bentuk="kartu" arah="atas" />), d: 21 },
  { id: "tr-grid-kilat", c: uji((p) => <GridTransisi a={A} b={B} p={p} mode="kilat" arah="kiri" />), d: 21 },
  { id: "tr-grid-balik", c: uji((p) => <GridTransisi a={B} b={Cg} p={p} mode="balik" arah="kanan-bawah" warna={C.accentInk} />), d: 21 },
  { id: "tr-kilat-putih", c: uji((p) => <KilatPutih a={Cg} b={A} p={p} mode="kilat" />), d: 21 },
  { id: "tr-kosong", c: uji((p) => <KilatPutih a={B} b={A} p={p} mode="kosong" arah="kiri" warna={C.paper} />), d: 21 },
  { id: "tr-ruang-negatif", c: uji((p) => <RuangNegatif a={B} b={<AdeganLockup />} p={p} />), d: 21 },
  { id: "tr-morph", c: uji((p) => <MorphKotak a={A} b={B} p={p} dari={KOTAK_A} ke={KOTAK_B} />), d: 21 },
  { id: "tr-tumpuk", c: uji((p) => <TumpukKartu a={A} b={B} p={p} arah="atas" />), d: 21 },
  { id: "tr-putar", c: uji((p) => <PutarRingan a={B} b={A} p={p} arah="kiri" />), d: 21 },
  { id: "tr-rantai", c: () => <BlokAkar latar={C.surface}><RantaiTransisi adegan={RANTAI} /></BlokAkar>, d: PANJANG_RANTAI },

  // ---------- efek ruang ----------
  { id: "ruang-grid-hidup", c: () => <BlokAkar><GridHidup mode="keduanya" mulai={0} arah="kiri" laju={1.2} /></BlokAkar>, d: 60 },
  { id: "ruang-frame-negatif", c: () => <BlokAkar><FrameNegatif mulai={4} label="02 · Problem">{B}</FrameNegatif></BlokAkar>, d: 60 },
  {
    id: "ruang-sapuan",
    c: () => (
      <BlokAkar latar={C.canvasBg}>
        <Tengah latar={null}>
          <SapuanCahaya di={6} w={860} h={340} radius={24} kuat={0.9}>
            <Kartu w={860} h={340} style={{ display: "flex", alignItems: "center", justifyContent: "center", borderRadius: 24 }}><TuntunlyLockup scale={2} /></Kartu>
          </SapuanCahaya>
        </Tengah>
      </BlokAkar>
    ),
    d: 40,
  },
  { id: "ruang-butir", c: () => <BlokAkar>{A}<Butir aktif opacity={0.1} /></BlokAkar>, d: 10 },

  // ---------- UI micro-animation ----------
  { id: "mikro-napas", c: () => <BlokAkar><Tengah><Napas ketukan={[10, 30, 50]} amp={0.06}><TuntunlyLockup scale={2.4} /></Napas></Tengah></BlokAkar>, d: 60 },
  { id: "mikro-pantul", c: () => <BlokAkar><Tengah><PantulMasuk mulai={4} arah="atas" jarak={60}><Pill teks="Canvas Connected" warna={C.tracks.audioAccent} isi /></PantulMasuk></Tengah></BlokAkar>, d: 40 },
  {
    id: "mikro-goyang",
    c: () => (
      <BlokAkar><Tengah>
        <Goyang di={[6, 26]} sumbu="putar" amp={6}><Pill teks="3 comments" warna={C.cursors.claude} isi /></Goyang>
      </Tengah></BlokAkar>
    ),
    d: 40,
  },
  {
    id: "mikro-garis",
    c: () => (
      <BlokAkar><Tengah>
        <div style={{ position: "relative", width: 1200, height: 400 }}>
          <Kartu w={300} h={180} style={{ position: "absolute", left: 0, top: 110, fontFamily: sans, fontSize: 30, fontWeight: 600 }}>Brief</Kartu>
          <Kartu w={300} h={180} style={{ position: "absolute", left: 900, top: 110, fontFamily: sans, fontSize: 30, fontWeight: 600 }}>Storyboard</Kartu>
          <GarisTergambar w={1200} h={400} d="M 310 200 C 520 40, 680 360, 890 200" mulai={4} durasi={18} tebal={5} style={{ position: "absolute", left: 0, top: 0 }} />
          <GarisTergambar w={1200} h={400} d="M 1130 140 l 14 14 l 26 -30" mulai={22} durasi={8} tebal={6} warna={C.tracks.audioAccent} style={{ position: "absolute", left: 0, top: 0 }} />
        </div>
      </Tengah></BlokAkar>
    ),
    d: 40,
  },
  {
    id: "mikro-angka",
    c: () => (
      <BlokAkar><Tengah>
        <div style={{ textAlign: "center", fontFamily: sans, color: C.ink }}>
          <AngkaBerjalan ke={1284} mulai={4} durasi={26} style={{ fontSize: 180, fontWeight: 700, letterSpacing: "-0.03em" }} />
          <div style={{ fontSize: 40, color: C.ink2, marginTop: 8 }}>frames rendered</div>
        </div>
      </Tengah></BlokAkar>
    ),
    d: 40,
  },
  {
    id: "mikro-meluncur",
    c: () => (
      <BlokAkar><Tengah>
        <MeluncurBertingkat mulai={4} arah="atas" jarak={70} celah={24} items={[
          <Pill key="p" teks="Plan" warna={C.cursors.plan} />, <Pill key="b" teks="Build" warna={C.cursors.build} />,
          <Pill key="r" teks="Review" warna={C.cursors.review} />, <Pill key="s" teks="Ship" warna={C.ink} isi />,
        ]} />
      </Tengah></BlokAkar>
    ),
    d: 40,
  },
  {
    id: "mikro-jejak",
    c: () => (
      <BlokAkar>
        <GridPutih sel={60} />
        <JejakKursor nama="Claude" jalur={[{ x: 260, y: 820, at: 0 }, { x: 1500, y: 300, at: 8, dur: 12 }, { x: 1200, y: 640, at: 26, dur: 8 }]} klik={[22]} />
      </BlokAkar>
    ),
    d: 40,
  },
  {
    id: "mikro-kedip",
    c: () => (
      <BlokAkar><Tengah>
        <div style={{ display: "flex", flexDirection: "column", gap: 48, alignItems: "flex-start" }}>
          <Kartu w={900} h={120} style={{ display: "flex", alignItems: "center", fontFamily: sans, fontSize: 40, color: C.ink, padding: "0 40px" }}>
            Make it feel premium<Kedip periode={12}><span style={{ display: "inline-block", width: 4, height: 46, background: C.accent, marginLeft: 6 }} /></Kedip>
          </Kartu>
          <div style={{ display: "flex", alignItems: "center", gap: 18, fontFamily: sans, fontSize: 36, fontWeight: 600, color: C.ink }}>
            <TitikHidup ukuran={20} periode={24} /> Canvas Connected
          </div>
        </div>
      </Tengah></BlokAkar>
    ),
    d: 40,
  },
  {
    id: "mikro-parallax",
    c: () => (
      <BlokAkar latar={C.canvasBg}>
        <ParallaxLapis dari={{ x: -90, push: 0 }} ke={{ x: 90, push: 80 }} durasi={58} kurva="heavy">
          <Lapis z={-300} fill><AdeganB /></Lapis>
          <Lapis z={0}><AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}><Kartu w={720} h={300} style={{ boxShadow: TOKENS.shadows.s2, fontFamily: sans, fontSize: 44, fontWeight: 600, color: C.ink }}>Make a 30s launch video</Kartu></AbsoluteFill></Lapis>
          <Lapis z={220}><div style={{ position: "absolute", left: 1220, top: 640 }}><Pill teks="Claude" warna={C.cursors.claude} isi /></div></Lapis>
        </ParallaxLapis>
      </BlokAkar>
    ),
    d: 60,
  },
  {
    id: "mikro-hover",
    c: () => (
      <BlokAkar latar={C.canvasBg}>
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
          <HoverLift di={12} lepas={30}>
            <Kartu w={520} h={300} style={{ boxShadow: "none", fontFamily: sans, fontSize: 40, fontWeight: 600, color: C.ink }}>02 · Problem</Kartu>
          </HoverLift>
        </AbsoluteFill>
        <KursorKolab akar={false} nama="You" jalur={[{ x: 1600, y: 900, at: 0 }, { x: 1060, y: 560, at: 2, dur: 10 }, { x: 1560, y: 860, at: 28, dur: 10 }]} />
      </BlokAkar>
    ),
    d: 40,
  },

  // ---------- primitif OVERHAUL-v2 §6 (nama yang diimpor babak) ----------
  { id: "tr-zoom", c: uji((p) => <ZoomThrough a={A} b={B} p={p} target={KOTAK_A} warnaObjek={C.accentTint} />), d: 21 },
  { id: "tr-iris-tutup", c: uji((p) => <Iris a={B} b={Cg} p={p} tutup titik={{ x: 960, y: 375 }} />), d: 21 },
  {
    id: "tr-bawa",
    c: uji((p) => (
      <BawaObjek a={A} b={B} p={p} dari={KOTAK_A} ke={KOTAK_B} radius={TOKENS.radii.card} tutupDari={C.surface}
        objek={<Kartu w={KOTAK_A.w} h={KOTAK_A.h} style={{ display: "flex", alignItems: "center", padding: "0 36px", fontFamily: sans, fontSize: 36, color: C.ink }}>Make a 30s launch video</Kartu>}
        objekKe={<Kartu w={KOTAK_B.w} h={KOTAK_B.h} style={{ display: "flex", alignItems: "center", justifyContent: "center", fontFamily: sans, fontSize: 34, fontWeight: 600, color: C.ink }}>02 · Problem</Kartu>} />
    )),
    d: 21,
  },
  {
    id: "mikro-angka-jalan",
    c: () => (
      <BlokAkar><Tengah>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 40, fontFamily: sans, color: C.ink }}>
          <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <Pill teks="Pending" warna={C.cursors.review} />
            <AngkaJalan dari={12} ke={0} mulai={4} durasi={28} style={{ fontSize: 120, fontWeight: 700 }} />
          </div>
          <AngkaJalan dari={0} ke={60} mulai={4} durasi={28} format={timecode(30, "+")} gulir="halus" style={{ fontFamily: TOKENS.fonts.mono, fontSize: 64, color: C.accentInk }} />
        </div>
      </Tengah></BlokAkar>
    ),
    d: 40,
  },
  {
    id: "ruang-grid-garis",
    c: () => <BlokAkar><GridGaris mulai={0} sorot={{ y: 540, warna: C.accent, di: 16 }} tarikDi={34} /></BlokAkar>,
    d: 50,
  },
  {
    id: "mikro-jalur",
    c: () => (
      <BlokAkar><Tengah>
        <div style={{ position: "relative", width: 1200, height: 420, fontFamily: sans, color: C.ink }}>
          <div style={{ position: "absolute", left: 80, top: 60, fontSize: 84, fontWeight: 700 }}>Ship today</div>
          <GarisTergambar w={1200} h={420} d={jalurGarisBawah(80, 520, 170)} mulai={2} durasi={10} tebal={8} style={{ position: "absolute", left: 0, top: 0 }} />
          <GarisTergambar w={1200} h={420} d={jalurElips(880, 110, 220, 80)} mulai={8} durasi={16} tebal={6} warna={C.claudeOrange} style={{ position: "absolute", left: 0, top: 0 }} />
          <Kartu w={120} h={120} style={{ position: "absolute", left: 80, top: 260 }} />
          <GarisTergambar w={1200} h={420} d={jalurCentang(80, 260, 120)} mulai={20} durasi={8} tebal={10} warna={C.tracks.audioAccent} style={{ position: "absolute", left: 0, top: 0 }} />
        </div>
      </Tengah></BlokAkar>
    ),
    d: 40,
  },
  { id: "blok-lockup-ketukan", c: () => <BlokAkar latar={C.surface}><LockupAnim akar={false} skala={3.2} ketukan={[18, 26, 34]} /></BlokAkar>, d: 44 },
  {
    id: "blok-kursor-jejak",
    c: () => (
      <BlokAkar>
        <GridPutih sel={60} />
        <KursorKolab akar={false} nama="Claude" jejak={8} jalur={[{ x: 260, y: 820, at: 0 }, { x: 1500, y: 300, at: 6, dur: 14 }, { x: 1100, y: 640, at: 26, dur: 8 }]} klik={[22]} />
      </BlokAkar>
    ),
    d: 40,
  },
  {
    id: "blok-montase-potong",
    c: () => (
      <MontaseKilasan gambar={["frames/timeline.png", "frames/chat.png", "frames/kartu.png", "frames/sbTrack.png"]} perGambar={4} arahPotong="bergantian"
        potong={[{ x: 0.2, y: 0.3, w: 0.4, h: 0.4 }, { x: 0.35, y: 0.25, w: 0.35, h: 0.35 }, { x: 0.3, y: 0.3, w: 0.4, h: 0.4 }]} />
    ),
    d: 16,
  },

  // ---------- kamera fokus ----------
  {
    id: "kamera-fokus",
    c: () => (
      <BlokAkar latar={C.canvasBg}>
        <KameraFokus background={C.canvasBg} target={[
          { at: 0, rect: { x: 0, y: 0, w: W, h: H }, isi: 1 },
          { at: 8, rect: ARTBOARD_B[0], gaya: "keluar", durasi: 16, isi: 0.62 },
          { at: 36, rect: ARTBOARD_B[2], gaya: "potong", isi: 0.62 },
          { at: 56, rect: { ...TRACK_B, w: 700 }, gaya: "masuk", durasi: 14, isi: 0.7 },
          { at: 74, rect: KOTAK_B, gaya: "sentak", durasi: 10, isi: 0.5, jangkar: { x: 0.42, y: 0.5 } },
        ]}>
          <AdeganB />
        </KameraFokus>
      </BlokAkar>
    ),
    d: 96,
  },
];

export const UjiGerak: React.FC = () => (
  <>
    {DAFTAR.map((u) => (
      <Composition key={u.id} id={u.id} component={u.c} width={W} height={H} fps={FPS} durationInFrames={u.d} />
    ))}
  </>
);
