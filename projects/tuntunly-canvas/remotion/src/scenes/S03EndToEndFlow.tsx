import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { move } from '../lib/curves';
import {
  BuddyActor,
  COLORS,
  CanvasTopBar,
  DisplayHeadline,
  FONTS,
  InteractiveCursor,
  PaperCanvas,
  RADII,
  SHADOWS,
  UiPlaceholderCard,
} from '../components';

/**
 * S03 (00:21.2 - 00:31.9, f636..f957 -> local 0..321):
 * Meet Tuntunly Canvas: End-to-End Flow
 * Keyframes: kf1=f18 (global 654), kf2=f114 (global 750), kf3=f228 (global 864)
 */
export const S03EndToEndFlow: React.FC = () => {
  const frame = useCurrentFrame();

  // Continuous horizontal camera pan across a 5440px wide Canvas world (zero cross-stage bleed)
  // kf1 (f18): panX=0 -> Stage 1 centered at x=165..1755
  // kf2 (f114): panX=-1920 -> Stage 2 (left=2085, width=1590) centered at x=165..1755
  // kf3 (f228): panX=-3840 -> Stage 3 (left=4005, width=1590) centered at x=165..1755
  const worldPanX =
    frame < 46
      ? 0
      : frame < 152
        ? -1920 * move(frame, 46, 62, 'heavy')
        : -1920 - 1920 * move(frame, 152, 68, 'heavy');

  const snapScale = frame < 40 ? 0.96 + 0.04 * move(frame, 0, 20, 'reveal') : 1;

  // Wire progress along the continuous board
  const wire1Progress = move(frame, 64, 52, 'reveal');
  const wire2Progress = move(frame, 162, 54, 'reveal');

  const activeMode = frame >= 185 ? 'Storyboard' : frame >= 80 ? 'Sketch' : 'Board';

  let cursorX = 960;
  let cursorY = 580;
  let cursorClick = 0;
  let cursorLabel: string | undefined;

  if (frame < 55) {
    cursorX = 960;
    cursorY = 570;
    cursorClick = frame >= 12 && frame <= 28 ? (frame - 12) / 16 : 0;
    cursorLabel = 'Open workspace';
  } else if (frame < 160) {
    const p = move(frame, 65, 48, 'land');
    cursorX = interpolate(p, [0, 1], [620, 1020]);
    cursorY = interpolate(p, [0, 1], [590, 565]);
    cursorLabel = 'Link to Storyboard';
  } else {
    const p = move(frame, 175, 50, 'land');
    cursorX = interpolate(p, [0, 1], [820, 1460]);
    cursorY = interpolate(p, [0, 1], [620, 695]);
    cursorClick = frame >= 218 && frame <= 238 ? (frame - 218) / 20 : 0;
    cursorLabel = 'Scrub live motion';
  }

  return (
    <PaperCanvas panX={worldPanX}>
      {/* Fixed top workspace header */}
      <div style={{ position: 'absolute', left: 120, right: 120, top: 44, zIndex: 10 }}>
        <CanvasTopBar activeMode={activeMode} />
      </div>

      {/* Continuous 5760px 2D world panning horizontally */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: 5760,
          height: 1080,
          transform: `translateX(${worldPanX}px) scale(${snapScale})`,
          transformOrigin: '960px 540px',
        }}
      >
        {/* Bezier flow connectors bridging Stage 1 -> Stage 2 -> Stage 3 */}
        <svg width="5760" height="1080" viewBox="0 0 5760 1080" fill="none" style={{ position: 'absolute', inset: 0 }}>
          <path
            d="M 1480 570 C 1740 570, 1840 540, 2120 540"
            stroke={COLORS.accent}
            strokeWidth="4"
            strokeLinecap="round"
            strokeDasharray="820"
            strokeDashoffset={820 * (1 - wire1Progress)}
          />
          <path
            d="M 2710 540 C 2840 540, 2870 540, 2990 540"
            stroke={COLORS.accent}
            strokeWidth="4"
            strokeLinecap="round"
            strokeDasharray="420"
            strokeDashoffset={420 * (1 - wire1Progress)}
          />
          <path
            d="M 3580 540 C 3740 540, 3820 560, 4040 560"
            stroke={COLORS.accent}
            strokeWidth="4"
            strokeLinecap="round"
            strokeDasharray="620"
            strokeDashoffset={620 * (1 - wire2Progress)}
          />
        </svg>

        {/* STAGE 1 (x: 165..1755, kf1): "Tuntunly Canvas." */}
        <div
          style={{
            position: 'absolute',
            left: 165,
            top: 230,
            width: 1590,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 28,
          }}
        >
          <BuddyActor
            role="plan"
            expression="proud"
            size={122}
            frame={frame}
            statusChip="PLAN · END-TO-END"
          />
          <DisplayHeadline text="Tuntunly Canvas." fontSize={92} />

          <div style={{ display: 'flex', gap: 18, marginTop: 12 }}>
            {['01 Notes & Sketch', '02 Structured Board', '03 React Storyboard'].map((step, i) => (
              <div
                key={step}
                style={{
                  padding: '14px 24px',
                  borderRadius: RADII.pill,
                  background: i === 0 ? COLORS.tint : COLORS.surface,
                  border: `1.5px solid ${i === 0 ? COLORS.accent : COLORS.lineStrong}`,
                  boxShadow: SHADOWS.shadow1,
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  fontWeight: 700,
                  color: i === 0 ? COLORS.accentInk : COLORS.ink,
                }}
              >
                {step}
              </div>
            ))}
          </div>
        </div>

        {/* STAGE 2 (x: 2085..3675, kf2): Document + Sketch -> Structured Design */}
        <div style={{ position: 'absolute', left: 2085, top: 180, width: 1590 }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 38 }}>
            <DisplayHeadline text="Notes to motion." fontSize={74} align="left" />
            <BuddyActor role="plan" expression="pointing" size={96} frame={frame} />
          </div>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 80 }}>
            <div
              style={{
                width: 620,
                padding: 30,
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `1px solid ${COLORS.line}`,
                boxShadow: SHADOWS.shadow2,
                display: 'flex',
                flexDirection: 'column',
                gap: 16,
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.accentInk }}>
                  DOCUMENT · VIDEO BRIEF
                </span>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.success }}>
                  SAVED
                </span>
              </div>
              <div style={{ fontSize: 28, fontWeight: 600, color: COLORS.ink }}>
                Launch Sequence
              </div>
              <div style={{ fontSize: 19, lineHeight: 1.5, color: COLORS.ink }}>
                <span style={{ background: COLORS.spark, padding: '2px 6px', borderRadius: 4, fontWeight: 600 }}>
                  Turn one messy brief into an animated video
                </span>{' '}
                inside the same workspace.
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 4 }}>
                <span style={{ padding: '5px 12px', borderRadius: RADII.pill, background: COLORS.surfaceSunk, fontFamily: FONTS.mono, fontSize: 12, fontWeight: 600 }}>
                  Related: Canvas
                </span>
                <span style={{ padding: '5px 12px', borderRadius: RADII.pill, background: COLORS.tint, color: COLORS.accentInk, fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700 }}>
                  Storyboard (4)
                </span>
              </div>
            </div>

            <div
              style={{
                width: 640,
                padding: 30,
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `2px solid ${COLORS.accent}`,
                boxShadow: SHADOWS.shadow2,
                display: 'flex',
                flexDirection: 'column',
                gap: 16,
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.accentInk }}>
                  CANVAS BOARD · CONNECTED
                </span>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2 }}>
                  4 LINKED NODES
                </span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14 }}>
                <div style={{ padding: 16, borderRadius: RADII.md, background: COLORS.paper, border: `1px solid ${COLORS.line}` }}>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 11, fontWeight: 700, color: COLORS.ink2 }}>FRAME 01</div>
                  <div style={{ fontSize: 18, fontWeight: 600, marginTop: 6 }}>Hook Sketch</div>
                </div>
                <div style={{ padding: 16, borderRadius: RADII.md, background: COLORS.tint, border: `1px solid ${COLORS.accent}` }}>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 11, fontWeight: 700, color: COLORS.accentInk }}>FRAME 02</div>
                  <div style={{ fontSize: 18, fontWeight: 600, marginTop: 6 }}>System Flow</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* STAGE 3 (x: 4005..5595, kf3): Storyboard Strip + Video Render Placeholder Card */}
        <div style={{ position: 'absolute', left: 4005, top: 170, width: 1590 }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 30 }}>
            <DisplayHeadline text="Live React storyboard." fontSize={74} align="left" />
            <BuddyActor
              role="build"
              expression="working"
              size={104}
              frame={frame}
              statusChip="BUILD · REMOTION"
            />
          </div>

          <div style={{ display: 'flex', gap: 36, alignItems: 'stretch' }}>
            <div
              style={{
                width: 820,
                padding: 24,
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `1px solid ${COLORS.line}`,
                boxShadow: SHADOWS.shadow1,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: 18,
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontFamily: FONTS.mono, fontSize: 13, fontWeight: 700, color: COLORS.ink }}>
                  STORYBOARD · 4 FRAMES (16:9)
                </span>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.accentInk }}>
                  REACT TSX SOURCE
                </span>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 14 }}>
                {[
                  { id: '01', dur: '3 s', title: 'Hook', active: false },
                  { id: '02', dur: '3 s', title: 'Flow', active: true },
                  { id: '03', dur: '4 s', title: 'MCP', active: false },
                  { id: '04', dur: '3 s', title: 'CTA', active: false },
                ].map((card) => (
                  <div
                    key={card.id}
                    style={{
                      padding: 12,
                      borderRadius: RADII.md,
                      background: card.active ? COLORS.tint : COLORS.paper,
                      border: `1.5px solid ${card.active ? COLORS.accent : COLORS.line}`,
                      display: 'flex',
                      flexDirection: 'column',
                      gap: 10,
                    }}
                  >
                    <div
                      style={{
                        height: 92,
                        borderRadius: 8,
                        background: COLORS.surface,
                        border: `1px solid ${COLORS.line}`,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        fontFamily: FONTS.mono,
                        fontSize: 18,
                        fontWeight: 700,
                        color: card.active ? COLORS.accentInk : COLORS.ink2,
                      }}
                    >
                      {card.id}
                    </div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span style={{ fontSize: 14, fontWeight: 600, color: COLORS.ink }}>{card.title}</span>
                      <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2 }}>
                        {card.dur}
                      </span>
                    </div>
                  </div>
                ))}
              </div>

              <div
                style={{
                  padding: '12px 16px',
                  borderRadius: RADII.md,
                  background: COLORS.surfaceSunk,
                  fontFamily: FONTS.mono,
                  fontSize: 13,
                  color: COLORS.ink,
                }}
              >
                {'<Scene id="02" fps={30} duration="3s" />'}
              </div>
            </div>

            <UiPlaceholderCard
              variant="video-render"
              badge="PREVIEW · LIVE MOTION"
              title="Video Render Preview"
              subtitle="Live Remotion export from storyboard"
              buddyRole="build"
              buddyExpression="working"
              buddyFrame={frame}
              width={730}
              elevated
            />
          </div>
        </div>
      </div>

      <InteractiveCursor
        x={cursorX}
        y={cursorY}
        label={cursorLabel}
        clickProgress={cursorClick}
      />
    </PaperCanvas>
  );
};
