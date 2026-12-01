import React from 'react';
import { AbsoluteFill } from 'remotion';
import { COLORS, FONTS, RADII, SHADOWS } from './tokens';

export type PaperCanvasProps = {
  /** Camera parallax offset applied at 0.2x to the dot grid (L1) */
  panX?: number;
  panY?: number;
  showDots?: boolean;
  children?: React.ReactNode;
};

/** L1 World Base: #F9F7F3 paper + crisp 24px #E7E4DE dot grid. */
export const PaperCanvas: React.FC<PaperCanvasProps> = ({
  panX = 0,
  panY = 0,
  showDots = true,
  children,
}) => {
  const ox = ((panX * 0.2) % 24 + 24) % 24;
  const oy = ((panY * 0.2) % 24 + 24) % 24;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: COLORS.paper,
        fontFamily: FONTS.sans,
        color: COLORS.ink,
        overflow: 'hidden',
      }}
    >
      {showDots && (
        <div
          style={{
            position: 'absolute',
            inset: -48,
            backgroundImage: `radial-gradient(${COLORS.lineStrong} 1.2px, transparent 1.2px)`,
            backgroundSize: '24px 24px',
            backgroundPosition: `${ox}px ${oy}px`,
            opacity: 0.55,
            pointerEvents: 'none',
          }}
        />
      )}
      {children}
    </AbsoluteFill>
  );
};

export type DisplayHeadlineProps = {
  text: string;
  accentWord?: string;
  fontSize?: number;
  align?: 'left' | 'center';
  style?: React.CSSProperties;
};

/** Crisp Geist 600 display headline (<= 4 words, zero glow, zero scrim). */
export const DisplayHeadline: React.FC<DisplayHeadlineProps> = ({
  text,
  accentWord,
  fontSize = 80,
  align = 'center',
  style,
}) => {
  if (!accentWord || !text.includes(accentWord)) {
    return (
      <div
        style={{
          fontFamily: FONTS.sans,
          fontSize,
          fontWeight: 600,
          letterSpacing: '-0.032em',
          lineHeight: 1.05,
          color: COLORS.ink,
          textAlign: align,
          ...style,
        }}
      >
        {text}
      </div>
    );
  }

  const [before, after] = text.split(accentWord);
  return (
    <div
      style={{
        fontFamily: FONTS.sans,
        fontSize,
        fontWeight: 600,
        letterSpacing: '-0.032em',
        lineHeight: 1.05,
        color: COLORS.ink,
        textAlign: align,
        ...style,
      }}
    >
      {before}
      <span
        style={{
          display: 'inline-block',
          padding: '2px 16px 6px',
          borderRadius: RADII.md,
          background: COLORS.tint,
          color: COLORS.accentInk,
          border: `1.5px solid ${COLORS.accent}`,
        }}
      >
        {accentWord}
      </span>
      {after}
    </div>
  );
};

export type CanvasMode = 'Board' | 'Sketch' | 'Storyboard';

/** Authentic Tuntunly Canvas top navigation bar (100% English UI labels). */
export const CanvasTopBar: React.FC<{
  title?: string;
  activeMode?: CanvasMode;
  connectActive?: boolean;
  style?: React.CSSProperties;
}> = ({ title = 'Launch Video · Canvas', activeMode = 'Board', connectActive = false, style }) => {
  const modes: CanvasMode[] = ['Board', 'Sketch', 'Storyboard'];
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '12px 20px',
        background: COLORS.surface,
        borderRadius: RADII.lg,
        border: `1px solid ${COLORS.line}`,
        boxShadow: SHADOWS.shadow1,
        fontFamily: FONTS.sans,
        ...style,
      }}
    >
      {/* Left: T mark + title */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
        <div
          style={{
            width: 34,
            height: 34,
            borderRadius: 10,
            background: COLORS.ink,
            color: COLORS.surface,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 700,
            fontSize: 18,
          }}
        >
          T
        </div>
        <div>
          <div style={{ fontSize: 16, fontWeight: 600, color: COLORS.ink, lineHeight: 1.2 }}>{title}</div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 11, fontWeight: 600, color: COLORS.ink2 }}>
            SAVED · WORKSPACE
          </div>
        </div>
      </div>

      {/* Center: Segmented mode switch */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 4,
          padding: 4,
          borderRadius: RADII.pill,
          background: COLORS.surfaceSunk,
          border: `1px solid ${COLORS.line}`,
        }}
      >
        {modes.map((m) => {
          const active = m === activeMode;
          return (
            <div
              key={m}
              style={{
                padding: '7px 18px',
                borderRadius: RADII.pill,
                background: active ? COLORS.ink : 'transparent',
                color: active ? COLORS.surface : COLORS.ink2,
                fontSize: 14,
                fontWeight: 600,
              }}
            >
              {m}
            </div>
          );
        })}
      </div>

      {/* Right: Connect AI + Export pills */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            padding: '8px 16px',
            borderRadius: RADII.pill,
            background: connectActive ? COLORS.tint : COLORS.surface,
            border: `1.5px solid ${connectActive ? COLORS.accent : COLORS.lineStrong}`,
            color: connectActive ? COLORS.accentInk : COLORS.ink,
            fontSize: 14,
            fontWeight: 600,
          }}
        >
          <span
            style={{
              width: 8,
              height: 8,
              borderRadius: RADII.pill,
              background: connectActive ? COLORS.success : COLORS.accent,
            }}
          />
          {connectActive ? 'MCP Connected' : 'Connect AI'}
        </div>
        <div
          style={{
            padding: '8px 18px',
            borderRadius: RADII.pill,
            background: COLORS.ink,
            color: COLORS.surface,
            fontSize: 14,
            fontWeight: 600,
          }}
        >
          + New
        </div>
      </div>
    </div>
  );
};

/** Crisp inline Tuntunly Wordmark using preloaded Geist + 4 Buddy role pills. */
export const TuntunlyWordmark: React.FC<{ scale?: number }> = ({ scale = 1 }) => {
  const barColors = ['#7B5CE1', '#7EBB3C', '#E85D2A', '#141414'];
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 18 * scale,
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 6 * scale }}>
        {barColors.map((c) => (
          <div
            key={c}
            style={{
              width: 12 * scale,
              height: 38 * scale,
              borderRadius: 6 * scale,
              background: c,
            }}
          />
        ))}
      </div>
      <span
        style={{
          fontFamily: FONTS.hero, // R8: wordmark = logo, tetap Geist
          fontSize: 48 * scale,
          fontWeight: 700,
          letterSpacing: '-0.035em',
          color: COLORS.ink,
          lineHeight: 1,
        }}
      >
        Tuntunly
      </span>
    </div>
  );
};
