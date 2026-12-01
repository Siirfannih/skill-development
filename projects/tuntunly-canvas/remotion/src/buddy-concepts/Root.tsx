import React from 'react';
import { AbsoluteFill, Composition, useCurrentFrame } from 'remotion';
import { CanvasFonts } from '../lib/fonts';
import { META_A } from './ConceptA';
import { META_B } from './ConceptB';
import { META_C } from './ConceptC';
import type { Direction, Expression, Role } from './shared';

const DIRECTIONS: Direction[] = [META_A, META_B, META_C];
const NAVY = '#0F2547';
const SANS = "'Geist', -apple-system, sans-serif";

const Sky: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: 'linear-gradient(180deg, #6FBEF8 0%, #A9DDFD 100%)', overflow: 'hidden' }}>
    {children}
  </AbsoluteFill>
);

/** Flat layered vector cloud: pale-blue back layer + white front layer. */
const Cloud: React.FC<{ x: number; y: number; s: number; flip?: boolean }> = ({ x, y, s, flip }) => {
  const puffs = (
    <>
      <circle cx="70" cy="70" r="46" />
      <circle cx="130" cy="48" r="58" />
      <circle cx="196" cy="74" r="40" />
      <rect x="40" y="70" width="190" height="44" rx="22" />
    </>
  );
  return (
    <svg
      width={300 * s}
      height={170 * s}
      viewBox="-20 -20 300 170"
      style={{ position: 'absolute', left: x, top: y, transform: flip ? 'scaleX(-1)' : undefined }}
    >
      <g fill="#D3ECFE" transform="translate(10 10)">
        {puffs}
      </g>
      <g fill="#FFFFFF">{puffs}</g>
    </svg>
  );
};

const Label: React.FC<{ children: React.ReactNode; size?: number; weight?: number; op?: number }> = ({
  children,
  size = 22,
  weight = 600,
  op = 0.7,
}) => (
  <div style={{ fontFamily: SANS, fontSize: size, fontWeight: weight, color: NAVY, opacity: op, textAlign: 'center' }}>
    {children}
  </div>
);

const Ground: React.FC<{ w: number }> = ({ w }) => (
  <div
    style={{
      width: w * 0.62,
      height: w * 0.07,
      borderRadius: '50%',
      background: 'rgba(16, 60, 120, 0.13)',
      marginTop: -w * 0.06,
    }}
  />
);

const Column: React.FC<{ d: Direction; frame: number }> = ({ d, frame }) => {
  const { Comp } = d;
  const roles: Role[] = ['plan', 'research', 'build', 'review'];
  const exprs: Expression[] = ['idle', 'surprised', 'blink'];
  return (
    <div style={{ width: 640, height: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: 40 }}>
      <div style={{ fontFamily: SANS, fontSize: 48, fontWeight: 800, color: NAVY, letterSpacing: '-0.02em' }}>{d.name}</div>
      <div
        style={{
          fontFamily: SANS,
          fontSize: 28,
          fontWeight: 500,
          lineHeight: 1.25,
          color: NAVY,
          opacity: 0.82,
          width: 560,
          textAlign: 'center',
          marginTop: 10,
          height: 72,
        }}
      >
        {d.line}
      </div>
      {/* hero */}
      <div style={{ marginTop: 14, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <Comp expression="proud" size={320} frame={frame} />
        <Ground w={320} />
        <Label>plan · proud</Label>
      </div>
      {/* expressions + avatar */}
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: 26, marginTop: 22 }}>
        {exprs.map((e) => (
          <div key={e} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <Comp expression={e} size={118} />
            <Label size={20}>{e}</Label>
          </div>
        ))}
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', marginLeft: 6 }}>
          <div style={{ display: 'flex', gap: 8, marginBottom: 6 }}>
            {(['idle', 'proud'] as Expression[]).map((e) => (
              <div
                key={e}
                style={{
                  width: 56,
                  height: 56,
                  borderRadius: 28,
                  background: '#FEFCF6',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <Comp expression={e} size={40} style={{ marginTop: -4 }} />
              </div>
            ))}
          </div>
          <Label size={20}>avatar 40 px</Label>
        </div>
      </div>
      {/* role family */}
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: 14, marginTop: 34 }}>
        {roles.map((r) => (
          <div key={r} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <Comp expression="idle" role={r} size={124} />
            <Label size={20}>{r}</Label>
          </div>
        ))}
      </div>
    </div>
  );
};

const ConceptsSheet: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <CanvasFonts />
      <Sky>
        <Cloud x={-60} y={930} s={1.3} />
        <Cloud x={1560} y={960} s={1.2} flip />
        <AbsoluteFill style={{ flexDirection: 'row' }}>
          {DIRECTIONS.map((d, i) => (
            <div key={d.key} style={{ position: 'relative' }}>
              {i > 0 ? (
                <div style={{ position: 'absolute', left: 0, top: 60, bottom: 60, width: 2, background: 'rgba(255,255,255,0.45)' }} />
              ) : null}
              <Column d={d} frame={frame} />
            </div>
          ))}
        </AbsoluteFill>
      </Sky>
    </>
  );
};

/** Macro: plan head rising from the bottom, filling the frame (tuft + crown + eyes only). */
const ConceptMacro: React.FC<{ d: Direction }> = ({ d }) => {
  const frame = useCurrentFrame();
  const { Comp, macro } = d;
  const topPx = 46;
  const eyePx = 840;
  const unit = (eyePx - topPx) / (macro.eyeY - macro.top); // px per viewBox unit
  const size = unit * 200;
  const left = 960 - macro.cx * unit;
  const top = topPx - macro.top * unit;
  return (
    <>
      <CanvasFonts />
      <Sky>
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          <circle cx={1640} cy={210} r={92} fill="#FFFFFF" />
        </svg>
        <Cloud x={-120} y={120} s={1.6} />
        <Cloud x={1420} y={330} s={1.3} flip />
        <Cloud x={-80} y={720} s={1.9} />
        <div style={{ position: 'absolute', left, top }}>
          <Comp expression="idle" size={size} frame={frame} />
        </div>
      </Sky>
    </>
  );
};

export const BuddyConceptsRoot: React.FC = () => (
  <>
    <Composition id="ConceptsSheet" component={ConceptsSheet} width={1920} height={1080} fps={30} durationInFrames={90} />
    {DIRECTIONS.map((d) => (
      <Composition
        key={d.key}
        id={`ConceptMacro-${d.key}`}
        component={() => <ConceptMacro d={d} />}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={90}
      />
    ))}
  </>
);
