import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { move } from '../lib/curves';
import {
  BuddyActor,
  COLORS,
  DisplayHeadline,
  FONTS,
  InteractiveCursor,
  PaperCanvas,
  RADII,
  SHADOWS,
} from '../components';

/**
 * S01 (00:00.0 - 00:11.4, f0..f342 -> local 0..342):
 * Open Canvas & Fragmented Handoffs
 * Keyframes: kf1=f15, kf2=f126, kf3=f264
 */
export const S01OpeningHandoffs: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Phase blend: Beat B01 (0..183) -> Beat B02 (183..342)
  const b02Enter = move(frame, 180, 26, 'heavy');
  const b01Exit = 1 - move(frame, 174, 18, 'leave');

  // Subtle camera pull-back 1.04x -> 1.00x in B01, gentle pan in B02
  const camScale =
    frame < 183
      ? interpolate(frame, [0, 170], [1.04, 1.0], { extrapolateRight: 'clamp' })
      : interpolate(frame, [183, 342], [1.0, 1.02], { extrapolateRight: 'clamp' });
  const panX = frame >= 183 ? interpolate(frame, [183, 342], [28, -24], { extrapolateRight: 'clamp' }) : 0;

  // B01 card entrances
  const sketchDraw = move(frame, 8, 28, 'reveal');
  const notePop = spring({ frame: Math.max(0, frame - 6), fps, config: { damping: 16, stiffness: 160 } });
  const promptPop = spring({ frame: Math.max(0, frame - 66), fps, config: { damping: 15, stiffness: 150 } });
  const dragMove = move(frame, 95, 55, 'heavy');

  // Buddy state
  const buddyExpression = frame >= 210 ? 'thinking' : frame >= 92 ? 'surprised' : 'idle';

  // Cursor path across S01
  let cursorX = 875;
  let cursorY = 308;
  let cursorLabel: string | undefined = 'Ready when you are';
  let cursorClick = 0;
  let showDragRect = false;

  if (frame < 55) {
    const p = move(frame, 0, 14, 'land');
    cursorX = interpolate(p, [0, 1], [1160, 895]);
    cursorY = interpolate(p, [0, 1], [480, 315]);
    cursorClick = frame >= 10 && frame <= 26 ? (frame - 10) / 16 : 0;
  } else if (frame < 183) {
    const p = move(frame, 60, 40, 'land');
    cursorX = interpolate(p, [0, 1], [895, 1140 + dragMove * 180]);
    cursorY = interpolate(p, [0, 1], [315, 565 - dragMove * 28]);
    cursorLabel = frame > 95 ? 'Move to slides?' : undefined;
    showDragRect = frame >= 96;
  } else {
    // B02: cursor bounces between 5 disconnected tool tabs
    const bounceP = move(frame, 200, 64, 'whip');
    cursorX = interpolate(bounceP, [0, 1], [1380, 620]);
    cursorY = 585 + Math.sin(frame * 0.14) * 26;
    cursorLabel = 'Export again?';
    cursorClick = frame >= 256 && frame <= 274 ? (frame - 256) / 18 : 0;
  }

  const fiveTools = [
    { name: 'Notes', tag: '.md', accent: COLORS.ink, yOff: -18 },
    { name: 'Figma', tag: 'UI', accent: COLORS.accent, yOff: 22 },
    { name: 'Chat', tag: 'AI', accent: '#E85D2A', yOff: -24 },
    { name: 'Timeline', tag: 'CUT', accent: '#7EBB3C', yOff: 16 },
    { name: 'Render', tag: 'MP4', accent: COLORS.ink, yOff: -12 },
  ];

  return (
    <PaperCanvas panX={panX}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translateX(${panX}px) scale(${camScale})`,
          transformOrigin: 'center center',
        }}
      >
        {/* BEAT B01: Open canvas + greeting + rough sketch & notes */}
        {b01Exit > 0.01 && (
          <div style={{ position: 'absolute', inset: 0, opacity: b01Exit }}>
            {/* Top-center focal lockup */}
            <div
              style={{
                position: 'absolute',
                left: 165,
                right: 165,
                top: 145,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 22,
              }}
            >
              <DisplayHeadline text="Ideas start messy." fontSize={82} />

              {/* Prompt pill + Buddy */}
              <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}>
                <BuddyActor
                  role="plan"
                  expression={buddyExpression}
                  size={104}
                  frame={frame}
                  speech={frame < 85 ? 'Open canvas.' : undefined}
                  bubblePosition="left"
                />
                <div
                  style={{
                    padding: '16px 26px',
                    borderRadius: RADII.pill,
                    background: COLORS.surface,
                    border: `1.5px solid ${COLORS.accent}`,
                    boxShadow: SHADOWS.shadow2,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 14,
                  }}
                >
                  <span style={{ fontSize: 24, fontWeight: 600, color: COLORS.ink }}>
                    Tuntunly Canvas
                  </span>
                  <span
                    style={{
                      width: 2.5,
                      height: 26,
                      background: COLORS.accent,
                      opacity: frame % 28 < 16 ? 1 : 0.25,
                    }}
                  />
                </div>
              </div>
            </div>

            {/* Rough Excalidraw-style sketch card (left-center) */}
            <div
              style={{
                position: 'absolute',
                left: 240,
                top: 485,
                width: 440,
                padding: 24,
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `1px solid ${COLORS.line}`,
                boxShadow: SHADOWS.shadow1,
                transform: `rotate(-1.5deg) scale(${0.92 + 0.08 * notePop})`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2, marginBottom: 12 }}>
                SKETCH · ROUGH STROKE
              </div>
              <svg width="390" height="140" viewBox="0 0 390 140" fill="none">
                <path
                  d="M18 96 C64 26, 128 24, 174 82 C210 124, 278 24, 366 56"
                  stroke={COLORS.accent}
                  strokeWidth="5"
                  strokeLinecap="round"
                  strokeDasharray="520"
                  strokeDashoffset={520 * (1 - sketchDraw)}
                />
                <rect
                  x="24"
                  y="32"
                  width="92"
                  height="54"
                  rx="10"
                  stroke={COLORS.ink}
                  strokeWidth="2.5"
                  strokeDasharray="6 6"
                  opacity={sketchDraw}
                />
                <circle cx="312" cy="88" r="24" stroke="#E85D2A" strokeWidth="3" opacity={sketchDraw} />
              </svg>
            </div>

            {/* Note card ("Launch hook") */}
            <div
              style={{
                position: 'absolute',
                left: 730,
                top: 470,
                width: 340,
                padding: 24,
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `1px solid ${COLORS.line}`,
                boxShadow: SHADOWS.shadow1,
                transform: `rotate(1deg) scale(${0.92 + 0.08 * notePop})`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.accentInk, marginBottom: 10 }}>
                NOTE · LAUNCH HOOK
              </div>
              <div style={{ fontSize: 22, fontWeight: 600, color: COLORS.ink, lineHeight: 1.25 }}>
                Start from one sketch. Ship a real video.
              </div>
            </div>

            {/* Prompt scrap ("Draft beat 1") dragged in kf2 */}
            {frame >= 64 && (
              <div
                style={{
                  position: 'absolute',
                  left: 1120 + dragMove * 180,
                  top: 495 - dragMove * 28,
                  width: 340,
                  padding: 24,
                  borderRadius: RADII.lg,
                  background: COLORS.surfaceSunk,
                  border: `1px solid ${COLORS.lineStrong}`,
                  boxShadow: SHADOWS.shadow2,
                  transform: `rotate(2deg) scale(${0.88 + 0.12 * promptPop})`,
                  opacity: promptPop,
                }}
              >
                <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2, marginBottom: 8 }}>
                  PROMPT SCRAP · DRAFT BEAT 1
                </div>
                <div style={{ fontSize: 18, fontWeight: 500, color: COLORS.ink, lineHeight: 1.35 }}>
                  “Animate the cursor into storyboard…”
                </div>
              </div>
            )}
          </div>
        )}

        {/* BEAT B02: Five disconnected app tabs drifting apart */}
        {b02Enter > 0.01 && (
          <div style={{ position: 'absolute', inset: 0, opacity: b02Enter }}>
            {/* Clean negative-space top header */}
            <div
              style={{
                position: 'absolute',
                left: 165,
                right: 165,
                top: 150,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 20,
              }}
            >
              <DisplayHeadline text="Too many handoffs." fontSize={84} />
              <BuddyActor
                role="plan"
                expression="thinking"
                size={98}
                frame={frame}
                speech="Which app has the latest file?"
                bubblePosition="right"
              />
            </div>

            {/* Dashed unlinked connectors behind the 5 tabs */}
            <svg
              width="1920"
              height="1080"
              viewBox="0 0 1920 1080"
              fill="none"
              style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
            >
              {[0, 1, 2, 3].map((idx) => {
                const x1 = 385 + idx * 300;
                const x2 = x1 + 145;
                const y1 = 640 + (idx % 2 === 0 ? -18 : 18);
                const y2 = 640 + (idx % 2 === 0 ? 18 : -18);
                return (
                  <g key={idx}>
                    <path
                      d={`M ${x1} ${y1} L ${x2} ${y2}`}
                      stroke={COLORS.lineStrong}
                      strokeWidth="2.5"
                      strokeDasharray="8 8"
                    />
                    <circle cx={(x1 + x2) / 2} cy={(y1 + y2) / 2} r="13" fill={COLORS.paper} stroke={COLORS.danger} strokeWidth="1.5" />
                    <path
                      d={`M ${(x1 + x2) / 2 - 4} ${(y1 + y2) / 2 - 4} L ${(x1 + x2) / 2 + 4} ${(y1 + y2) / 2 + 4} M ${(x1 + x2) / 2 + 4} ${(y1 + y2) / 2 - 4} L ${(x1 + x2) / 2 - 4} ${(y1 + y2) / 2 + 4}`}
                      stroke={COLORS.danger}
                      strokeWidth="2"
                      strokeLinecap="round"
                    />
                  </g>
                );
              })}
            </svg>

            {/* 5 floating separated tool tabs */}
            <div
              style={{
                position: 'absolute',
                left: 185,
                right: 185,
                top: 530,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              {fiveTools.map((tool, i) => {
                const drift = (i - 2) * (12 * b02Enter);
                return (
                  <div
                    key={tool.name}
                    style={{
                      width: 248,
                      padding: 22,
                      borderRadius: RADII.lg,
                      background: COLORS.surface,
                      border: `1px solid ${COLORS.lineStrong}`,
                      boxShadow: SHADOWS.shadow1,
                      transform: `translate(${drift}px, ${tool.yOff}px)`,
                      display: 'flex',
                      flexDirection: 'column',
                      gap: 14,
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span
                        style={{
                          padding: '3px 10px',
                          borderRadius: RADII.pill,
                          background: COLORS.surfaceSunk,
                          fontFamily: FONTS.mono,
                          fontSize: 12,
                          fontWeight: 700,
                          color: COLORS.ink2,
                        }}
                      >
                        {tool.tag}
                      </span>
                      <span style={{ width: 8, height: 8, borderRadius: 99, background: tool.accent }} />
                    </div>
                    <div style={{ fontSize: 24, fontWeight: 600, color: COLORS.ink }}>{tool.name}</div>
                    <div style={{ height: 10, width: '78%', borderRadius: 6, background: COLORS.surfaceSunk }} />
                    <div style={{ height: 10, width: '54%', borderRadius: 6, background: COLORS.line }} />
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>

      {/* L4 Foreground Kinetic Cursor */}
      <InteractiveCursor
        x={cursorX}
        y={cursorY}
        label={cursorLabel}
        pillBg={frame >= 183 ? COLORS.ink : COLORS.accent}
        clickProgress={cursorClick}
        dragRect={
          showDragRect
            ? {
                x: 1105 + dragMove * 180,
                y: 480 - dragMove * 28,
                width: 372,
                height: 170,
                label: 'DRAG CARD',
              }
            : undefined
        }
      />
    </PaperCanvas>
  );
};
