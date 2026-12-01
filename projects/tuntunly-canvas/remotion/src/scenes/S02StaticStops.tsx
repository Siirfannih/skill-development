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
 * S02 (00:11.4 - 00:21.2, f342..f636 -> local 0..294):
 * Where Static Canvases Stop
 * Keyframes: kf1=f18 (global 360), kf2=f126 (global 468), kf3=f228 (global 570)
 */
export const S02StaticStops: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Slow push 1.00x -> 1.08x during B03 (0..180), settle back to 1.00x in B04 (180..294)
  const camScale =
    frame < 180
      ? interpolate(frame, [0, 170], [1.0, 1.08], { extrapolateRight: 'clamp' })
      : interpolate(frame, [180, 260], [1.08, 1.0], { extrapolateRight: 'clamp' });

  // Dead grey nodes dim to 0.35 in kf2 (f110..170), then sweep off left in kf3 (f175..220)
  const dimFactor = frame >= 100 ? interpolate(frame, [100, 126], [1, 0.35], { extrapolateRight: 'clamp' }) : 1;
  const sweepOffX = frame >= 172 ? -1850 * move(frame, 172, 42, 'whip') : 0;

  // Purple baseline rail enters for kf3 ("Built to finish.")
  const railEnter = move(frame, 185, 34, 'heavy');
  const buildBuddyPop = spring({ frame: Math.max(0, frame - 196), fps, config: { damping: 14, stiffness: 150 } });

  // Cursor action
  let cursorX = 1140;
  let cursorY = 590;
  let cursorClick = 0;
  let cursorLabel: string | undefined;

  if (frame < 172) {
    const p = move(frame, 6, 48, 'land');
    cursorX = interpolate(p, [0, 1], [1420, 1132]);
    cursorY = interpolate(p, [0, 1], [760, 588]);
    if (frame >= 115 && frame <= 140) {
      cursorClick = (frame - 115) / 25;
      cursorLabel = 'Nothing happens';
    }
  } else {
    const sweepP = move(frame, 172, 50, 'whip');
    cursorX = interpolate(sweepP, [0, 1], [340, 1480]);
    cursorY = 540;
    cursorLabel = frame < 240 ? 'Clear dead track' : undefined;
  }

  return (
    <PaperCanvas>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `scale(${camScale})`,
          transformOrigin: 'center center',
        }}
      >
        {/* BEAT B03: Static grey moodboard nodes + frozen Play frame */}
        {sweepOffX > -1700 && (
          <div
            style={{
              position: 'absolute',
              inset: 0,
              transform: `translateX(${sweepOffX}px)`,
              opacity: dimFactor,
            }}
          >
            {/* Clean top-left display text */}
            <div style={{ position: 'absolute', left: 165, top: 145, display: 'flex', alignItems: 'center', gap: 28 }}>
              <DisplayHeadline text="Static stops early." fontSize={76} align="left" />
              <BuddyActor
                role="research"
                expression={frame >= 110 ? 'pointing' : 'thinking'}
                size={98}
                frame={frame}
              />
            </div>

            {/* Dashed static node connectors */}
            <svg width="1920" height="1080" viewBox="0 0 1920 1080" fill="none" style={{ position: 'absolute', inset: 0 }}>
              <path d="M 550 560 L 940 560" stroke={COLORS.lineStrong} strokeWidth="2.5" strokeDasharray="8 8" />
              <path d="M 550 740 L 940 605" stroke={COLORS.lineStrong} strokeWidth="2.5" strokeDasharray="8 8" />
            </svg>

            {/* Left 2 grey moodboard cards */}
            <div
              style={{
                position: 'absolute',
                left: 220,
                top: 430,
                width: 330,
                padding: 22,
                borderRadius: RADII.lg,
                background: COLORS.surfaceSunk,
                border: `1px solid ${COLORS.lineStrong}`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2, marginBottom: 12 }}>
                STATIC MOODBOARD
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
                <div style={{ height: 74, borderRadius: 8, background: COLORS.line }} />
                <div style={{ height: 74, borderRadius: 8, background: COLORS.lineStrong }} />
              </div>
            </div>

            <div
              style={{
                position: 'absolute',
                left: 250,
                top: 660,
                width: 300,
                padding: 20,
                borderRadius: RADII.lg,
                background: COLORS.surfaceSunk,
                border: `1px solid ${COLORS.lineStrong}`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2, marginBottom: 10 }}>
                DEAD STICKY NODE
              </div>
              <div style={{ height: 12, width: '80%', borderRadius: 6, background: COLORS.lineStrong }} />
            </div>

            {/* Hero frozen node with disabled Play pill */}
            <div
              style={{
                position: 'absolute',
                left: 940,
                top: 430,
                width: 520,
                padding: 28,
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `1.5px solid ${COLORS.lineStrong}`,
                boxShadow: SHADOWS.shadow1,
                display: 'flex',
                flexDirection: 'column',
                gap: 18,
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2 }}>
                  FRAME 01 · UNPLAYABLE
                </span>
                <span
                  style={{
                    padding: '4px 12px',
                    borderRadius: RADII.pill,
                    background: COLORS.surfaceSunk,
                    color: COLORS.ink3,
                    fontFamily: FONTS.mono,
                    fontSize: 12,
                    fontWeight: 700,
                  }}
                >
                  NO TIMELINE
                </span>
              </div>
              <div
                style={{
                  height: 170,
                  borderRadius: RADII.md,
                  background: COLORS.surfaceSunk,
                  border: `1px dashed ${COLORS.lineStrong}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                {/* Disabled Play pill */}
                <div
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 10,
                    padding: '12px 24px',
                    borderRadius: RADII.pill,
                    background: COLORS.line,
                    color: COLORS.ink3,
                    fontSize: 18,
                    fontWeight: 600,
                  }}
                >
                  <svg width={14} height={16} viewBox="0 0 14 16" fill="none">
                    <path d="M2 2 L12 8 L2 14 Z" fill={COLORS.ink3} />
                  </svg>
                  Play (Disabled)
                </div>
              </div>
            </div>
          </div>
        )}

        {/* BEAT B04: Clean reset + #7B5CE1 baseline rail + Build buddy + "Built to finish." */}
        {railEnter > 0.01 && (
          <div
            style={{
              position: 'absolute',
              inset: 0,
              opacity: railEnter,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 32,
            }}
          >
            <div style={{ transform: `scale(${0.85 + 0.15 * buildBuddyPop})` }}>
              <BuddyActor
                role="build"
                expression="idle"
                size={124}
                frame={frame}
                statusChip="BUILD · READY"
              />
            </div>

            <DisplayHeadline text="Built to finish." fontSize={88} />

            {/* Crisp #7B5CE1 timeline anchor rail */}
            <div
              style={{
                width: 1120 * railEnter,
                height: 6,
                borderRadius: RADII.pill,
                background: COLORS.accent,
                position: 'relative',
                marginTop: 12,
              }}
            >
              {[0, 0.33, 0.66, 1].map((pos, idx) => (
                <div
                  key={idx}
                  style={{
                    position: 'absolute',
                    left: `${pos * 100}%`,
                    top: -7,
                    width: 20,
                    height: 20,
                    borderRadius: RADII.pill,
                    background: COLORS.surface,
                    border: `4px solid ${COLORS.accent}`,
                    transform: 'translateX(-50%)',
                  }}
                />
              ))}
            </div>
          </div>
        )}
      </div>

      <InteractiveCursor
        x={cursorX}
        y={cursorY}
        label={cursorLabel}
        pillBg={frame >= 172 ? COLORS.accent : COLORS.ink}
        clickProgress={cursorClick}
      />
    </PaperCanvas>
  );
};
