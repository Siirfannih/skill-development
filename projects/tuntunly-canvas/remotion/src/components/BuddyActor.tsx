import React from 'react';
import { TuntunlyBuddy, type BuddyExpression, type BuddyRole } from './TuntunlyBuddy';
import { COLORS, FONTS, RADII, SHADOWS, buddyColors } from './tokens';

export type BuddyMount =
  | 'free'
  | 'docked-bottom-right'
  | 'docked-bottom-left'
  | 'peek-left'
  | 'peek-right'
  | 'peek-bottom';

export type BuddyActorProps = {
  role?: BuddyRole;
  expression?: BuddyExpression;
  size?: number;
  frame?: number;
  badge?: boolean;
  /** Optional speech bubble displayed above or beside buddy */
  speech?: string;
  bubblePosition?: 'top' | 'left' | 'right';
  /** Optional compact monospace/sans status chip below buddy */
  statusChip?: string;
  /** Optional actor center position (used with cursorPos for proximity bounce) */
  position?: { x: number; y: number };
  /** Optional cursor coordinates to trigger deterministic proximity scale/lift */
  cursorPos?: { x: number; y: number };
  proximityRadius?: number;
  /** Optional preset mount helper for docked or edge-peeking placement */
  mount?: BuddyMount;
  /** 0..1 progress for peek-* mounts (0 = tucked out, 1 = peeking in) */
  peekProgress?: number;
  scale?: number;
  opacity?: number;
  style?: React.CSSProperties;
};

const clamp01 = (v: number) => Math.min(1, Math.max(0, v));

export function getMountStyle(mount: BuddyMount, peekProgress = 1): React.CSSProperties {
  const p = clamp01(peekProgress);
  switch (mount) {
    case 'docked-bottom-right':
      return { position: 'absolute', right: 48, bottom: 42 };
    case 'docked-bottom-left':
      return { position: 'absolute', left: 48, bottom: 42 };
    case 'peek-left':
      return {
        position: 'absolute',
        left: -40 + p * 72,
        bottom: 140,
        transform: `rotate(${8 * p}deg)`,
      };
    case 'peek-right':
      return {
        position: 'absolute',
        right: -40 + p * 72,
        bottom: 140,
        transform: `rotate(${-8 * p}deg)`,
      };
    case 'peek-bottom':
      return {
        position: 'absolute',
        left: '50%',
        bottom: -68 + p * 92,
        transform: 'translateX(-50%)',
      };
    case 'free':
    default:
      return {};
  }
}

export const BuddyActor: React.FC<BuddyActorProps> = ({
  role = 'plan',
  expression = 'idle',
  size = 112,
  frame,
  badge = false,
  speech,
  bubblePosition = 'top',
  statusChip,
  position,
  cursorPos,
  proximityRadius = 180,
  mount = 'free',
  peekProgress = 1,
  scale = 1,
  opacity = 1,
  style,
}) => {
  let proximityBoost = 0;
  if (position && cursorPos && proximityRadius > 0) {
    const dist = Math.hypot(cursorPos.x - position.x, cursorPos.y - position.y);
    proximityBoost = clamp01(1 - dist / proximityRadius);
  }

  const resolvedScale = scale * (1 + proximityBoost * 0.08);
  const liftY = -proximityBoost * 6;
  const roleColor = buddyColors[role];
  const mountStyle = getMountStyle(mount, peekProgress);

  const bubbleElement = speech ? (
    <div
      style={{
        padding: '8px 14px',
        borderRadius: RADII.md,
        background: COLORS.surface,
        border: `1px solid ${COLORS.lineStrong}`,
        boxShadow: SHADOWS.shadow1,
        color: COLORS.ink,
        fontFamily: FONTS.sans,
        fontSize: 15,
        fontWeight: 500,
        lineHeight: 1.3,
        maxWidth: 260,
        whiteSpace: 'normal',
      }}
    >
      {speech}
    </div>
  ) : null;

  const isHorizontal = bubblePosition === 'left' || bubblePosition === 'right';

  return (
    <div
      style={{
        display: 'inline-flex',
        flexDirection: isHorizontal ? 'row' : 'column',
        alignItems: 'center',
        gap: 10,
        opacity,
        ...mountStyle,
        ...style,
      }}
    >
      {bubblePosition === 'left' && bubbleElement}
      {bubblePosition === 'top' && bubbleElement}

      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 8,
          transform: `translateY(${liftY}px) scale(${resolvedScale})`,
          transformOrigin: 'center bottom',
        }}
      >
        <TuntunlyBuddy
          role={role}
          expression={expression}
          size={size}
          frame={frame}
          badge={badge}
        />
        {statusChip && (
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 6,
              padding: '4px 10px',
              borderRadius: RADII.pill,
              background: COLORS.surface,
              border: `1px solid ${COLORS.line}`,
              boxShadow: SHADOWS.shadow1,
              fontFamily: FONTS.mono,
              fontSize: 11,
              fontWeight: 700,
              color: COLORS.ink,
              letterSpacing: '0.05em',
              textTransform: 'uppercase',
            }}
          >
            <span
              style={{
                width: 7,
                height: 7,
                borderRadius: RADII.pill,
                background: roleColor,
              }}
            />
            {statusChip}
          </div>
        )}
      </div>

      {bubblePosition === 'right' && bubbleElement}
    </div>
  );
};
