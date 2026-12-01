import React from 'react';
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS, RADII, SHADOWS } from '../components/tokens';
import { InteractiveCursor } from '../components/InteractiveCursor';
import { LinearThemeBg, MindsparkleBuddy } from './shared';
import { HighlighterSweep } from '../lib/ae-primitives/teks/HighlighterSweep';
import { CURVE, buttonPress, clamp01, drift, lerp, move, react, tactileArc } from '../lib/curves';

// R7b · VO megan v5 (words_v5.json), frame lokal V09 (global = 1410 + lokal):
//   "Your process."        0  (process. 20)
//   "Your iterations."    42  (iterations. 55)  -> kata berganti + strip versi v1/v2/v3
//   "Your control."       86  (control. 94)     -> kotak seleksi + highlight
//   "One living workspace," 130 / 141 / 154     -> kamera mundur: frame ini jadi satu kartu di kanvas
//   "built to finish what you start." 178–209   -> klik Render, progres 100 %, "Ready"
//   216–229 push-through ke thumbnail render ("A canvas for") -> match cut V10 lokal 0.
const T_ITER = 42;
const T_CTRL = 86;
const T_PULL = 124;
const PULL_LEN = 34;
const T_RENDER_CLICK = 176;
const T_RENDER_START = 180;
const T_READY = 207;
const T_PUSH = 152;
const T_THRU = 214;
const THRU_LEN = 16; // 214..229

// Tata letak kanvas (koordinat dunia). Frame adegan ini = kartu 0..1920 × 0..1080.
const WS_SCALE = 0.5;
const COL_W = 530;
const LEFT_X = -630;
const RIGHT_X = 2020;
const TOP_Y = -180;
const BOT_Y = 600;
const CARD_H = 660;
const THUMB = { x: RIGHT_X + 40, y: BOT_Y + 132, w: COL_W - 80 };
const THUMB_H = (THUMB.w * 9) / 16;
const THUMB_C = { x: THUMB.x + THUMB.w / 2, y: THUMB.y + THUMB_H / 2 };
const RENDER_BTN = { x: RIGHT_X + COL_W - 150, y: BOT_Y + CARD_H - 70 };
// R13 hitbox lock: seluruh koordinat kursor diturunkan langsung dari geometri widget Style & Export
const STYLE_CARD = { right: 195, top: 160, width: 390 };
const STYLE_LEFT = 1920 - STYLE_CARD.right - STYLE_CARD.width; // 1335
const SEMIBOLD_BTN = { x: STYLE_LEFT + 24 + 114 + 55, y: STYLE_CARD.top + 20 + 28 + 14 + 21 }; // {1528, 243}
const FOCUS_PILL = { x: 1920 - STYLE_CARD.right - 20 - 34, y: STYLE_CARD.top + 20 + 14 }; // {1671, 194}
const EXPORT_TOGGLE = { x: 1920 - 195 - 20 - 14 - 24, y: 1080 - 165 - 20 - 23 }; // {1667, 872}
// V10 lokal 0 mendarat dari skala 1.12; frame terakhir V09 thumbnail mengisi 87 % lebar layar.
const THRU_END_SCALE = (1920 * 0.87) / THUMB.w;

// Tengah optis (arahan Irfan R7b): pusat visual huruf di ±47 % tinggi frame (y ≈ 507), bukan 50 %.
const HEAD_DY = -30;
/** Offset optis teks "A canvas for" di V10; thumbnail render harus identik supaya match cut rapi. */
export const V10_KIN_DY = -31;

const PULL_CURVE = Easing.bezier(0.5, 0, 0.12, 1); // C06 reveal-out: akselerasi singkat, deselerasi panjang

const world = (x: number, y: number, cam: { s: number; cx: number; cy: number }) => ({
  x: (x - cam.cx) * cam.s + 960,
  y: (y - cam.cy) * cam.s + 540,
});

const cardStyle = (active = false): React.CSSProperties => ({
  position: 'absolute',
  width: COL_W,
  height: CARD_H,
  borderRadius: 32,
  background: COLORS.surface,
  border: `3px solid ${active ? COLORS.accent : COLORS.lineStrong}`,
  boxShadow: '0 16px 48px -16px rgba(20, 20, 20, 0.16), 0 0 0 2px rgba(20, 20, 20, 0.04)',
  padding: 40,
  boxSizing: 'border-box',
  fontFamily: FONTS.sans,
  color: COLORS.ink,
});

// Ukuran dunia ×0,5 di layar saat workspace: semua teks yang dibaca ≥ 48 px dunia (= 24 px @1080).
const CardTitle: React.FC<{ title: string; tag?: string; tagOn?: boolean }> = ({ title, tag, tagOn }) => (
  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 28 }}>
    <span style={{ fontSize: 56, fontWeight: 800, letterSpacing: '-0.03em' }}>{title}</span>
    {tag && (
      <span
        style={{
          padding: '4px 18px',
          borderRadius: RADII.pill,
          background: tagOn ? '#E8F5EE' : COLORS.surfaceSunk,
          color: tagOn ? COLORS.success : COLORS.ink2,
          fontFamily: FONTS.mono,
          fontSize: 48,
          fontWeight: 700,
        }}
      >
        {tag}
      </span>
    )}
  </div>
);

/** Thumbnail render = frame pertama V10 (lightBottom + "A canvas for"), diperkecil. Dipakai untuk match cut. */
const RenderThumb: React.FC<{ reveal: number }> = ({ reveal }) => {
  const k = THUMB.w / 1920;
  return (
    <div
      style={{
        position: 'absolute',
        left: THUMB.x,
        top: THUMB.y,
        width: THUMB.w,
        height: THUMB_H,
        borderRadius: 14,
        overflow: 'hidden',
        boxShadow: `0 0 0 2px ${COLORS.line}`,
      }}
    >
      <div style={{ position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${k})`, transformOrigin: '0 0' }}>
        <LinearThemeBg variant="lightBottom" dotGrid dotOpacity={0.52} />
        <AbsoluteFill style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `translateY(${V10_KIN_DY}px)` }}>
          <div style={{ fontFamily: FONTS.sans, fontSize: 92, fontWeight: 500, letterSpacing: '-0.036em', color: COLORS.ink, lineHeight: 1.05 }}>
            A canvas for
          </div>
        </AbsoluteFill>
      </div>
      {/* bagian yang belum dirender: pratinjau pudar (isi tetap terlihat), terbuka mengikuti progres */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          bottom: 0,
          right: 0,
          width: `${(1 - reveal) * 100}%`,
          background: 'rgba(242, 239, 234, 0.62)',
          borderLeft: reveal > 0.001 && reveal < 0.999 ? `4px solid ${COLORS.accent}` : 'none',
        }}
      />
    </div>
  );
};

export const V09InteractiveProcess: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isIterations = frame >= T_ITER && frame < T_CTRL;
  const isControl = frame >= T_CTRL;

  const widgetsIn = spring({ frame: frame + 5, fps, config: { damping: 16, stiffness: 170, mass: 0.9 } });
  const controlSnap = spring({ frame: Math.max(0, frame - T_CTRL), fps, config: { damping: 14, stiffness: 220, mass: 0.85 } });

  // ---------- Kamera (dunia → layar) ----------
  const pull = interpolate(frame, [T_PULL, T_PULL + PULL_LEN], [0, 1], {
    easing: PULL_CURVE,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const push = move(frame, T_PUSH, T_THRU - T_PUSH, 'drift');
  const thru = interpolate(frame, [T_THRU, T_THRU + THRU_LEN - 1], [0, 1], {
    easing: CURVE.leave,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const pushFocus = { x: lerp(960, THUMB_C.x, 0.34), y: lerp(540, THUMB_C.y, 0.34) };
  const sPull = Math.exp(lerp(0, Math.log(WS_SCALE), pull));
  const sPush = sPull * Math.exp(lerp(0, Math.log(1.2), push));
  const sThru = Math.exp(lerp(Math.log(sPush), Math.log(THRU_END_SCALE), thru));
  const thruC = move(frame, T_THRU, 9, 'heavy'); // pusat kamera menuju thumbnail lebih dulu dari zoom
  const cam = {
    s: sThru,
    cx: lerp(lerp(960, pushFocus.x, push), THUMB_C.x, thruC),
    cy: lerp(lerp(540, pushFocus.y, push), THUMB_C.y, thruC),
  };
  const thruBlur = frame >= T_THRU + 9 ? Math.min(8.5, (frame - (T_THRU + 8)) * 1.4) : 0;

  // ---------- Iterasi: strip versi ----------
  const verIn = (i: number) =>
    spring({ frame: Math.max(0, frame - (T_ITER + react(i + 1, fps))), fps, config: { damping: 15, stiffness: 230, mass: 0.8 } });
  const stripOut = move(frame, T_CTRL - 7, 6, 'leave');

  // slot swap kata tebal: process. -> iterations.
  const swapOut = move(frame, T_ITER, 4, 'leave');
  const swapIn = move(frame, T_ITER + 1, 6, 'reveal');

  // ---------- Kursor (hitbox lock ke Semibold, Focus, Export, dan Render) ----------
  const cP1 = tactileArc(frame, 6, 30, { x: 420, y: 760 }, SEMIBOLD_BTN, -48);
  const cP1b = tactileArc(frame, 54, 24, SEMIBOLD_BTN, FOCUS_PILL, -18);
  const cP2 = tactileArc(frame, 90, 22, FOCUS_PILL, EXPORT_TOGGLE, 36);
  const cP3 = tactileArc(frame, 152, 20, EXPORT_TOGGLE, RENDER_BTN, -44);
  const cursorWorld = frame < 54 ? cP1 : frame < 90 ? cP1b : frame < 152 ? cP2 : cP3;
  const cursorScreen = world(cursorWorld.x, cursorWorld.y, cam);
  const cDrift = drift(frame, fps, frame < T_PULL ? 2.0 : 1.0, 4);
  const pStyle = buttonPress(frame, 46);
  const pFocus = buttonPress(frame, 82);
  const pExport = buttonPress(frame, 116);
  const pRender = buttonPress(frame, T_RENDER_CLICK);
  const clickStyle = pStyle.ring;
  const clickFocus = pFocus.ring;
  const clickExport = pExport.ring;
  const clickRender = pRender.ring;
  const clickNow =
    frame < 70 ? clickStyle : frame < 105 ? clickFocus : frame < 150 ? clickExport : clickRender;

  const styleUpdated = frame >= 50;
  const exportOn = frame >= 120;
  const swatchActive = styleUpdated ? 1 : 0;
  const boxWidth = interpolate(controlSnap, [0, 1], [0.96, 1]);

  // ---------- Render ----------
  const renderP = interpolate(frame, [T_RENDER_START, T_READY], [0, 1], {
    easing: Easing.bezier(0.3, 0, 0.6, 1),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const isReady = frame >= T_READY;
  const readyPop = spring({ frame: Math.max(0, frame - T_READY), fps, config: { damping: 13, stiffness: 240, mass: 0.7 } });
  const btnOut = move(frame, T_RENDER_START - 1, 5, 'leave');
  const btnPress = pRender.scale;

  // kawat: tergambar saat kamera mundur (react, jeda tak rata)
  const wire = (i: number) => move(frame, T_PULL + 14 + react(i, fps, 1.4), 16, 'reveal');
  const frameRadius = 40 * pull;

  const versions = [
    { v: 'v1', note: '10:02', w1: 400, w2: 400, c2: COLORS.ink2, c1: COLORS.ink2 },
    { v: 'v2', note: '10:09', w1: 400, w2: 800, c2: COLORS.ink, c1: COLORS.ink },
    { v: 'v3', note: 'now', w1: 400, w2: 800, c2: COLORS.accent, c1: COLORS.ink },
  ];

  const storyRows = [
    { id: 'F08', name: 'Real canvas' },
    { id: 'F09', name: 'Your process', active: true },
    { id: 'F10', name: 'A canvas for' },
  ];

  return (
    <AbsoluteFill style={{ fontFamily: FONTS.sans, overflow: 'hidden', background: COLORS.surfaceSunk }}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: 1920,
          height: 1080,
          transformOrigin: '0 0',
          transform: `translate(960px, 540px) scale(${cam.s}) translate(${-cam.cx}px, ${-cam.cy}px)`,
          filter: thruBlur > 0 ? `blur(${thruBlur}px)` : undefined,
        }}
      >
        {/* Kanvas luar: titik grid ikut dunia */}
        {pull > 0 && (
          <div
            style={{
              position: 'absolute',
              left: -2400,
              top: -1400,
              width: 6720,
              height: 3880,
              backgroundImage: `radial-gradient(${COLORS.lineStrong} 3px, transparent 3px)`,
              backgroundSize: '48px 48px',
              transform: `translate(${(960 - cam.cx) * 0.25}px, ${(540 - cam.cy) * 0.25}px)`,
              opacity: 0.7,
            }}
          />
        )}

        {/* Kawat antar kartu: Notes/Sketch -> Design (frame ini) -> Storyboard -> Render */}
        {pull > 0 && (
          <svg
            style={{ position: 'absolute', left: -1000, top: -600, overflow: 'visible' }}
            width={4000}
            height={2400}
            viewBox="-1000 -600 4000 2400"
          >
            {[
              `M ${LEFT_X + COL_W} 150 C ${LEFT_X + COL_W + 60} 150, -60 300, 0 300`,
              `M ${LEFT_X + COL_W} ${BOT_Y + 330} C ${LEFT_X + COL_W + 60} ${BOT_Y + 330}, -60 780, 0 780`,
              `M 1920 300 C 1980 300, ${RIGHT_X - 60} 150, ${RIGHT_X} 150`,
              `M ${RIGHT_X + COL_W / 2} ${TOP_Y + CARD_H} L ${RIGHT_X + COL_W / 2} ${BOT_Y}`,
            ].map((d, i) => {
              const p = wire(i);
              const hot = i === 3 && frame >= T_RENDER_START;
              return (
                <g key={i}>
                  <path
                    d={d}
                    fill="none"
                    stroke={hot ? COLORS.accent : COLORS.ink3}
                    strokeWidth={6}
                    strokeLinecap="round"
                    pathLength={1}
                    strokeDasharray="1 1"
                    strokeDashoffset={1 - p}
                  />
                </g>
              );
            })}
          </svg>
        )}

        {/* Notes */}
        <div style={{ ...cardStyle(), left: LEFT_X, top: TOP_Y }}>
          <CardTitle title="Notes" />
          <div style={{ fontSize: 48, fontWeight: 500, lineHeight: 1.22, letterSpacing: '-0.02em' }}>
            Every strong idea starts messy.
          </div>
          <div style={{ marginTop: 26, fontSize: 48, fontWeight: 400, lineHeight: 1.22, color: COLORS.ink2, letterSpacing: '-0.02em' }}>
            Show it, then ship the video.
          </div>
        </div>

        {/* Sketch: coretan tata letak yang menjadi frame ini */}
        <div style={{ ...cardStyle(), left: LEFT_X, top: BOT_Y }}>
          <CardTitle title="Sketch" />
          <svg width={COL_W - 80} height={300} viewBox="0 0 450 300" style={{ display: 'block' }}>
            <path d="M 6 8 L 444 4 L 446 292 L 4 296 Z" fill="none" stroke={COLORS.ink} strokeWidth={4} strokeLinejoin="round" />
            {[
              'M 26 24 L 128 22 L 130 82 L 24 84 Z',
              'M 322 22 L 426 24 L 424 84 L 320 82 Z',
              'M 24 214 L 130 212 L 128 274 L 26 276 Z',
              'M 320 214 L 426 216 L 424 274 L 322 276 Z',
            ].map((d) => (
              <path key={d} d={d} fill={COLORS.tint} stroke={COLORS.accent} strokeWidth={4} strokeLinejoin="round" />
            ))}
            <text x={225} y={166} textAnchor="middle" fontFamily="Inter, sans-serif" fontSize={52} fill={COLORS.ink} letterSpacing="-1.5">
              <tspan fontWeight={400}>Your </tspan>
              <tspan fontWeight={800}>process.</tspan>
            </text>
          </svg>
        </div>

        {/* Storyboard */}
        <div style={{ ...cardStyle(), left: RIGHT_X, top: TOP_Y }}>
          <CardTitle title="Storyboard" />
          <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
            {storyRows.map((r) => (
              <div
                key={r.id}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '14px 18px',
                  borderRadius: 18,
                  background: r.active ? COLORS.tint : COLORS.surfaceSunk,
                  border: `3px solid ${r.active ? COLORS.accent : 'transparent'}`,
                }}
              >
                <span style={{ fontSize: 48, fontWeight: r.active ? 800 : 500, color: r.active ? COLORS.accentInk : COLORS.ink, letterSpacing: '-0.03em', whiteSpace: 'nowrap' }}>
                  <span style={{ fontWeight: 800, marginRight: 12, color: r.active ? COLORS.accentInk : COLORS.ink2 }}>{r.id}</span>
                  {r.name}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Render */}
        <div style={{ ...cardStyle(isReady), left: RIGHT_X, top: BOT_Y }}>
          <CardTitle title="Render" tag="MP4" tagOn={isReady} />
        </div>
        <RenderThumb reveal={renderP} />
        <div
          style={{
            position: 'absolute',
            left: RIGHT_X + 40,
            top: THUMB.y + THUMB_H + 26,
            width: THUMB.w,
            height: 14,
            borderRadius: 7,
            background: COLORS.surfaceSunk,
            overflow: 'hidden',
          }}
        >
          <div style={{ width: `${renderP * 100}%`, height: '100%', background: isReady ? COLORS.success : COLORS.accent }} />
        </div>
        <div
          style={{
            position: 'absolute',
            left: RIGHT_X + 40,
            top: RENDER_BTN.y - 40,
            width: THUMB.w,
            height: 80,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            whiteSpace: 'nowrap',
          }}
        >
          <span
            style={{
              fontSize: 34,
              fontWeight: 700,
              letterSpacing: '-0.025em',
              color: isReady ? COLORS.success : frame >= T_RENDER_START ? COLORS.ink : COLORS.ink2,
              fontVariantNumeric: 'tabular-nums',
              transform: isReady ? `scale(${interpolate(readyPop, [0, 1], [0.9, 1])})` : undefined,
              transformOrigin: 'left center',
            }}
          >
            {isReady ? 'Ready ✓' : frame >= T_RENDER_START ? `Rendering ${Math.round(renderP * 100)}%` : 'launch.mp4'}
          </span>
          {btnOut < 1 && (
            <span
              style={{
                padding: '10px 22px',
                borderRadius: RADII.pill,
                background: COLORS.ink,
                color: '#FFFFFF',
                fontSize: 30,
                fontWeight: 700,
                transform: `scale(${btnPress * (1 - btnOut)})`,
                opacity: 1 - btnOut,
              }}
            >
              Render
            </span>
          )}
        </div>

        {/* ===== Frame adegan (Design) = kartu tengah ===== */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 1920,
            height: 1080,
            borderRadius: frameRadius,
            overflow: 'hidden',
            boxShadow: pull > 0 ? `0 0 0 ${4 * pull}px ${COLORS.accent}, 0 24px 80px -20px rgba(20,20,20,${0.22 * pull})` : 'none',
          }}
        >
          <LinearThemeBg variant="paper" dotGrid dotOpacity={0.8} />

          {/* Headline 2 bobot */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: `calc(50% + ${HEAD_DY}px)`,
              transform: `translate(-50%, -50%) scale(${isControl ? boxWidth : 1})`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              zIndex: 10,
            }}
          >
            {!isControl ? (
              <div
                style={{
                  fontSize: 108,
                  letterSpacing: '-0.04em',
                  lineHeight: 1.04,
                  color: COLORS.ink,
                  whiteSpace: 'nowrap',
                  opacity: clamp01(widgetsIn * 1.4),
                  transform: `translateY(${interpolate(widgetsIn, [0, 1], [20, 0])}px)`,
                  display: 'flex',
                }}
              >
                <span style={{ fontWeight: 400 }}>Your&nbsp;</span>
                <span style={{ position: 'relative', display: 'inline-block', overflow: 'hidden', paddingBottom: 6 }}>
                  {frame < T_ITER + 1 ? (
                    <span style={{ fontWeight: 800, display: 'inline-block' }}>process.</span>
                  ) : (
                    <>
                      <span
                        style={{
                          fontWeight: 800,
                          display: 'inline-block',
                          transform: `translateY(${(1 - swapIn) * 110}%)`,
                        }}
                      >
                        iterations.
                      </span>
                      {swapOut < 1 && (
                        <span
                          style={{
                            position: 'absolute',
                            left: 0,
                            top: 0,
                            fontWeight: 800,
                            transform: `translateY(${-swapOut * 110}%)`,
                          }}
                        >
                          process.
                        </span>
                      )}
                    </>
                  )}
                </span>
              </div>
            ) : (
              <div
                style={{
                  position: 'relative',
                  padding: '18px 34px',
                  borderRadius: 16,
                  border: `2.5px solid ${COLORS.accent}`,
                  background: 'rgba(236, 230, 255, 0.42)',
                  boxShadow: SHADOWS.shadow2,
                }}
              >
                {[
                  { left: -7, top: -7 },
                  { right: -7, top: -7 },
                  { left: -7, bottom: -7 },
                  { right: -7, bottom: -7 },
                ].map((pos, idx) => (
                  <div
                    key={idx}
                    style={{
                      position: 'absolute',
                      width: 12,
                      height: 12,
                      borderRadius: 3,
                      background: COLORS.surface,
                      border: `2.5px solid ${COLORS.accent}`,
                      ...pos,
                    }}
                  />
                ))}
                <div
                  style={{
                    position: 'absolute',
                    left: 10,
                    top: -40,
                    padding: '4px 12px',
                    borderRadius: 7,
                    background: COLORS.accent,
                    color: '#FFFFFF',
                    fontFamily: FONTS.mono,
                    fontSize: 20,
                    fontWeight: 700,
                    letterSpacing: '0.04em',
                  }}
                >
                  CONTROL · LOCKED
                </div>
                <div style={{ fontSize: 108, letterSpacing: '-0.04em', lineHeight: 1.04, color: COLORS.ink, whiteSpace: 'nowrap' }}>
                  <HighlighterSweep color={COLORS.tint} start={T_CTRL + 2} durationInFrames={14} coverage={0.85} padX={0.08} radius={8}>
                    <span style={{ fontWeight: 400 }}>Your </span>
                    <span style={{ fontWeight: 800 }}>control.</span>
                  </HighlighterSweep>
                </div>
              </div>
            )}
          </div>

          {/* "Your iterations.": strip versi nyata dari headline ini (v1 -> v2 -> v3) */}
          {frame >= T_ITER && stripOut < 1 && (
            <div
              style={{
                position: 'absolute',
                left: 0,
                right: 0,
                top: 628 + HEAD_DY,
                display: 'flex',
                justifyContent: 'center',
                gap: 16,
                transform: `translateY(${stripOut * 60}px)`,
                opacity: 1 - stripOut,
              }}
            >
              {versions.map((ver, i) => {
                const p = verIn(i);
                const current = i === 2;
                return (
                  <div
                    key={ver.v}
                    style={{
                      width: 228,
                      height: 134,
                      borderRadius: 16,
                      background: COLORS.surface,
                      border: `2.5px solid ${current ? COLORS.accent : COLORS.lineStrong}`,
                      boxShadow: SHADOWS.shadow2,
                      padding: '12px 16px',
                      boxSizing: 'border-box',
                      display: 'flex',
                      flexDirection: 'column',
                      justifyContent: 'space-between',
                      opacity: clamp01(p * 1.5),
                      transform: `translateY(${interpolate(p, [0, 1], [46, 0])}px)`,
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontFamily: FONTS.mono, fontSize: 24, fontWeight: 700 }}>
                      <span style={{ color: current ? COLORS.accentInk : COLORS.ink }}>{ver.v}</span>
                      <span style={{ color: COLORS.ink2, fontWeight: 600 }}>{ver.note}</span>
                    </div>
                    <div style={{ fontSize: 31, letterSpacing: '-0.035em', whiteSpace: 'nowrap', lineHeight: 1.1, paddingBottom: 6 }}>
                      <span style={{ fontWeight: ver.w1, color: ver.c1 }}>Your </span>
                      <span style={{ fontWeight: ver.w2, color: ver.c2 }}>process.</span>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {/* Widget 1: Layers · Tools Opener */}
          <div
            style={{
              position: 'absolute',
              left: 195,
              top: 160,
              width: 370,
              borderRadius: 18,
              background: COLORS.surface,
              border: `1.5px solid ${isControl ? COLORS.accent : COLORS.lineStrong}`,
              boxShadow: SHADOWS.shadow2,
              padding: 20,
              boxSizing: 'border-box',
              opacity: clamp01(widgetsIn * 1.4),
              transform: `translateY(${interpolate(widgetsIn, [0, 1], [-22, 0])}px)`,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14 }}>
              <span style={{ fontSize: 18, color: COLORS.ink }}>
                <strong style={{ fontWeight: 800 }}>Layers</strong>
                <span style={{ fontWeight: 400, color: COLORS.ink2 }}> · Tools Opener</span>
              </span>
              <span
                style={{
                  padding: '3px 9px',
                  borderRadius: RADII.pill,
                  background: isControl ? COLORS.tint : COLORS.surfaceSunk,
                  color: isControl ? COLORS.accentInk : COLORS.ink2,
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  fontWeight: 700,
                }}
              >
                {isControl ? 'FOCUSED' : '3 ACTIVE'}
              </span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {[
                { label: 'Paper BG', active: false },
                { label: 'Edge Doodles', active: false },
                { label: 'Tool Letters', active: isControl },
              ].map((row) => (
                <div
                  key={row.label}
                  style={{
                    padding: '9px 12px',
                    borderRadius: 10,
                    background: row.active ? COLORS.tint : COLORS.surfaceSunk,
                    border: `1px solid ${row.active ? COLORS.accent : 'transparent'}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    fontSize: 16,
                    fontWeight: row.active ? 700 : 500,
                    color: row.active ? COLORS.accentInk : COLORS.ink,
                  }}
                >
                  <span>{row.label}</span>
                  <span style={{ fontFamily: FONTS.mono, fontSize: 15, opacity: 0.7 }}>{row.active ? 'LOCK' : 'SHOW'}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Widget 2: Style · Type & Accent */}
          <div
            style={{
              position: 'absolute',
              right: 195,
              top: 160,
              width: 390,
              borderRadius: 18,
              background: COLORS.surface,
              border: `1.5px solid ${styleUpdated ? COLORS.accent : COLORS.lineStrong}`,
              boxShadow: SHADOWS.shadow2,
              padding: 20,
              boxSizing: 'border-box',
              opacity: clamp01(widgetsIn * 1.4),
              transform: `translateY(${interpolate(widgetsIn, [0, 1], [-22, 0])}px)`,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14 }}>
              <span style={{ fontSize: 18, color: COLORS.ink }}>
                <strong style={{ fontWeight: 800 }}>Style</strong>
                <span style={{ fontWeight: 400, color: COLORS.ink2 }}> · Type & Accent</span>
              </span>
              <span
                style={{
                  padding: '4px 10px',
                  borderRadius: RADII.pill,
                  background: isControl ? COLORS.accent : COLORS.surfaceSunk,
                  color: isControl ? '#FFFFFF' : COLORS.ink2,
                  fontSize: 15,
                  fontWeight: 700,
                }}
              >
                {isControl ? 'Focus ON' : 'Focus'}
              </span>
            </div>
            <div style={{ display: 'flex', gap: 6, padding: 4, borderRadius: 12, background: COLORS.surfaceSunk, border: `1px solid ${COLORS.line}` }}>
              {['Regular', 'Semibold', 'Italic'].map((w) => {
                const active = styleUpdated ? w === 'Semibold' : w === 'Regular';
                return (
                  <div
                    key={w}
                    style={{
                      flex: 1,
                      padding: '8px 0',
                      borderRadius: 9,
                      background: active ? COLORS.surface : 'transparent',
                      boxShadow: active ? SHADOWS.shadow1 : 'none',
                      textAlign: 'center',
                      fontSize: 15,
                      fontWeight: active ? 700 : 500,
                      fontStyle: w === 'Italic' ? 'italic' : 'normal',
                      color: active ? COLORS.ink : COLORS.ink2,
                    }}
                  >
                    {w}
                  </div>
                );
              })}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 14 }}>
              <span style={{ fontFamily: FONTS.mono, fontSize: 14, fontWeight: 600, color: COLORS.ink2 }}>SWATCH</span>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                {[COLORS.ink, COLORS.accent, '#E85D2A', COLORS.success].map((c, idx) => {
                  const selected = idx === swatchActive;
                  return (
                    <div
                      key={c}
                      style={{
                        width: 26,
                        height: 26,
                        borderRadius: RADII.pill,
                        background: c,
                        border: selected ? `3px solid ${COLORS.surface}` : 'none',
                        boxShadow: selected ? `0 0 0 2.5px ${COLORS.accent}` : 'none',
                      }}
                    />
                  );
                })}
              </div>
            </div>
          </div>

          {/* Widget 3: Prompt · Context Link */}
          <div
            style={{
              position: 'absolute',
              left: 195,
              bottom: 165,
              width: 370,
              borderRadius: 18,
              background: COLORS.surface,
              border: `1.5px solid ${COLORS.lineStrong}`,
              boxShadow: SHADOWS.shadow2,
              padding: 20,
              boxSizing: 'border-box',
              opacity: clamp01(widgetsIn * 1.4),
              transform: `translateY(${interpolate(widgetsIn, [0, 1], [24, 0])}px)`,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
              <span style={{ fontSize: 18, color: COLORS.ink }}>
                <strong style={{ fontWeight: 800 }}>Prompt</strong>
                <span style={{ fontWeight: 400, color: COLORS.ink2 }}> · Context Link</span>
              </span>
              <span
                style={{
                  padding: '3px 9px',
                  borderRadius: RADII.pill,
                  background: isControl ? '#E8F5EE' : COLORS.tint,
                  color: isControl ? COLORS.success : COLORS.accentInk,
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  fontWeight: 700,
                }}
              >
                {isControl ? 'SYNCED ✓' : 'MCP READY'}
              </span>
            </div>
            <div style={{ padding: '10px 12px', borderRadius: 10, background: COLORS.surfaceSunk, fontFamily: FONTS.mono, fontSize: 14, color: COLORS.ink2 }}>
              frame: 01_tools_opener · 1920×1080
            </div>
            <div
              style={{
                marginTop: 12,
                padding: '10px 14px',
                borderRadius: 10,
                background: isControl ? COLORS.ink : COLORS.tint,
                color: isControl ? '#FFFFFF' : COLORS.accentInk,
                fontSize: 16,
                fontWeight: 700,
                textAlign: 'center',
              }}
            >
              {isControl ? '✓ Copied to Claude' : '⎘ Copy as prompt'}
            </div>
          </div>

          {/* Widget 4: Buddy + Export MP4 / Remotion */}
          <div
            style={{
              position: 'absolute',
              right: 195,
              bottom: 165,
              width: 390,
              borderRadius: 18,
              background: COLORS.surface,
              border: `1.5px solid ${exportOn ? COLORS.accent : COLORS.lineStrong}`,
              boxShadow: SHADOWS.shadow2,
              padding: 20,
              boxSizing: 'border-box',
              opacity: clamp01(widgetsIn * 1.4),
              transform: `translateY(${interpolate(widgetsIn, [0, 1], [24, 0])}px)`,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <MindsparkleBuddy role={isControl ? 'build' : 'plan'} expression={isControl ? 'working' : 'idle'} size={64} sparkle={isControl} frame={frame} />
              <div>
                <div style={{ fontSize: 19, color: COLORS.ink }}>
                  <strong style={{ fontWeight: 800 }}>{isControl ? 'Build Buddy' : 'Buddy'}</strong>
                  <span style={{ fontWeight: 400, color: COLORS.ink2 }}>{isControl ? ' · Active' : ' · Plan'}</span>
                </div>
                <div style={{ fontSize: 15, fontWeight: 400, color: COLORS.ink2, marginTop: 2 }}>
                  {isControl ? 'Rendering clean React code' : 'Structuring frame notes'}
                </div>
              </div>
            </div>
            <div
              style={{
                marginTop: 14,
                padding: '10px 14px',
                borderRadius: 12,
                background: COLORS.surfaceSunk,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <span style={{ fontSize: 16, fontWeight: 600, color: COLORS.ink }}>Export MP4 / Remotion</span>
              <div
                style={{
                  width: 48,
                  height: 26,
                  borderRadius: RADII.pill,
                  background: exportOn ? COLORS.accent : COLORS.lineStrong,
                  padding: 3,
                  boxSizing: 'border-box',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: exportOn ? 'flex-end' : 'flex-start',
                }}
              >
                <div style={{ width: 20, height: 20, borderRadius: RADII.pill, background: COLORS.surface, boxShadow: SHADOWS.shadow1 }} />
              </div>
            </div>
          </div>
        </div>

        {/* Label kartu tengah, muncul saat kamera mundur (48 px dunia = 24 px layar) */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: -92,
            display: 'flex',
            alignItems: 'center',
            gap: 18,
            opacity: clamp01((pull - 0.5) * 2.5),
            fontSize: 52,
            fontWeight: 800,
            letterSpacing: '-0.03em',
            color: COLORS.ink,
          }}
        >
          Design
          <span style={{ fontFamily: FONTS.mono, fontSize: 48, fontWeight: 700, color: COLORS.accentInk }}>F09 · live</span>
        </div>
      </div>

      <InteractiveCursor
        x={cursorScreen.x + cDrift.x}
        y={cursorScreen.y + cDrift.y}
        tiltDeg={cursorWorld.tiltDeg}
        clickProgress={clickNow}
        scale={1.08}
        opacity={interpolate(frame, [T_THRU, T_THRU + 6], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}
      />
    </AbsoluteFill>
  );
};
