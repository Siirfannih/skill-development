import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { COLORS, FONTS, RADII } from '../components/tokens';
import { AppLogo, LinearThemeBg } from './shared';
import { clamp01, CURVE, drift, move } from '../lib/curves';
import { NarrationLine, type NarrWord } from './narrationLine';

// ─────────────────────────────────────────────────────────────────────────────
// V06 (135 f) · R7 (koreksi Irfan 30 Nov). Satu keluarga font: Geist saja.
//   F07a  local  0–14  "Result" kinetic typography: satu kata besar, huruf menghantam masuk
//   F07b  local 14–28  kamera whip-tilt turun → "AI slop" Geist 800 di tengah + kilau menyapu
//   F07c  local 28–47  kolase desain AI slop masuk bertahap dari luar frame, mengepung teks di pinggir
//   F07d  local 47–57  kamera dolly menembus kolase (kartu lewat tepi frame), merah → gelap
//   F08a  local 55–131 SATU baris kata per kata "Your tools don't speak the same language." (R12: ikut VO v5)
//   F08b  local 126–135 .fig + .mp4 menyatu dalam cahaya bintang ungu → flash halus ke V07 (dipadatkan)
// ─────────────────────────────────────────────────────────────────────────────

const T = {
  resultIn: 0,
  whipStart: 14,
  whipFrames: 8,
  slopPop: 17,
  slopGlint: 28,
  glintFrames: 14,
  collageIn: 28,
  diveStart: 47,
  diveFrames: 10,
  lineStart: 56,
  lineExit: 128, // R12 #2: "language." selesai src 125.8 (g609.6) → teks penuh sampai 128, keluar 128–131
  mergeStart: 128,
  flashStart: 129,
};

const W = 1920;
const H = 1080;
const CX = W / 2;
const CY = H / 2;

// ── "AI slop": Geist 800 (bukan font lain); hero lewat ukuran, bobot, warna, gerak ──
const SLOP_SIZE = 236;
const SLOP_TRACK = -0.045; // em
const SLOP_GLYPHS = [
  { ch: 'A', fill: COLORS.paper, rot: -4, d: 0 },
  { ch: 'I', fill: COLORS.paper, rot: 3, d: 1 },
  { ch: ' ', fill: COLORS.paper, rot: 0, d: 2 },
  { ch: 's', fill: COLORS.redSoft, rot: -3, d: 3 },
  { ch: 'l', fill: COLORS.redSoft, rot: 4, d: 4 },
  { ch: 'o', fill: COLORS.redSoft, rot: -5, d: 5 },
  { ch: 'p', fill: COLORS.redSoft, rot: 3, d: 6 },
];
const SLOP_TEXT_STYLE: React.CSSProperties = {
  fontFamily: FONTS.sans,
  fontSize: SLOP_SIZE,
  fontWeight: 800,
  letterSpacing: `${SLOP_TRACK}em`,
  lineHeight: 1,
  fontKerning: 'none',
  fontFeatureSettings: '"liga" 0, "kern" 0',
  whiteSpace: 'pre',
};

// ── kolase AI slop (dibuat sendiri, vektor/HTML) ─────────────────────────────
// Ciri pilihan Irfan: gradien ungu norak, kartu SaaS kosong, teks rusak, emoji berserakan,
// font campur aduk, ilustrasi 3D generik. Sengaja jelek, tapi disusun sebagai cincin di pinggir
// frame; zona aman teks (±450 × ±150 px dari tengah) tidak dimasuki.
// "Font campur aduk" = isi lelucon slop: hanya font generik sistem (serif/monospace) + variasi Geist.
const SERIF = 'serif';
const COMIC = 'serif'; // dipakai dengan italic → "font dekoratif" murahan
const IMPACT = FONTS.sans; // dipakai dengan bobot 800 + uppercase
const EMOJI = "'Noto Color Emoji', 'Apple Color Emoji', 'Segoe UI Emoji', sans-serif";
const NORAK = 'linear-gradient(135deg, #7C3AED 0%, #DB2777 55%, #F59E0B 100%)';

const SaasHeroCard: React.FC = () => (
  <div
    style={{
      width: 450,
      height: 270,
      borderRadius: 30,
      background: NORAK,
      padding: '24px 28px',
      boxSizing: 'border-box',
      color: '#FFFFFF',
      boxShadow: '0 24px 60px rgba(0,0,0,0.45)',
      display: 'flex',
      flexDirection: 'column',
      gap: 10,
    }}
  >
    <span
      style={{
        alignSelf: 'flex-start',
        fontFamily: FONTS.mono,
        fontSize: 14,
        fontWeight: 700,
        padding: '5px 12px',
        borderRadius: 999,
        background: 'rgba(255,255,255,0.26)',
      }}
    >
      <span style={{ fontFamily: EMOJI }}>✨</span> NEW · AI-POWERED
    </span>
    <span style={{ fontFamily: SERIF, fontStyle: 'italic', fontWeight: 700, fontSize: 38, lineHeight: 1.02 }}>
      Revolutionize Your Workflow <span style={{ fontFamily: EMOJI, fontStyle: 'normal' }}>🚀</span>
    </span>
    <span style={{ fontFamily: FONTS.sans, fontSize: 17, opacity: 0.85 }}>Unlck teh pwoer of AI-drivn synergy</span>
    <div style={{ display: 'flex', gap: 10, marginTop: 4 }}>
      <span
        style={{
          fontFamily: COMIC, fontStyle: 'italic',
          fontSize: 19,
          fontWeight: 700,
          color: '#7C3AED',
          background: '#FFFFFF',
          borderRadius: 999,
          padding: '9px 20px',
        }}
      >
        Get Startd →
      </span>
      <span
        style={{
          fontFamily: FONTS.sans,
          fontSize: 17,
          border: '2px solid rgba(255,255,255,0.7)',
          borderRadius: 999,
          padding: '8px 16px',
        }}
      >
        Learn Mroe
      </span>
    </div>
  </div>
);

const HypeBadge: React.FC = () => (
  <div
    style={{
      padding: '12px 28px',
      borderRadius: 18,
      background: 'linear-gradient(90deg, #22D3EE 0%, #A855F7 50%, #F472B6 100%)',
      border: '4px solid #FDE047',
      fontFamily: IMPACT, fontWeight: 800, textTransform: 'uppercase',
      fontSize: 34,
      color: '#FFFFFF',
      letterSpacing: '0.02em',
      textShadow: '3px 3px 0 #7E22CE',
      whiteSpace: 'nowrap',
    }}
  >
    <span style={{ fontFamily: EMOJI, textShadow: 'none' }}>🤖</span> 10X FASTER WITH AI!!!{' '}
    <span style={{ fontFamily: EMOJI, textShadow: 'none' }}>🔥</span>
  </div>
);

const GlossyBlob: React.FC = () => (
  <div style={{ position: 'relative', width: 300, height: 280 }}>
    {/* torus generik */}
    <div
      style={{
        position: 'absolute',
        left: 10,
        top: 120,
        width: 280,
        height: 90,
        borderRadius: '50%',
        border: '22px solid transparent',
        background: 'linear-gradient(#0000,#0000) padding-box, linear-gradient(90deg,#22D3EE,#A855F7,#F472B6) border-box',
        transform: 'rotate(-14deg)',
      }}
    />
    {/* bola mengilap "3D render" */}
    <div
      style={{
        position: 'absolute',
        left: 55,
        top: 20,
        width: 200,
        height: 200,
        borderRadius: '50%',
        background:
          'radial-gradient(circle at 32% 28%, #FFFFFF 0%, #F9A8D4 12%, #C026D3 46%, #4C1D95 82%, #1E1B4B 100%)',
        boxShadow: '0 30px 50px rgba(0,0,0,0.45)',
      }}
    />
    <div
      style={{
        position: 'absolute',
        left: 236,
        top: 8,
        width: 58,
        height: 58,
        borderRadius: '50%',
        background: 'radial-gradient(circle at 35% 30%, #FFFFFF 0%, #67E8F9 25%, #0E7490 90%)',
      }}
    />
  </div>
);

const EmptyDashboard: React.FC = () => (
  <div
    style={{
      width: 340,
      height: 270,
      borderRadius: 22,
      background: '#FFFFFF',
      padding: 20,
      boxSizing: 'border-box',
      boxShadow: '0 24px 60px rgba(0,0,0,0.45)',
      display: 'flex',
      flexDirection: 'column',
      gap: 12,
    }}
  >
    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
      {['#F87171', '#FBBF24', '#34D399'].map((c) => (
        <span key={c} style={{ width: 11, height: 11, borderRadius: '50%', background: c }} />
      ))}
      <span style={{ marginLeft: 8, fontFamily: COMIC, fontStyle: 'italic', fontSize: 20, fontWeight: 700, color: '#6D28D9' }}>Dashbaord</span>
    </div>
    <div style={{ display: 'flex', gap: 10 }}>
      <div style={{ flex: 1, borderRadius: 12, background: '#F3F4F6', padding: 10 }}>
        <div style={{ fontFamily: IMPACT, fontWeight: 800, textTransform: 'uppercase', fontSize: 30, color: '#16A34A' }}>+247%</div>
        <div style={{ fontFamily: SERIF, fontSize: 13, color: '#9CA3AF' }}>Lorem ipsum</div>
      </div>
      <div style={{ flex: 1, borderRadius: 12, background: '#F3F4F6', padding: 10 }}>
        <div style={{ height: 12, width: '80%', borderRadius: 6, background: '#E5E7EB', marginBottom: 8 }} />
        <div style={{ height: 12, width: '55%', borderRadius: 6, background: '#E5E7EB' }} />
      </div>
    </div>
    <div style={{ flex: 1, display: 'flex', alignItems: 'flex-end', gap: 9, padding: '0 6px' }}>
      {[38, 62, 30, 80, 52, 94, 44].map((h, i) => (
        <div
          key={i}
          style={{
            flex: 1,
            height: `${h}%`,
            borderRadius: '6px 6px 0 0',
            background: 'linear-gradient(180deg, #A855F7 0%, #EC4899 100%)',
          }}
        />
      ))}
    </div>
  </div>
);

const BrokenCopyCard: React.FC = () => (
  <div
    style={{
      width: 450,
      borderRadius: 18,
      background: '#FEF9C3',
      padding: '18px 24px',
      boxSizing: 'border-box',
      boxShadow: '0 24px 60px rgba(0,0,0,0.45)',
      display: 'flex',
      flexDirection: 'column',
      gap: 6,
    }}
  >
    <span style={{ fontFamily: SERIF, fontStyle: 'italic', fontSize: 32, color: '#111827', lineHeight: 1.05 }}>
      Seamlessly levrage the futrue
    </span>
    <span style={{ fontFamily: FONTS.mono, fontSize: 19, color: '#DC2626' }}>{'of {{product_name}} ✦✦'}</span>
    <span style={{ fontFamily: FONTS.mono, fontSize: 15, color: '#6B7280', textDecoration: 'line-through' }}>
      [object Object] undefined NaN
    </span>
  </div>
);

const EmojiRow: React.FC = () => (
  <div style={{ display: 'flex', gap: 30, fontFamily: EMOJI, fontSize: 60, lineHeight: 1 }}>
    {['🚀', '✨', '🔥', '💯', '🎉'].map((e, i) => (
      <span key={e} style={{ display: 'inline-block', transform: `rotate(${[-12, 8, -4, 14, -9][i]}deg) translateY(${[0, -14, 6, -8, 4][i]}px)` }}>
        {e}
      </span>
    ))}
  </div>
);

const IsoIllustration: React.FC = () => (
  <div style={{ position: 'relative', width: 330, height: 250 }}>
    <svg width={330} height={210} viewBox="0 0 330 210">
      <defs>
        <linearGradient id="v06-iso-top" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#F0ABFC" />
          <stop offset="1" stopColor="#A855F7" />
        </linearGradient>
        <linearGradient id="v06-iso-left" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#7C3AED" />
          <stop offset="1" stopColor="#3B0764" />
        </linearGradient>
        <linearGradient id="v06-iso-right" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#EC4899" />
          <stop offset="1" stopColor="#831843" />
        </linearGradient>
        <linearGradient id="v06-iso-pyr" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#67E8F9" />
          <stop offset="1" stopColor="#2563EB" />
        </linearGradient>
      </defs>
      {/* kubus isometrik */}
      <polygon points="100,30 170,65 100,100 30,65" fill="url(#v06-iso-top)" />
      <polygon points="30,65 100,100 100,180 30,145" fill="url(#v06-iso-left)" />
      <polygon points="100,100 170,65 170,145 100,180" fill="url(#v06-iso-right)" />
      {/* piramida */}
      <polygon points="250,40 300,170 250,195" fill="url(#v06-iso-pyr)" />
      <polygon points="250,40 250,195 200,170" fill="#1E3A8A" />
    </svg>
    <span
      style={{
        position: 'absolute',
        left: 18,
        bottom: 0,
        fontFamily: IMPACT, fontWeight: 800, textTransform: 'uppercase',
        fontSize: 40,
        background: 'linear-gradient(90deg, #FDE047, #F472B6)',
        WebkitBackgroundClip: 'text',
        backgroundClip: 'text',
        color: 'transparent',
        whiteSpace: 'nowrap',
      }}
    >
      NEXT-GEN AI
    </span>
  </div>
);

const Testimonial: React.FC = () => (
  <div
    style={{
      width: 330,
      borderRadius: 22,
      background: '#FFFFFF',
      padding: '20px 22px',
      boxSizing: 'border-box',
      boxShadow: '0 24px 60px rgba(0,0,0,0.45)',
      display: 'flex',
      flexDirection: 'column',
      gap: 8,
    }}
  >
    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
      <span style={{ width: 46, height: 46, borderRadius: '50%', background: NORAK }} />
      <span style={{ fontSize: 24, color: '#F59E0B', letterSpacing: 2 }}>★★★★★</span>
    </div>
    <span style={{ fontFamily: COMIC, fontStyle: 'italic', fontSize: 26, fontWeight: 700, color: '#111827', lineHeight: 1.1 }}>
      “Game chnager!!!” <span style={{ fontFamily: EMOJI }}>🙌</span>
    </span>
    <span style={{ fontFamily: SERIF, fontSize: 16, color: '#6B7280' }}>— Jhon D., CEO of Company</span>
  </div>
);

const Sticker: React.FC<{ e: string; size: number }> = ({ e, size }) => (
  <span style={{ fontFamily: EMOJI, fontSize: size, lineHeight: 1 }}>{e}</span>
);

type CollagePiece = {
  x: number; // pusat slot (koordinat frame)
  y: number;
  rot: number;
  delay: number;
  node: React.ReactNode;
};

const COLLAGE: CollagePiece[] = [
  { x: 285, y: 200, rot: -7, delay: 0, node: <SaasHeroCard /> },
  { x: 1660, y: 560, rot: 5, delay: 1, node: <EmptyDashboard /> },
  { x: 230, y: 575, rot: -4, delay: 3, node: <Testimonial /> },
  { x: 1650, y: 205, rot: 0, delay: 4, node: <GlossyBlob /> },
  { x: 1480, y: 915, rot: -4, delay: 5, node: <BrokenCopyCard /> },
  { x: 330, y: 905, rot: 3, delay: 6, node: <IsoIllustration /> },
  { x: 960, y: 118, rot: 3, delay: 6, node: <HypeBadge /> },
  { x: 940, y: 975, rot: 0, delay: 7, node: <EmojiRow /> },
  { x: 610, y: 330, rot: -14, delay: 8, node: <Sticker e="✨" size={46} /> },
  { x: 1400, y: 345, rot: 12, delay: 8, node: <Sticker e="🤖" size={52} /> },
  { x: 640, y: 770, rot: 10, delay: 8, node: <Sticker e="💫" size={46} /> },
  { x: 1330, y: 790, rot: -10, delay: 9, node: <Sticker e="🦄" size={54} /> },
];

const ResultAndSlopSubBeat: React.FC<{ frame: number }> = ({ frame }) => {
  const { fps } = useVideoConfig();

  // kamera: whip-tilt turun dari "Result" ke "AI slop" (transisi lewat gerak kamera, bukan efek tempel)
  const whip = move(frame, T.whipStart, T.whipFrames, 'whip');
  const tilt = -whip * H;
  // push pelan saat kolase mengepung, lalu dolly menembus kolase (F07d)
  const push = interpolate(frame, [T.slopPop, T.diveStart], [1, 1.06], {
    easing: CURVE.drift,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const dive = move(frame, T.diveStart, T.diveFrames, 'leave');
  const camScale = push * (1 + dive * 2.4);
  const camDrift = drift(frame, fps, 4, 4.1);
  const darkFade = move(frame, T.diveStart + 2, T.diveFrames - 1, 'heavy');

  // F07a "Result": huruf menghantam masuk satu per satu (jeda tidak rata), tracking merapat
  const RESULT = 'Result';
  const resultPush = interpolate(frame, [0, T.whipStart + 4], [1.0, 1.06], {
    easing: CURVE.drift,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const resultDelays = [0, 1, 2, 4, 5, 7];
  const glintP = move(frame, T.slopGlint, T.glintFrames, 'whip');

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <LinearThemeBg variant="darkRedBottom" dotGrid dotOpacity={0.14} panX={camDrift.x * 0.5} panY={camDrift.y * 0.5} seedId="v06-dark-red" />
      {darkFade > 0 && (
        <AbsoluteFill style={{ opacity: darkFade }}>
          <LinearThemeBg variant="darkBottom" dotGrid dotOpacity={0.08} panX={camDrift.x * 0.5} panY={camDrift.y * 0.5} seedId="v06-dark-fade" />
        </AbsoluteFill>
      )}

      {/* lapis "Result" */}
      {whip < 0.999 && (
        <AbsoluteFill
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            paddingBottom: 52, // tengah optis (R7c)
            transform: `translate(${camDrift.x}px, ${camDrift.y + tilt}px) scale(${resultPush})`,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'baseline' }}>
            {RESULT.split('').map((ch, i) => {
              const p = move(frame, T.resultIn + resultDelays[i], 7, 'land');
              const track = interpolate(frame, [0, 12], [0.08, -0.045], {
                easing: CURVE.reveal,
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
              });
              return (
                <span
                  key={i}
                  style={{
                    display: 'inline-block',
                    fontFamily: FONTS.sans,
                    fontSize: 250,
                    fontWeight: 700,
                    lineHeight: 1,
                    letterSpacing: `${track}em`,
                    color: COLORS.paper,
                    opacity: Math.min(1, p * 2.2),
                    transform: `translateY(${(1 - p) * -150}px) scale(${1.5 - 0.5 * p})`,
                  }}
                >
                  {ch}
                </span>
              );
            })}
          </div>
        </AbsoluteFill>
      )}

      {/* lapis "AI slop" + kolase (satu dunia, satu kamera) */}
      {whip > 0.001 && (
        <AbsoluteFill
          style={{
            transform: `translate(${camDrift.x}px, ${camDrift.y + tilt + H}px) scale(${camScale})`,
            transformOrigin: `${CX}px ${CY}px`,
          }}
        >
          {COLLAGE.map((pc, i) => {
            const p = move(frame, T.collageIn + pc.delay, 10, 'land');
            if (p <= 0) return null;
            // datang dari luar frame searah vektor pusat → slot (mengepung dari pinggir)
            const vx = pc.x - CX;
            const vy = pc.y - CY;
            const len = Math.max(1, Math.hypot(vx, vy));
            const far = 900;
            const ox = (vx / len) * far * (1 - p);
            const oy = (vy / len) * far * (1 - p);
            const jitter = Math.sin(frame * 0.9 + i * 1.7) * 0.9; // motion-ok: intentional slop card jitter
            return (
              <div
                key={i}
                style={{
                  position: 'absolute',
                  left: pc.x + ox,
                  top: pc.y + oy,
                  transform: `translate(-50%, -50%) rotate(${pc.rot * (0.4 + 0.6 * p) + jitter}deg) scale(${0.85 + 0.15 * p})`,
                }}
              >
                {pc.node}
              </div>
            );
          })}

          {/* "AI slop" Geist 800 di tengah + RGB chromatic glitch split & slice shift deterministik */}
          <AbsoluteFill
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              paddingBottom: 64 /* tengah optis (R7c) */,
              transform: `translate(${camDrift.x * 0.35}px, ${camDrift.y * 0.35}px)`,
            }}
          >
            {(() => {
              const gRel = Math.max(0, Math.floor(frame - T.slopPop));
              const glitchActive = [1, 2, 3, 6, 7, 8, 11, 12, 17, 18, 23, 24].includes(gRel);
              const gx = glitchActive ? (gRel % 2 === 0 ? 12 : -11) : 4;
              const gy = glitchActive ? (gRel % 3 === 0 ? -3 : 2) : 0;
              const skew = glitchActive ? (gRel % 2 === 0 ? 4.5 : -4.5) : 0;
              return (
                <div style={{ position: 'relative', display: 'flex', alignItems: 'baseline' }}>
                  {glitchActive && (
                    <>
                      <span
                        style={{
                          ...SLOP_TEXT_STYLE,
                          position: 'absolute',
                          left: 0,
                          top: 0,
                          color: '#00F0FF',
                          opacity: 0.72,
                          mixBlendMode: 'screen',
                          transform: `translate(${-gx}px, ${gy}px) skewX(${-skew}deg)`,
                          clipPath: 'inset(12% 0 42% 0)',
                        }}
                      >
                        AI slop
                      </span>
                      <span
                        style={{
                          ...SLOP_TEXT_STYLE,
                          position: 'absolute',
                          left: 0,
                          top: 0,
                          color: '#FF2A5F',
                          opacity: 0.72,
                          mixBlendMode: 'screen',
                          transform: `translate(${gx}px, ${-gy}px) skewX(${skew}deg)`,
                          clipPath: 'inset(48% 0 8% 0)',
                        }}
                      >
                        AI slop
                      </span>
                    </>
                  )}
                  {SLOP_GLYPHS.map((g, i) => {
                    const s = spring({
                      frame: frame - (T.slopPop + g.d),
                      fps,
                      config: { damping: 15, stiffness: 280, mass: 0.6 },
                    });
                    const settle = 1 - Math.min(1, s);
                    const glyphGlitchX = glitchActive && i >= 3 ? (i % 2 === 0 ? gx * 0.6 : -gx * 0.5) : 0;
                    const glyphSkew = glitchActive && i >= 3 ? skew * (i % 2 === 0 ? 1 : -1) : 0;
                    return (
                      <span
                        key={i}
                        style={{
                          ...SLOP_TEXT_STYLE,
                          display: 'inline-block',
                          color: g.fill,
                          opacity: Math.min(1, s * 3),
                          textShadow: glitchActive
                            ? '7px 0 rgba(0, 240, 255, 0.72), -7px 0 rgba(255, 42, 95, 0.72)'
                            : i >= 3
                              ? '3px 0 rgba(0, 240, 255, 0.35), -3px 0 rgba(255, 42, 95, 0.35), 0 0 46px rgba(255, 92, 120, 0.28)'
                              : '0 0 46px rgba(255, 92, 120, 0.28)',
                          transform: `translate(${glyphGlitchX}px, ${settle * 90}px) rotate(${g.rot * settle * 3}deg) skewX(${glyphSkew}deg) scale(${0.6 + 0.4 * Math.max(0, s)})`,
                        }}
                      >
                        {g.ch}
                      </span>
                    );
                  })}
              {/* kilau: salinan teks yang sama, hanya pita putih miring yang terlihat (background-clip: text) */}
              {glintP > 0 && glintP < 1 && (
                <span
                  style={{
                    ...SLOP_TEXT_STYLE,
                    position: 'absolute',
                    left: 0,
                    top: 0,
                    color: 'transparent',
                    backgroundImage:
                      'linear-gradient(105deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0) 40%, rgba(255,255,255,0.55) 46%, rgba(255,255,255,0.95) 50%, rgba(255,255,255,0.55) 54%, rgba(255,255,255,0) 60%, rgba(255,255,255,0) 100%)',
                    backgroundSize: '300% 100%',
                    backgroundPosition: `${100 - glintP * 100}% 0%`,
                    WebkitBackgroundClip: 'text',
                    backgroundClip: 'text',
                    filter: 'drop-shadow(0 0 10px rgba(255,255,255,0.35))',
                  }}
                >
                  AI slop
                </span>
              )}
                </div>
              );
            })()}
          </AbsoluteFill>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

// ── F08a: satu baris kata per kata ───────────────────────────────────────────
const F08A_WORDS: NarrWord[] = [
  // R12 #2: jangkar VO v5, src = (24 + t*30 - 495) * 135/123
  { text: 'Your', at: 55 },
  { text: 'tools', at: 70 },
  { text: 'don\u2019t', at: 80 },
  { text: 'speak', at: 88 },
  { text: 'the', at: 95 },
  { text: 'same', at: 98 },
  { text: 'language.', at: 107, accent: true },
];

// ── F08b: cahaya halus (gradien radial 28 tingkat, falloff gaussian, alfa → 0 tepat di tepi) ──
const softGlow = (rgb: string, peak: number, sigma: number, plateau = 0) => {
  const N = 72;
  const stops: string[] = [];
  for (let k = 0; k <= N; k++) {
    const t = k / N;
    const u = Math.max(0, (t - plateau) / Math.max(0.0001, 1 - plateau));
    const a = peak * Math.exp(-Math.pow(u / sigma, 2)) * (1 - Math.pow(t, 6));
    stops.push(`rgba(${rgb}, ${a.toFixed(4)}) ${(t * 100).toFixed(2)}%`);
  }
  return `radial-gradient(circle closest-side, ${stops.join(', ')})`;
};

const GlowDisc: React.FC<{ d: number; bg: string; opacity?: number }> = ({ d, bg, opacity = 1 }) => (
  <div
    style={{
      position: 'absolute',
      left: CX - d / 2,
      top: CY - d / 2,
      width: d,
      height: d,
      background: bg,
      opacity,
      pointerEvents: 'none',
    }}
  />
);

const MergeChip: React.FC<{ side: 'left' | 'right'; offset: number; enter: number; fade: number }> = ({
  side,
  offset,
  enter,
  fade,
}) => (
  <div
    style={{
      position: 'absolute',
      left: side === 'left' ? CX - offset : CX + offset,
      top: CY,
      transform: `translate(${side === 'left' ? '-100%' : '0%'}, -50%) scale(${enter})`,
      width: 320,
      height: 112,
      background: 'rgba(20, 14, 42, 0.94)',
      border: '2px solid rgba(196, 179, 250, 0.48)',
      borderRadius: 22,
      padding: '0 26px',
      boxSizing: 'border-box',
      boxShadow: '0 20px 50px rgba(7, 6, 11, 0.65)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      opacity: enter * fade,
    }}
  >
    <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
      <div
        style={{
          width: 54,
          height: 54,
          borderRadius: 14,
          background: side === 'left' ? 'rgba(255, 255, 255, 0.1)' : 'rgba(123, 92, 225, 0.28)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {side === 'left' ? (
          <AppLogo name="figma" size={32} />
        ) : (
          <svg width={30} height={30} viewBox="0 0 24 24" fill="none">
            <rect x={2.5} y={4.5} width={19} height={15} rx={3.5} stroke={COLORS.lavenderText} strokeWidth={1.9} />
            <path d="M10 9L15.5 12L10 15V9Z" fill={COLORS.lavenderText} />
          </svg>
        )}
      </div>
      <span style={{ fontFamily: FONTS.sans, fontSize: 28, fontWeight: 700, color: COLORS.paper, letterSpacing: '-0.02em' }}>
        {side === 'left' ? 'Figma' : 'Video'}
      </span>
    </div>
    <span
      style={{
        fontFamily: FONTS.mono,
        fontSize: 16,
        fontWeight: 700,
        color: COLORS.lavenderText,
        background: 'rgba(123, 92, 225, 0.25)',
        borderRadius: RADII.sm,
        padding: '6px 11px',
      }}
    >
      {side === 'left' ? '.fig' : '.mp4'}
    </span>
  </div>
);

const LanguageLineAndMerge: React.FC<{ frame: number }> = ({ frame }) => {
  const { fps } = useVideoConfig();
  const camDrift = drift(frame, fps, 4, 5.2);

  // F08a: dolly pelan, lalu kamera menembus baris → F08b
  const lineDolly = interpolate(frame, [T.lineStart, T.lineExit], [0.98, 1.04], {
    easing: CURVE.drift,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const lineDive = move(frame, T.lineExit, 3, 'leave');
  const lineOpacity = 1 - interpolate(frame, [T.lineExit, T.lineExit + 3], [0, 1], {
    easing: CURVE.leave,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // F08b: dua chip menyatu, bintang lahir, cahaya membesar halus jadi flash
  // R12: dipadatkan ke 126–134 supaya "language." tetap utuh sampai VO selesai
  const objEnter = move(frame, T.mergeStart, 3, 'land');
  const converge = move(frame, T.mergeStart + 1, 5, 'heavy');
  // fuse: kedua chip masuk ke bintang (bukan berhenti lalu memudar abu-abu di tengah cahaya)
  const fuse = move(frame, T.mergeStart + 4, 3, 'leave');
  const chipOffset = interpolate(converge, [0, 1], [380, 40]) - 230 * fuse;
  const chipFade = interpolate(frame, [T.mergeStart + 5, T.mergeStart + 7], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const glowIn = move(frame, T.mergeStart + 1, 4, 'reveal');
  const f = move(frame, T.flashStart, 135 - T.flashStart, 'heavy'); // 0 → 1 tepat di akhir adegan
  const starOpacity = glowIn * (1 - interpolate(f, [0.45, 0.85], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const starScale = 0.85 + 0.15 * glowIn + 0.5 * f;
  // flash: lavender-putih penuh tepat di frame terakhir V06 (134) → V07 mulai dari terang
  const wash = interpolate(frame, [131, 134], [0, 1], {
    easing: CURVE.heavy,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const mergeActive = frame >= T.mergeStart;

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <LinearThemeBg variant="darkBottom" dotGrid dotOpacity={0.08} seedId="v06-dark-bot" />

      {mergeActive && (
        <AbsoluteFill style={{ transform: `translate(${camDrift.x}px, ${camDrift.y}px)` }}>
          {/* cahaya: 3 lapis gaussian, tanpa tepi lingkaran (alfa 0 di tepi kotak) */}
          <GlowDisc d={1100 + 1900 * f} bg={softGlow('123, 92, 225', 0.5 + 0.35 * f, 0.42)} opacity={glowIn} />
          <GlowDisc d={560 + 1700 * f} bg={softGlow('196, 179, 250', 0.62 + 0.38 * f, 0.4)} opacity={glowIn} />
          <GlowDisc
            d={260 + 2400 * Math.pow(f, 1.3)}
            bg={softGlow('255, 255, 255', 0.95, 0.42, 0.06 + 0.14 * f)}
            opacity={glowIn}
          />
          {f > 0 && (
            <svg
              width={1920}
              height={1080}
              viewBox="0 0 1920 1080"
              style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
            >
              <circle
                cx={CX}
                cy={CY}
                r={90 + f * 1250}
                fill="none"
                stroke="rgba(255, 255, 255, 0.72)"
                strokeWidth={Math.max(2, 26 * (1 - f))}
                opacity={clamp01((1 - f * 0.85) * 0.9)}
              />
              {Array.from({ length: 12 }).map((_, rIdx) => {
                const ang = (rIdx * 30 * Math.PI) / 180;
                const r0 = 80 + f * 320;
                const r1 = 180 + f * 960;
                return (
                  <line
                    key={rIdx}
                    x1={CX + Math.cos(ang) * r0}
                    y1={CY + Math.sin(ang) * r0}
                    x2={CX + Math.cos(ang) * r1}
                    y2={CY + Math.sin(ang) * r1}
                    stroke="rgba(236, 228, 255, 0.85)"
                    strokeWidth={Math.max(1.5, 6 * (1 - f))}
                    strokeLinecap="round"
                    opacity={clamp01(Math.sin(Math.PI * f) * 0.85)}
                  />
                );
              })}
            </svg>
          )}

          <MergeChip side="left" offset={chipOffset} enter={objEnter * (1 - 0.45 * fuse)} fade={chipFade} />
          <MergeChip side="right" offset={chipOffset} enter={objEnter * (1 - 0.45 * fuse)} fade={chipFade} />

          {/* bintang ungu */}
          <svg
            width={210}
            height={210}
            viewBox="0 0 64 64"
            style={{
              position: 'absolute',
              left: CX - 105,
              top: CY - 105,
              opacity: starOpacity,
              transform: `scale(${starScale}) rotate(${(frame - T.mergeStart) * 2.2}deg)`,
            }}
          >
            <path d="M32 2 Q35 29 62 32 Q35 35 32 62 Q29 35 2 32 Q29 29 32 2 Z" fill={COLORS.accent} />
            <path d="M32 10 Q34 30 54 32 Q34 34 32 54 Q30 34 10 32 Q30 30 32 10 Z" fill="#FFFFFF" />
          </svg>

          {/* dither halus di atas cahaya → tanpa banding 8-bit */}
          <svg width={W} height={H} style={{ position: 'absolute', inset: 0, opacity: 0.07 * glowIn, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
            <filter id="v06-glow-dither">
              <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="1" stitchTiles="stitch" />
            </filter>
            <rect width="100%" height="100%" filter="url(#v06-glow-dither)" />
          </svg>

        </AbsoluteFill>
      )}
      {lineOpacity > 0.01 && (
        <AbsoluteFill
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            paddingBottom: 60, // tengah optis (R7c)
            transform: `translate(${camDrift.x}px, ${camDrift.y}px) scale(${lineDolly * (1 + lineDive * 1.6)})`,
            opacity: lineOpacity,
          }}
        >
          <NarrationLine frame={frame} words={F08A_WORDS} fontSize={64} />
        </AbsoluteFill>
      )}

      {/* flash lavender-putih menjembatani ke V07 (F09a); di luar lapis kamera supaya menutup tepi frame */}
      {wash > 0 && <AbsoluteFill style={{ background: '#FBF9FF', opacity: wash, pointerEvents: 'none' }} />}
      {/* dither akhir di atas flash: memecah tangga 8-bit (cincin) di area hampir putih; hilang di frame terakhir */}
      {mergeActive && wash < 0.999 && (
        <svg width={W} height={H} style={{ position: 'absolute', inset: 0, opacity: 0.045 * glowIn * (1 - Math.pow(wash, 4)), pointerEvents: 'none' }}>
          <filter id="v06-flash-dither">
            <feTurbulence type="fractalNoise" baseFrequency="0.95" numOctaves="1" seed="7" stitchTiles="stitch" />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="100%" height="100%" filter="url(#v06-flash-dither)" />
        </svg>
      )}
    </AbsoluteFill>
  );
};

export const V06NotWeakAndChain: React.FC = () => {
  const frame = useCurrentFrame();
  if (frame < T.lineStart) {
    return <ResultAndSlopSubBeat frame={frame} />;
  }
  return <LanguageLineAndMerge frame={frame} />;
};
