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
 * S04 (00:31.9 - 00:47.0, f957..f1410 -> local 0..453):
 * Bring Your Own AI via MCP & Copy as Prompt
 * Keyframes: kf1=f18 (global 975), kf2=f138 (global 1095), kf3=f318 (global 1275)
 */
export const S04ByoAiMcp: React.FC = () => {
  const frame = useCurrentFrame();

  const camScale =
    frame < 240
      ? interpolate(frame, [0, 120], [1.0, 1.05], { extrapolateRight: 'clamp' })
      : interpolate(frame, [240, 330], [1.05, 1.0], { extrapolateRight: 'clamp' });

  const b08Enter = move(frame, 240, 26, 'heavy');
  const b07Exit = 1 - move(frame, 232, 20, 'leave');
  const wireConnect = move(frame, 75, 65, 'reveal');
  const promptHop = move(frame, 285, 45, 'land');

  let cursorX = 1385;
  let cursorY = 76;
  let cursorClick = 0;
  let cursorLabel: string | undefined;

  if (frame < 85) {
    const p = move(frame, 0, 24, 'land');
    cursorX = interpolate(p, [0, 1], [1160, 1410]);
    cursorY = interpolate(p, [0, 1], [240, 74]);
    cursorClick = frame >= 12 && frame <= 32 ? (frame - 12) / 20 : 0;
    cursorLabel = 'Connect AI';
  } else if (frame < 240) {
    const p = move(frame, 95, 48, 'land');
    cursorX = interpolate(p, [0, 1], [1410, 1200]);
    cursorY = interpolate(p, [0, 1], [74, 466]);
    cursorLabel = 'MCP Ready';
  } else {
    const p = move(frame, 250, 48, 'land');
    cursorX = interpolate(p, [0, 1], [1200, 345]);
    cursorY = interpolate(p, [0, 1], [466, 434]);
    cursorClick = frame >= 306 && frame <= 328 ? (frame - 306) / 22 : 0;
    cursorLabel = 'Copy as prompt';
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
        <div style={{ position: 'absolute', left: 120, right: 120, top: 44, zIndex: 10 }}>
          <CanvasTopBar title="Settings · Connect AI" activeMode="Storyboard" connectActive={frame >= 80} />
        </div>

        {/* BEAT B07: Connect AI / MCP + Claude / ChatGPT / Coding Agent */}
        {b07Exit > 0.01 && (
          <div style={{ position: 'absolute', inset: 0, opacity: b07Exit }}>
            <div
              style={{
                position: 'absolute',
                left: 165,
                right: 165,
                top: 170,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <DisplayHeadline
                text={frame < 85 ? 'Plug in via MCP.' : 'Your own AI.'}
                fontSize={80}
                align="left"
              />
              <BuddyActor
                role="research"
                expression={frame >= 95 ? 'working' : 'pointing'}
                size={104}
                frame={frame}
                statusChip={frame >= 95 ? 'MCP · CONNECTED' : 'MCP · BRIDGE'}
              />
            </div>

            {frame < 90 && (
              <div
                style={{
                  position: 'absolute',
                  left: 165,
                  right: 165,
                  top: 340,
                  display: 'flex',
                  gap: 36,
                  alignItems: 'stretch',
                }}
              >
                <div
                  style={{
                    flex: 1,
                    padding: 28,
                    borderRadius: RADII.lg,
                    background: COLORS.surface,
                    border: `1px solid ${COLORS.line}`,
                    boxShadow: SHADOWS.shadow2,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: 18,
                  }}
                >
                  <div style={{ fontFamily: FONTS.mono, fontSize: 13, fontWeight: 700, color: COLORS.accentInk }}>
                    SETTINGS · MCP ENDPOINT
                  </div>
                  <div
                    style={{
                      padding: '16px 20px',
                      borderRadius: RADII.md,
                      background: COLORS.surfaceSunk,
                      border: `1px solid ${COLORS.lineStrong}`,
                      fontFamily: FONTS.mono,
                      fontSize: 16,
                      fontWeight: 600,
                      color: COLORS.ink,
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                    }}
                  >
                    <span>https://canvas.jadisatu.cloud/mcp</span>
                    <span
                      style={{
                        padding: '6px 14px',
                        borderRadius: RADII.pill,
                        background: COLORS.ink,
                        color: COLORS.surface,
                        fontFamily: FONTS.sans,
                        fontSize: 13,
                        fontWeight: 600,
                      }}
                    >
                      Copy URL
                    </span>
                  </div>
                  <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                    {['Claude', 'ChatGPT', 'Cursor', 'Codex', 'Gemini'].map((tab, idx) => (
                      <div
                        key={tab}
                        style={{
                          padding: '8px 16px',
                          borderRadius: RADII.pill,
                          background: idx === 0 ? COLORS.tint : COLORS.paper,
                          border: `1px solid ${idx === 0 ? COLORS.accent : COLORS.line}`,
                          fontSize: 15,
                          fontWeight: 600,
                          color: idx === 0 ? COLORS.accentInk : COLORS.ink,
                        }}
                      >
                        {tab}
                      </div>
                    ))}
                  </div>
                </div>

                <UiPlaceholderCard
                  variant="mcp-connect"
                  badge="UI SKETCH · MCP CONNECT"
                  title="Agent Tool Bridge"
                  subtitle="OAuth & MCP live session"
                  width={540}
                  elevated
                />
              </div>
            )}

            {frame >= 90 && (
              <div style={{ position: 'absolute', inset: 0 }}>
                <svg width="1920" height="1080" viewBox="0 0 1920 1080" fill="none" style={{ position: 'absolute', inset: 0 }}>
                  {[430, 590, 750].map((yPos, i) => (
                    <path
                      key={i}
                      d={`M 620 ${yPos} C 820 ${yPos}, 880 590, 1080 590`}
                      stroke={COLORS.accent}
                      strokeWidth="3.5"
                      strokeLinecap="round"
                      strokeDasharray="620"
                      strokeDashoffset={620 * (1 - wireConnect)}
                    />
                  ))}
                </svg>

                <div style={{ position: 'absolute', left: 210, top: 375, display: 'flex', flexDirection: 'column', gap: 38 }}>
                  {[
                    { name: 'Claude', sub: 'Anthropic MCP', color: '#E85D2A', code: 'CL' },
                    { name: 'ChatGPT', sub: 'Custom Connector', color: '#141414', code: 'GP' },
                    { name: 'Coding Agent', sub: 'Codex · Cursor · Gemini', color: '#7B5CE1', code: 'AG' },
                  ].map((agent) => (
                    <div
                      key={agent.name}
                      style={{
                        width: 410,
                        padding: '18px 22px',
                        borderRadius: RADII.lg,
                        background: COLORS.surface,
                        border: `1.5px solid ${COLORS.lineStrong}`,
                        boxShadow: SHADOWS.shadow1,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                        <div
                          style={{
                            width: 44,
                            height: 44,
                            borderRadius: 12,
                            background: agent.color,
                            color: COLORS.surface,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            fontFamily: FONTS.mono,
                            fontSize: 15,
                            fontWeight: 700,
                          }}
                        >
                          {agent.code}
                        </div>
                        <div>
                          <div style={{ fontSize: 20, fontWeight: 600, color: COLORS.ink }}>{agent.name}</div>
                          <div style={{ fontFamily: FONTS.mono, fontSize: 12, color: COLORS.ink2 }}>{agent.sub}</div>
                        </div>
                      </div>
                      <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.success }}>
                        LINKED
                      </span>
                    </div>
                  ))}
                </div>

                <div
                  style={{
                    position: 'absolute',
                    left: 1080,
                    top: 430,
                    width: 640,
                    padding: 32,
                    borderRadius: RADII.lg,
                    background: COLORS.surface,
                    border: `2px solid ${COLORS.accent}`,
                    boxShadow: SHADOWS.shadow2,
                    display: 'flex',
                    flexDirection: 'column',
                    gap: 18,
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span
                      style={{
                        padding: '5px 14px',
                        borderRadius: RADII.pill,
                        background: '#E6F5EC',
                        color: COLORS.success,
                        fontFamily: FONTS.mono,
                        fontSize: 13,
                        fontWeight: 700,
                      }}
                    >
                      MCP CONNECTED
                    </span>
                    <span style={{ fontFamily: FONTS.mono, fontSize: 13, fontWeight: 600, color: COLORS.ink2 }}>
                      YOUR SUBSCRIPTION
                    </span>
                  </div>
                  <div style={{ fontSize: 30, fontWeight: 600, color: COLORS.ink, lineHeight: 1.2 }}>
                    Your agents read &amp; edit the board directly.
                  </div>
                  <div
                    style={{
                      padding: '12px 16px',
                      borderRadius: RADII.md,
                      background: COLORS.surfaceSunk,
                      fontFamily: FONTS.mono,
                      fontSize: 14,
                      color: COLORS.ink2,
                    }}
                  >
                    Zero token markup · Zero extra AI plan
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* BEAT B08 (kf3): Copy as prompt round-trip */}
        {b08Enter > 0.01 && (
          <div style={{ position: 'absolute', inset: 0, opacity: b08Enter }}>
            <div
              style={{
                position: 'absolute',
                left: 165,
                right: 165,
                top: 170,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}
            >
              <DisplayHeadline text="Copy as prompt." fontSize={82} align="left" />
              <BuddyActor
                role="build"
                expression="proud"
                size={104}
                frame={frame}
                statusChip="ZERO MARKUP"
              />
            </div>

            {/* Dashed connector arc across center gap */}
            <svg width="1920" height="1080" viewBox="0 0 1920 1080" fill="none" style={{ position: 'absolute', inset: 0 }}>
              <path
                d="M 730 565 C 860 565, 980 565, 1170 565"
                stroke={COLORS.accent}
                strokeWidth="3"
                strokeDasharray="8 8"
              />
            </svg>

            {/* Left: Selected Card + Toolbar */}
            <div
              style={{
                position: 'absolute',
                left: 175,
                top: 405,
                width: 550,
                display: 'flex',
                flexDirection: 'column',
                gap: 16,
              }}
            >
              <div
                style={{
                  alignSelf: 'flex-start',
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 8,
                  padding: 8,
                  borderRadius: RADII.pill,
                  background: COLORS.surface,
                  border: `1px solid ${COLORS.lineStrong}`,
                  boxShadow: SHADOWS.shadow2,
                }}
              >
                <span style={{ padding: '8px 14px', fontSize: 14, fontWeight: 600, color: COLORS.ink2 }}>
                  Duplicate
                </span>
                <span
                  style={{
                    padding: '8px 18px',
                    borderRadius: RADII.pill,
                    background: COLORS.ink,
                    color: COLORS.surface,
                    fontSize: 14,
                    fontWeight: 600,
                  }}
                >
                  Copy as prompt
                </span>
              </div>

              <div
                style={{
                  padding: 26,
                  borderRadius: RADII.lg,
                  background: COLORS.surface,
                  border: `2px solid ${COLORS.accent}`,
                  boxShadow: SHADOWS.shadow2,
                }}
              >
                <div style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.accentInk, marginBottom: 8 }}>
                  SELECTED CARD · FRAME 02
                </div>
                <div style={{ fontSize: 24, fontWeight: 600, color: COLORS.ink, marginBottom: 8 }}>
                  Hero Hook Sequence
                </div>
                <div style={{ fontSize: 16, color: COLORS.ink2 }}>
                  Structured layout + coordinates exported cleanly as context.
                </div>
              </div>
            </div>

            {/* Travelling Prompt Payload Chip centered cleanly in the gap (x: 780..1120) */}
            <div
              style={{
                position: 'absolute',
                left: 800 + promptHop * 70,
                top: 540 - Math.sin(promptHop * Math.PI) * 52,
                zIndex: 5,
                padding: '12px 20px',
                borderRadius: RADII.pill,
                background: COLORS.tint,
                border: `1.5px solid ${COLORS.accent}`,
                boxShadow: SHADOWS.shadow2,
                fontFamily: FONTS.mono,
                fontSize: 14,
                fontWeight: 700,
                color: COLORS.accentInk,
                whiteSpace: 'nowrap',
              }}
            >
              PROMPT CHIP → AGENT
            </div>

            {/* Right: Updated Storyboard Card */}
            <div
              style={{
                position: 'absolute',
                left: 1175,
                top: 415,
                width: 575,
                padding: 28,
                borderRadius: RADII.lg,
                background: COLORS.surface,
                border: `1.5px solid ${COLORS.lineStrong}`,
                boxShadow: SHADOWS.shadow2,
                display: 'flex',
                flexDirection: 'column',
                gap: 16,
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.success }}>
                  LIVE AGENT UPDATE · V2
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
                  NO TOKEN MARKUP
                </span>
              </div>
              <div
                style={{
                  height: 150,
                  borderRadius: RADII.md,
                  background: COLORS.paper,
                  border: `1px solid ${COLORS.line}`,
                  padding: 18,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  gap: 10,
                }}
              >
                <div style={{ fontSize: 22, fontWeight: 600, color: COLORS.ink }}>
                  Storyboard updated in place.
                </div>
                <div style={{ fontFamily: FONTS.mono, fontSize: 14, color: COLORS.ink2 }}>
                  pacing: 3.0s · contrast: 17.2:1 · ready
                </div>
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
