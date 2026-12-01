import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { COLORS, FONTS, RADII, SHADOWS } from '../components/tokens';
import { InteractiveCursor } from '../components/InteractiveCursor';
import { AppLogo, LinearThemeBg, type AppLogoName } from './shared';
import { CURVE, drift, move, react, tactileArc } from '../lib/curves';
import { DirectionalBlur } from '../lib/ae-primitives';

const CHAOS_BADGES: Array<{
  name: AppLogoName;
  size: number;
  left: number;
  top: number;
  tilt: number;
  phase: number;
}> = [
  { name: 'notion', size: 96, left: 150, top: 135, tilt: -8, phase: 0.4 },
  { name: 'figma', size: 100, left: 1640, top: 300, tilt: 7, phase: 1.5 },
  { name: 'chatgpt', size: 96, left: 105, top: 435, tilt: 6, phase: 2.6 },
  { name: 'claude', size: 100, left: 1665, top: 450, tilt: -6, phase: 3.7 },
  { name: 'capcut', size: 96, left: 1595, top: 745, tilt: 8, phase: 4.8 },
];

const FigmaToolBar: React.FC<{ progress: number }> = ({ progress }) => {
  const s = interpolate(progress, [0, 1], [0.82, 1]);
  return (
    <div
      style={{
        position: 'absolute',
        left: 255,
        top: 470,
        transform: `rotate(-12deg) scale(${s})`,
        transformOrigin: 'center center',
        background: COLORS.surface,
        borderRadius: 20,
        padding: '12px 10px',
        boxShadow: SHADOWS.shadow2,
        border: `1px solid ${COLORS.line}`,
        display: 'flex',
        flexDirection: 'column',
        gap: 12,
        alignItems: 'center',
        opacity: progress,
      }}
    >
      {/* Active select tool */}
      <div
        style={{
          width: 40,
          height: 40,
          borderRadius: 12,
          background: '#0D99FF',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <svg width={20} height={20} viewBox="0 0 24 24" fill="none">
          <path d="M5 3L19 11.5L12.5 13.5L10.5 20L5 3Z" fill="#FFFFFF" />
        </svg>
      </div>
      {/* Frame # */}
      <svg width={22} height={22} viewBox="0 0 24 24" fill="none" stroke={COLORS.ink} strokeWidth={1.9}>
        <path d="M4 9H20M4 15H20M9 4V20M15 4V20" strokeLinecap="round" />
      </svg>
      {/* Rectangle */}
      <svg width={22} height={22} viewBox="0 0 24 24" fill="none" stroke={COLORS.ink} strokeWidth={1.9}>
        <rect x={4} y={4} width={16} height={16} rx={2.5} />
      </svg>
      {/* Pen nib */}
      <svg width={22} height={22} viewBox="0 0 24 24" fill="none" stroke={COLORS.ink} strokeWidth={1.9}>
        <path d="M12 19L19 12L21 14L14 21L12 19Z" />
        <path d="M18 13L16.5 5.5L2 2L5.5 16.5L13 18L18 13Z" strokeLinejoin="round" />
        <circle cx={11} cy={11} r={2} />
      </svg>
      {/* Type T */}
      <div
        style={{
          fontFamily: FONTS.sans,
          fontSize: 21,
          fontWeight: 600,
          color: COLORS.ink,
          lineHeight: 1,
        }}
      >
        T
      </div>
      {/* Comment bubble icon */}
      <svg width={22} height={22} viewBox="0 0 24 24" fill="none" stroke={COLORS.ink} strokeWidth={1.9}>
        <path
          d="M21 11.5A8.5 8.5 0 0 1 8.4 19L3 20.5L4.5 15.1A8.5 8.5 0 1 1 21 11.5Z"
          strokeLinejoin="round"
        />
      </svg>
      {/* Code tag */}
      <div
        style={{
          width: 34,
          height: 28,
          borderRadius: 8,
          border: `1.5px solid ${COLORS.lineStrong}`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: FONTS.mono,
          fontSize: 12,
          fontWeight: 700,
          color: COLORS.ink2,
        }}
      >
        {'</>'}
      </div>
    </div>
  );
};

const FigmaChaosLayer: React.FC<{ frame: number }> = ({ frame }) => {
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - 60);
  const camZoom = interpolate(local, [0, 119], [0.985, 1.03], {
    easing: CURVE.drift,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const camDrift = drift(frame, fps, 5, 2.3);

  // R8b (koreksi Irfan, satu frame satu pesan): kamera fokus ke kata dulu, kata per kata di onset VO
  // ("five" lokal 1, "different" 9, "tools" 22 — frame sumber; TimeMap 1,25×), lalu zoom out dan objek masuk SATU per SATU.
  const fiveIn = move(local, 0, 9, 'land');
  const diffIn = move(local, 8, 9, 'land');
  const toolsIn = move(local, 21, 10, 'land');
  const typeIn = toolsIn;
  const OBJ0 = 30;
  const commentIn = move(local, OBJ0, 12, 'land');
  const hexIn = move(local, OBJ0 + 6, 12, 'land');
  const toolbarIn = move(local, OBJ0 + 12, 12, 'land');
  const exportIn = move(local, OBJ0 + 18, 12, 'land');
  const BADGE0 = OBJ0 + 24;
  const camKeys = [0, 6, 14, 22, 28, 47];
  const camOpt = { easing: CURVE.heavy, extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
  const fx = interpolate(local, camKeys, [650, 650, 755, 895, 895, 960], camOpt);
  const fy = interpolate(local, camKeys, [440, 440, 505, 540, 540, 540], camOpt);
  const fz = interpolate(local, camKeys, [1.72, 1.68, 1.56, 1.54, 1.50, 1], camOpt);

  const cur = tactileArc(local, 10, 48, { x: 1090, y: 745 }, { x: 1245, y: 688 }, -38);

  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: COLORS.paper }}>
      <LinearThemeBg
        variant="paper"
        dotGrid
        dotOpacity={0.95}
        panX={(960 - fx) * 0.45 + camDrift.x * 0.6}
        panY={(540 - fy) * 0.45 + camDrift.y * 0.6}
        seedId="v04-paper-chaos"
      />

      {/* Redrawn Browser + Figma Tab Chrome */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: 54,
          background: '#F4F2ED',
          borderBottom: `1px solid ${COLORS.line}`,
          display: 'flex',
          alignItems: 'center',
          padding: '0 24px',
          gap: 18,
          zIndex: 4,
        }}
      >
        <div style={{ display: 'flex', gap: 9 }}>
          <div style={{ width: 13, height: 13, borderRadius: '50%', background: '#FF5F57' }} />
          <div style={{ width: 13, height: 13, borderRadius: '50%', background: '#FEBC2E' }} />
          <div style={{ width: 13, height: 13, borderRadius: '50%', background: '#28C840' }} />
        </div>
        <div
          style={{
            height: 54,
            display: 'flex',
            alignItems: 'center',
            padding: '0 14px',
            borderLeft: `1px solid ${COLORS.line}`,
            borderRight: `1px solid ${COLORS.line}`,
          }}
        >
          <AppLogo name="figma" size={20} />
        </div>
        <div
          style={{
            height: 44,
            marginTop: 10,
            padding: '0 18px',
            borderRadius: '10px 10px 0 0',
            background: COLORS.surface,
            border: `1px solid ${COLORS.line}`,
            borderBottom: 'none',
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            fontFamily: FONTS.sans,
            fontSize: 15,
            fontWeight: 500,
            color: COLORS.ink,
          }}
        >
          <span
            style={{
              width: 10,
              height: 10,
              borderRadius: 3,
              background: COLORS.accent,
              display: 'inline-block',
            }}
          />
          Figma Canvas #1
          <span style={{ color: COLORS.ink3, marginLeft: 10, fontSize: 16 }}>×</span>
        </div>
        <div style={{ color: COLORS.ink3, fontSize: 22, fontWeight: 400, marginLeft: 4 }}>+</div>
      </div>

      {/* Floating Figma Sub-toolbar */}
      <div
        style={{
          position: 'absolute',
          top: 74,
          left: 42,
          right: 42,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          zIndex: 4,
        }}
      >
        <div
          style={{
            background: COLORS.surface,
            borderRadius: 12,
            border: `1px solid ${COLORS.line}`,
            boxShadow: SHADOWS.shadow1,
            padding: '8px 16px',
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            fontFamily: FONTS.sans,
            fontSize: 15,
            fontWeight: 600,
            color: COLORS.ink,
          }}
        >
          <AppLogo name="figma" size={18} />
          <span>Figma Canvas #1 ▾</span>
          <span style={{ width: 1, height: 18, background: COLORS.line }} />
          <span style={{ color: COLORS.ink2, fontWeight: 500 }}>Export Chaos</span>
        </div>

        <div
          style={{
            background: COLORS.surface,
            borderRadius: 12,
            border: `1px solid ${COLORS.line}`,
            boxShadow: SHADOWS.shadow1,
            padding: '6px 8px 6px 14px',
            display: 'flex',
            alignItems: 'center',
            gap: 12,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center' }}>
            {['#141414', '#7B5CE1', '#237A55'].map((c, idx) => (
              <div
                key={c}
                style={{
                  width: 26,
                  height: 26,
                  borderRadius: '50%',
                  background: c,
                  border: '2px solid #FFFFFF',
                  marginLeft: idx === 0 ? 0 : -8,
                }}
              />
            ))}
          </div>
          <svg width={15} height={15} viewBox="0 0 16 16" fill="none">
            <path d="M4 2.5L13 8L4 13.5V2.5Z" stroke={COLORS.ink2} strokeWidth={1.6} strokeLinejoin="round" />
          </svg>
          <div
            style={{
              background: '#0D99FF',
              color: '#FFFFFF',
              borderRadius: 8,
              padding: '6px 14px',
              fontFamily: FONTS.sans,
              fontSize: 14,
              fontWeight: 600,
            }}
          >
            Share
          </div>
        </div>
      </div>

      {/* Camera-transformed Collage World */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translate(${960 - fx + camDrift.x}px, ${540 - fy + camDrift.y}px) scale(${camZoom * fz})`,
          transformOrigin: `${fx}px ${fy}px`,
        }}
      >
        {/* Top dark URL pill */}
        <div
          style={{
            position: 'absolute',
            left: 925,
            top: 148,
            transform: `rotate(7deg) translateY(${(1 - commentIn) * -28}px)`,
            background: COLORS.ink,
            color: '#D6D2CA',
            borderRadius: 10,
            padding: '9px 18px',
            fontFamily: FONTS.mono,
            fontSize: 15,
            boxShadow: SHADOWS.shadow2,
            opacity: commentIn,
          }}
        >
          <span style={{ color: '#0D99FF', marginRight: 4 }}>|</span>Type or paste URL
        </div>

        {/* Blue Figma comment bubble */}
        <div
          style={{
            position: 'absolute',
            left: 1270,
            top: 160,
            transform: `rotate(-2.5deg) scale(${0.92 + 0.08 * commentIn})`,
            background: '#0D99FF',
            color: '#FFFFFF',
            borderRadius: 18,
            padding: '14px 20px',
            boxShadow: SHADOWS.shadow2,
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            maxWidth: 440,
            opacity: commentIn,
          }}
        >
          <div
            style={{
              width: 34,
              height: 34,
              borderRadius: '50%',
              background: '#1C1338',
              border: '2px solid rgba(255,255,255,0.85)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: FONTS.sans,
              fontSize: 13,
              fontWeight: 700,
              color: '#FFFFFF',
              flexShrink: 0,
            }}
          >
            IF
          </div>
          <div style={{ fontFamily: FONTS.sans, fontSize: 15, lineHeight: 1.32 }}>
            <div style={{ fontWeight: 700, marginBottom: 2 }}>
              Irfan <span style={{ fontWeight: 400, opacity: 0.8 }}>Just now</span>
            </div>
            <div>Can you animate this Figma layout into a video?</div>
          </div>
        </div>

        {/* Tilted Blue Slider / Ruler Bar with Grab Hand */}
        <div
          style={{
            position: 'absolute',
            left: 1315,
            top: 525,
            width: 410,
            height: 42,
            transform: `rotate(-12deg) scale(${0.9 + 0.1 * hexIn})`,
            background: '#FFFFFF',
            borderRadius: RADII.pill,
            boxShadow: SHADOWS.shadow2,
            border: `1px solid ${COLORS.line}`,
            display: 'flex',
            alignItems: 'center',
            padding: 4,
            opacity: hexIn,
          }}
        >
          <div
            style={{
              width: '78%',
              height: '100%',
              borderRadius: RADII.pill,
              background: '#0D99FF',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              padding: '0 22px',
            }}
          >
            {[0, 1, 2, 3].map((dot) => (
              <div
                key={dot}
                style={{ width: 7, height: 7, borderRadius: '50%', background: 'rgba(10, 35, 66, 0.45)' }}
              />
            ))}
            <div
              style={{
                width: 32,
                height: 32,
                borderRadius: '50%',
                background: '#FFFFFF',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                boxShadow: SHADOWS.shadow1,
              }}
            >
              <div style={{ width: 10, height: 10, borderRadius: '50%', background: '#0D99FF' }} />
            </div>
          </div>
          {/* Grab hand SVG on bar */}
          <svg
            width={28}
            height={28}
            viewBox="0 0 24 24"
            style={{ position: 'absolute', left: 168, top: 24, filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.2))' }}
          >
            <path
              d="M9 11V6.5a1.5 1.5 0 0 1 3 0V11m0-4.5a1.5 1.5 0 0 1 3 0V11m0-3.5a1.5 1.5 0 0 1 3 0V14a6 6 0 0 1-6 6h-1.5a5.5 5.5 0 0 1-5-3.2L4.7 13a1.5 1.5 0 0 1 2.4-1.7L9 13"
              fill="#FFFFFF"
              stroke={COLORS.ink}
              strokeWidth={1.6}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </div>

        {/* Hex Color Chip */}
        <div
          style={{
            position: 'absolute',
            left: 1355,
            top: 710,
            transform: `rotate(4deg) translateY(${(1 - hexIn) * 18}px)`,
            background: COLORS.surface,
            borderRadius: 12,
            border: `1px solid ${COLORS.lineStrong}`,
            boxShadow: SHADOWS.shadow1,
            padding: '10px 16px',
            display: 'flex',
            alignItems: 'center',
            gap: 14,
            fontFamily: FONTS.mono,
            fontSize: 17,
            fontWeight: 600,
            color: COLORS.ink,
            opacity: hexIn,
          }}
        >
          <div style={{ width: 22, height: 22, borderRadius: 6, background: COLORS.accent }} />
          <span>7B5CE1</span>
          <span style={{ width: 1, height: 20, background: COLORS.line }} />
          <span>100 %</span>
        </div>

        {/* Expressive 2-Weight Grok Typography: Geist 500 setup ("five different") + Geist 800 punch ("tools") */}
        <div
          style={{
            position: 'absolute',
            left: 530,
            top: 335,
            transform: `rotate(-4deg) scale(${0.92 + 0.08 * fiveIn})`,
            fontFamily: FONTS.sans,
            fontSize: 132,
            fontWeight: 500,
            letterSpacing: '-0.04em',
            lineHeight: 0.94,
            color: COLORS.ink2,
            opacity: fiveIn,
          }}
        >
          five
        </div>

        <div
          style={{
            position: 'absolute',
            left: 485,
            top: 472,
            transform: `rotate(2deg) scale(${0.92 + 0.08 * diffIn})`,
            fontFamily: FONTS.sans,
            fontSize: 142,
            fontWeight: 500,
            letterSpacing: '-0.04em',
            lineHeight: 0.94,
            color: COLORS.ink,
            opacity: diffIn,
          }}
        >
          different
        </div>

        {/* "tools" (Geist 800) inside dashed #7B5CE1 Figma Selection Box */}
        <div
          style={{
            position: 'absolute',
            left: 700,
            top: 618,
            transform: `rotate(-2.5deg) scale(${0.92 + 0.08 * typeIn})`,
            border: `2.5px solid ${COLORS.accent}`,
            background: 'rgba(123, 92, 225, 0.05)',
            borderRadius: 10,
            padding: '6px 30px 14px',
            opacity: typeIn,
          }}
        >
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: -32,
              background: COLORS.accent,
              color: '#FFFFFF',
              fontFamily: FONTS.mono,
              fontSize: 13,
              fontWeight: 700,
              padding: '3px 10px',
              borderRadius: 6,
            }}
          >
            Frame 5 · 412 × 168
          </div>
          {[
            { left: -6, top: -6 },
            { right: -6, top: -6 },
            { left: -6, bottom: -6 },
            { right: -6, bottom: -6 },
          ].map((pos, idx) => (
            <div
              key={idx}
              style={{
                position: 'absolute',
                width: 11,
                height: 11,
                background: '#FFFFFF',
                border: `2.5px solid ${COLORS.accent}`,
                borderRadius: 2,
                ...pos,
              }}
            />
          ))}
          <div
            style={{
              fontFamily: FONTS.sans,
              fontSize: 158,
              fontWeight: 800,
              letterSpacing: '-0.05em',
              lineHeight: 0.92,
              color: COLORS.ink,
            }}
          >
            tools
          </div>
        </div>

        {/* Purple Pill Tag */}
        <div
          style={{
            position: 'absolute',
            left: 135,
            top: 255,
            transform: `rotate(-8deg) scale(${0.9 + 0.1 * toolbarIn})`,
            background: COLORS.accent,
            color: '#FFFFFF',
            borderRadius: RADII.pill,
            padding: '10px 18px',
            boxShadow: SHADOWS.shadow2,
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            fontFamily: FONTS.sans,
            fontSize: 15,
            fontWeight: 600,
            opacity: toolbarIn,
          }}
        >
          <span>5 tools · 0 sync</span>
          <span
            style={{
              background: '#5838B0',
              borderRadius: RADII.pill,
              padding: '3px 10px',
              fontSize: 12,
              fontWeight: 700,
            }}
          >
            Manual
          </span>
        </div>

        {/* Rotated Figma Tool Bar */}
        <FigmaToolBar progress={toolbarIn} />

        {/* Floating Dark Export Dropdown */}
        <div
          style={{
            position: 'absolute',
            left: 120,
            top: 655,
            width: 180,
            transform: `rotate(-4deg) translateY(${(1 - exportIn) * 32}px)`,
            background: '#17171A',
            borderRadius: 20,
            padding: 12,
            boxShadow: SHADOWS.darkCard,
            display: 'flex',
            flexDirection: 'column',
            gap: 6,
            opacity: exportIn,
          }}
        >
          {[
            { label: 'PNG', active: false },
            { label: 'JPG', active: true },
            { label: 'SVG', active: false },
            { label: 'MP4', active: false },
          ].map((item) => (
            <div
              key={item.label}
              style={{
                borderRadius: 11,
                padding: '9px 14px',
                background: item.active ? '#0D99FF' : 'transparent',
                color: item.active ? '#FFFFFF' : '#E5E2DC',
                fontFamily: FONTS.sans,
                fontSize: 18,
                fontWeight: 600,
                display: 'flex',
                alignItems: 'center',
                gap: 10,
              }}
            >
              <span style={{ width: 16, fontSize: 15 }}>{item.active ? '✓' : ''}</span>
              <span>{item.label}</span>
            </div>
          ))}
        </div>

        {/* Bottom-right small direction chip */}
        <div
          style={{
            position: 'absolute',
            left: 1030,
            top: 838,
            transform: `rotate(6deg) scale(${0.9 + 0.1 * hexIn})`,
            background: COLORS.surface,
            borderRadius: 14,
            border: `1px solid ${COLORS.lineStrong}`,
            boxShadow: SHADOWS.shadow1,
            padding: '10px 18px',
            display: 'flex',
            alignItems: 'center',
            gap: 16,
            fontFamily: FONTS.mono,
            fontSize: 14,
            fontWeight: 700,
            color: COLORS.ink,
            opacity: hexIn,
          }}
        >
          <span>EXPORT</span>
          <span style={{ color: COLORS.ink3 }}>→</span>
          <span>REBUILD</span>
        </div>

        {/* 5 Official Company SVG Icon Badges */}
        {CHAOS_BADGES.map((b, idx) => {
          const delay = BADGE0 + Math.round(react(idx, fps, 1.1)); // logo masuk satu per satu sesudah kamera mundur
          const pop = spring({
            frame: Math.max(0, local - delay),
            fps,
            config: { damping: 12, stiffness: 210, mass: 0.75 },
          });
          const floatY = Math.sin(local * 0.09 + b.phase) * 7;
          const wobble = Math.sin(local * 0.06 + b.phase) * 2.2;
          return (
            <div
              key={b.name}
              style={{
                position: 'absolute',
                left: b.left + (960 - fx) * 0.08,
                top: b.top + floatY + (540 - fy) * 0.08,
                transform: `rotate(${b.tilt + wobble}deg) scale(${pop})`,
                transformOrigin: 'center center',
                filter: 'drop-shadow(0 18px 30px rgba(20, 20, 20, 0.14))',
              }}
            >
              <AppLogo name={b.name} size={b.size} badge padding={18} />
            </div>
          );
        })}

        {/* Active Designer Cursor */}
        <InteractiveCursor
          x={cur.x}
          y={cur.y}
          tiltDeg={cur.tiltDeg}
          label="Export again..."
          pillBg="#FFC700"
          pillColor={COLORS.ink}
          size={30}
          opacity={move(local, OBJ0 + 8, 8, 'land')}
        />
      </div>
    </AbsoluteFill>
  );
};

export const V04BounceAndChaos: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Sub-beat 1: 0..59 ("Then you bounce") — Dual-weight Grok: 500 ("Then you") + 800 ("bounce")
  if (frame < 60) {
    const camScale = interpolate(frame, [0, 59], [1, 1.06], {
      easing: CURVE.drift,
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    // R8 seam vertikal (X07, ganti dunia gelap → terang): keluar ke atas makin cepat, potong di puncak kecepatan
    const exitP = move(frame, 52, 8, 'leave');
    const exitY = -exitP * 1150;
    const exitScale = 1;
    const exitBlur = 70 * exitP * exitP;
    const camDrift = drift(frame, fps, 4, 1.2);

    const words = [
      { text: 'Then', weight: 500, color: COLORS.ink, delay: react(0, fps), phase: 0.3, amp: 22 },
      { text: 'you', weight: 500, color: COLORS.ink, delay: react(1, fps), phase: 2.2, amp: 24 },
      { text: 'bounce', weight: 800, color: COLORS.accent, delay: react(2, fps), phase: 3.9, amp: 40 },
    ];

    return (
      <AbsoluteFill style={{ overflow: 'hidden' }}>
        <LinearThemeBg variant="lightBottom" dotGrid dotOpacity={0.55} panX={camDrift.x * 0.5} panY={camDrift.y * 0.5} seedId="v04-light-1" />
        <AbsoluteFill
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transform: `translate(${camDrift.x}px, ${camDrift.y + exitY}px) scale(${camScale * exitScale})`,
            filter: exitBlur > 0.5 ? `blur(${(exitBlur * 0.12).toFixed(1)}px)` : undefined,
            paddingBottom: 76, // R7d optical lift ke ~47%
          }}
        >
          <div
            style={{
              display: 'flex',
              alignItems: 'baseline',
              justifyContent: 'center',
              gap: 36,
              fontFamily: FONTS.sans,
              fontSize: 136,
              letterSpacing: '-0.04em',
              lineHeight: 1,
            }}
          >
            {words.map((w, idx) => {
              const age = Math.max(0, frame - w.delay);
              const enter = spring({
                frame: age,
                fps,
                config: { damping: 9, stiffness: 190, mass: 0.8 },
              });
              const bounceWave =
                Math.sin(age * 0.25 + w.phase) * Math.exp(-Math.max(0, age - 10) * 0.04) * w.amp;
              const bounceVel =
                Math.cos(age * 0.25 + w.phase) * 0.25 * Math.exp(-Math.max(0, age - 10) * 0.04) * w.amp;
              const y = (1 - enter) * 140 + bounceWave;
              const stretchY = 1 + Math.min(0.11, Math.abs(bounceVel) * 0.012);
              const stretchX = 1 / Math.sqrt(stretchY);
              const blurAmt =
                idx === 2 ? Math.min(3.2, Math.abs(bounceVel) * 0.32) : Math.min(1.5, Math.abs(bounceVel) * 0.15);
              const opacity = interpolate(age, [0, 5], [0, 1], { extrapolateRight: 'clamp' });

              return (
                <div
                  key={w.text}
                  style={{
                    transform: `translateY(${y}px) scale(${stretchX}, ${stretchY})`,
                    transformOrigin: 'center bottom',
                    fontWeight: w.weight,
                    color: w.color,
                    opacity,
                    display: 'inline-block',
                  }}
                >
                  <DirectionalBlur angle={90} amount={blurAmt} fill={false}>
                    <span>{w.text}</span>
                  </DirectionalBlur>
                </div>
              );
            })}
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }

  // Sub-beat 2 (60..124) & Sub-beat 3 (125..179):
  // 100% Camera-driven pan inside a 3840px-wide world (left: 0 Figma Chaos -> left: 1920 Dark World).
  const panFraction = (f: number) =>
    f < 125
      ? 0
      : interpolate(f, [127, 178], [0, 1], {
          easing: CURVE.whip,
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });

  const panFrac = panFraction(frame);
  const panX = -panFrac * 1920;
  // R8 seam vertikal: dunia terang mendarat dari bawah (expo-out 13 f), blur hanya saat cepat
  const enterP = move(frame, 60, 13, 'land');
  const enterY = (1 - enterP) * 900;
  const enterBlur = 60 * (1 - enterP) * (1 - enterP);

  // Compute physical camera velocity (px/frame) for authentic horizontal DirectionalBlur during pan
  const panVel = Math.abs(panFraction(frame + 0.5) - panFraction(frame - 0.5)) * 1920;
  const panBlur = frame >= 125 ? Math.min(14, panVel * 0.16) : 0;
  const panChroma = frame >= 125 ? Math.min(3.5, panVel * 0.03) : 0;

  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: COLORS.darkVoid }}>
      {/* 3840px-wide continuous 2D world moved by camera pan */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: 3840,
          height: 1080,
          transform: `translate(${panX}px, ${enterY}px)`,
        }}
      >
        {/* Left Half (x: 0..1920): Figma Chaos Board */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 1920,
            height: 1080,
            overflow: 'hidden',
          }}
        >
          <DirectionalBlur angle={enterBlur > panBlur ? 90 : 0} amount={Math.max(panBlur, enterBlur)} chroma={panChroma} opaque>
            <FigmaChaosLayer frame={frame} />
          </DirectionalBlur>
        </div>

        {/* Right Half (x: 1920..3840): Incoming darkBottom World */}
        <div
          style={{
            position: 'absolute',
            left: 1920,
            top: 0,
            width: 1920,
            height: 1080,
            overflow: 'hidden',
          }}
        >
          <LinearThemeBg variant="darkBottom" dotGrid dotOpacity={0.08} seedId="v05-dark-line" />
          {/* Subtle seam shadow cast onto incoming dark stage edge */}
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 0,
              bottom: 0,
              width: 36,
              background: 'linear-gradient(90deg, rgba(7,6,11,0.55) 0%, rgba(7,6,11,0) 100%)',
              pointerEvents: 'none',
            }}
          />
        </div>
      </div>
    </AbsoluteFill>
  );
};
