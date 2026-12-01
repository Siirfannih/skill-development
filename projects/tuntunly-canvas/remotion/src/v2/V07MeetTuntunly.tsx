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
import { LinearThemeBg, MindsparkleBuddy } from './shared';
import { CURVE, buttonPress, clamp01, drift, lerp, move, tactileArc } from '../lib/curves';
import { V08RealCanvasSimulation } from './V08RealCanvasSimulation';

const MEET_TEXT = 'Meet Tuntunly Canvas';

export const V07MeetTuntunly: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Phase split (R7 QC, 30 Nov 2026):
  // F09a: local 0..63 — "Meet Tuntunly Canvas" ditulis; kursor mengklik kata "Canvas".
  //       Klik itu sebabnya: kamera zoom-through ke kata "Canvas" (C05, 52-64, kurva leave),
  //       micro-blend 3 f di puncak kecepatan ke UI (X04).
  // F09b: local 60..149 — shell Canvas mendarat dari blur (C21) = establishing satu-satunya di babak ini,
  //       lalu kamera masuk ke kartu "Start from one sketch" (≥ 60 % tinggi frame, teks ≥ 24 px),
  //       kursor klik "+ Add a note" (107). R12 #3: f110 halaman langsung berganti (tanpa fade, tanpa blur,
  //       tanpa zoom 3.2x) ke kanvas berisi 1 kartu = V08 f0 persis; skala mendarat 1.14 → 1.08 sampai f150.
  const ZOOM_THROUGH = { start: 52, frames: 12 };
  const zoomThroughT = move(frame, ZOOM_THROUGH.start, ZOOM_THROUGH.frames, 'leave');
  const uiTransition = interpolate(frame, [60, 64], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const openerGone = interpolate(frame, [61, 64], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Kamera UI (fokus dunia fx,fy di tengah layar, skala s)
  const CARD_FOCUS = { x: 960, y: 520 };
  const landT = move(frame, 60, 16, 'land');
  const pushT = move(frame, 84, 18, 'heavy');
  const uiScale = interpolate(landT, [0, 1], [1.35, 1]) * interpolate(pushT, [0, 1], [1, 2.3]);
  const focusX = lerp(960, CARD_FOCUS.x, pushT);
  const focusY = lerp(540, CARD_FOCUS.y, pushT);
  const uiBlur = interpolate(frame, [60, 68], [8, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const addNotePress = buttonPress(frame, 107);
  // R12 #3: sesudah klik, kanvas baru (1 kartu Sketch · F01) = V08 f0; mendarat dari 1.055× ke 1× (dunia 1.14 → 1.08)
  const NOTE_SWAP = 110;
  const swapped = frame >= NOTE_SWAP;
  const canvasLand = interpolate(move(frame, NOTE_SWAP, 40, 'land'), [0, 1], [1.055, 1]);

  // --- F09a animations (local 0..64) ---
  const typedCount = Math.floor(
    interpolate(frame, [3, 27], [0, MEET_TEXT.length], {
      easing: CURVE.reveal,
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    }),
  );
  const shownText = MEET_TEXT.slice(0, typedCount);
  // 2-weight Grok pairing: "Meet " (500) + "Tuntunly " (800) + "Canvas" (800 #7B5CE1)
  const seg1 = shownText.slice(0, 5); // "Meet "
  const seg2 = shownText.slice(5, 14); // "Tuntunly "
  const seg3 = shownText.slice(14); // "Canvas"
  const caretOn = frame % 16 < 10 || frame < 28;

  const headlineIn = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 180, mass: 0.9 },
  });

  const buddyPeek = spring({
    frame: Math.max(0, frame - 8),
    fps,
    config: { damping: 12, stiffness: 200, mass: 0.8 },
  });
  const buddyHop = Math.max(0, Math.sin(Math.max(0, frame - 14) * 0.16)) * 10;

  // Kursor mendarat di kata "Canvas" lalu klik (sebab zoom-through)
  const cursorPosA = tactileArc(
    frame,
    10,
    26,
    { x: 1560, y: 860 },
    { x: 1300, y: 498 },
    -58,
  );
  const idleDriftA = drift(frame, fps, 3, 3);
  const pressA = buttonPress(frame, 40);
  const clickA = pressA.ring;

  const openerOpacity = 1 - openerGone;
  // zoom-through ke pusat kata "Canvas" (±1255, 522)
  const openerScale = interpolate(zoomThroughT, [0, 1], [1, 4.2]);

  // --- F09b animations (local 60..149) ---
  // Shell UI mendarat utuh lewat zoom-through (C21): tanpa pegas masuk per elemen,
  // supaya frame pendaratan tidak kosong.
  const topBarSpring = 1;
  const headerSpring = 1;
  const heroCardSpring = 1;
  const zoomPillSpring = 1;
  const toolbarSpring = 1;

  // Kursor (koordinat layar, di luar kamera supaya ukurannya tetap) menuju "+ Add a note" sesudah kamera masuk
  const cursorPosB = tactileArc(
    frame,
    84,
    20,
    { x: 1540, y: 930 },
    { x: 1002, y: 702 },
    -46,
  );
  const clickB = addNotePress.ring;
  const idleDriftB = drift(frame, fps, 2, 7);
  const cursorBOpacity =
    interpolate(frame, [80, 88], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) *
    interpolate(frame, [NOTE_SWAP + 2, NOTE_SWAP + 10], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const toolbarItems: { label: string; active: boolean; icon: string }[] = [
    { label: 'Select', active: true, icon: 'M6 3 L18 13 L12 13.6 L15.4 20.4 L13 21.4 L9.8 14.6 L6 18.4 Z' },
    { label: 'Hand', active: false, icon: 'M8 12 V5.5 a1.5 1.5 0 0 1 3 0 V11 M11 10 V4 a1.5 1.5 0 0 1 3 0 V11 M14 10.5 V5.5 a1.5 1.5 0 0 1 3 0 V14 c0 4 -2.5 7 -6 7 c-2.5 0 -4 -1.2 -5.4 -3.4 L3.6 14 a1.5 1.5 0 0 1 2.6 -1.5 L8 15' },
    { label: 'Note', active: false, icon: 'M4 4 H20 V14 L14 20 H4 Z M14 20 V14 H20' },
    { label: 'Text', active: false, icon: 'M5 5 H19 M12 5 V20 M9 20 H15' },
    { label: 'Image', active: false, icon: 'M3.5 5 H20.5 V19 H3.5 Z M3.5 16 L9 11 L13 15 L16 12.5 L20.5 16.5 M15.5 8.5 a1 1 0 1 0 0.01 0' },
    { label: 'Connection', active: false, icon: 'M6 18 C 10 18, 14 6, 18 6 M4 18 a2 2 0 1 0 4 0 a2 2 0 1 0 -4 0 M16 6 a2 2 0 1 0 4 0 a2 2 0 1 0 -4 0' },
    { label: 'Frame', active: false, icon: 'M8 3 V21 M16 3 V21 M3 8 H21 M3 16 H21' },
    { label: 'Add', active: false, icon: 'M12 5 V19 M5 12 H19' },
  ];

  return (
    <AbsoluteFill style={{ fontFamily: FONTS.sans, overflow: 'hidden' }}>
      {/* F09a Layer: Light Linear Opener (NO Canvas UI yet) */}
      {openerOpacity > 0.01 && (
        <AbsoluteFill
          style={{
            opacity: openerOpacity,
            transform: `scale(${openerScale})`,
            transformOrigin: '1255px 472px', // R7c: ikut teks naik 50 px
          }}
        >
          <LinearThemeBg variant="lightBottom" dotGrid dotOpacity={0.28} />

          {/* Cheery peeking MindsparkleBuddy */}
          <div
            style={{
              position: 'absolute',
              left: 880,
              top: 205 - buddyHop,
              transform: `translate(-50%, 0) scale(${interpolate(buddyPeek, [0, 1], [0.4, 1])}) translateY(${interpolate(buddyPeek, [0, 1], [48, 0])}px)`,
              opacity: clamp01(buddyPeek * 1.4),
            }}
          >
            <MindsparkleBuddy
              role="plan"
              expression={frame > 34 ? 'idle' : 'proud'}
              size={112}
              frame={frame}
            />
          </div>

          {/* Center HeyClicky-style 2-weight Grok typing reveal */}
          <div
            style={{
              position: 'absolute',
              left: 165,
              right: 165,
              top: 420, // R7c: tengah optis
              display: 'flex',
              justifyContent: 'center',
              alignItems: 'center',
              transform: `translateY(${interpolate(headlineIn, [0, 1], [28, 0])}px)`,
              opacity: clamp01(headlineIn * 1.3),
            }}
          >
            <div
              style={{
                fontSize: 94,
                letterSpacing: '-0.036em',
                lineHeight: 1.08,
                color: COLORS.ink,
                whiteSpace: 'nowrap',
                display: 'inline-flex',
                alignItems: 'center',
              }}
            >
              {/* whiteSpace 'pre': spasi di ujung span tidak dibuang oleh inline-flex ("Meet Tuntunly Canvas") */}
              {seg1 && <span style={{ fontWeight: 500, whiteSpace: 'pre' }}>{seg1}</span>}
              {seg2 && <span style={{ fontWeight: 800, whiteSpace: 'pre' }}>{seg2}</span>}
              {seg3 && (
                <span style={{ fontWeight: 800, color: COLORS.accent, whiteSpace: 'pre' }}>{seg3}</span>
              )}
              <span
                style={{
                  display: 'inline-block',
                  width: 5,
                  height: 86,
                  marginLeft: 8,
                  borderRadius: 3,
                  background: COLORS.accent,
                  opacity: caretOn ? 1 : 0,
                }}
              />
            </div>
          </div>

          {/* Clean sub-caption line */}
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              top: 555,
              textAlign: 'center',
              fontSize: 24,
              fontWeight: 400,
              color: COLORS.ink2,
              opacity: interpolate(frame, [16, 30], [0, 1], {
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
              }),
            }}
          >
            One visual workspace that <strong style={{ fontWeight: 700, color: COLORS.ink }}>connects every step.</strong>
          </div>

          <InteractiveCursor
            x={cursorPosA.x + idleDriftA.x}
            y={cursorPosA.y + idleDriftA.y}
            tiltDeg={cursorPosA.tiltDeg}
            label="hey, let's build!"
            pillBg={COLORS.accent}
            pillColor="#FFFFFF"
            clickProgress={clickA}
            scale={1.3 * pressA.scale}
            opacity={interpolate(frame, [6, 14], [0, 1], {
              extrapolateLeft: 'clamp',
              extrapolateRight: 'clamp',
            })}
          />
        </AbsoluteFill>
      )}

      {/* F09b Layer: Authentic Tuntunly Canvas UI Shell Bouncing Into Frame */}
      {uiTransition > 0.01 && !swapped && (
        <AbsoluteFill style={{ opacity: uiTransition, background: COLORS.paper }}>
          <AbsoluteFill
            style={{
              transformOrigin: '0 0',
              transform: `translate(${960 - focusX * uiScale}px, ${540 - focusY * uiScale}px) scale(${uiScale})`,
              filter: uiBlur > 0.05 ? `blur(${uiBlur}px)` : undefined,
            }}
          >
          <LinearThemeBg variant="paper" dotGrid dotOpacity={0.78} panX={(960 - focusX) * 0.45} panY={(540 - focusY) * 0.45} />

          {/* Top Navigation Bar (from canvas.png) */}
          <div
            style={{
              position: 'absolute',
              left: 0,
              right: 0,
              top: 0,
              height: 68,
              background: COLORS.surface,
              borderBottom: `1px solid ${COLORS.line}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '0 28px',
              transform: `translateY(${interpolate(topBarSpring, [0, 1], [-80, 0])}px)`,
              boxShadow: '0 2px 10px rgba(20, 20, 20, 0.03)',
            }}
          >
            {/* Left workspace breadcrumb */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 3 }}>
                  {['#7B5CE1', '#7EBB3C', '#E85D2A', '#141414'].map((c) => (
                    <div
                      key={c}
                      style={{
                        width: 5,
                        height: 18,
                        borderRadius: 2.5,
                        background: c,
                      }}
                    />
                  ))}
                </div>
                <span style={{ fontSize: 16, fontWeight: 700, color: COLORS.ink }}>
                  Tuntunly
                </span>
                <span style={{ fontSize: 12, color: COLORS.ink3 }}>⌄</span>
              </div>

              <span style={{ fontSize: 16, fontWeight: 600, color: COLORS.ink }}>
                Launch Video
              </span>

              <div
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 6,
                  fontSize: 13,
                  fontWeight: 500,
                  color: COLORS.ink3,
                }}
              >
                <span style={{ color: COLORS.success, fontWeight: 700 }}>✓</span>
                Saved
              </div>
            </div>

            {/* Center mode tabs */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              {['Canvas', 'Storyboard', 'Sketch'].map((tab) => {
                const active = tab === 'Canvas';
                return (
                  <div
                    key={tab}
                    style={{
                      padding: '8px 18px',
                      borderRadius: 10,
                      background: active ? COLORS.tint : 'transparent',
                      color: active ? COLORS.accentInk : COLORS.ink2,
                      fontSize: 15,
                      fontWeight: active ? 600 : 500,
                    }}
                  >
                    {tab}
                  </div>
                );
              })}
            </div>

            {/* Right undo/redo + Connect AI */}
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 14, color: COLORS.ink3, fontSize: 18 }}>
                <span>↶</span>
                <span>↷</span>
                <span>⋯</span>
              </div>
              <div
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 8,
                  padding: '8px 16px',
                  borderRadius: 10,
                  background: COLORS.surface,
                  border: `1.5px solid ${COLORS.lineStrong}`,
                  fontSize: 14,
                  fontWeight: 600,
                  color: COLORS.ink,
                }}
              >
                <span
                  style={{
                    width: 8,
                    height: 8,
                    borderRadius: RADII.pill,
                    background: COLORS.accent,
                  }}
                />
                Connect AI
              </div>
            </div>
          </div>

          {/* Top-left Board Header */}
          <div
            style={{
              position: 'absolute',
              left: 36,
              top: 94,
              opacity: clamp01(headerSpring * 1.4),
              transform: `translateY(${interpolate(headerSpring, [0, 1], [16, 0])}px)`,
            }}
          >
            <div style={{ fontSize: 24, fontWeight: 800, color: COLORS.ink, letterSpacing: '-0.02em' }}>
              Launch Video
            </div>
            <div style={{ fontSize: 14, fontWeight: 400, color: COLORS.ink2, marginTop: 4 }}>
              Gather references, build the story, then develop it with AI.
            </div>
          </div>

          {/* Center Hero Start Card ("Start from one sketch") */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: '48%',
              transform: `translate(-50%, -50%) scale(${interpolate(heroCardSpring, [0, 1], [0.84, 1])})`,
              opacity: clamp01(heroCardSpring * 1.4),
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              textAlign: 'center',
            }}
          >
            {/* Layered stack icon */}
            <svg width="46" height="46" viewBox="0 0 24 24" fill="none" style={{ marginBottom: 16 }}>
              <path
                d="M12 3L3 7.5L12 12L21 7.5L12 3Z"
                stroke={COLORS.ink2}
                strokeWidth="1.8"
                strokeLinejoin="round"
              />
              <path
                d="M3 12L12 16.5L21 12"
                stroke={COLORS.ink2}
                strokeWidth="1.8"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              <path
                d="M3 16.5L12 21L21 16.5"
                stroke={COLORS.ink3}
                strokeWidth="1.8"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>

            <div
              style={{
                fontSize: 34,
                color: COLORS.ink,
                letterSpacing: '-0.028em',
              }}
            >
              <span style={{ fontWeight: 500 }}>Start from </span>
              <span style={{ fontWeight: 800 }}>one sketch</span>
            </div>
            <div
              style={{
                fontSize: 16,
                fontWeight: 400,
                color: COLORS.ink2,
                marginTop: 8,
                maxWidth: 420,
                lineHeight: 1.5,
              }}
            >
              Build context from scratch, then invite an AI model to look at it and develop it with you.
            </div>

            <div
              style={{
                marginTop: 24,
                padding: '13px 26px',
                borderRadius: 12,
                background: COLORS.accent,
                color: '#FFFFFF',
                fontSize: 16,
                fontWeight: 700,
                boxShadow: frame >= 100 ? '0 14px 32px -8px rgba(123, 92, 225, 0.58)' : '0 8px 20px -6px rgba(123, 92, 225, 0.45)',
                transform: `scale(${addNotePress.scale}) translateY(${frame >= 100 && frame < 107 ? -2 : 0}px)`,
              }}
            >
              + Add a note
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 14 }}>
              {['Upload reference', 'Start drawing', 'Connect AI'].map((btn) => (
                <div
                  key={btn}
                  style={{
                    padding: '10px 18px',
                    borderRadius: 10,
                    background: COLORS.surface,
                    border: `1px solid ${COLORS.lineStrong}`,
                    fontSize: 14,
                    fontWeight: 500,
                    color: COLORS.ink,
                    boxShadow: SHADOWS.shadow1,
                  }}
                >
                  {btn}
                </div>
              ))}
            </div>
          </div>

          {/* Subtle Buddy badge docked cleanly top-right of board */}
          <div
            style={{
              position: 'absolute',
              right: 40,
              top: 94,
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              padding: '8px 14px',
              borderRadius: RADII.pill,
              background: COLORS.surface,
              border: `1px solid ${COLORS.line}`,
              boxShadow: SHADOWS.shadow1,
              opacity: clamp01(headerSpring * 1.4),
              transform: `translateY(${interpolate(headerSpring, [0, 1], [-12, 0])}px)`,
            }}
          >
            <TuntunlyBuddy role="plan" expression="idle" size={30} frame={frame} />
            <span style={{ fontSize: 13, fontWeight: 600, color: COLORS.ink }}>
              Plan Buddy ready
            </span>
          </div>

          {/* Bottom-left zoom pill + card count */}
          <div
            style={{
              position: 'absolute',
              left: 32,
              bottom: 30,
              transform: `translateY(${interpolate(zoomPillSpring, [0, 1], [60, 0])}px)`,
              opacity: clamp01(zoomPillSpring * 1.4),
            }}
          >
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: 18,
                padding: '10px 18px',
                borderRadius: 14,
                background: COLORS.surface,
                border: `1px solid ${COLORS.line}`,
                boxShadow: SHADOWS.shadow2,
                fontSize: 15,
                fontWeight: 600,
                color: COLORS.ink,
              }}
            >
              <span style={{ color: COLORS.ink2 }}>−</span>
              <span>100%</span>
              <span style={{ fontSize: 11, color: COLORS.ink3 }}>⌄</span>
              <span style={{ color: COLORS.ink2 }}>+</span>
            </div>
            <div
              style={{
                marginTop: 8,
                marginLeft: 4,
                fontFamily: FONTS.mono,
                fontSize: 12,
                fontWeight: 600,
                color: COLORS.ink3,
              }}
            >
              0 cards
            </div>
          </div>

          {/* Bottom-center floating pill toolbar (from canvas.png) */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              bottom: 30,
              transform: `translate(-50%, ${interpolate(toolbarSpring, [0, 1], [110, 0])}px)`,
              opacity: clamp01(toolbarSpring * 1.4),
              display: 'flex',
              alignItems: 'center',
              gap: 6,
              padding: '8px 12px',
              borderRadius: 20,
              background: COLORS.surface,
              border: `1px solid ${COLORS.line}`,
              boxShadow: SHADOWS.shadow2,
            }}
          >
            {toolbarItems.map((item) => (
              <div
                key={item.label}
                style={{
                  minWidth: 66,
                  padding: '8px 10px',
                  borderRadius: 14,
                  background: item.active ? COLORS.tint : 'transparent',
                  color: item.active ? COLORS.accentInk : COLORS.ink,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: 5,
                }}
              >
                <svg width={20} height={20} viewBox="0 0 24 24" fill="none">
                  <path
                    d={item.icon}
                    stroke={item.active ? COLORS.accentInk : COLORS.ink2}
                    strokeWidth={1.8}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    fill={item.active ? 'rgba(123, 92, 225, 0.18)' : 'none'}
                  />
                </svg>
                <span style={{ fontSize: 12, fontWeight: item.active ? 700 : 500 }}>
                  {item.label}
                </span>
              </div>
            ))}
          </div>

          </AbsoluteFill>

          {cursorBOpacity > 0.01 && (
            <InteractiveCursor
              x={cursorPosB.x + idleDriftB.x}
              y={cursorPosB.y + idleDriftB.y}
              tiltDeg={cursorPosB.tiltDeg}
              clickProgress={clickB}
              scale={1.5}
              opacity={cursorBOpacity}
            />
          )}
        </AbsoluteFill>
      )}
      {/* R12 #3: halaman kanvas baru, potongan bersih (tanpa fade/blur), lanjut tanpa sambungan ke V08 f0 */}
      {swapped && (
        <AbsoluteFill style={{ transform: `scale(${canvasLand})`, transformOrigin: 'center center' }}>
          <Sequence from={frame} layout="none">
            <V08RealCanvasSimulation />
          </Sequence>
        </AbsoluteFill>
      )}
      {swapped && cursorBOpacity > 0.01 && (
        <InteractiveCursor
          x={cursorPosB.x + idleDriftB.x}
          y={cursorPosB.y + idleDriftB.y}
          tiltDeg={cursorPosB.tiltDeg}
          clickProgress={clickB}
          scale={1.5}
          opacity={cursorBOpacity}
        />
      )}
      {/* sisa flash F08b (#FBF9FF) meluruh 1→0 dalam 5 f supaya masuk V07 tidak meloncat */}
      {frame < 6 && (
        <AbsoluteFill
          style={{
            background: '#FBF9FF',
            opacity: interpolate(frame, [0, 5], [1, 0], { extrapolateRight: 'clamp' }),
          }}
        />
      )}
    </AbsoluteFill>
  );
};
