import React, { useId } from 'react';

/**
 * Shared renderer for the three Buddy directions.
 * Principles (from the Grokbot study, not its shapes): one-colour body with a single
 * top-left light, no outline, no mouth, two pill eyes carry every expression.
 */
export type Expression = 'idle' | 'proud' | 'surprised' | 'blink';
export type Role = 'plan' | 'research' | 'build' | 'review';
export type ConceptProps = {
  expression: Expression;
  /** Rendered width & height in px (square 200×200 viewBox, feet on y=190). */
  size: number;
  /** Optional Remotion frame for deterministic breath & blink. */
  frame?: number;
  /** Defaults to 'plan'. Other roles are family sketches. */
  role?: Role;
  style?: React.CSSProperties;
};

export type Tone = { light: string; base: string; dark: string; eye: string };
export const TONES: Record<Role, Tone> = {
  plan: { light: '#A38DF6', base: '#7B5CE1', dark: '#5636C2', eye: '#FEFCF6' },
  research: { light: '#A6D866', base: '#7EBB3C', dark: '#5A9324', eye: '#FEFCF6' },
  build: { light: '#F98D5E', base: '#E85D2A', dark: '#C2431A', eye: '#FEFCF6' },
  review: { light: '#4A4A52', base: '#141414', dark: '#050505', eye: '#FEFCF6' },
};

export type EyeStyle = {
  /** pill width (viewBox units) */
  w: number;
  /** pill height */
  h: number;
  /** degrees; see mode */
  tilt: number;
  /** 'same' = both lean the same way (looking ahead); 'outward' = tops lean apart; 'upright' */
  mode: 'same' | 'outward';
};

export type RoleShape = {
  /** Union of these paths is the silhouette (no outline). */
  shapes: string[];
  /** Eye centres [left, right] */
  eyes: [[number, number], [number, number]];
  /** Optional per-role eye scale */
  eyeScale?: number;
};

const Eye: React.FC<{
  x: number;
  y: number;
  side: -1 | 1;
  st: EyeStyle;
  expr: Expression;
  color: string;
  k: number;
}> = ({ x, y, side, st, expr, color, k }) => {
  const w = st.w * k;
  const h = st.h * k;
  const baseAngle = st.mode === 'same' ? st.tilt : side * st.tilt;
  if (expr === 'proud') {
    // happy crescent: the pill bent upward
    const a = h * 0.3;
    const c = h * 0.16;
    const cy = y - h * 0.06;
    return (
      <path
        d={`M ${x - a} ${cy + c} Q ${x} ${cy - c * 2.3} ${x + a} ${cy + c}`}
        stroke={color}
        strokeWidth={w * 0.92}
        strokeLinecap="round"
        fill="none"
        transform={`rotate(${baseAngle * 0.5} ${x} ${cy})`}
      />
    );
  }
  if (expr === 'blink') {
    const L = h * 0.6;
    const T = w * 0.62;
    const ang = st.mode === 'same' ? st.tilt * 0.4 : side * 8;
    return (
      <rect
        x={x - L / 2}
        y={y + h * 0.12 - T / 2}
        width={L}
        height={T}
        rx={T / 2}
        fill={color}
        transform={`rotate(${ang} ${x} ${y + h * 0.12})`}
      />
    );
  }
  const big = expr === 'surprised';
  const ww = big ? w * 1.18 : w;
  const hh = big ? h * 1.12 : h;
  const cx = big ? x + side * w * 0.18 : x;
  const cy = big ? y - h * 0.14 : y;
  const ang = big ? baseAngle * 0.25 : baseAngle;
  return (
    <rect
      x={cx - ww / 2}
      y={cy - hh / 2}
      width={ww}
      height={hh}
      rx={ww / 2}
      fill={color}
      transform={`rotate(${ang} ${cx} ${cy})`}
    />
  );
};

export const BuddyFigure: React.FC<{
  shape: RoleShape;
  tone: Tone;
  eyeStyle: EyeStyle;
  expression: Expression;
  size: number;
  frame?: number;
  style?: React.CSSProperties;
  /** highlight centre (top-left light) */
  light?: [number, number];
}> = ({ shape, tone, eyeStyle, expression, size, frame, style, light = [64, 70] }) => {
  const id = useId().replace(/[^a-zA-Z0-9]/g, '');
  const blinkNow = frame !== undefined && expression === 'idle' && frame % 90 >= 84;
  const expr: Expression = blinkNow ? 'blink' : expression;
  const breath = frame !== undefined ? Math.sin(frame * 0.12) * 0.012 : 0;
  const s =
    expr === 'surprised'
      ? { sx: 0.965, sy: 1.05 }
      : expr === 'proud'
        ? { sx: 1.015, sy: 1.025 }
        : { sx: 1 - breath * 0.6, sy: 1 + breath };
  const k = shape.eyeScale ?? 1;
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 200 200"
      style={{ overflow: 'visible', display: 'block', ...style }}
    >
      <defs>
        <linearGradient id={`l${id}`} gradientUnits="userSpaceOnUse" x1="38" y1="18" x2="168" y2="198">
          <stop offset="0" stopColor={tone.light} />
          <stop offset="0.48" stopColor={tone.base} />
          <stop offset="1" stopColor={tone.dark} />
        </linearGradient>
        <radialGradient id={`h${id}`} gradientUnits="userSpaceOnUse" cx={light[0]} cy={light[1]} r="78">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.2" />
          <stop offset="0.6" stopColor="#FFFFFF" stopOpacity="0.06" />
          <stop offset="1" stopColor="#FFFFFF" stopOpacity="0" />
        </radialGradient>
        <mask id={`m${id}`} maskUnits="userSpaceOnUse" x="-40" y="-40" width="280" height="280">
          {shape.shapes.map((d, i) => (
            <path key={i} d={d} fill="#FFFFFF" />
          ))}
        </mask>
      </defs>
      <g transform={`translate(100 190) scale(${s.sx} ${s.sy}) translate(-100 -190)`}>
        <g mask={`url(#m${id})`}>
          <rect x="-40" y="-40" width="280" height="280" fill={`url(#l${id})`} />
          <rect x="-40" y="-40" width="280" height="280" fill={`url(#h${id})`} />
        </g>
        {shape.eyes.map(([x, y], i) => (
          <Eye
            key={i}
            x={x}
            y={y}
            side={i === 0 ? -1 : 1}
            st={eyeStyle}
            expr={expr}
            color={tone.eye}
            k={k}
          />
        ))}
      </g>
    </svg>
  );
};

/** Each direction exports this bundle so sheets/macros stay generic. */
export type Direction = {
  key: 'A' | 'B' | 'C';
  name: string;
  line: string;
  Comp: React.FC<ConceptProps>;
  /** top of tuft and eye-line (plan), viewBox units — used to frame the macro */
  macro: { top: number; eyeY: number; cx: number };
};
