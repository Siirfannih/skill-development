import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { COLORS, FONTS } from '../components/tokens';
import { clamp01, lerp, move } from '../lib/curves';
import { DirectionalBlur } from '../lib/ae-primitives/inti/DirectionalBlur';
import { PEGAS } from '../lib/ae-primitives/presets';
import { SpatialAnchorCamera, type FocalKey } from '../lib/ae-primitives/kamera/SpatialAnchorCamera';
import { LinearThemeBg } from './shared';

const WORLD_WIDTH = 4200;
const WORLD_HEIGHT = 1080;

// Macro C04 close-up pan left-to-right across 275px "starts messy.":
// - f=21 (F02a): giant "starts " fills viewport with live left-trailing DirectionalBlur
// - f=63 (F02b): camera settles sharp on massive #7B5CE1 "messy."
const CAMERA_PATH: FocalKey[] = [
  { at: 0, fx: 0.25, fy: 0.5, s: 1.48, ax: 0.45, ay: 0.5, drift: 0.015 },
  {
    at: 4,
    fx: 0.39,
    fy: 0.5,
    s: 1.58,
    ax: 0.56,
    ay: 0.5,
    drift: 0.015,
    pegas: { damping: 22, stiffness: 98, mass: 1 },
  },
  {
    at: 34,
    fx: 0.605,
    fy: 0.5,
    s: 1.66,
    ax: 0.5,
    ay: 0.5,
    drift: 0.018,
    pegas: PEGAS.jangkar,
  },
];

export const V02StartMessy: React.FC = () => {
  const frame = useCurrentFrame();

  // Organic tilt follow during rapid close-up pan, settling to 0 deg on "messy."
  const tiltDeg = interpolate(frame, [0, 21, 52, 63, 89], [-1.5, -0.8, 0.25, 0, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Left-edge trailing motion blur on "starts" + velocity handoff from V01 dive (f0..f8)
  const entryDecel = move(frame, 0, 8, 'land');
  const entryScale = lerp(1.16, 1, entryDecel);
  const entryBlur = lerp(12, 0, clamp01(frame / 7));
  const startsTrailBlur = Math.max(
    entryBlur,
    interpolate(frame, [6, 21, 42], [2.8, 3.2, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    }),
  );

  // "messy." glides into view cleanly as camera tracks onto it
  const messyReveal = move(frame, 15, 22, 'reveal');
  const messyShiftY = (1 - messyReveal) * 38;

  // Exit push momentum in the final 10 frames before cut to V03
  const exitPush = move(frame, 78, 11, 'leave');
  const exitScale = 1 + exitPush * 0.08;

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <LinearThemeBg variant="lightBottom" dotGrid dotOpacity={0.45} panX={-frame * 1.4} panY={0} />

      <AbsoluteFill
        style={{
          transform: `rotate(${tiltDeg}deg) scale(${entryScale * exitScale})`,
          transformOrigin: '50% 50%',
        }}
      >
        <SpatialAnchorCamera smooth={3.6}
          path={CAMERA_PATH}
          contentWidth={WORLD_WIDTH}
          contentHeight={WORLD_HEIGHT}
          shutter={210}
          maxBlur={16}
          opaque={false}
        >
          <div
            style={{
              width: WORLD_WIDTH,
              height: WORLD_HEIGHT,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              paddingBottom: 80, // R7d optical lift ke ~47%
              boxSizing: 'border-box',
            }}
          >
            <div
              style={{
                display: 'inline-flex',
                alignItems: 'baseline',
                fontFamily: FONTS.sans,
                fontSize: 275,
                letterSpacing: '-0.045em',
                lineHeight: 0.95,
                whiteSpace: 'nowrap',
              }}
            >
              <DirectionalBlur angle={0} amount={startsTrailBlur} fill={false}>
                <span
                  style={{
                    color: COLORS.ink,
                    fontWeight: 500,
                    display: 'inline-block',
                    paddingRight: '0.26em',
                  }}
                >
                  starts
                </span>
              </DirectionalBlur>

              <span
                style={{
                  display: 'inline-block',
                  overflow: 'hidden',
                  verticalAlign: 'baseline',
                  padding: '22px 14px',
                  margin: '-22px -14px',
                }}
              >
                <span
                  style={{
                    color: COLORS.accent,
                    fontWeight: 800,
                    display: 'inline-block',
                    transform: `translateY(${messyShiftY}px)`,
                    opacity: interpolate(messyReveal, [0, 0.25, 1], [0.25, 0.9, 1]),
                  }}
                >
                  messy.
                </span>
              </span>
            </div>
          </div>
        </SpatialAnchorCamera>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
