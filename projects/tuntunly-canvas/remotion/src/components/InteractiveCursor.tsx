import React from 'react';
import { COLORS, FONTS, RADII, SHADOWS } from './tokens';

export type CursorDragRect = {
  x: number;
  y: number;
  width: number;
  height: number;
  color?: string;
  label?: string;
};

export type InteractiveCursorProps = {
  /** Tip X coordinate in composition pixels */
  x: number;
  /** Tip Y coordinate in composition pixels */
  y: number;
  /** Optional speech / action pill attached next to pointer */
  label?: string;
  pillBg?: string;
  pillColor?: string;
  pillBorder?: string;
  /** Optional click pulse progress 0..1 (0 = inactive, >0 expands ring + subtle press) */
  clickProgress?: number;
  /** Optional drag selection outline rendered on canvas */
  dragRect?: CursorDragRect;
  /** Subtle travel rotation angle in degrees */
  tiltDeg?: number;
  /** Pointer scale multiplier */
  scale?: number;
  /** Pointer size in px (height ~1.25x width) */
  size?: number;
  /** Pointer fill & stroke colors */
  fill?: string;
  stroke?: string;
  opacity?: number;
  style?: React.CSSProperties;
};

const clamp01 = (v: number) => Math.min(1, Math.max(0, v));

export const InteractiveCursor: React.FC<InteractiveCursorProps> = ({
  x,
  y,
  label,
  pillBg = COLORS.accent,
  pillColor = COLORS.surface,
  pillBorder = 'rgba(20, 20, 20, 0.14)',
  clickProgress = 0,
  dragRect,
  tiltDeg = 0,
  scale = 1,
  size = 28,
  fill = COLORS.ink,
  stroke = COLORS.surface,
  opacity = 1,
  style,
}) => {
  const cp = clamp01(clickProgress);
  const pressScale = cp > 0 ? 1 - 0.1 * Math.sin(Math.PI * cp) : 1;
  const ringRadius = 10 + cp * 34;
  const ringOpacity = cp > 0 ? (1 - cp) * 0.65 : 0;
  const ringStrokeWidth = 2.5 - cp * 1.2;

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        pointerEvents: 'none',
        opacity,
        ...style,
      }}
    >
      {dragRect && (
        <div
          style={{
            position: 'absolute',
            left: dragRect.x,
            top: dragRect.y,
            width: dragRect.width,
            height: dragRect.height,
            borderRadius: RADII.md,
            border: `2px dashed ${dragRect.color ?? COLORS.accent}`,
            background: 'rgba(123, 92, 225, 0.05)',
            boxSizing: 'border-box',
          }}
        >
          {/* Four corner selection handles */}
          {[
            { left: -5, top: -5 },
            { right: -5, top: -5 },
            { left: -5, bottom: -5 },
            { right: -5, bottom: -5 },
          ].map((pos, idx) => (
            <div
              key={idx}
              style={{
                position: 'absolute',
                width: 9,
                height: 9,
                borderRadius: 2,
                background: COLORS.surface,
                border: `2px solid ${dragRect.color ?? COLORS.accent}`,
                ...pos,
              }}
            />
          ))}
          {dragRect.label && (
            <div
              style={{
                position: 'absolute',
                left: 10,
                top: -26,
                padding: '2px 8px',
                borderRadius: 6,
                background: dragRect.color ?? COLORS.accent,
                color: COLORS.surface,
                fontFamily: FONTS.mono,
                fontSize: 12,
                fontWeight: 700,
                letterSpacing: '0.04em',
              }}
            >
              {dragRect.label}
            </div>
          )}
        </div>
      )}

      {/* Click ripple ring centered at pointer tip (x, y) */}
      {cp > 0 && (
        <svg
          width={100}
          height={100}
          viewBox="-50 -50 100 100"
          style={{
            position: 'absolute',
            left: x - 50,
            top: y - 50,
            overflow: 'visible',
          }}
        >
          <circle
            cx={0}
            cy={0}
            r={ringRadius}
            fill="none"
            stroke={pillBg}
            strokeWidth={ringStrokeWidth}
            opacity={ringOpacity}
            style={{ filter: 'drop-shadow(0 0 6px rgba(123, 92, 225, 0.55))' }}
          />
          <circle
            cx={0}
            cy={0}
            r={Math.max(3, ringRadius * 0.48)}
            fill={pillBg}
            opacity={ringOpacity * 0.30}
          />
        </svg>
      )}

      {/* Pointer arrow + optional pill */}
      <div
        style={{
          position: 'absolute',
          left: x,
          top: y,
          transform: `scale(${scale * pressScale}) rotate(${tiltDeg.toFixed(2)}deg)`,
          transformOrigin: '0 0',
        }}
      >
        <svg
          width={size}
          height={size * 1.25}
          viewBox="0 0 24 30"
          fill="none"
          style={{
            display: 'block',
            filter: `drop-shadow(0 ${cp > 0 ? 1.5 : 4}px ${cp > 0 ? 3 : 8}px rgba(20, 20, 20, ${cp > 0 ? 0.26 : 0.20}))`,
            overflow: 'visible',
          }}
        >
          <path
            d="M2.2 1.8 L2.2 23.6 L7.6 18.2 L11.4 26.8 L15.1 25.1 L11.3 16.5 L19.2 16.5 Z"
            fill={fill}
            stroke={stroke}
            strokeWidth={2}
            strokeLinejoin="round"
          />
        </svg>

        {label && (
          <div
            style={{
              position: 'absolute',
              left: size * 0.78,
              top: size * 0.82,
              padding: '6px 12px',
              borderRadius: RADII.pill,
              background: pillBg,
              color: pillColor,
              border: `1px solid ${pillBorder}`,
              boxShadow: SHADOWS.shadow1,
              fontFamily: FONTS.sans,
              fontSize: 15,
              fontWeight: 600,
              lineHeight: 1.2,
              whiteSpace: 'nowrap',
            }}
          >
            {label}
          </div>
        )}
      </div>
    </div>
  );
};
