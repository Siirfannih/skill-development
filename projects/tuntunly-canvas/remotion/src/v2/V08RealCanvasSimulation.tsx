import React from 'react';
import {
  AbsoluteFill,
  Sequence,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS, RADII, SHADOWS } from '../components/tokens';
import { InteractiveCursor } from '../components/InteractiveCursor';
import { TuntunlyBuddy } from '../components/TuntunlyBuddy';
import { SpatialAnchorCamera, type FocalKey } from '../lib/ae-primitives/kamera/SpatialAnchorCamera';
import { PEGAS } from '../lib/ae-primitives/presets';
import { AppLogo, LinearThemeBg } from './shared';
import { CURVE, buttonPress, clamp01, drift, lerp, move, react, tactileArc } from '../lib/curves';
import { V01ToolsOpener } from './V01ToolsOpener';

// R12 (1 Des 2026): V08 = 758 f, VO v5 (vo/words_v5.json). Frame lokal = 24 + t·30 − 768.
// SATU kanvas terpadu dalam SATU SpatialAnchorCamera (tanpa dunia BOARD vs STORYBOARD, tanpa push/swap/blur):
//   x    0..640   panel chat claude.ai (sudah terbuka sejak f0, di luar kamera sampai f458)
//   x  660..2800  app Tuntunly: topbar, grid node 2×2 (Sketch · Design / Storyboard · Video), drawer Connect AI / MCP
//
// Beat (frame lokal V08 → kata VO):
//   0-58     mendarat dari V07 (1 kartu) → masuk ke node Sketch; coretan pensil tergambar   "sketches," 55
//   58-96    kabel → node Design (tipe, layout, palet)                                       "structured design," 76
//   96-141   kabel turun → node Storyboard: <V01ToolsOpener /> berjalan live                 "live React storyboards," 114
//   141-196  kabel → node Video: render 0→100 %, lalu .mp4 diputar                           "and rendered motion." 162
//   196-405  drawer Connect AI / MCP: "you already pay for" (garis tangan 242–276)           "Powered…" 205 · "Claude," 304 ·
//            klik Claude, ChatGPT, agen sendiri; URL MCP menyala                              "ChatGPT," 323 · "…through MCP." 354-418
//   408-455  Storyboard · Frame 01 + 2 pin catatan revisi; klik "Copy as a prompt"           "Copy any card as a prompt." 423-491
//   458-505  kamera bergeser ke kiri (s 1.0): chat Claude masuk frame; paste + kirim 472
//   486-540  Claude: tool call MCP + balasan; Frame 01 berubah live di kanan
//   494/544  badge topbar MCP: "No extra AI subscription" · "0% token markup"              "No extra…" 494 · "No token markup." 544
//   585-700  inspektor Tuntunly: Built-in design rules, Review → Taste gates, cohesive     "Built-in design rules…" 585-703
//   700-745  kamera mundur ke s 1.0: kursor "You · director" klik Approve → Approved ✓    "so you stay the director." 712-751
//   751-758  whip keluar (SeqWhipOut di komposisi) → V09

const W = 1920;
const H = 1080;
const BW = 2800; // lebar dunia terpadu

// ---------- geometri dunia ----------
const CLAUDE_W = 640;
const APP_LEFT = 660;
const TOPBAR_H = 64;
const NODE_W = 470;
const NODE_H = 400;
const ANCHOR_DY = 200;
const NODE_POS = [
  { x: 740, y: 112 }, // N1 Sketch
  { x: 1300, y: 112 }, // N2 Design
  { x: 740, y: 642 }, // N3 Storyboard · Frame 01 (dekat sisi kanan chat Claude)
  { x: 1300, y: 642 }, // N4 Video
];
type Pt = { x: number; y: number };
// kabel: titik a (keluar) → b (masuk), arah normal keluar/masuk
const WIRES: { a: Pt; an: Pt; b: Pt; bn: Pt }[] = [
  { a: { x: 1210, y: 312 }, an: { x: 1, y: 0 }, b: { x: 1300, y: 312 }, bn: { x: 1, y: 0 } },
  { a: { x: 1380, y: 512 }, an: { x: 0, y: 1 }, b: { x: 1130, y: 642 }, bn: { x: 0, y: 1 } },
  { a: { x: 1210, y: 842 }, an: { x: 1, y: 0 }, b: { x: 1300, y: 842 }, bn: { x: 1, y: 0 } },
];
const DRAWER = { left: 1880, top: 140, width: 800 };
const INSPECTOR = { left: 1250, top: 566, width: 650, height: 444 };
// tombol (koordinat dunia) untuk kursor
const CONNECT_BTN_X = DRAWER.left + DRAWER.width - 30 - 16 - 64;
const CONNECT_Y = [DRAWER.top + 159, DRAWER.top + 255, DRAWER.top + 351]; // Claude, ChatGPT, agen sendiri
const COPY_BTN = { x: 1093, y: 940 };
const SEND_BTN = { x: 590, y: 1023 };
const REVIEW_C = { x: INSPECTOR.left + 24 + 140, y: INSPECTOR.top + INSPECTOR.height - 46 };
const APPROVE_C = { x: INSPECTOR.left + 24 + 290 + 110, y: INSPECTOR.top + INSPECTOR.height - 46 };

const fxB = (x: number) => x / BW;
const fy = (y: number) => y / H;

const NODE_PEGAS = { damping: 28, stiffness: 82, mass: 1.1 };
const GLIDE_PEGAS = { damping: 26, stiffness: 74, mass: 1.15 };
// R13: gerakan kamera kontinu ber-momentum (tanpa hop 0->12 maupun keyframe mikro stop-start di MCP Drawer)
const CAMERA_PATH: FocalKey[] = [
  { at: 0, fx: fxB(1180), fy: fy(345), s: 1.96, drift: 0.012 },
  { at: 58, fx: fxB(1535), fy: fy(345), s: 2.02, drift: 0.01, pegas: NODE_PEGAS },
  { at: 96, fx: fxB(1180), fy: fy(835), s: 2.02, drift: 0.01, pegas: NODE_PEGAS },
  { at: 141, fx: fxB(1535), fy: fy(835), s: 2.02, drift: 0.012, pegas: NODE_PEGAS },
  // Satu pan kontinu mulus menyapu drawer MCP (tanpa stop-start 4 langkah)
  { at: 198, fx: fxB(DRAWER.left + DRAWER.width / 2), fy: fy(446), s: 1.66, drift: 0.01, pegas: GLIDE_PEGAS },
  { at: 382, fx: fxB(DRAWER.left + DRAWER.width / 2 + 10), fy: fy(460), s: 1.72, drift: 0.012, pegas: GLIDE_PEGAS },
  // Copy as a prompt: Storyboard · Frame 01 dengan 2 pin catatan
  { at: 408, fx: fxB(1100), fy: fy(822), s: 2.18, drift: 0.012, pegas: GLIDE_PEGAS },
  // geser kontinu ke kiri (1.24x): chat Claude + Frame 01 mengisi viewport (>= 24px di HP)
  { at: 458, fx: fxB(645), fy: fy(645), s: 1.24, drift: 0.008, pegas: GLIDE_PEGAS },
  // inspektor Tuntunly: design rules + taste gates
  { at: 585, fx: fxB(1310), fy: fy(815), s: 1.45, drift: 0.01, pegas: NODE_PEGAS },
  // mundur mulus: seluruh ruang kerja, kamu sutradaranya
  { at: 696, fx: fxB(960), fy: 0.5, s: 1.0, drift: 0.012, pegas: GLIDE_PEGAS },
];

const HOLD = 54; // R8b: V01 = 55 f; pratinjau memakai mode preview (tanpa selam keluar)

const TopNav: React.FC<{ connected: boolean; chipA: number; chipB: number }> = ({ connected, chipA, chipB }) => (
  <div
    style={{
      position: 'absolute',
      left: APP_LEFT,
      width: BW - APP_LEFT,
      top: 0,
      height: TOPBAR_H,
      background: COLORS.surface,
      borderBottom: `1px solid ${COLORS.line}`,
      zIndex: 20,
    }}
  >
    <div style={{ position: 'absolute', left: 24, top: 0, height: TOPBAR_H, display: 'flex', alignItems: 'center', gap: 16 }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
        <div style={{ display: 'flex', gap: 3 }}>
          {['#7B5CE1', '#7EBB3C', '#E85D2A', '#141414'].map((c) => (
            <div key={c} style={{ width: 5, height: 17, borderRadius: 2.5, background: c }} />
          ))}
        </div>
        <span style={{ fontSize: 16, fontWeight: 700, color: COLORS.ink }}>Tuntunly</span>
        <span style={{ fontSize: 12, color: COLORS.ink3 }}>⌄</span>
      </div>
      <span style={{ fontSize: 16, fontWeight: 600, color: COLORS.ink }}>Launch Video</span>
    </div>
    <div style={{ position: 'absolute', left: 990 - APP_LEFT, top: 0, height: TOPBAR_H, display: 'flex', alignItems: 'center', gap: 8 }}>
      {(['Canvas', 'Storyboard', 'Sketch'] as const).map((t) => {
        const active = t === 'Canvas';
        return (
          <div
            key={t}
            style={{
              padding: '7px 18px',
              borderRadius: 10,
              background: active ? COLORS.tint : 'transparent',
              color: active ? COLORS.accentInk : COLORS.ink2,
              fontSize: 15,
              fontWeight: active ? 600 : 500,
            }}
          >
            {t}
          </div>
        );
      })}
    </div>
    {/* status MCP ringkas di workspace bar (klaim harga di sini, bukan di chat Claude) */}
    <div style={{ position: 'absolute', right: BW - 1900, top: 0, height: TOPBAR_H, display: 'flex', alignItems: 'center', gap: 8 }}>
      {[
        { t: chipA, label: 'No extra AI subscription' },
        { t: chipB, label: '0% token markup' },
      ].map((c) =>
        c.t > 0.001 ? (
          <div
            key={c.label}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 7,
              padding: '7px 13px',
              borderRadius: RADII.pill,
              background: '#E8F5EE',
              border: '1px solid rgba(35, 122, 85, 0.3)',
              color: COLORS.success,
              fontSize: 14,
              fontWeight: 700,
              whiteSpace: 'nowrap',
              opacity: clamp01(c.t * 1.5),
              transform: `scale(${interpolate(c.t, [0, 1], [0.8, 1])})`,
            }}
          >
            <span style={{ fontWeight: 800 }}>✓</span>
            {c.label}
          </div>
        ) : null,
      )}
      <div
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: 8,
          padding: '8px 14px',
          borderRadius: 10,
          background: connected ? COLORS.tint : COLORS.surface,
          border: `1.5px solid ${connected ? COLORS.accent : COLORS.lineStrong}`,
          fontSize: 14,
          fontWeight: 600,
          color: connected ? COLORS.accentInk : COLORS.ink,
          whiteSpace: 'nowrap',
        }}
      >
        <span style={{ width: 8, height: 8, borderRadius: RADII.pill, background: connected ? COLORS.success : COLORS.accent }} />
        {connected ? 'MCP · 3 connected' : 'Connect AI'}
      </div>
    </div>
  </div>
);

/**
 * Frame 01 yang sebenarnya (V01ToolsOpener 1920×1080) di frame `at`, diskalakan.
 * <Freeze> (Remotion 4.0.380) memakai frame absolut timeline → di dalam Sequence V08 frame anak negatif dan
 * pembuka kosong. Sequence dengan from = frame lokal − at memberi anak tepat frame `at`.
 */
const OpenerFrame: React.FC<{ at: number; scale: number }> = ({ at, scale }) => {
  const frame = useCurrentFrame();
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: 0,
        width: W,
        height: H,
        transform: `scale(${scale})`,
        transformOrigin: '0 0',
        overflow: 'hidden',
      }}
    >
      <Sequence from={frame - Math.round(at)} layout="none">
        <V01ToolsOpener preview />
      </Sequence>
    </div>
  );
};

const NodeLabel: React.FC<{ text: string; color: string; alignRight?: boolean; children?: React.ReactNode }> = ({ text, color, alignRight, children }) => (
  <div
    style={{
      position: 'absolute',
      ...(alignRight ? { right: 0 } : { left: 0 }),
      top: -50,
      display: 'inline-flex',
      alignItems: 'center',
      gap: 8,
      padding: children ? '5px 14px 5px 6px' : '6px 14px',
      borderRadius: RADII.pill,
      background: color,
      color: '#FFFFFF',
      fontSize: 17,
      fontWeight: 700,
      boxShadow: SHADOWS.shadow1,
      whiteSpace: 'nowrap',
    }}
  >
    {children}
    <span>{text}</span>
  </div>
);

/** Titik sambung kabel. side left/right: tinggi ANCHOR_DY; top/bottom: pada posisi x lokal. */
const Anchor: React.FC<{ side: 'left' | 'right' | 'top' | 'bottom'; on: boolean; x?: number }> = ({ side, on, x = NODE_W / 2 }) => {
  const pos: React.CSSProperties =
    side === 'left' || side === 'right'
      ? { [side]: -9, top: ANCHOR_DY - 9 }
      : { left: x - 9, [side]: -9 };
  return (
    <div
      style={{
        position: 'absolute',
        ...pos,
        width: 18,
        height: 18,
        borderRadius: RADII.pill,
        background: on ? COLORS.accent : COLORS.surface,
        border: `3px solid ${on ? COLORS.surface : COLORS.accent}`,
        boxSizing: 'border-box',
      }}
    />
  );
};

/** Kotak node; `spawn` 0→1 = kartu lahir saat kabel tiba (kartu pertama sudah ada sejak V07). */
const nodeBox = (i: number, active: boolean, focused = false, spawn = 1): React.CSSProperties => ({
  position: 'absolute',
  left: NODE_POS[i].x,
  top: NODE_POS[i].y,
  width: NODE_W,
  height: NODE_H,
  borderRadius: 20,
  background: COLORS.surface,
  border: `2.5px solid ${active ? COLORS.accent : COLORS.line}`,
  boxShadow: focused
    ? '0 30px 68px -18px rgba(24, 18, 48, 0.25), 0 0 0 1px rgba(123, 92, 225, 0.14)'
    : SHADOWS.shadow2,
  transform: `translateY(${focused ? -6 : 0}px) scale(${(focused ? 1.018 : 1) * interpolate(spawn, [0, 1], [0.9, 1])})`,
  opacity: (active || focused ? 1 : 0.88) * clamp01(spawn * 1.4),
  padding: 22,
  boxSizing: 'border-box',
});

const PREVIEW_W = NODE_W - 44;
const PREVIEW_H = Math.round((PREVIEW_W * 9) / 16);

// pin catatan revisi di Frame 01 (koordinat pratinjau 426×240)
const PINS = [
  { n: 1, x: 165, y: 84, note: 'Lift headline contrast', dx: -125, dy: 66 },
  { n: 2, x: 340, y: 84, note: 'More room around “idea”', dx: -118, dy: 66 },
];

const PASTED_PROMPT = [
  'Revise Storyboard · Frame 01 (Launch Video) using my 2 notes:',
  '1. Lift the contrast on the headline “Every strong”.',
  '2. Clean up the margin spacing around “idea”.',
];
const CLAUDE_REPLY = 'Applied both fixes to Frame 01: lifted headline contrast and cleared margin spacing around ‘idea’.';
const CLAUDE_INK = '#3D3929';
const CLAUDE_LINE = '#E8E4DA';
const CLAUDE_SEND = '#C16248';

export const V08RealCanvasSimulation: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // ================= PAPAN =================
  const sketchDraw = move(frame, 18, 30, 'reveal');
  const wire = [move(frame, 58, 16, 'land'), move(frame, 96, 16, 'land'), move(frame, 141, 16, 'land')];
  // kartu lahir saat kabel hampir tiba (V07/f0 = 1 kartu)
  const spawn = [1, move(frame, 68, 10, 'land'), move(frame, 106, 10, 'land'), move(frame, 151, 10, 'land')];
  const nodeOn = [frame >= 4, frame >= 72, frame >= 110, frame >= 155];
  const designIn = move(frame, 70, 12, 'land');
  const storyF = Math.max(0, Math.min(HOLD, frame - 92));
  const renderPct = clamp01((frame - 143) / 16);
  const rendered = frame >= 159;
  const videoF = rendered ? Math.min(HOLD, 20 + (frame - 159)) : 0;

  // drawer
  const drawerIn = spring({ frame: Math.max(0, frame - 194), fps, config: { damping: 18, stiffness: 190, mass: 0.9 } });
  const drawerOut = move(frame, 402, 10, 'leave');
  const drawerX = interpolate(drawerIn, [0, 1], [720, 0]) + drawerOut * 760;
  const drawerShown = frame >= 194 && drawerOut < 1;
  const veil = clamp01(drawerIn) * (1 - drawerOut);
  // R12 #4: garis tangan di bawah "you already pay for", sinkron VO g1009.8..1044.0 = lokal 242..276
  const payUnderline = move(frame, 242, 34, 'tactile');
  const connectAt = [292, 323, 354];
  const appsOn = connectAt.map((f) => frame >= f);
  const mcpLit = frame >= 396;

  // copy as a prompt (N3 + 2 pin catatan)
  const pinIn = [move(frame, 410, 8, 'snap'), move(frame, 415, 8, 'snap')];
  const COPY_CLICK = 428;
  const promptCopied = frame >= COPY_CLICK + 3;
  const toastIn = spring({ frame: Math.max(0, frame - (COPY_CLICK + 4)), fps, config: { damping: 14, stiffness: 220, mass: 0.8 } });
  const toastOut = move(frame, 470, 8, 'leave');

  // chat Claude: paste 466, kirim 472
  const SEND_CLICK = 472;
  const pasted = frame >= 466 && frame < SEND_CLICK + 3;
  const userBubbleIn = spring({ frame: Math.max(0, frame - (SEND_CLICK + 4)), fps, config: { damping: 16, stiffness: 190, mass: 0.85 } });
  const claudeIn = spring({ frame: Math.max(0, frame - 486), fps, config: { damping: 16, stiffness: 190, mass: 0.85 } });
  const toolDone = frame >= 530;
  const replyChars = Math.floor(
    interpolate(frame, [500, 540], [0, CLAUDE_REPLY.length], { easing: CURVE.drift, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
  );
  // Frame 01 berubah live saat Claude menulis lewat MCP
  const fix1 = move(frame, 500, 10, 'tactile');
  const fix2 = move(frame, 516, 12, 'tactile');
  const pinFixed = [frame >= 510, frame >= 528];

  // badge MCP di topbar: tepat di onset VO ("No extra AI subscription." 494 · "No token markup." 544)
  const chipA = spring({ frame: Math.max(0, frame - 492), fps, config: { damping: 14, stiffness: 220, mass: 0.8 } });
  const chipB = spring({ frame: Math.max(0, frame - 542), fps, config: { damping: 16, stiffness: 190, mass: 0.85 } });

  // inspektor Tuntunly (kanan): rules + taste gates → Approved
  const inspectorIn = move(frame, 584, 12, 'land');
  const rules = [
    { label: 'One type family · Geist', at: 595 },
    { label: 'Brand palette only', at: 604 },
    { label: 'One focus per frame', at: 613 },
    { label: 'Text ≥ 24 px on phone', at: 622 },
  ];
  const gatesOpen = spring({ frame: Math.max(0, frame - 634), fps, config: { damping: 18, stiffness: 220, mass: 0.85 } });
  const gates = [
    { label: 'Hierarchy', at: 646 },
    { label: 'Contrast 4.5 : 1', at: 655 },
    { label: 'Spacing & margins', at: 664 },
    { label: 'Matches frames 02–12', at: 676 },
  ];
  const cohesive = frame >= 686;
  const approved = frame >= 734;
  const directorScale = interpolate(frame, [700, 716], [0.95, 1.05], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // ---------- kursor (koordinat dunia) ----------
  const wireTip = (i: number) => {
    const { a, b } = WIRES[i];
    const p = wire[i];
    const lift = Math.sin(p * Math.PI) * 28;
    return { x: lerp(a.x, b.x, p) - WIRES[i].an.y * lift * 0.4, y: lerp(a.y, b.y, p) - lift * (1 - WIRES[i].an.y * 0.6) };
  };
  let cursor: { x: number; y: number; tiltDeg: number } = tactileArc(frame, 2, 30, { x: 1040, y: 600 }, { x: 1070, y: 230 }, -36);
  if (frame >= 32) cursor = tactileArc(frame, 32, 22, { x: 1070, y: 230 }, { x: WIRES[0].a.x + 2, y: WIRES[0].a.y }, 32);
  if (frame >= 58) cursor = { ...wireTip(0), tiltDeg: Math.sin(wire[0] * Math.PI) * 5 };
  if (frame >= 80) cursor = tactileArc(frame, 80, 14, WIRES[0].b, { x: WIRES[1].a.x, y: WIRES[1].a.y + 2 }, -28);
  if (frame >= 96) cursor = { ...wireTip(1), tiltDeg: Math.sin(wire[1] * Math.PI) * 5 };
  if (frame >= 120) cursor = tactileArc(frame, 120, 18, WIRES[1].b, { x: WIRES[2].a.x + 2, y: WIRES[2].a.y }, -28);
  if (frame >= 141) cursor = { ...wireTip(2), tiltDeg: Math.sin(wire[2] * Math.PI) * 5 };
  if (frame >= 200) cursor = tactileArc(frame, 200, 70, WIRES[2].b, { x: CONNECT_BTN_X, y: CONNECT_Y[0] }, -65);
  if (frame >= 296) cursor = tactileArc(frame, 296, 18, { x: CONNECT_BTN_X, y: CONNECT_Y[0] }, { x: CONNECT_BTN_X, y: CONNECT_Y[1] }, 16);
  if (frame >= 327) cursor = tactileArc(frame, 327, 18, { x: CONNECT_BTN_X, y: CONNECT_Y[1] }, { x: CONNECT_BTN_X, y: CONNECT_Y[2] }, 16);
  if (frame >= 404) cursor = tactileArc(frame, 404, 20, { x: CONNECT_BTN_X, y: CONNECT_Y[2] }, COPY_BTN, -48);
  if (frame >= 452) cursor = tactileArc(frame, 452, 16, COPY_BTN, SEND_BTN, 40);
  if (frame >= 600) cursor = tactileArc(frame, 600, 22, SEND_BTN, { x: REVIEW_C.x + 12, y: REVIEW_C.y + 8 }, -52);
  if (frame >= 700) cursor = tactileArc(frame, 700, 24, { x: REVIEW_C.x + 12, y: REVIEW_C.y + 8 }, { x: APPROVE_C.x - 42, y: APPROVE_C.y + 18 }, -26);
  const cursorDrift = drift(frame, fps, 2, 5);
  const clickAt = [55, 286, 317, 348, COPY_CLICK, SEND_CLICK, 628, 726];
  const press = clickAt.reduce((acc, f) => {
    const bp = buttonPress(frame, f);
    return bp.ring > 0 ? bp : acc;
  }, { scale: 1, ring: 0 });
  const focusedNode = frame < 58 ? 0 : frame < 96 ? 1 : frame < 141 ? 2 : 3;
  const cursorOpacity = interpolate(frame, [0, 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  // kursor tinggal di dunia: skala dikompensasi saat kamera mundur supaya ukuran layar tetap terbaca
  const cursorScale = interpolate(frame, [452, 500, 584, 600, 700, 716], [0.95, 1.6, 1.6, 1.15, 1.15, 1.6], {
    easing: CURVE.heavy,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ fontFamily: FONTS.sans, overflow: 'hidden', background: COLORS.paper }}>
      <SpatialAnchorCamera smooth={4.4} path={CAMERA_PATH} contentWidth={BW} contentHeight={H} shutter={90} maxBlur={4} background={COLORS.paper}>
        <div style={{ position: 'relative', width: BW, height: H, background: COLORS.paper }}>
          <LinearThemeBg variant="paper" dotGrid dotOpacity={0.8} />

          {/* ================= chat claude.ai (kiri, terbuka sejak f0) ================= */}
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 0,
              width: CLAUDE_W,
              height: H,
              background: '#FAF9F5',
              borderRight: `1px solid ${CLAUDE_LINE}`,
              zIndex: 10,
              color: CLAUDE_INK,
            }}
          >
            {/* header thread */}
            <div
              style={{
                height: TOPBAR_H,
                padding: '0 24px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                borderBottom: `1px solid ${CLAUDE_LINE}`,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <svg width={22} height={22} viewBox="0 0 24 24" fill="none">
                  <rect x={3.5} y={4.5} width={17} height={15} rx={3} stroke={CLAUDE_INK} strokeWidth={1.6} />
                  <path d="M9.5 4.5 V19.5" stroke={CLAUDE_INK} strokeWidth={1.6} />
                </svg>
                <span style={{ fontSize: 17, fontWeight: 600 }}>Launch Video · Frame 01</span>
                <span style={{ fontSize: 12, color: '#8A8577' }}>⌄</span>
              </div>
              <div style={{ padding: '6px 14px', borderRadius: 9, border: `1px solid ${CLAUDE_LINE}`, background: '#FFFFFF', fontSize: 14, fontWeight: 600 }}>
                Share
              </div>
            </div>

            {/* percakapan */}
            <div style={{ position: 'absolute', left: 32, right: 32, top: TOPBAR_H + 172, display: 'flex', flexDirection: 'column', gap: 18 }}>
              {/* jejak sesi: MCP Tuntunly sudah tersambung ke proyek */}
              <div style={{ alignSelf: 'flex-end', maxWidth: 440, padding: '11px 16px', borderRadius: 16, background: '#F0EEE7', fontSize: 19, lineHeight: 1.42 }}>
                Connect the Tuntunly MCP to Launch Video.
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                <ToolCall name="tuntunly_mcp · connect_project" done />
                <div style={{ fontSize: 19, lineHeight: 1.45 }}>Connected. I can read your board and edit frames in Launch Video.</div>
              </div>

              {frame >= SEND_CLICK + 4 && (
                <div
                  style={{
                    alignSelf: 'flex-end',
                    maxWidth: 470,
                    padding: '12px 16px',
                    borderRadius: 16,
                    background: '#F0EEE7',
                    fontSize: 20,
                    lineHeight: 1.45,
                    opacity: clamp01(userBubbleIn * 1.4),
                    transform: `translateY(${interpolate(userBubbleIn, [0, 1], [14, 0])}px)`,
                  }}
                >
                  {PASTED_PROMPT.map((l) => (
                    <div key={l}>{l}</div>
                  ))}
                </div>
              )}

              {frame >= 486 && (
                <div
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: 10,
                    opacity: clamp01(claudeIn * 1.4),
                    transform: `translateY(${interpolate(claudeIn, [0, 1], [14, 0])}px)`,
                  }}
                >
                  <ToolCall name="tuntunly_mcp · apply_frame_revision" done={toolDone} frame={frame} />
                  <div style={{ fontSize: 20, lineHeight: 1.48, minHeight: 58 }}>{CLAUDE_REPLY.slice(0, replyChars)}</div>
                  {replyChars >= CLAUDE_REPLY.length && <ClaudeMark frame={frame} />}
                </div>
              )}
            </div>

            {/* composer */}
            <div
              style={{
                position: 'absolute',
                left: 24,
                right: 24,
                bottom: 24,
                height: 128,
                borderRadius: 20,
                background: '#FFFFFF',
                border: `1px solid ${CLAUDE_LINE}`,
                boxShadow: '0 2px 10px rgba(61, 57, 41, 0.05)',
                padding: '16px 18px 12px',
                boxSizing: 'border-box',
              }}
            >
              <div style={{ height: 52, overflow: 'hidden', fontSize: 16, lineHeight: 1.6, color: pasted ? CLAUDE_INK : '#9A9588' }}>
                {pasted ? `${PASTED_PROMPT[0]} ${PASTED_PROMPT[1]}…` : 'Reply to Claude…'}
              </div>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 8 }}>
                <div style={{ width: 32, height: 32, borderRadius: 9, border: `1px solid ${CLAUDE_LINE}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 20, color: '#6B6658' }}>
                  +
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                  <span style={{ fontSize: 14, fontWeight: 500, color: '#6B6658' }}>Sonnet 5.5 ⌄</span>
                  <svg width={18} height={18} viewBox="0 0 24 24" fill="none">
                    <rect x={9} y={3} width={6} height={11} rx={3} stroke="#6B6658" strokeWidth={1.8} />
                    <path d="M5.5 11 a6.5 6.5 0 0 0 13 0 M12 17.5 V21" stroke="#6B6658" strokeWidth={1.8} strokeLinecap="round" />
                  </svg>
                  <div
                    style={{
                      width: 34,
                      height: 34,
                      borderRadius: 10,
                      background: CLAUDE_SEND,
                      opacity: pasted ? 1 : 0.45,
                      color: '#FFFFFF',
                      fontSize: 17,
                      fontWeight: 800,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      transform: `scale(${buttonPress(frame, SEND_CLICK).scale})`,
                    }}
                  >
                    ↑
                  </div>
                </div>
              </div>
            </div>
          </div>
          {/* sela antar jendela */}
          <div style={{ position: 'absolute', left: CLAUDE_W, top: 0, width: APP_LEFT - CLAUDE_W, height: H, background: '#ECE9E2', zIndex: 10 }} />

          {/* ================= app Tuntunly ================= */}
          <TopNav connected={mcpLit} chipA={chipA} chipB={chipB} />

          {/* Tuntunly Workspace MCP status pills (pada papan Tuntunly di atas Storyboard, di luar chat Claude) */}
          {(chipA > 0.02 || chipB > 0.02) && (
            <div style={{ position: 'absolute', left: 740, top: 534, display: 'flex', alignItems: 'center', gap: 10, zIndex: 12 }}>
              {[
                { t: chipA, label: 'No extra AI subscription' },
                { t: chipB, label: '0% token markup' },
              ].map((c) =>
                c.t > 0.02 ? (
                  <div
                    key={c.label}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: 7,
                      padding: '7px 14px',
                      borderRadius: RADII.pill,
                      background: '#E8F5EE',
                      border: '1px solid rgba(35, 122, 85, 0.32)',
                      color: COLORS.success,
                      fontSize: 16,
                      fontWeight: 700,
                      whiteSpace: 'nowrap',
                      boxShadow: SHADOWS.shadow1,
                      opacity: clamp01(c.t * 1.5),
                      transform: `scale(${interpolate(c.t, [0, 1], [0.85, 1])})`,
                    }}
                  >
                    <span style={{ fontWeight: 800 }}>✓</span>
                    {c.label}
                  </div>
                ) : null,
              )}
            </div>
          )}

          {/* ---------- N1 Sketch ---------- */}
          <div style={nodeBox(0, nodeOn[0], focusedNode === 0 && frame < 194, spawn[0])}>
            <NodeLabel text="Sketch · F01 Tools Opener" color={COLORS.accent}>
              <TuntunlyBuddy role="plan" expression="idle" size={28} badge frame={frame} />
            </NodeLabel>
            <div
              style={{
                position: 'relative',
                width: PREVIEW_W,
                height: PREVIEW_H,
                borderRadius: 12,
                background: '#FFFDF5',
                border: `1px solid ${COLORS.line}`,
                overflow: 'hidden',
              }}
            >
              {/* catatan tangan: kalimat + coretan pensil yang menandai huruf-alat */}
              {(() => {
                const full = 'Every strong idea';
                const chars = Math.floor(interpolate(frame, [2, 24], [0, full.length], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
                const shown = full.slice(0, chars);
                const p1 = shown.slice(0, 13);
                const p2 = shown.slice(13);
                const caretVis = chars < full.length && (frame % 10 < 6);
                return (
                  <div
                    style={{
                      position: 'absolute',
                      left: 0,
                      right: 0,
                      top: 52,
                      textAlign: 'center',
                      fontSize: 42,
                      letterSpacing: '-0.03em',
                      color: '#3A3840',
                      transform: 'rotate(-1.5deg)',
                      minHeight: 52,
                    }}
                  >
                    <span style={{ fontWeight: 500 }}>{p1}</span>
                    <span style={{ fontWeight: 800 }}>{p2}</span>
                    {caretVis && (
                      <span style={{ display: 'inline-block', width: 3, height: 38, marginLeft: 3, verticalAlign: '-6px', background: COLORS.accent }} />
                    )}
                  </div>
                );
              })()}
              <svg width={PREVIEW_W} height={PREVIEW_H} viewBox={`0 0 ${PREVIEW_W} ${PREVIEW_H}`} style={{ position: 'absolute', inset: 0 }}>
                <g fill="none" stroke="#5C5A63" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" opacity={sketchDraw > 0.01 ? 1 : 0}>
                  {/* bingkai 16:9 */}
                  <path d="M18 18 L408 15 L410 222 L16 224 Z" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - sketchDraw} opacity={0.5} />
                  {/* penanda bawah "strong" -> tombol play */}
                  <path d="M164 114 Q195 124 228 114" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp01(sketchDraw * 1.4 - 0.2)} stroke={COLORS.accent} strokeWidth={3.5} />
                  {/* garis bawah aksen biru di bawah "idea" -> frame card */}
                  <path d="M308 114 L384 110" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp01(sketchDraw * 1.4 - 0.3)} stroke="#2F7BF6" strokeWidth={4} />
                  {/* coretan zigzag sudut kiri bawah */}
                  <path d="M28 206 L50 176 L60 204 L82 172 L92 202" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - clamp01(sketchDraw * 1.5 - 0.4)} stroke="#E85D2A" strokeWidth={4} />
                </g>
              </svg>
              <div style={{ position: 'absolute', left: 196, top: 180, fontSize: 19, fontWeight: 700, color: COLORS.accentInk, opacity: clamp01(sketchDraw * 2 - 0.8) }}>
                o = play · d = frame card
              </div>
            </div>
            <div style={{ marginTop: 16, fontSize: 26, color: COLORS.ink, letterSpacing: '-0.02em' }}>
              <span style={{ fontWeight: 500 }}>Rough </span>
              <span style={{ fontWeight: 800 }}>sketch</span>
            </div>
            <div style={{ marginTop: 6, fontSize: 20, fontWeight: 500, color: COLORS.ink2 }}>Letters become tools · edge doodles</div>
            <Anchor side="right" on={wire[0] > 0} />
          </div>

          {/* ---------- N2 Structured design ---------- */}
          <div style={nodeBox(1, nodeOn[1], focusedNode === 1 && frame < 194, spawn[1])}>
            <NodeLabel text="Design · type & layout" color="#2F7BF6" />
            <div
              style={{
                position: 'relative',
                width: PREVIEW_W,
                height: 150,
                borderRadius: 12,
                background: COLORS.paper,
                border: `1px solid ${COLORS.line}`,
                overflow: 'hidden',
              }}
            >
              {/* kisi 12 kolom + garis dasar: struktur yang membuat desain "terstruktur" */}
              <svg width={PREVIEW_W} height={150} style={{ position: 'absolute', inset: 0, opacity: designIn }}>
                {Array.from({ length: 13 }).map((_, k) => (
                  <line key={k} x1={13 + k * 33.3} y1={0} x2={13 + k * 33.3} y2={150} stroke="rgba(47,123,246,0.18)" strokeWidth={1} />
                ))}
                <line x1={0} y1={96} x2={PREVIEW_W} y2={96} stroke="rgba(240,80,138,0.5)" strokeWidth={1.5} />
              </svg>
              <div
                style={{
                  position: 'absolute',
                  left: 0,
                  right: 0,
                  top: 48,
                  textAlign: 'center',
                  fontSize: 50,
                  letterSpacing: '-0.035em',
                  color: COLORS.ink,
                  lineHeight: 1,
                  opacity: clamp01(designIn * 1.5),
                }}
              >
                <span style={{ fontWeight: 600 }}>Every strong </span>
                <span style={{ fontWeight: 800 }}>idea</span>
              </div>
            </div>
            <div style={{ marginTop: 14, display: 'flex', flexDirection: 'column', gap: 8 }}>
              {[
                { k: 'Type', v: 'Geist 176 · 600 / 800' },
                { k: 'Layout', v: '1 line · centered' },
              ].map((r, i) => (
                <div
                  key={r.k}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    fontSize: 18,
                    opacity: clamp01((frame - 74 - Math.round(react(i, fps, 0.7))) / 6),
                  }}
                >
                  <span style={{ fontWeight: 600, color: COLORS.ink }}>{r.k}</span>
                  <span style={{ fontFamily: FONTS.mono, fontSize: 16, color: COLORS.ink2 }}>{r.v}</span>
                </div>
              ))}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 18, opacity: clamp01((frame - 80) / 6) }}>
                <span style={{ fontWeight: 600, color: COLORS.ink }}>Palette</span>
                <div style={{ display: 'flex', gap: 6 }}>
                  {['#7B5CE1', '#2F7BF6', '#7EBB3C', '#E85D2A', '#F0508A', '#141414'].map((c) => (
                    <div key={c} style={{ width: 22, height: 22, borderRadius: 6, background: c }} />
                  ))}
                </div>
              </div>
            </div>
            <Anchor side="left" on={wire[0] >= 1} />
            <Anchor side="bottom" x={WIRES[1].a.x - NODE_POS[1].x} on={wire[1] > 0} />
          </div>

          {/* ---------- N3 Storyboard · Frame 01 (pin catatan + Copy as a prompt) ---------- */}
          <div
            style={{
              ...nodeBox(2, nodeOn[2] || approved, (focusedNode === 2 && frame < 194) || (frame >= 408 && frame < 458), spawn[2]),
              border: `2.5px solid ${approved ? COLORS.success : nodeOn[2] ? COLORS.accent : COLORS.line}`,
            }}
          >
            <NodeLabel text="Storyboard · Frame 01" color={COLORS.ink} />
            <div style={{ position: 'relative', width: PREVIEW_W, height: PREVIEW_H, borderRadius: 12, overflow: 'hidden', border: `1px solid ${COLORS.line}`, background: COLORS.paper }}>
              {frame >= 90 && <OpenerFrame at={storyF} scale={PREVIEW_W / W} />}
              {/* versi draf: headline kontras rendah → Claude mengangkat kontras lewat MCP (berubah live) */}
              <div
                style={{
                  position: 'absolute',
                  left: 4,
                  top: 78,
                  width: 250,
                  height: 64,
                  background: 'rgba(249, 247, 243, 0.62)',
                  opacity: 1 - fix1,
                }}
              />
              {/* panduan margin di sekitar "idea": sempit → lega */}
              {frame >= 408 && (
                <svg width={PREVIEW_W} height={PREVIEW_H} style={{ position: 'absolute', inset: 0, opacity: pinIn[1] * (1 - move(frame, 560, 10, 'leave')) }}>
                  {[-1, 1].map((side) => {
                    const gx = 340 + side * interpolate(fix2, [0, 1], [62, 80]);
                    return <line key={side} x1={gx} y1={64} x2={gx} y2={146} stroke={pinFixed[1] ? COLORS.success : '#E85D2A'} strokeWidth={2} />;
                  })}
                </svg>
              )}
              {PINS.map((p, k) =>
                pinIn[k] > 0.001 ? (
                  <React.Fragment key={p.n}>
                    <div
                      style={{
                        position: 'absolute',
                        left: p.x - 13,
                        top: p.y - 13,
                        width: 26,
                        height: 26,
                        borderRadius: RADII.pill,
                        background: pinFixed[k] ? COLORS.success : '#E85D2A',
                        border: '2.5px solid #FFFFFF',
                        boxShadow: SHADOWS.shadow1,
                        color: '#FFFFFF',
                        fontSize: 13,
                        fontWeight: 800,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        transform: `scale(${pinIn[k]})`,
                      }}
                    >
                      {pinFixed[k] ? '✓' : p.n}
                    </div>
                    <div
                      style={{
                        position: 'absolute',
                        left: p.x + p.dx,
                        top: p.y + p.dy,
                        padding: '4px 9px',
                        borderRadius: 8,
                        background: '#FFFFFF',
                        border: `1px solid ${pinFixed[k] ? 'rgba(35, 122, 85, 0.35)' : 'rgba(232, 93, 42, 0.4)'}`,
                        boxShadow: SHADOWS.shadow1,
                        fontSize: 13,
                        fontWeight: 700,
                        color: pinFixed[k] ? COLORS.success : COLORS.ink,
                        whiteSpace: 'nowrap',
                        opacity: clamp01(pinIn[k] * 1.4),
                      }}
                    >
                      {pinFixed[k] ? 'Fixed by Claude' : p.note}
                    </div>
                  </React.Fragment>
                ) : null,
              )}
              <div
                style={{
                  position: 'absolute',
                  right: 10,
                  top: 10,
                  padding: '4px 10px',
                  borderRadius: RADII.pill,
                  background: '#E5484D',
                  color: '#FFFFFF',
                  fontFamily: FONTS.mono,
                  fontSize: 14,
                  fontWeight: 700,
                }}
              >
                ● LIVE
              </div>
              {/* umpan balik copy */}
              {promptCopied && toastOut < 1 && (
                <div
                  style={{
                    position: 'absolute',
                    left: 12,
                    top: 10,
                    padding: '7px 14px',
                    borderRadius: RADII.pill,
                    background: COLORS.ink,
                    color: '#FFFFFF',
                    fontSize: 15,
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 8,
                    boxShadow: SHADOWS.shadow2,
                    opacity: clamp01(toastIn * 1.5) * (1 - toastOut),
                    transform: `translateY(${interpolate(toastIn, [0, 1], [-10, 0])}px)`,
                    whiteSpace: 'nowrap',
                  }}
                >
                  <span style={{ color: '#4ADE80', fontWeight: 800 }}>✓</span>
                  <span style={{ fontWeight: 600 }}>Prompt + 2 notes copied</span>
                </div>
              )}
            </div>
            <div style={{ marginTop: 14, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10 }}>
              <div
                style={{
                  padding: '10px 12px',
                  borderRadius: 10,
                  background: '#16141C',
                  color: '#E9E6F5',
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  whiteSpace: 'nowrap',
                }}
              >
                <span style={{ color: '#C4B3FA' }}>&lt;V01ToolsOpener</span> /&gt;
              </div>
              <div
                style={{
                  padding: '10px 14px',
                  borderRadius: 10,
                  background: promptCopied ? COLORS.accent : COLORS.tint,
                  color: promptCopied ? '#FFFFFF' : COLORS.accentInk,
                  border: `1.5px solid ${COLORS.accent}`,
                  fontSize: 16,
                  fontWeight: 700,
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 8,
                  whiteSpace: 'nowrap',
                  transform: `scale(${buttonPress(frame, COPY_CLICK).scale})`,
                }}
              >
                <span>{promptCopied ? '✓' : '⎘'}</span>
                <span>Copy as a prompt</span>
              </div>
            </div>
            <div style={{ marginTop: 12, display: 'flex', justifyContent: 'space-between', fontSize: 18, color: COLORS.ink2 }}>
              <span>{frame >= 410 ? (pinFixed[1] ? '2 notes resolved' : '2 notes') : 'No notes'}</span>
              <span>55 f · 30 fps · React</span>
            </div>
            <Anchor side="top" x={WIRES[1].b.x - NODE_POS[2].x} on={wire[1] >= 1} />
            <Anchor side="right" on={wire[2] > 0} />
          </div>

          {/* ---------- N4 Rendered video ---------- */}
          <div style={nodeBox(3, nodeOn[3], focusedNode === 3 && frame < 194, spawn[3])}>
            <NodeLabel text="Video · frame01.mp4" color={COLORS.success} alignRight />
            <div style={{ position: 'relative', width: PREVIEW_W, height: PREVIEW_H, borderRadius: 12, overflow: 'hidden', background: COLORS.paper, border: `1px solid ${COLORS.line}` }}>
              {rendered ? (
                <OpenerFrame at={videoF} scale={PREVIEW_W / W} />
              ) : (
                <>
                  {frame >= 141 && <OpenerFrame at={HOLD} scale={PREVIEW_W / W} />}
                  {/* render menyapu kiri → kanan: bagian yang belum ter-render tertutup */}
                  <div
                    style={{
                      position: 'absolute',
                      top: 0,
                      bottom: 0,
                      right: 0,
                      width: `${(1 - renderPct) * 100}%`,
                      background: '#EFECE6',
                      borderLeft: `3px solid ${COLORS.success}`,
                    }}
                  />
                </>
              )}
            </div>
            {/* bar putar */}
            <div style={{ marginTop: 14, display: 'flex', alignItems: 'center', gap: 12 }}>
              <span style={{ fontSize: 18, color: COLORS.ink }}>{rendered ? '▶' : '◼'}</span>
              <div style={{ flex: 1, height: 6, borderRadius: RADII.pill, background: COLORS.surfaceSunk, position: 'relative' }}>
                <div
                  style={{
                    width: `${(rendered ? videoF / 55 : renderPct) * 100}%`,
                    height: '100%',
                    borderRadius: RADII.pill,
                    background: rendered ? COLORS.accent : COLORS.success,
                  }}
                />
                {rendered && (
                  <div
                    style={{
                      position: 'absolute',
                      left: `${(videoF / 55) * 100}%`,
                      top: '50%',
                      transform: 'translate(-50%, -50%)',
                      width: 16,
                      height: 16,
                      borderRadius: RADII.pill,
                      background: COLORS.ink,
                      border: `2.5px solid ${COLORS.surface}`,
                    }}
                  />
                )}
              </div>
              <span style={{ fontFamily: FONTS.mono, fontSize: 16, color: COLORS.ink2 }}>
                {rendered ? `00:${(videoF / 30).toFixed(2).padStart(5, '0')}` : `${Math.round(renderPct * 100)}%`}
              </span>
            </div>
            <div style={{ marginTop: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 18, color: COLORS.ink2 }}>
              <span style={{ fontFamily: FONTS.mono, fontSize: 17 }}>1920×1080 · 30 fps · 1.83 s</span>
              <span
                style={{
                  padding: '4px 12px',
                  borderRadius: RADII.pill,
                  background: rendered ? '#E8F5EE' : COLORS.surfaceSunk,
                  color: rendered ? COLORS.success : COLORS.ink2,
                  fontWeight: 700,
                }}
              >
                {rendered ? 'Rendered ✓' : 'Rendering…'}
              </span>
            </div>
            <Anchor side="left" on={wire[2] >= 1} />
          </div>

          {/* ---------- kabel ---------- */}
          <svg width={BW} height={H} viewBox={`0 0 ${BW} ${H}`} style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 5 }}>
            {wire.map((p, i) => {
              if (p <= 0.001) return null;
              const { a, an } = WIRES[i];
              const e = wireTip(i);
              // kabel turun (Design → Storyboard) tetap di celah antarbaris, tidak melintasi label kartu
              const k = an.y !== 0 ? 36 : Math.max(30, Math.hypot(e.x - a.x, e.y - a.y) * 0.45);
              const c1 = { x: a.x + an.x * k, y: a.y + an.y * k };
              const c2 = { x: e.x - WIRES[i].bn.x * k, y: e.y - WIRES[i].bn.y * k };
              const pulseT = p >= 0.99 ? (frame * 0.045 + [0, 0.37, 0.71][i]) % 1 : 0;
              const om = 1 - pulseT;
              const px = om * om * om * a.x + 3 * om * om * pulseT * c1.x + 3 * om * pulseT * pulseT * c2.x + pulseT * pulseT * pulseT * e.x;
              const py = om * om * om * a.y + 3 * om * om * pulseT * c1.y + 3 * om * pulseT * pulseT * c2.y + pulseT * pulseT * pulseT * e.y;
              const lockRing = p >= 0.98 ? clamp01(1 - (wire[i] - 0.98) * 12) : 0;
              return (
                <g key={i}>
                  <path
                    d={`M ${a.x} ${a.y} C ${c1.x} ${c1.y}, ${c2.x} ${c2.y}, ${e.x} ${e.y}`}
                    fill="none"
                    stroke={COLORS.accent}
                    strokeWidth={5}
                    strokeLinecap="round"
                  />
                  {p >= 0.99 && (
                    <>
                      <circle cx={px} cy={py} r={10} fill="rgba(123, 92, 225, 0.28)" />
                      <circle cx={px} cy={py} r={5} fill="#FFFFFF" stroke={COLORS.accent} strokeWidth={2.5} />
                    </>
                  )}
                  {lockRing > 0.05 && (
                    <circle cx={e.x} cy={e.y} r={10 + (1 - lockRing) * 22} fill="none" stroke={COLORS.accent} strokeWidth={2.5} opacity={lockRing * 0.7} />
                  )}
                  <circle cx={e.x} cy={e.y} r={8} fill={COLORS.accent} />
                </g>
              );
            })}
          </svg>

          {/* veil saat drawer terbuka (hanya area app) */}
          {veil > 0.01 && (
            <div style={{ position: 'absolute', left: APP_LEFT, right: 0, top: TOPBAR_H, bottom: 0, background: 'rgba(249, 247, 243, 0.92)', opacity: veil, zIndex: 17 }} />
          )}

          {/* ---------- Drawer Connect AI / MCP ---------- */}
          {drawerShown && (
            <div
              style={{
                position: 'absolute',
                left: DRAWER.left,
                top: DRAWER.top,
                width: DRAWER.width,
                borderRadius: 22,
                background: COLORS.surface,
                border: `1.5px solid ${COLORS.lineStrong}`,
                boxShadow: SHADOWS.shadow2,
                padding: 30,
                boxSizing: 'border-box',
                transform: `translateX(${drawerX}px)`,
                zIndex: 18,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
                <div>
                  <div style={{ fontSize: 30, color: COLORS.ink, letterSpacing: '-0.02em', lineHeight: 1.2 }}>
                    <span style={{ fontWeight: 500 }}>Connect </span>
                    <strong style={{ fontWeight: 800 }}>AI / MCP</strong>
                  </div>
                  <div style={{ position: 'relative', display: 'inline-block', fontSize: 19, color: COLORS.ink2, marginTop: 4 }}>
                    Plug in the AI{' '}
                    <span style={{ position: 'relative', display: 'inline-block' }}>
                      <strong style={{ fontWeight: 700, color: COLORS.ink }}>you already pay for</strong>
                      {/* R12 #4: garis tangan stabilo di bawah descender (y/p), ujung bulat, kurva bezier organik */}
                      <svg
                        width="100%"
                        height={14}
                        viewBox="0 0 200 14"
                        preserveAspectRatio="none"
                        style={{ position: 'absolute', left: -3, right: -3, width: 'calc(100% + 6px)', bottom: -12, overflow: 'visible' }}
                      >
                        <path
                          d="M3 8.5 C 38 4.2, 92 10.8, 136 6.6 S 186 5.2, 197 7.4"
                          fill="none"
                          stroke={COLORS.spark}
                          strokeWidth={4.5}
                          strokeLinecap="round"
                          vectorEffect="non-scaling-stroke"
                          pathLength={1}
                          strokeDasharray={1}
                          strokeDashoffset={1 - payUnderline}
                          opacity={payUnderline > 0.001 ? 1 : 0}
                        />
                      </svg>
                    </span>
                  </div>
                </div>
                <div
                  style={{
                    width: 34,
                    height: 34,
                    borderRadius: 9,
                    background: COLORS.surfaceSunk,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 18,
                    color: COLORS.ink2,
                  }}
                >
                  ×
                </div>
              </div>

              <div style={{ marginTop: 20, display: 'flex', flexDirection: 'column', gap: 12 }}>
                {[
                  { name: 'Claude', sub: 'Read board · Edit frames · Review', logo: 'claude' as const },
                  { name: 'ChatGPT', sub: 'Custom MCP connector', logo: 'chatgpt' as const },
                  { name: 'Your coding agent', sub: 'CLI · stdio or HTTP', logo: null },
                ].map((app, i) => {
                  const on = appsOn[i];
                  const cPress = buttonPress(frame, connectAt[i] - 6);
                  return (
                    <div
                      key={app.name}
                      style={{
                        height: 84,
                        padding: '0 16px',
                        borderRadius: 16,
                        background: COLORS.surface,
                        border: on ? `2px solid ${COLORS.accent}` : `1px solid ${COLORS.line}`,
                        boxSizing: 'border-box',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                        {app.logo ? (
                          <AppLogo name={app.logo} size={52} badge padding={10} />
                        ) : (
                          <div
                            style={{
                              width: 52,
                              height: 52,
                              borderRadius: 14,
                              background: '#16141C',
                              color: '#7EBB3C',
                              fontFamily: FONTS.mono,
                              fontSize: 20,
                              fontWeight: 700,
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'center',
                            }}
                          >
                            &gt;_
                          </div>
                        )}
                        <div>
                          <div style={{ fontSize: 22, fontWeight: 800, color: COLORS.ink }}>{app.name}</div>
                          <div style={{ fontSize: 19, color: COLORS.ink2 }}>{app.sub}</div>
                        </div>
                      </div>
                      <div
                        style={{
                          width: 128,
                          textAlign: 'center',
                          padding: '8px 0',
                          borderRadius: RADII.pill,
                          background: on ? '#E8F5EE' : COLORS.accent,
                          color: on ? COLORS.success : '#FFFFFF',
                          fontSize: 17,
                          fontWeight: 700,
                          transform: `scale(${cPress.scale})`,
                        }}
                      >
                        {on ? 'Connected ✓' : 'Connect'}
                      </div>
                    </div>
                  );
                })}
              </div>

              <div style={{ marginTop: 20 }}>
                <div style={{ fontFamily: FONTS.mono, fontSize: 16, fontWeight: 700, color: COLORS.ink3, letterSpacing: '0.05em' }}>
                  MCP SERVER URL
                </div>
                <div
                  style={{
                    marginTop: 8,
                    padding: '13px 16px',
                    borderRadius: 12,
                    background: mcpLit ? COLORS.tint : COLORS.surfaceSunk,
                    border: `1.5px solid ${mcpLit ? COLORS.accent : COLORS.line}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    fontFamily: FONTS.mono,
                    fontSize: 17,
                    fontWeight: 600,
                    color: COLORS.ink,
                  }}
                >
                  <span>tuntunly.com/mcp</span>
                  <span style={{ color: mcpLit ? COLORS.success : COLORS.accentInk }}>{mcpLit ? '3 connected' : 'Copy'}</span>
                </div>
              </div>
            </div>
          )}

          {/* ---------- inspektor Tuntunly: design rules + taste gates ---------- */}
          {inspectorIn > 0.001 && (
            <div
              style={{
                position: 'absolute',
                left: INSPECTOR.left,
                top: INSPECTOR.top,
                width: INSPECTOR.width,
                height: INSPECTOR.height,
                padding: '20px 24px',
                boxSizing: 'border-box',
                borderRadius: 20,
                background: COLORS.surface,
                border: `1.5px solid ${approved ? COLORS.accent : cohesive ? COLORS.success : COLORS.lineStrong}`,
                boxShadow: '0 24px 56px -18px rgba(24, 18, 48, 0.28), 0 0 0 1px rgba(20,20,20,0.04)',
                zIndex: 19,
                opacity: clamp01(inspectorIn * 1.4),
                transform: `translateY(${interpolate(inspectorIn, [0, 1], [26, 0])}px)`,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 13, fontWeight: 700, color: COLORS.ink3, letterSpacing: '0.05em' }}>INSPECTOR</div>
                  <div style={{ fontSize: 21, color: COLORS.ink, marginTop: 2 }}>
                    <span style={{ fontWeight: 500 }}>Frame 01 · </span>
                    <strong style={{ fontWeight: 800 }}>Tools Opener</strong>
                  </div>
                </div>
                <div
                  style={{
                    padding: '6px 13px',
                    borderRadius: RADII.pill,
                    background: approved ? COLORS.accent : cohesive ? '#E8F5EE' : COLORS.surfaceSunk,
                    color: approved ? '#FFFFFF' : cohesive ? COLORS.success : COLORS.ink2,
                    fontSize: 15,
                    fontWeight: 700,
                  }}
                >
                  {approved ? 'Approved ✓' : cohesive ? 'Cohesive ✓' : 'Revised by Claude'}
                </div>
              </div>

              <div style={{ marginTop: 16, fontSize: 17, color: COLORS.ink }}>
                <span style={{ fontWeight: 500 }}>Built-in </span>
                <strong style={{ fontWeight: 800 }}>design rules</strong>
              </div>
              <div style={{ marginTop: 8, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
                {rules.map((r) => (
                  <CheckRow key={r.label} label={r.label} done={frame >= r.at} pop={spring({ frame: Math.max(0, frame - r.at), fps, config: { damping: 14, stiffness: 240, mass: 0.7 } })} />
                ))}
              </div>

              <div style={{ marginTop: 16, display: 'flex', alignItems: 'baseline', justifyContent: 'space-between' }}>
                <div style={{ fontSize: 17, color: COLORS.ink }}>
                  <span style={{ fontWeight: 500 }}>Taste </span>
                  <strong style={{ fontWeight: 800 }}>gates</strong>
                </div>
                <div style={{ fontSize: 15, fontWeight: 700, color: cohesive ? COLORS.success : COLORS.ink3 }}>
                  {cohesive ? 'Every frame cohesive · 12 / 12' : frame >= 634 ? 'Checking 12 frames…' : 'Run review'}
                </div>
              </div>
              <div style={{ marginTop: 8, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8, opacity: 0.45 + 0.55 * clamp01(gatesOpen) }}>
                {gates.map((g) => (
                  <CheckRow key={g.label} label={g.label} done={frame >= g.at} pop={spring({ frame: Math.max(0, frame - g.at), fps, config: { damping: 14, stiffness: 240, mass: 0.7 } })} />
                ))}
              </div>

              <div style={{ position: 'absolute', left: 24, right: 24, bottom: 20, display: 'flex', gap: 10 }}>
                <div
                  style={{
                    width: 280,
                    height: 52,
                    borderRadius: 11,
                    boxSizing: 'border-box',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 17,
                    fontWeight: 700,
                    background: cohesive ? '#E8F5EE' : COLORS.tint,
                    border: `1.5px solid ${cohesive ? COLORS.success : COLORS.accent}`,
                    color: cohesive ? COLORS.success : COLORS.accentInk,
                    transform: `scale(${buttonPress(frame, 628).scale})`,
                  }}
                >
                  {cohesive ? 'Taste gates · PASS ✓' : 'Review with AI'}
                </div>
                <div
                  style={{
                    flex: 1,
                    height: 52,
                    borderRadius: 11,
                    boxSizing: 'border-box',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 20,
                    fontWeight: 800,
                    background: approved ? COLORS.accent : COLORS.surface,
                    border: `1.5px solid ${COLORS.accent}`,
                    color: approved ? '#FFFFFF' : COLORS.accentInk,
                    transform: `scale(${buttonPress(frame, 726).scale})`,
                  }}
                >
                  {approved ? 'Approved ✓' : 'Approve'}
                </div>
              </div>
            </div>
          )}

          <div style={{ position: 'absolute', inset: 0, zIndex: 30, pointerEvents: 'none' }}>
            <InteractiveCursor
              x={cursor.x + cursorDrift.x}
              y={cursor.y + cursorDrift.y}
              tiltDeg={cursor.tiltDeg}
              clickProgress={press.ring}
              scale={cursorScale * press.scale * (frame >= 700 ? directorScale : 1)}
              label={frame >= 708 ? 'You · director' : undefined}
              pillBg={COLORS.ink}
              pillColor="#FFFFFF"
              opacity={cursorOpacity}
            />
          </div>
        </div>
      </SpatialAnchorCamera>
    </AbsoluteFill>
  );
};

/** Blok tool call ringkas ala claude.ai (bukan chip label). */
const ToolCall: React.FC<{ name: string; done: boolean; frame?: number }> = ({ name, done, frame = 0 }) => (
  <div
    style={{
      alignSelf: 'flex-start',
      display: 'inline-flex',
      alignItems: 'center',
      gap: 10,
      padding: '8px 13px',
      borderRadius: 10,
      background: '#FFFFFF',
      border: `1px solid ${CLAUDE_LINE}`,
      fontSize: 14,
      color: '#6B6658',
    }}
  >
    <svg width={16} height={16} viewBox="0 0 24 24" fill="none">
      <path d="M14.5 5.5 a4 4 0 0 0 -5 5 L4 16 l4 4 5.5 -5.5 a4 4 0 0 0 5 -5 l-2.6 2.6 -2.6 -0.6 -0.6 -2.6 Z" stroke="#6B6658" strokeWidth={1.7} strokeLinejoin="round" />
    </svg>
    <span style={{ fontFamily: FONTS.mono, fontWeight: 600 }}>{name}</span>
    {done ? (
      <span style={{ color: COLORS.success, fontWeight: 800 }}>✓</span>
    ) : (
      <svg width={14} height={14} viewBox="0 0 24 24" style={{ transform: `rotate(${frame * 14}deg)` }}>
        <path d="M12 3 a9 9 0 1 1 -9 9" fill="none" stroke={CLAUDE_SEND} strokeWidth={3} strokeLinecap="round" />
      </svg>
    )}
  </div>
);

/** Tanda Claude kecil di akhir balasan (seperti claude.ai). */
const ClaudeMark: React.FC<{ frame: number }> = ({ frame }) => (
  <div style={{ opacity: clamp01((frame - 540) / 6) }}>
    <AppLogo name="claude" size={22} />
  </div>
);

const CheckRow: React.FC<{ label: string; done: boolean; pop: number }> = ({ label, done, pop }) => (
  <div
    style={{
      padding: '8px 12px',
      borderRadius: 10,
      background: done ? '#F4FAF6' : COLORS.surfaceSunk,
      border: `1px solid ${done ? 'rgba(35, 122, 85, 0.22)' : COLORS.line}`,
      display: 'flex',
      alignItems: 'center',
      gap: 10,
      whiteSpace: 'nowrap',
    }}
  >
    <span
      style={{
        width: 22,
        height: 22,
        borderRadius: RADII.pill,
        background: done ? COLORS.success : 'transparent',
        border: done ? 'none' : `2px solid ${COLORS.lineStrong}`,
        boxSizing: 'border-box',
        color: '#FFFFFF',
        fontSize: 12,
        fontWeight: 800,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0,
        transform: `scale(${done ? interpolate(pop, [0, 1], [0.6, 1]) : 1})`,
      }}
    >
      {done ? '✓' : ''}
    </span>
    <span style={{ fontSize: 17, fontWeight: 600, color: done ? COLORS.ink : COLORS.ink3 }}>{label}</span>
  </div>
);
