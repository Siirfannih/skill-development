import React from 'react';
import { AbsoluteFill, Composition, useCurrentFrame } from 'remotion';
import {
  TuntunlyBuddy,
  type BuddyExpression,
  type BuddyRole,
} from '../components/TuntunlyBuddy';
import { TuntunlyBuddy2 } from '../components/TuntunlyBuddy2';

const ROLES: BuddyRole[] = ['plan', 'research', 'build', 'review'];
const EXPRS: BuddyExpression[] = [
  'idle',
  'thinking',
  'checking',
  'surprised',
  'proud',
  'pointing',
  'working',
  'celebrate',
];
const PAPER = '#F9F7F3';
const INK = '#141414';
const MONO = '"JetBrains Mono", ui-monospace, monospace';

const Label: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({
  children,
  style,
}) => (
  <div
    style={{
      fontFamily: MONO,
      fontSize: 13,
      letterSpacing: '0.08em',
      textTransform: 'uppercase',
      color: '#8A8892',
      ...style,
    }}
  >
    {children}
  </div>
);

/** 4 roles × 8 expressions; each role shows the v1 row (old) above the v2 row (new). */
const BuddySheet: React.FC<{ size: number; badge: boolean }> = ({ size, badge }) => {
  const frame = useCurrentFrame();
  const top = 64;
  const left = 130;
  const colW = (1920 - left - 30) / EXPRS.length;
  const rowH = (1080 - top - 16) / (ROLES.length * 2);
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      {EXPRS.map((e, c) => (
        <Label
          key={e}
          style={{ position: 'absolute', top: 26, left: left + c * colW, width: colW, textAlign: 'center' }}
        >
          {e}
        </Label>
      ))}
      {ROLES.map((r, ri) =>
        [0, 1].map((v) => {
          const row = ri * 2 + v;
          const y = top + row * rowH;
          return (
            <React.Fragment key={`${r}-${v}`}>
              <div
                style={{
                  position: 'absolute',
                  top: y,
                  left: 0,
                  width: 1920,
                  height: rowH,
                  background: v === 1 ? '#FFFFFF' : 'transparent',
                  borderTop: v === 0 ? '1px solid #E7E4DE' : 'none',
                }}
              />
              <Label style={{ position: 'absolute', top: y + rowH / 2 - 16, left: 24, color: INK }}>
                {r}
                <div style={{ color: v === 1 ? '#237A55' : '#8A8892' }}>{v === 0 ? 'v1 old' : 'v2 new'}</div>
              </Label>
              {EXPRS.map((e, c) => (
                <div
                  key={e}
                  style={{
                    position: 'absolute',
                    top: y + (rowH - size) / 2,
                    left: left + c * colW + (colW - size) / 2,
                  }}
                >
                  {v === 0 ? (
                    <TuntunlyBuddy role={r} expression={e} size={size} frame={frame} badge={badge} />
                  ) : (
                    <TuntunlyBuddy2 role={r} expression={e} size={size} frame={frame} badge={badge} />
                  )}
                </div>
              ))}
            </React.Fragment>
          );
        }),
      )}
    </AbsoluteFill>
  );
};

/** Opening-frame simulation: body ≈ 1000 px tall. */
const BuddyHero: React.FC<{ role: BuddyRole; expression: BuddyExpression }> = ({ role, expression }) => {
  const frame = useCurrentFrame();
  const size = 1300; // body spans ~92/120 of the viewBox → ~1000 px
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <div style={{ position: 'absolute', left: (1920 - size) / 2, top: 1050 - (106 / 120) * size }}>
        <TuntunlyBuddy2 role={role} expression={expression} size={size} frame={frame} />
      </div>
      <Label style={{ position: 'absolute', left: 32, top: 28 }}>
        TuntunlyBuddy2 · {role} · {expression} · body ≈ 1000 px
      </Label>
    </AbsoluteFill>
  );
};

export const BuddyPreviewRoot: React.FC = () => (
  <>
    <Composition
      id="BuddySheet"
      component={BuddySheet}
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={120}
      defaultProps={{ size: 112, badge: false }}
    />
    <Composition
      id="BuddySmall"
      component={BuddySheet}
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={120}
      defaultProps={{ size: 64, badge: false }}
    />
    <Composition
      id="BuddyHero"
      component={BuddyHero}
      width={1920}
      height={1080}
      fps={30}
      durationInFrames={120}
      defaultProps={{ role: 'plan' as BuddyRole, expression: 'proud' as BuddyExpression }}
    />
  </>
);
