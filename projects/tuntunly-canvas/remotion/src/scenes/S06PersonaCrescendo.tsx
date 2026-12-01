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
  TuntunlyBuddy,
  TuntunlyWordmark,
  buddyColors,
} from '../components';

/**
 * S06 (00:57.3 - 01:11.0, f1719..f2130 -> local 0..411):
 * Closing Crescendo & CTA (tuntunly.com)
 * Keyframes: kf1=f26 (global 1745), kf2=f156 (global 1875), kf3=f321 (global 2040)
 */
export const S06PersonaCrescendo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isB11 = frame < 123;
  const isB12 = frame >= 123 && frame < 207;
  const isEnd = frame >= 207;

  const macroScale = isB11 ? interpolate(frame, [0, 90], [1.1, 0.98], { extrapolateRight: 'clamp' }) : 1;

  // B12: f123..207 (84f). At kf2 (local 156 -> b12Rel=33), all 3 cards visible, cursor on Educator.
  const b12Rel = Math.max(0, frame - 123);
  const activePersona = b12Rel >= 54 ? 2 : b12Rel >= 22 ? 1 : 0;

  const ctaClick = frame >= 306 && frame <= 340 ? (frame - 306) / 34 : 0;

  let cursorX = 960;
  let cursorY = 640;
  let cursorLabel: string | undefined;

  if (isB11) {
    cursorX = 1280;
    cursorY = 630;
    cursorLabel = 'One workspace';
  } else if (isB12) {
    cursorX = interpolate(b12Rel, [4, 33, 68], [490, 960, 1430], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    cursorY = 695;
    cursorLabel = activePersona === 0 ? 'Builder' : activePersona === 1 ? 'Educator' : 'Student';
  } else {
    const moveToCta = move(frame - 207, 65, 38, 'land');
    cursorX = interpolate(moveToCta, [0, 1], [1220, 995]);
    cursorY = interpolate(moveToCta, [0, 1], [820, 695]);
    cursorLabel = undefined;
  }

  const pipelineNodes = [
    { step: '01', title: 'Notes & Sketch', sub: 'Open paper canvas', color: COLORS.ink },
    { step: '02', title: 'Canvas Board', sub: 'MCP + Copy prompt', color: COLORS.accent },
    { step: '03', title: 'Storyboard', sub: 'Live React frames', color: '#7EBB3C' },
    { step: '04', title: 'Video Render', sub: 'MP4 @ 30fps', color: '#E85D2A' },
  ];

  const personas: Array<{
    title: string;
    desc: string;
    role: 'build' | 'research' | 'plan';
    expr: 'proud' | 'celebrate';
    appearAt: number;
  }> = [
    { title: 'Builder.', desc: 'Ship launches & product demos fast.', role: 'build', expr: 'proud', appearAt: 0 },
    { title: 'Educator.', desc: 'Turn lessons into visual storyboards.', role: 'research', expr: 'proud', appearAt: 6 },
    { title: 'Student.', desc: 'Organize notes & study visually.', role: 'plan', expr: 'celebrate', appearAt: 12 },
  ];

  return (
    <PaperCanvas>
      {isB11 && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            transform: `scale(${macroScale})`,
            transformOrigin: 'center center',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 44,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 24 }}>
            <DisplayHeadline text="Built to finish." fontSize={84} />
            <BuddyActor role="build" expression="proud" size={104} frame={frame} />
          </div>

          <div style={{ position: 'relative', width: 1560, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <svg width="1560" height="220" viewBox="0 0 1560 220" fill="none" style={{ position: 'absolute', left: 0, top: 0 }}>
              <path d="M 180 110 L 1380 110" stroke={COLORS.accent} strokeWidth="4" strokeLinecap="round" />
            </svg>

            {pipelineNodes.map((n) => (
              <div
                key={n.step}
                style={{
                  position: 'relative',
                  width: 340,
                  padding: 26,
                  borderRadius: RADII.lg,
                  background: COLORS.surface,
                  border: `1.5px solid ${COLORS.lineStrong}`,
                  boxShadow: SHADOWS.shadow2,
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 10,
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontFamily: FONTS.mono, fontSize: 13, fontWeight: 700, color: COLORS.accentInk }}>
                    STAGE {n.step}
                  </span>
                  <span style={{ width: 10, height: 10, borderRadius: 99, background: n.color }} />
                </div>
                <div style={{ fontSize: 24, fontWeight: 600, color: COLORS.ink }}>{n.title}</div>
                <div style={{ fontSize: 15, color: COLORS.ink2 }}>{n.sub}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {isB12 && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 44,
          }}
        >
          <DisplayHeadline text="Canvas for" fontSize={78} />

          <div style={{ display: 'flex', gap: 32, alignItems: 'stretch' }}>
            {personas.map((p, idx) => {
              const pop = spring({
                frame: Math.max(0, b12Rel - p.appearAt),
                fps,
                config: { damping: 14, stiffness: 190 },
              });
              const active = idx === activePersona;
              const roleColor = buddyColors[p.role];
              return (
                <div
                  key={p.title}
                  style={{
                    width: 440,
                    padding: 32,
                    borderRadius: RADII.xl,
                    background: COLORS.surface,
                    border: `2px solid ${active ? roleColor : COLORS.lineStrong}`,
                    boxShadow: active ? SHADOWS.shadow2 : SHADOWS.shadow1,
                    transform: `scale(${(0.92 + 0.08 * pop) * (active ? 1.03 : 1)})`,
                    opacity: pop,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: 18,
                    textAlign: 'center',
                  }}
                >
                  <TuntunlyBuddy role={p.role} expression={p.expr} size={116} frame={frame} />
                  <div style={{ fontSize: 42, fontWeight: 700, letterSpacing: '-0.025em', color: COLORS.ink }}>
                    {p.title}
                  </div>
                  <div style={{ fontSize: 18, color: COLORS.ink2, lineHeight: 1.4 }}>{p.desc}</div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {isEnd && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 28,
          }}
        >
          <TuntunlyBuddy
            role="plan"
            expression={frame >= 285 ? 'celebrate' : 'proud'}
            size={132}
            frame={frame}
          />

          <TuntunlyWordmark scale={1.35} />

          <div
            style={{
              fontSize: 32,
              fontWeight: 500,
              color: COLORS.ink2,
              letterSpacing: '-0.015em',
            }}
          >
            The work behind your best work.
          </div>

          <div
            style={{
              marginTop: 12,
              padding: '20px 44px',
              borderRadius: RADII.pill,
              background: COLORS.ink,
              color: COLORS.surface,
              boxShadow: SHADOWS.shadow2,
              fontFamily: FONTS.mono,
              fontSize: 28,
              fontWeight: 700,
              letterSpacing: '-0.01em',
              transform: `scale(${ctaClick > 0 ? 1 - 0.04 * Math.sin(Math.PI * Math.min(1, ctaClick)) : 1})`,
            }}
          >
            tuntunly.com
          </div>

          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 16,
              fontWeight: 600,
              color: COLORS.ink2,
              letterSpacing: '0.03em',
            }}
          >
            canvas.jadisatu.cloud
          </div>
        </div>
      )}

      <InteractiveCursor
        x={cursorX}
        y={cursorY}
        label={cursorLabel}
        clickProgress={ctaClick}
      />
    </PaperCanvas>
  );
};
