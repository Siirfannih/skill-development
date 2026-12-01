import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { COLORS, FONTS } from '../components/tokens';
import { CURVE, buttonPress, clamp01, lerp, move, tactileArc } from '../lib/curves';
import { InteractiveCursor } from '../components/InteractiveCursor';
import { DirectionalBlur } from '../lib/ae-primitives/inti/DirectionalBlur';
import { LinearThemeBg } from './shared';

// R7 (30 Nov 2026, koreksi Irfan): pembuka = "Creator Studio x OpenAI".
//  Tanpa Buddy, tanpa awan. Latar paper terang (satu sistem dengan V02 light linear), satu keluarga font (Geist).
//  F01a "Every strong idea" ditulis huruf per huruf; sebagian huruf menjadi alat kerja Tuntunly
//       (playhead, crop, sticky note, seleksi desain, tombol play, pensil, kartu storyboard F01, kilau AI).
//       Dekor tepi ala OpenAI (titik warna, coretan, panah) muncul di tepi frame, tidak masuk pita teks.
//  Kamera (koreksi Irfan): mulai dekat di tengah, MUNDUR (zoom out) selama writing, tahan, lalu slide cepat
//  ke kiri (whip pan + directional blur) keluar ke V02 — searah pan kiri→kanan V02.
// R8b (koreksi Irfan 30 Nov: "Every strong idea muncul duluan dan habis duluan, VO baru mulai di detik kedua"):
//  teks ditulis TEPAT di onset VO tiap kata (VO_START 24 → Every 24, strong 33, idea 43; vo/words_v5.json).
//  0–24 pra-gulung: hanya kursor ketik berkedip di titik awal tulisan (satu fokus).
//  Kamera ikut kata yang sedang ditulis (C18), mundur saat baris penuh (C06), lalu MENYELAM ke "idea"
//  (C03 push-through, blur hanya 2–3 f terakhir) dan dipotong di puncak kecepatan ke "starts" raksasa V02.
//  Bukan slide ala PPT.
export const V01_TIMING = {
  words: [
    { at: 24, span: 7 }, // Every
    { at: 33, span: 8 }, // strong
    { at: 43, span: 7 }, // idea
  ],
  letterFrames: 8,
  toolDelay: 4, // alat muncul sesudah hurufnya mendarat
  toolFrames: 10,
  pullStart: 20,
  pullFrames: 24,
  pushStart: 47,
  pushFrames: 8,
  total: 55,
} as const;
const WORD_LEN = [5, 6, 4];
const WORD_FOCUS_X = [425, 975, 1510]; // pusat tiap kata di layout 1920 (diukur dari still)

const SIZE = 176;
const BLUE = '#2F7BF6';
const GREEN = '#7EBB3C';
const ORANGE = '#E85D2A';
const PINK = '#F0508A';
const PULL_FROM_ZOOM = 1.32;
const PUSH_TO_ZOOM = 2.9;

type Tool = 'playhead' | 'crop' | 'sticky' | 'select' | 'play' | 'pencil' | 'card' | 'spark';
type Letter = { ch: string; weight?: number; color?: string; tool?: Tool };

const LETTERS: Letter[] = [
  { ch: 'E' },
  { ch: 'v', weight: 800, color: COLORS.accent },
  { ch: 'e', tool: 'playhead' },
  { ch: 'r' },
  { ch: 'y', weight: 800, color: GREEN, tool: 'crop' },
  { ch: ' ' },
  { ch: 's', weight: 800, tool: 'sticky' },
  { ch: 't', tool: 'select' },
  { ch: 'r' },
  { ch: 'o', tool: 'play' },
  { ch: 'n' },
  { ch: 'g', weight: 800, color: ORANGE },
  { ch: ' ' },
  { ch: 'i', tool: 'pencil' },
  { ch: 'd', tool: 'card' },
  { ch: 'e', weight: 800, color: PINK },
  { ch: 'a', tool: 'spark' },
];

// ---------- alat per huruf (satuan em, relatif ke ukuran huruf) ----------
const Spark: React.FC<{ size: number; fill: string; style?: React.CSSProperties }> = ({ size, fill, style }) => (
  <svg width={size} height={size} viewBox="0 0 40 40" style={{ position: 'absolute', overflow: 'visible', ...style }}>
    <path d="M20 0 C21.5 13 27 18.5 40 20 C27 21.5 21.5 27 20 40 C18.5 27 13 21.5 0 20 C13 18.5 18.5 13 20 0 Z" fill={fill} />
  </svg>
);

const ToolBehind: React.FC<{ tool?: Tool; t: number; active: number; frame?: number }> = ({ tool, t, active, frame = 0 }) => {
  if (!tool || t <= 0) return null;
  if (tool === 'sticky') {
    return (
      <div
        style={{
          position: 'absolute',
          left: '-0.08em',
          right: '-0.08em',
          top: '0.24em',
          bottom: '0.02em',
          background: COLORS.spark,
          borderRadius: '0.035em',
          boxShadow: '0 0.03em 0.06em rgba(20,20,20,0.12)',
          transform: `translateY(${(1 - t) * -0.35}em) rotate(${lerp(-16, -6, t) + (t > 0.7 ? Math.sin(frame * 0.14) * 2.4 : 0)}deg)`,
          opacity: clamp01(t * 2),
        }}
      />
    );
  }
  if (tool === 'card') {
    const border = active > 0 ? COLORS.accent : COLORS.ink;
    return (
      <div
        style={{
          position: 'absolute',
          left: '-0.07em',
          right: '-0.07em',
          top: '0.08em',
          bottom: '0.14em',
          background: COLORS.surface,
          border: `0.018em solid ${border}`,
          borderRadius: '0.05em',
          boxShadow: active > 0 ? `0 0 0 ${0.03 * active}em rgba(123,92,225,0.22)` : '0 0.03em 0.08em rgba(20,20,20,0.08)',
          transform: `scale(${lerp(0.82, 1, t)})`,
          opacity: clamp01(t * 2),
        }}
      >
        <div
          style={{
            position: 'absolute',
            left: '-0.018em',
            top: '-0.16em',
            padding: '0.02em 0.06em',
            background: border,
            color: COLORS.surface,
            fontFamily: FONTS.mono,
            fontWeight: 500,
            fontSize: '0.11em',
            letterSpacing: 0,
            lineHeight: 1.2,
            borderRadius: '0.25em 0.25em 0 0',
          }}
        >
          Frame-01
        </div>
      </div>
    );
  }
  return null;
};

const ToolFront: React.FC<{ tool?: Tool; t: number; frame: number }> = ({ tool, t, frame }) => {
  if (!tool || t <= 0) return null;
  if (tool === 'playhead') {
    return (
      <div style={{ position: 'absolute', left: `${46 + (t > 0.6 ? Math.sin(frame * 0.16) * 4.5 : 0)}%`, top: '0.02em', height: '1.04em', width: 0 }}>
        <div
          style={{
            position: 'absolute',
            left: '-0.008em',
            width: '0.016em',
            top: 0,
            height: '100%',
            background: BLUE,
            transform: `scaleY(${t})`,
            transformOrigin: 'top',
          }}
        />
        <div
          style={{
            position: 'absolute',
            left: '-0.045em',
            top: '-0.06em',
            width: '0.09em',
            height: '0.11em',
            borderRadius: '0.03em 0.03em 0.045em 0.045em',
            background: BLUE,
            transform: `scale(${t})`,
          }}
        />
      </div>
    );
  }
  if (tool === 'crop') {
    const k = lerp(1.18, 1, t);
    const c = (pos: React.CSSProperties, rot: number) => (
      <div
        style={{
          position: 'absolute',
          width: '0.13em',
          height: '0.13em',
          borderLeft: `0.022em solid ${COLORS.ink}`,
          borderTop: `0.022em solid ${COLORS.ink}`,
          transform: `rotate(${rot}deg)`,
          ...pos,
        }}
      />
    );
    return (
      <div
        style={{
          position: 'absolute',
          left: '-0.04em',
          right: '-0.04em',
          top: '0.3em',
          bottom: '0.02em',
          transform: `scale(${k + (t > 0.7 ? Math.sin(frame * 0.18) * 0.035 : 0)})`,
          opacity: clamp01(t * 2),
        }}
      >
        {[1, 2].map((n) => (
          <React.Fragment key={n}>
            <div style={{ position: 'absolute', left: `${(n * 100) / 3}%`, top: 0, bottom: 0, width: '0.006em', background: 'rgba(255,255,255,0.9)' }} />
            <div style={{ position: 'absolute', top: `${(n * 100) / 3}%`, left: 0, right: 0, height: '0.006em', background: 'rgba(255,255,255,0.9)' }} />
          </React.Fragment>
        ))}
        {c({ left: 0, top: 0 }, 0)}
        {c({ right: 0, top: 0 }, 90)}
        {c({ right: 0, bottom: 0 }, 180)}
        {c({ left: 0, bottom: 0 }, 270)}
      </div>
    );
  }
  if (tool === 'select') {
    const h = (pos: React.CSSProperties) => (
      <div
        style={{
          position: 'absolute',
          width: '0.05em',
          height: '0.05em',
          margin: '-0.025em',
          background: COLORS.surface,
          border: `0.008em solid ${BLUE}`,
          ...pos,
        }}
      />
    );
    return (
      <div
        style={{
          position: 'absolute',
          left: '-0.02em',
          right: '-0.02em',
          top: '0.2em',
          bottom: '0.2em',
          border: `0.008em solid ${BLUE}`,
          transform: `scale(${lerp(1.25, 1, t)})`,
          opacity: clamp01(t * 2),
        }}
      >
        {h({ left: 0, top: 0 })}
        {h({ left: '100%', top: 0 })}
        {h({ left: '100%', top: '100%' })}
        {h({ left: 0, top: '100%' })}
      </div>
    );
  }
  if (tool === 'play') {
    const d = 0.56;
    return (
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: '0.66em',
          width: `${d}em`,
          height: `${d}em`,
          marginLeft: `${-d / 2}em`,
          marginTop: `${-d / 2}em`,
          borderRadius: '50%',
          background: COLORS.ink,
          transform: `scale(${lerp(0.4, 1, t) + Math.sin(clamp01(t) * Math.PI) * 0.12 + (t > 0.7 ? Math.sin(frame * 0.2) * 0.045 : 0)})`,
        }}
      >
        <svg viewBox="0 0 20 20" style={{ position: 'absolute', inset: '26%', width: '48%', height: '48%', overflow: 'visible' }}>
          <path d="M6 3.5 L16.5 10 L6 16.5 Z" fill={COLORS.surface} stroke={COLORS.surface} strokeWidth={2} strokeLinejoin="round" />
        </svg>
      </div>
    );
  }
  if (tool === 'pencil') {
    return (
      <svg
        viewBox="0 0 30 160"
        style={{
          position: 'absolute',
          left: '50%',
          top: '0.16em',
          width: '0.17em',
          height: '0.9em',
          marginLeft: '-0.085em',
          overflow: 'visible',
          transform: `translateY(${(1 - t) * -0.5}em) rotate(${(1 - t) * 18 + (t > 0.6 ? Math.sin(frame * 0.28) * 4.2 : 0)}deg)`,
          transformOrigin: '50% 100%',
          opacity: clamp01(t * 2),
        }}
      >
        <rect x="2" y="0" width="26" height="20" rx="8" fill={PINK} />
        <rect x="2" y="18" width="26" height="12" fill={COLORS.lineStrong} />
        <rect x="2" y="30" width="26" height="96" fill={GREEN} />
        <rect x="10.5" y="30" width="9" height="96" fill="rgba(255,255,255,0.28)" />
        <path d="M2 126 L28 126 L15 156 Z" fill="#F3D9B1" />
        <path d="M10.4 145.4 L19.6 145.4 L15 156 Z" fill={COLORS.ink} />
      </svg>
    );
  }
  if (tool === 'spark') {
    const s = Math.max(0, lerp(0, 1, t) + Math.sin(clamp01(t) * Math.PI) * 0.25);
    const tw = 1 + Math.sin(frame * 0.18) * 0.06;
    return (
      <>
        <Spark size={SIZE * 0.24 * s * tw} fill={COLORS.accent} style={{ right: '-0.2em', top: '0.08em', transform: `rotate(${(1 - t) * 90 + frame * 2.1}deg)` }} />
        <Spark size={SIZE * 0.11 * s} fill={COLORS.spark} style={{ right: '-0.3em', top: '0.36em', transform: `rotate(${-frame * 3.1}deg)` }} />
      </>
    );
  }
  return null;
};

// ---------- dekor tepi ala OpenAI (palet merek, di luar pita teks) ----------
type Dot = { x: number; y: number; r: number; fill: string; at: number };
const DOTS: Dot[] = [
  { x: 180, y: 190, r: 52, fill: COLORS.accent, at: 2 },
  { x: 318, y: 112, r: 16, fill: COLORS.spark, at: 6 },
  { x: 96, y: 330, r: 22, fill: COLORS.lavenderSoft, at: 10 },
  { x: 1690, y: 170, r: 74, fill: GREEN, at: 4 },
  { x: 1585, y: 262, r: 34, fill: BLUE, at: 8 },
  { x: 1830, y: 330, r: 14, fill: ORANGE, at: 12 },
  { x: 1760, y: 880, r: 60, fill: '#F9C6D3', at: 6 },
  { x: 1650, y: 965, r: 20, fill: COLORS.spark, at: 12 },
  { x: 300, y: 930, r: 30, fill: COLORS.lavenderSoft, at: 9 },
  { x: 900, y: 120, r: 12, fill: PINK, at: 14 },
  { x: 1120, y: 965, r: 24, fill: BLUE, at: 10 },
];

const EdgeDoodles: React.FC<{ frame: number }> = ({ frame }) => {
  const scribT = move(frame, 4, 26, 'reveal');
  const arrowT = move(frame, 16, 14, 'land');
  const burstT = move(frame, 10, 16, 'land');
  const arrowHop = arrowT > 0.8 ? Math.sin(frame * 0.18) * 10 : 0;
  const arrowSquash = arrowT > 0.8 ? 1 + Math.sin(frame * 0.18) * 0.06 : 1;
  const scribTilt = Math.sin(frame * 0.09) * 1.8;
  return (
    <>
      {DOTS.map((d, i) => {
        const t = move(frame, d.at, 14, 'land');
        // motion-ok: orbit 2D, napas skala, dan morph bentuk ringan independen per elemen vektor
        const orbX = Math.sin(frame * 0.075 + i * 2.1) * (d.r > 40 ? 9 : 6); // motion-ok: phase per circle
        const orbY = Math.cos(frame * 0.065 + i * 1.7) * (d.r > 40 ? 11 : 7); // motion-ok: phase per circle
        const morph = i % 3 === 0 ? 50 - 15 * (0.5 + 0.5 * Math.sin(frame * 0.11 + i)) : 50; // motion-ok: circle-to-squircle morph
        const spin = i % 3 === 0 ? Math.sin(frame * 0.06 + i) * 18 : 0; // motion-ok: organic rotation
        const pulse = 1 + Math.sin(frame * 0.11 + i * 1.3) * 0.06; // motion-ok: breathing scale
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: d.x - d.r + orbX,
              top: d.y - d.r + orbY,
              width: d.r * 2,
              height: d.r * 2,
              borderRadius: `${morph.toFixed(1)}%`,
              background: d.fill,
              transform: `rotate(${spin.toFixed(1)}deg) scale(${(t + Math.sin(clamp01(t) * Math.PI) * 0.15) * pulse})`,
            }}
          />
        );
      })}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
        {/* coretan zigzag kiri-bawah dengan goyangan organik sesudah tergambar */}
        <path
          d="M40 1060 L190 830 L120 1080 L300 850 L250 1090 L420 900"
          fill="none"
          stroke={ORANGE}
          strokeWidth={30}
          strokeLinecap="round"
          strokeLinejoin="round"
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - scribT}
          style={{ transform: `rotate(${scribTilt.toFixed(2)}deg)`, transformOrigin: '220px 960px' }}
        />
        {/* panah naik hidup dengan pantulan ringan */}
        <g
          transform={`translate(560 ${lerp(1010, 930, arrowT) + arrowHop}) scale(${(2 - arrowSquash).toFixed(3)} ${arrowSquash.toFixed(3)})`}
          opacity={clamp01(arrowT * 2)}
          stroke={GREEN}
          strokeWidth={14}
          strokeLinecap="round"
          strokeLinejoin="round"
          fill="none"
        >
          <path d="M0 70 L0 -40" />
          <path d="M-34 -6 L0 -40 L34 -6" />
        </g>
        {/* ledakan garis kanan-bawah berputar + denyut sinar */}
        <g transform={`translate(1880 640) rotate(${(frame * 1.4).toFixed(1)})`} stroke={BLUE} strokeWidth={10} strokeLinecap="round" opacity={clamp01(burstT * 2)}>
          {[-60, -30, 0, 30, 60].map((a, idx) => {
            const reach = lerp(40, 110, burstT) + Math.sin(frame * 0.22 + idx * 1.1) * 10; // motion-ok: ray pulse
            return (
              <line
                key={a}
                x1={-Math.cos((a * Math.PI) / 180) * 40}
                y1={Math.sin((a * Math.PI) / 180) * 40}
                x2={-Math.cos((a * Math.PI) / 180) * reach}
                y2={Math.sin((a * Math.PI) / 180) * reach}
              />
            );
          })}
        </g>
      </svg>
    </>
  );
};

export const V01ToolsOpener: React.FC<{ preview?: boolean }> = ({ preview = false }) => {
  const frame = useCurrentFrame();
  const T = V01_TIMING;
  const W0 = T.words[0], W1 = T.words[1], W2 = T.words[2];

  // ---------- KAMERA: ikut kata (C18) → mundur (C06) → menyelam ke "idea" (C03) ----------
  const breathe = 1 + Math.sin(frame * 0.02) * 0.004;
  const wordFocus = interpolate(
    frame,
    [0, W0.at, W0.at + W0.span, W1.at + 3, W2.at - 2, W2.at + W2.span],
    [WORD_FOCUS_X[0] - 125, WORD_FOCUS_X[0], WORD_FOCUS_X[0] + 90, WORD_FOCUS_X[1], WORD_FOCUS_X[2] - 200, WORD_FOCUS_X[2]],
    { easing: CURVE.heavy, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' },
  );
  const pullT = move(frame, T.pullStart, T.pullFrames, 'heavy');
  const pushT = preview ? 0 : move(frame, T.pushStart, T.pushFrames, 'leave');
  const zoom = breathe * lerp(PULL_FROM_ZOOM, 1, pullT) * lerp(1, PUSH_TO_ZOOM, pushT);
  const fx = lerp(lerp(wordFocus, 960, pullT * 0.85), WORD_FOCUS_X[2], pushT);
  const pushBlur = pushT > 0.35 ? (pushT - 0.35) * 26 : 0; // directional speed blur bersih mengalir ke V02
  const caretOn = frame >= 18 && frame < W0.at && frame % 12 < 8;

  // Hook pembuka (f0..f24): bingkai artboard vektor tergambar seketika + kursor mendarat menempatkan caret ketik
  const artDraw = move(frame, 1, 14, 'snap');
  const artExpand = move(frame, 20, 12, 'heavy');
  const artOpacity = clamp01(1 - artExpand * 1.15);
  const hookCur = tactileArc(frame, 3, 15, { x: 640, y: 690 }, { x: 165, y: 495 }, -48);
  const hookPress = buttonPress(frame, 19);
  const hookCurOpacity =
    interpolate(frame, [2, 5], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) *
    (1 - move(frame, 21, 4, 'leave'));

  let li = 0;
  let wi = 0;
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <LinearThemeBg variant="paper" dotGrid dotOpacity={0.62} panX={(960 - fx) * 0.55} panY={0} />
      <DirectionalBlur angle={0} amount={pushBlur} fill>
        <AbsoluteFill
          style={{
            transform: `translateX(${960 - fx}px) scale(${zoom})`,
            transformOrigin: `${fx}px 502px`,
          }}
        >
          <EdgeDoodles frame={frame + 6} />

          {/* Artboard hook frame f0..f24 di sekitar pita teks */}
          {artOpacity > 0.01 && (
            <div
              style={{
                position: 'absolute',
                left: 120 - artExpand * 140,
                top: 336 - artExpand * 40,
                width: 1680 + artExpand * 280,
                height: 332 + artExpand * 80,
                opacity: artOpacity,
                pointerEvents: 'none',
              }}
            >
              <svg width="100%" height="100%" viewBox="0 0 1680 332" fill="none" style={{ overflow: 'visible' }}>
                <rect
                  x={2}
                  y={2}
                  width={1676}
                  height={328}
                  rx={20}
                  stroke={COLORS.accent}
                  strokeWidth={2.5}
                  strokeDasharray="1 1"
                  pathLength={1}
                  strokeDashoffset={1 - artDraw}
                  fill="rgba(123, 92, 225, 0.035)"
                />
              </svg>
              <div
                style={{
                  position: 'absolute',
                  left: 18,
                  top: -36,
                  padding: '4px 12px',
                  borderRadius: 8,
                  background: COLORS.accent,
                  color: '#FFFFFF',
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  fontWeight: 700,
                  letterSpacing: '0.04em',
                  transform: `scale(${clamp01(artDraw * 1.4)})`,
                  transformOrigin: 'left bottom',
                }}
              >
                FRAME 01 · CANVAS
              </div>
              {(['tl', 'tr', 'bl', 'br'] as const).map((corner) => (
                <div
                  key={corner}
                  style={{
                    position: 'absolute',
                    left: corner.includes('l') ? -6 : undefined,
                    right: corner.includes('r') ? -6 : undefined,
                    top: corner.includes('t') ? -6 : undefined,
                    bottom: corner.includes('b') ? -6 : undefined,
                    width: 12,
                    height: 12,
                    borderRadius: 3,
                    background: '#FFFFFF',
                    border: `2.5px solid ${COLORS.accent}`,
                    transform: `scale(${artDraw})`,
                  }}
                />
              ))}
            </div>
          )}

          {!preview && hookCurOpacity > 0.01 && (
            <InteractiveCursor
              x={hookCur.x}
              y={hookCur.y}
              tiltDeg={hookCur.tiltDeg}
              scale={hookPress.scale * 1.15}
              clickProgress={hookPress.ring}
              pillBg={COLORS.accent}
              label="Type opener…"
              opacity={hookCurOpacity}
            />
          )}

        {/* tengah optis: naik 38 px (R7c) */}
        <AbsoluteFill style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', paddingBottom: 76 }}>
          <div
            style={{
              position: 'relative',
              display: 'flex',
              alignItems: 'flex-start',
              fontFamily: FONTS.hero, // R8: Every strong idea tetap Geist
              fontSize: SIZE,
              lineHeight: 1.1,
              letterSpacing: '-0.035em',
              color: COLORS.ink,
              whiteSpace: 'nowrap',
            }}
          >
            {caretOn && (
              <span style={{ position: 'absolute', left: -14, top: '0.12em', width: 7, height: '0.86em', background: COLORS.ink, borderRadius: 2 }} />
            )}
            {LETTERS.map((l, i) => {
              if (l.ch === ' ') { wi++; li = 0; return <span key={i} style={{ width: '0.24em' }} />; }
              const k = li++;
              const W = T.words[wi];
              const start = W.at + (WORD_LEN[wi] > 1 ? (k / (WORD_LEN[wi] - 1)) * (W.span - 2) : 0);
              const t = move(frame, start, T.letterFrames, 'reveal');
              const toolT = move(frame, start + T.toolDelay, T.toolFrames, 'land');
              const hideGlyph = l.tool === 'play' || l.tool === 'pencil';
              return (
                <span
                  key={i}
                  style={{
                    position: 'relative',
                    display: 'inline-block',
                    fontWeight: l.weight ?? 600,
                    color: l.color ?? COLORS.ink,
                    margin: l.tool === 'card' || l.tool === 'sticky' ? '0 0.14em' : l.tool === 'pencil' ? '0 0.06em' : undefined,
                  }}
                >
                  <ToolBehind frame={frame} tool={l.tool} t={toolT} active={0} />
                  <span style={{ display: 'inline-block', overflow: 'hidden', position: 'relative', padding: '0 0.04em 0.18em', margin: '0 -0.04em -0.18em' }}>
                    <span
                      style={{
                        display: 'inline-block',
                        transform: `translateY(${(1 - t) * 75}%)`,
                        opacity: hideGlyph ? 0 : clamp01(t * 1.6),
                      }}
                    >
                      {l.ch}
                    </span>
                  </span>
                  <ToolFront tool={l.tool} t={toolT} frame={frame} />
                </span>
              );
            })}
          </div>
        </AbsoluteFill>

        </AbsoluteFill>
      </DirectionalBlur>
    </AbsoluteFill>
  );
};
