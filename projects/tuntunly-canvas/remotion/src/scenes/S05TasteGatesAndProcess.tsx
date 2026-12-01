import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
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
  UiPlaceholderCard,
} from '../components';

/**
 * S05 (00:47.0 - 00:57.3, f1410..f1719 -> local 0..309):
 * Taste Gates & Interactive Process Beat (janengtran style)
 * Keyframes: kf1=f25 (global 1435), kf2=f120 (global 1530), kf3=f225 (global 1635)
 */
export const S05TasteGatesAndProcess: React.FC = () => {
  const frame = useCurrentFrame();

  // Beat B09 (0..204): Taste Gates -> Beat B10 (204..309): Interactive "Your process / iterations / control"
  const b10Enter = move(frame, 198, 22, 'heavy');
  const b09Exit = 1 - move(frame, 194, 16, 'leave');

  const camScale =
    frame < 204
      ? interpolate(frame, [0, 130], [1.0, 1.04], { extrapolateRight: 'clamp' })
      : interpolate(frame, [204, 309], [1.0, 1.04], { extrapolateRight: 'clamp' });

  // B09 alignment snap between kf1 (f25) and kf2 (f120)
  const alignSnap = move(frame, 48, 42, 'heavy');
  const gatePassCount = frame >= 105 ? 4 : frame >= 70 ? 3 : 2;

  // B10 active phrase index (0: Your process., 1: Your iterations., 2: Your control.)
  const b10Rel = Math.max(0, frame - 204);
  const stepIndex = b10Rel >= 70 ? 2 : b10Rel >= 35 ? 1 : 0;
  const phrases = ['Your process.', 'Your iterations.', 'Your control.'];
  const roles: Array<'plan' | 'build' | 'review'> = ['plan', 'build', 'review'];
  const expressions: Array<'pointing' | 'working' | 'checking'> = ['pointing', 'working', 'checking'];

  // Widget positions around centered headline (janengtran style)
  const widgetTargets = [
    { x: 370, y: 315 },  // Widget 1: Board & Sketch
    { x: 1510, y: 330 }, // Widget 2: MCP & Prompt
    { x: 1470, y: 760 }, // Widget 3: Taste Gate & Render
  ];

  let cursorX = 760;
  let cursorY = 580;
  let cursorClick = 0;
  let cursorLabel: string | undefined;

  if (frame < 194) {
    const p = move(frame, 10, 50, 'land');
    cursorX = interpolate(p, [0, 1], [690, 930]);
    cursorY = interpolate(p, [0, 1], [595, 515]);
    cursorClick = frame >= 98 && frame <= 122 ? (frame - 98) / 24 : 0;
    cursorLabel = gatePassCount === 4 ? 'Taste gates PASS' : 'Align spacing';
  } else {
    const target = widgetTargets[stepIndex];
    const stepStart = stepIndex * 35;
    const localStep = b10Rel - stepStart;
    const prevTarget = widgetTargets[Math.max(0, stepIndex - 1)];
    const hop = move(localStep, 0, 14, 'whip');
    cursorX = stepIndex === 0 ? target.x : interpolate(hop, [0, 1], [prevTarget.x, target.x]);
    cursorY = stepIndex === 0 ? target.y : interpolate(hop, [0, 1], [prevTarget.y, target.y]);
    cursorClick = localStep >= 10 && localStep <= 30 ? (localStep - 10) / 20 : 0;
    cursorLabel = stepIndex === 0 ? 'Process' : stepIndex === 1 ? 'Iterate' : 'Control';
  }

  const gateItems = ['Hierarchy', 'Contrast', 'Spacing', 'Focus'];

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
        {/* BEAT B09: Taste Gates ("Stay the director.") */}
        {b09Exit > 0.01 && (
          <div style={{ position: 'absolute', inset: 0, opacity: b09Exit }}>
            <div
              style={{
                position: 'absolute',
                left: 165,
                right: 165,
                top: 145,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <DisplayHeadline
                text={gatePassCount === 4 ? 'Stay the director.' : 'Built-in taste gates.'}
                fontSize={78}
                align="left"
              />
              <BuddyActor
                role="review"
                expression={gatePassCount === 4 ? 'proud' : 'checking'}
                size={108}
                frame={frame}
                statusChip={gatePassCount === 4 ? 'REVIEW · PASS' : 'REVIEW · CHECKING'}
              />
            </div>

            <div
              style={{
                position: 'absolute',
                left: 165,
                right: 165,
                top: 340,
                display: 'flex',
                gap: 40,
                alignItems: 'stretch',
              }}
            >
              {/* Left: Storyboard Frame snapping into alignment */}
              <div
                style={{
                  flex: 1,
                  padding: 32,
                  borderRadius: RADII.lg,
                  background: COLORS.surface,
                  border: `1.5px solid ${gatePassCount === 4 ? COLORS.success : COLORS.accent}`,
                  boxShadow: SHADOWS.shadow2,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  position: 'relative',
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontFamily: FONTS.mono, fontSize: 13, fontWeight: 700, color: COLORS.ink2 }}>
                    STORYBOARD · FRAME 03
                  </span>
                  <span
                    style={{
                      padding: '4px 12px',
                      borderRadius: RADII.pill,
                      background: COLORS.surfaceSunk,
                      fontFamily: FONTS.mono,
                      fontSize: 12,
                      fontWeight: 700,
                      color: COLORS.ink,
                    }}
                  >
                    MARGIN 24 PX
                  </span>
                </div>

                <div
                  style={{
                    marginTop: 20,
                    padding: 28,
                    borderRadius: RADII.md,
                    background: COLORS.paper,
                    border: `1px dashed ${COLORS.accent}`,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: 14,
                    transform: `translate(${(1 - alignSnap) * 18}px, ${(1 - alignSnap) * 10}px)`,
                  }}
                >
                  <div style={{ fontSize: 38, fontWeight: 600, letterSpacing: '-0.025em', color: COLORS.ink }}>
                    Clean 16:9 composition.
                  </div>
                  <div style={{ fontSize: 18, color: COLORS.ink2 }}>
                    Balanced spacing, legible scale, zero competing focal clutter.
                  </div>
                </div>

                <div style={{ marginTop: 20, display: 'flex', gap: 12 }}>
                  {['SAFE AREA OK', 'CONTRAST 17.2:1'].map((tag) => (
                    <span
                      key={tag}
                      style={{
                        padding: '6px 12px',
                        borderRadius: RADII.pill,
                        background: COLORS.tint,
                        color: COLORS.accentInk,
                        fontFamily: FONTS.mono,
                        fontSize: 12,
                        fontWeight: 700,
                      }}
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>

              {/* Right: Architectural Taste Gate Placeholder Card */}
              <UiPlaceholderCard
                variant="custom"
                badge="PREVIEW · AI REVIEW"
                title="Taste Gate Inspector"
                subtitle="Deterministic layout & contrast check"
                buddyRole="review"
                buddyExpression={gatePassCount === 4 ? 'proud' : 'checking'}
                buddyFrame={frame}
                width={580}
                elevated
              >
                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                  {gateItems.map((name, idx) => {
                    const passed = idx < gatePassCount;
                    return (
                      <div
                        key={name}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          padding: '12px 16px',
                          borderRadius: RADII.md,
                          background: COLORS.paper,
                          border: `1px solid ${passed ? COLORS.success : COLORS.warning}`,
                        }}
                      >
                        <span style={{ fontSize: 17, fontWeight: 600, color: COLORS.ink }}>{name}</span>
                        <span
                          style={{
                            padding: '4px 12px',
                            borderRadius: RADII.pill,
                            background: passed ? '#E6F5EC' : '#FEF5E6',
                            color: passed ? COLORS.success : COLORS.warning,
                            fontFamily: FONTS.mono,
                            fontSize: 12,
                            fontWeight: 700,
                          }}
                        >
                          {passed ? 'PASS' : 'CHECKING'}
                        </span>
                      </div>
                    );
                  })}
                </div>
              </UiPlaceholderCard>
            </div>
          </div>
        )}

        {/* BEAT B10 (kf3): janengtran-style interactive live-widget rhythm */}
        {b10Enter > 0.01 && (
          <div style={{ position: 'absolute', inset: 0, opacity: b10Enter }}>
            {/* Top-left modular widget 1: Board & Sketch */}
            <div
              style={{
                position: 'absolute',
                left: 190,
                top: 210,
                width: 340,
                padding: 22,
                borderRadius: RADII.lg,
                background: stepIndex === 0 ? COLORS.tint : COLORS.surface,
                border: `2px solid ${stepIndex === 0 ? COLORS.accent : COLORS.lineStrong}`,
                boxShadow: stepIndex === 0 ? SHADOWS.shadow2 : SHADOWS.shadow1,
                transform: `scale(${stepIndex === 0 ? 1.03 : 0.98})`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: stepIndex === 0 ? COLORS.accentInk : COLORS.ink2 }}>
                01 · BOARD &amp; SKETCH
              </div>
              <div style={{ fontSize: 22, fontWeight: 600, marginTop: 6, color: COLORS.ink }}>
                Notes + Sketch
              </div>
              <div style={{ marginTop: 12, display: 'flex', gap: 8 }}>
                <span style={{ padding: '4px 10px', borderRadius: RADII.pill, background: COLORS.surface, fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700 }}>
                  Select
                </span>
                <span style={{ padding: '4px 10px', borderRadius: RADII.pill, background: COLORS.ink, color: COLORS.surface, fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700 }}>
                  Active
                </span>
              </div>
            </div>

            {/* Top-right modular widget 2: MCP & Prompt */}
            <div
              style={{
                position: 'absolute',
                right: 190,
                top: 220,
                width: 340,
                padding: 22,
                borderRadius: RADII.lg,
                background: stepIndex === 1 ? COLORS.tint : COLORS.surface,
                border: `2px solid ${stepIndex === 1 ? COLORS.accent : COLORS.lineStrong}`,
                boxShadow: stepIndex === 1 ? SHADOWS.shadow2 : SHADOWS.shadow1,
                transform: `scale(${stepIndex === 1 ? 1.03 : 0.98})`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: stepIndex === 1 ? COLORS.accentInk : COLORS.ink2 }}>
                02 · MCP &amp; PROMPT
              </div>
              <div style={{ fontSize: 22, fontWeight: 600, marginTop: 6, color: COLORS.ink }}>
                Copy as prompt
              </div>
              <div style={{ marginTop: 12, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, color: COLORS.ink2 }}>Claude · Codex</span>
                <div style={{ width: 42, height: 22, borderRadius: RADII.pill, background: stepIndex === 1 ? COLORS.accent : COLORS.lineStrong, padding: 3 }}>
                  <div style={{ width: 16, height: 16, borderRadius: 99, background: COLORS.surface, marginLeft: stepIndex === 1 ? 20 : 0 }} />
                </div>
              </div>
            </div>

            {/* Bottom-left modular widget 3: Buddy role switcher */}
            <div
              style={{
                position: 'absolute',
                left: 210,
                bottom: 185,
                padding: '16px 22px',
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `1.5px solid ${COLORS.lineStrong}`,
                boxShadow: SHADOWS.shadow1,
                display: 'flex',
                alignItems: 'center',
                gap: 16,
              }}
            >
              <BuddyActor
                role={roles[stepIndex]}
                expression={expressions[stepIndex]}
                size={84}
                frame={frame}
              />
              <div>
                <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink2 }}>
                  ACTIVE CO-EDITOR
                </div>
                <div style={{ fontSize: 20, fontWeight: 600, color: COLORS.ink, textTransform: 'capitalize' }}>
                  {roles[stepIndex]} Buddy
                </div>
              </div>
            </div>

            {/* Bottom-right modular widget 4: Taste Gate & Render */}
            <div
              style={{
                position: 'absolute',
                right: 200,
                bottom: 185,
                width: 340,
                padding: 22,
                borderRadius: RADII.lg,
                background: stepIndex === 2 ? COLORS.tint : COLORS.surface,
                border: `2px solid ${stepIndex === 2 ? COLORS.accent : COLORS.lineStrong}`,
                boxShadow: stepIndex === 2 ? SHADOWS.shadow2 : SHADOWS.shadow1,
                transform: `scale(${stepIndex === 2 ? 1.03 : 0.98})`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: stepIndex === 2 ? COLORS.accentInk : COLORS.ink2 }}>
                03 · GATE &amp; RENDER
              </div>
              <div style={{ fontSize: 22, fontWeight: 600, marginTop: 6, color: COLORS.ink }}>
                Export MP4
              </div>
              <div style={{ marginTop: 10, fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.success }}>
                4 / 4 TASTE GATES PASS
              </div>
            </div>

            {/* Center anchored kinetic headline */}
            <div
              style={{
                position: 'absolute',
                left: 360,
                right: 360,
                top: 430,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 20,
              }}
            >
              <DisplayHeadline text={phrases[stepIndex]} fontSize={92} />

              {/* 3-step active pill sequence */}
              <div style={{ display: 'flex', gap: 12 }}>
                {['01 PROCESS', '02 ITERATIONS', '03 CONTROL'].map((lbl, idx) => {
                  const active = idx === stepIndex;
                  return (
                    <div
                      key={lbl}
                      style={{
                        padding: '8px 18px',
                        borderRadius: RADII.pill,
                        background: active ? COLORS.ink : COLORS.surface,
                        color: active ? COLORS.surface : COLORS.ink2,
                        border: `1px solid ${active ? COLORS.ink : COLORS.lineStrong}`,
                        fontFamily: FONTS.mono,
                        fontSize: 13,
                        fontWeight: 700,
                      }}
                    >
                      {lbl}
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        )}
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
