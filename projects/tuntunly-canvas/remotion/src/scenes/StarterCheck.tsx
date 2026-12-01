import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { move } from '../lib/curves';
import {
  BuddyActor,
  COLORS,
  FONTS,
  InteractiveCursor,
  RADII,
  SAFE_FRAME,
  UiPlaceholderCard,
} from '../components';

export const StarterCheck: React.FC = () => {
  const frame = useCurrentFrame();
  const enter = move(frame, 0, 18, 'reveal');

  return (
    <AbsoluteFill
      style={{
        background: COLORS.paper,
        fontFamily: FONTS.sans,
        color: COLORS.ink,
      }}
    >
      {/* Safe frame architectural guide */}
      <div
        style={{
          position: 'absolute',
          left: SAFE_FRAME.xMin,
          top: SAFE_FRAME.yMin,
          width: SAFE_FRAME.width,
          height: SAFE_FRAME.height,
          border: `1px dashed ${COLORS.lineStrong}`,
          borderRadius: RADII.xl,
          boxSizing: 'border-box',
          padding: 44,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          opacity: 0.45 + 0.55 * enter,
        }}
      >
        {/* Top bar */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            <div
              style={{
                display: 'inline-block',
                padding: '5px 12px',
                borderRadius: RADII.pill,
                background: COLORS.tint,
                color: COLORS.accentInk,
                fontFamily: FONTS.mono,
                fontSize: 13,
                fontWeight: 700,
                letterSpacing: '0.06em',
              }}
            >
              TUNTUNLY CANVAS · PHASE 3A SMOKE CHECK
            </div>
            <h1
              style={{
                margin: '16px 0 8px',
                fontSize: 64,
                fontWeight: 700,
                letterSpacing: '-0.03em',
                lineHeight: 1.05,
                color: COLORS.ink,
              }}
            >
              One codebase, still to motion.
            </h1>
            <p
              style={{
                margin: 0,
                fontSize: 24,
                fontWeight: 400,
                color: COLORS.ink2,
                lineHeight: 1.4,
              }}
            >
              Geist + JetBrains Mono + AE-Primitives + Buddy &amp; Cursor primitives verified.
            </p>
          </div>

          <BuddyActor
            role="plan"
            expression="pointing"
            size={112}
            frame={frame}
            speech="Phase 3A scaffold ready."
            bubblePosition="left"
            statusChip="PLAN · READY"
          />
        </div>

        {/* Center row of UI placeholder cards */}
        <div style={{ display: 'flex', gap: 28, alignItems: 'stretch' }}>
          <UiPlaceholderCard
            variant="document"
            subtitle="Brief & script structure slot"
            width={500}
            elevated
          />
          <UiPlaceholderCard
            variant="storyboard"
            subtitle="Single-source Remotion frames"
            width={540}
          />
          <UiPlaceholderCard
            variant="mcp-connect"
            subtitle="Live workspace bridge"
            width={404}
          />
        </div>

        {/* Bottom footer metadata */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            fontFamily: FONTS.mono,
            fontSize: 13,
            fontWeight: 600,
            color: COLORS.ink3,
          }}
        >
          <span>SAFE FRAME 165..1755 × 140..935</span>
          <span>1920×1080 · 30 FPS · PAPER #F9F7F3</span>
        </div>
      </div>

      {/* Interactive cursor with drag selection + click pulse */}
      <InteractiveCursor
        x={760}
        y={520}
        label="Inspect storyboard"
        clickProgress={0.45}
        dragRect={{
          x: 725,
          y: 412,
          width: 540,
          height: 258,
          label: 'SELECTED · STORYBOARD',
        }}
      />
    </AbsoluteFill>
  );
};
