import React from 'react';
import { TuntunlyBuddy, type BuddyExpression, type BuddyRole } from './TuntunlyBuddy';
import { COLORS, FONTS, RADII, SHADOWS } from './tokens';

export type UiSketchVariant =
  | 'document'
  | 'mcp-connect'
  | 'storyboard'
  | 'timeline'
  | 'video-render'
  | 'taste-gate'
  | 'custom';

export type UiPlaceholderCardProps = {
  variant?: UiSketchVariant;
  /** Override default monospace badge, e.g. "PREVIEW · VIDEO RENDER" */
  badge?: string;
  title?: string;
  subtitle?: string;
  statusLabel?: string;
  accentColor?: string;
  /** Optional circular TuntunlyBuddy avatar on top-right of placeholder card */
  buddyRole?: BuddyRole;
  buddyExpression?: BuddyExpression;
  buddyFrame?: number;
  width?: number | string;
  height?: number | string;
  elevated?: boolean;
  style?: React.CSSProperties;
  children?: React.ReactNode;
};

const VARIANT_DEFAULTS: Record<UiSketchVariant, { badge: string; title: string }> = {
  document: { badge: 'UI SKETCH · DOCUMENT', title: 'Workspace Brief' },
  'mcp-connect': { badge: 'UI SKETCH · MCP CONNECT', title: 'Agent Tool Bridge' },
  storyboard: { badge: 'UI SKETCH · STORYBOARD', title: 'Scene Frame Grid' },
  timeline: { badge: 'UI SKETCH · TIMELINE', title: 'Sequence & Audio Tracks' },
  'video-render': { badge: 'PREVIEW · LIVE MOTION', title: 'Rendered Video Export' },
  'taste-gate': { badge: 'PREVIEW · AI REVIEW', title: 'Taste Gate Check' },
  custom: { badge: 'UI SKETCH · PANEL', title: 'Canvas View' },
};

const SkeletonLine: React.FC<{ width: string; height?: number; color?: string }> = ({
  width,
  height = 10,
  color = COLORS.surfaceSunk,
}) => (
  <div
    style={{
      width,
      height,
      borderRadius: 6,
      background: color,
    }}
  />
);

const VariantWireframe: React.FC<{ variant: UiSketchVariant; accent: string }> = ({
  variant,
  accent,
}) => {
  switch (variant) {
    case 'document':
      return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 28, height: 28, borderRadius: 8, background: COLORS.tint }} />
            <SkeletonLine width="56%" height={14} color={COLORS.line} />
          </div>
          <div
            style={{
              padding: 14,
              borderRadius: RADII.md,
              border: `1px dashed ${COLORS.lineStrong}`,
              background: COLORS.paper,
              display: 'flex',
              flexDirection: 'column',
              gap: 9,
            }}
          >
            <SkeletonLine width="92%" />
            <SkeletonLine width="78%" />
            <SkeletonLine width="64%" />
          </div>
        </div>
      );

    case 'mcp-connect':
      return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {['Claude Code / Desktop', 'ChatGPT / Codex', 'Custom Agent CLI'].map((label, i) => (
            <div
              key={label}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '10px 14px',
                borderRadius: RADII.md,
                border: `1px ${i === 0 ? 'solid' : 'dashed'} ${i === 0 ? accent : COLORS.lineStrong}`,
                background: i === 0 ? COLORS.tint : COLORS.paper,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <div
                  style={{
                    width: 10,
                    height: 10,
                    borderRadius: RADII.pill,
                    background: i === 0 ? accent : COLORS.lineStrong,
                  }}
                />
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 15,
                    fontWeight: 600,
                    color: COLORS.ink,
                  }}
                >
                  {label}
                </span>
              </div>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 11,
                  fontWeight: 700,
                  color: i === 0 ? COLORS.accentInk : COLORS.ink2,
                }}
              >
                {i === 0 ? 'READY' : 'MCP'}
              </span>
            </div>
          ))}
        </div>
      );

    case 'storyboard':
      return (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 12 }}>
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              style={{
                padding: 10,
                borderRadius: RADII.md,
                border: `1px dashed ${i === 1 ? accent : COLORS.lineStrong}`,
                background: COLORS.paper,
                display: 'flex',
                flexDirection: 'column',
                gap: 8,
              }}
            >
              <div
                style={{
                  height: 64,
                  borderRadius: 8,
                  background: i === 1 ? COLORS.tint : COLORS.surfaceSunk,
                  border: `1px solid ${COLORS.line}`,
                }}
              />
              <SkeletonLine width="75%" height={8} color={COLORS.line} />
            </div>
          ))}
        </div>
      );

    case 'video-render':
      return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {/* 16:9 viewport preview box */}
          <div
            style={{
              height: 184,
              borderRadius: RADII.md,
              background: COLORS.paper,
              border: `1px solid ${COLORS.line}`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 10,
              position: 'relative',
            }}
          >
            <div
              style={{
                width: 52,
                height: 52,
                borderRadius: RADII.pill,
                background: COLORS.ink,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <svg width={18} height={20} viewBox="0 0 18 20" fill="none">
                <path d="M3 2 L16 10 L3 18 Z" fill={COLORS.surface} />
              </svg>
            </div>
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 12,
                fontWeight: 700,
                color: COLORS.ink2,
                letterSpacing: '0.04em',
              }}
            >
              1080P · 30 FPS · REMOTION MP4
            </span>
          </div>

          {/* Scrubber track */}
          <div
            style={{
              padding: '10px 12px',
              borderRadius: RADII.sm,
              background: COLORS.surfaceSunk,
              display: 'flex',
              alignItems: 'center',
              gap: 12,
            }}
          >
            <div style={{ flex: 1, height: 6, borderRadius: RADII.pill, background: COLORS.lineStrong, position: 'relative' }}>
              <div style={{ width: '58%', height: '100%', borderRadius: RADII.pill, background: accent }} />
              <div
                style={{
                  position: 'absolute',
                  left: '58%',
                  top: -5,
                  width: 16,
                  height: 16,
                  borderRadius: RADII.pill,
                  background: COLORS.surface,
                  border: `3px solid ${accent}`,
                  transform: 'translateX(-50%)',
                }}
              />
            </div>
            <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 700, color: COLORS.ink }}>
              00:28 / 01:11
            </span>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontFamily: FONTS.mono, fontSize: 12, fontWeight: 600, color: COLORS.ink2 }}>
              SINGLE CODEBASE RENDER
            </span>
            <div
              style={{
                padding: '8px 16px',
                borderRadius: RADII.pill,
                background: COLORS.ink,
                color: COLORS.surface,
                fontFamily: FONTS.sans,
                fontSize: 14,
                fontWeight: 600,
              }}
            >
              Export MP4
            </div>
          </div>
        </div>
      );

    case 'taste-gate':
      return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {[
            { name: 'Hierarchy', state: 'PASS' },
            { name: 'Contrast', state: 'PASS' },
            { name: 'Spacing', state: 'PASS' },
            { name: 'Focus', state: 'PASS' },
          ].map((item) => (
            <div
              key={item.name}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '10px 14px',
                borderRadius: RADII.md,
                background: COLORS.paper,
                border: `1px solid ${COLORS.line}`,
              }}
            >
              <span style={{ fontSize: 16, fontWeight: 600, color: COLORS.ink }}>{item.name}</span>
              <span
                style={{
                  padding: '3px 10px',
                  borderRadius: RADII.pill,
                  background: '#E6F5EC',
                  color: COLORS.success,
                  fontFamily: FONTS.mono,
                  fontSize: 12,
                  fontWeight: 700,
                }}
              >
                {item.state}
              </span>
            </div>
          ))}
        </div>
      );

    case 'timeline':
      return (
        <div
          style={{
            padding: 12,
            borderRadius: RADII.md,
            border: `1px dashed ${COLORS.lineStrong}`,
            background: COLORS.paper,
            display: 'flex',
            flexDirection: 'column',
            gap: 10,
          }}
        >
          <div style={{ display: 'flex', gap: 8 }}>
            <div style={{ width: '34%', height: 22, borderRadius: 6, background: COLORS.tint, border: `1px solid ${accent}` }} />
            <div style={{ width: '44%', height: 22, borderRadius: 6, background: COLORS.surfaceSunk, border: `1px solid ${COLORS.line}` }} />
            <div style={{ width: '18%', height: 22, borderRadius: 6, background: COLORS.surfaceSunk, border: `1px solid ${COLORS.line}` }} />
          </div>
          <div style={{ display: 'flex', gap: 8 }}>
            <div style={{ width: '62%', height: 14, borderRadius: 6, background: COLORS.line }} />
            <div style={{ width: '32%', height: 14, borderRadius: 6, background: COLORS.line }} />
          </div>
        </div>
      );

    case 'custom':
    default:
      return (
        <div
          style={{
            padding: 16,
            borderRadius: RADII.md,
            border: `1px dashed ${COLORS.lineStrong}`,
            background: COLORS.paper,
            display: 'flex',
            flexDirection: 'column',
            gap: 10,
          }}
        >
          <SkeletonLine width="82%" />
          <SkeletonLine width="64%" />
        </div>
      );
  }
};

export const UiPlaceholderCard: React.FC<UiPlaceholderCardProps> = ({
  variant = 'document',
  badge,
  title,
  subtitle,
  statusLabel,
  accentColor = COLORS.accent,
  buddyRole,
  buddyExpression = 'working',
  buddyFrame,
  width = 480,
  height,
  elevated = false,
  style,
  children,
}) => {
  const defaults = VARIANT_DEFAULTS[variant];
  const resolvedBadge = badge ?? defaults.badge;
  const resolvedTitle = title ?? defaults.title;

  return (
    <div
      style={{
        width,
        height,
        background: COLORS.surface,
        borderRadius: RADII.lg,
        border: `1.5px dashed ${COLORS.lineStrong}`,
        boxShadow: elevated ? SHADOWS.shadow2 : SHADOWS.shadow1,
        padding: 24,
        boxSizing: 'border-box',
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
        fontFamily: FONTS.sans,
        ...style,
      }}
    >
      {/* Header strip: uppercase mono eyebrow pill + optional status or Buddy badge */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 12,
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 7,
            padding: '4px 10px',
            borderRadius: RADII.pill,
            background: COLORS.tint,
            color: COLORS.accentInk,
            fontFamily: FONTS.mono,
            fontSize: 12,
            fontWeight: 700,
            letterSpacing: '0.05em',
          }}
        >
          <span
            style={{
              width: 6,
              height: 6,
              borderRadius: RADII.pill,
              background: accentColor,
            }}
          />
          {resolvedBadge}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          {statusLabel && (
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 12,
                fontWeight: 600,
                color: COLORS.ink2,
                letterSpacing: '0.04em',
              }}
            >
              {statusLabel}
            </span>
          )}
          {buddyRole && (
            <TuntunlyBuddy
              role={buddyRole}
              expression={buddyExpression}
              size={34}
              frame={buddyFrame}
              badge
            />
          )}
        </div>
      </div>

      {/* Card title & subtitle */}
      <div>
        <div
          style={{
            fontSize: 22,
            fontWeight: 600,
            color: COLORS.ink,
            letterSpacing: '-0.02em',
            lineHeight: 1.2,
          }}
        >
          {resolvedTitle}
        </div>
        {subtitle && (
          <div
            style={{
              marginTop: 4,
              fontSize: 15,
              fontWeight: 400,
              color: COLORS.ink2,
              lineHeight: 1.4,
            }}
          >
            {subtitle}
          </div>
        )}
      </div>

      {/* Variant wireframe or custom slotted content */}
      {children ?? <VariantWireframe variant={variant} accent={accentColor} />}
    </div>
  );
};
