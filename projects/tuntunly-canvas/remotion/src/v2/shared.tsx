import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { COLORS, GRADIENTS, SHADOWS } from '../components/tokens';
import { TuntunlyBuddy, type BuddyExpression, type BuddyRole } from '../components/TuntunlyBuddy';

// R8b · timeline disinkron ke VO v5 yang mulai global f24 (koreksi Irfan: teks tidak boleh mendahului VO;
// pra-gulung 0,8 dtk hanya kursor ketik). Jangkar kata = 24 + t*30. Semua adegan sesudah V01 maju 21 f dari R8.
// src = durasi asli adegan; TimeMap memutar adegan asli secepat src/duration (>= 1, tidak pernah melambat).
export const VO_START = 24;
export const V2_TIMELINE = {
  V01: { from: 0, duration: 55, src: 55 }, // Every 24 · strong 33 · idea 43 → selam ke "starts" 55
  V02: { from: 55, duration: 39, src: 72 }, // "starts messy" → "a quick" 94
  V03: { from: 85, duration: 93, src: 120 }, // masuk lewat mask titik "messy." (X02) 85–94 → "Then" 178
  V04: { from: 178, duration: 103, src: 178, anchors: [[0, 0], [33, 59], [34, 60], [85, 125], [103, 178]] }, // "five" 213 · pan mendarat di "Most" 281
  V05: { from: 281, duration: 214, src: 214 }, // F06a "Most…boxes" 281–395 · whip · F06b "Ask…" 395–495
  V06: { from: 495, duration: 123, src: 135 }, // "AI slop." + "Your tools…" + flash → "Meet" 618
  V07: { from: 618, duration: 150, src: 150 }, // "Meet Tuntunly Canvas. It takes you…"
  V08: { from: 768, duration: 758, src: 758 }, // demo fitur → "Your" 1526
  V09: { from: 1526, duration: 230, src: 230 }, // "Your process…" → "A canvas" 1756
  V10: { from: 1756, duration: 329, src: 329 }, // "A canvas for…" → akhir VO 2054 + ekor
} as const;

export type V2StillSpec = {
  id: string;
  frame: number;
  act: string;
  theme: string;
  camera: string;
  vo: string;
  note: string;
};

export const V2_STILLS: V2StillSpec[] = [
  { id: 'F01a', frame: 32, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'L4 Foreground + Grok Buddy', vo: 'Every strong idea...', note: 'Foreground giant 2-weight "Every strong idea" + massive Grok-scale Plan Buddy.' },
  { id: 'F01b', frame: 88, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'C05 Fly-Through + Dive', vo: '...idea [dive to white]', note: 'Camera flies past 50% foreground text as giant Buddy dives into bright white sun light.' },
  { id: 'F02a', frame: 126, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Macro Track', vo: '...starts...', note: 'Huge 260-300px 2-weight "starts messy." filling 75%+ frame with DirectionalBlur.' },
  { id: 'F02b', frame: 168, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Macro Settle', vo: '...messy.', note: 'Minimal whitespace: camera lands sharp on oversized #7B5CE1 "messy."' },
  { id: 'F03a', frame: 215, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C19 Micro Drift', vo: 'a quick sketch,', note: '1 focus: blank redrawn 16:9 artboard with vector ruler ticks & pencil cursor.' },
  { id: 'F03b', frame: 255, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'X07 Cut', vo: 'a rough note,', note: '1 focus: blank crisp document sheet with blinking line-1 caret.' },
  { id: 'F03c', frame: 295, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C20 Punch', vo: 'an empty prompt.', note: '1 focus: blank rounded AI prompt pill with blinking cursor & disabled send.' },
  { id: 'F04', frame: 345, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'DARK LINEAR', camera: 'Spring 2-Weight', vo: 'Then you bounce', note: 'Dual-weight Geist 400+800 kinetic "Then you bounce" over Dark Linear gradient.' },
  { id: 'F05a', frame: 405, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'FIGMA CHAOS', camera: 'C08 Collage', vo: 'between five different tools...', note: 'Tilted Figma-style chaos with 5 official SVGs: Notion, Figma, ChatGPT, Claude, CapCut.' },
  { id: 'F05b', frame: 468, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'CAMERA PAN', camera: 'C04/C07 Pan L->R', vo: '...just to make it move.', note: 'NO slider wipe: pure camera pan shifts Figma collage off left as dark world enters right.' },
  { id: 'F06a', frame: 583, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'DARK LINEAR', camera: 'Grok 1-Line + addx Dolly', vo: 'Most canvases stop at disconnected nodes.', note: 'ONE centered Geist 64px line built word by word with the VO; single accent word "disconnected" (700, lavender); wide empty dark space.' },
  { id: 'F06b', frame: 620, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'CLAUDE AI UI', camera: 'C03 Push', vo: 'Ask AI to turn Figma into video...', note: 'User prompts Claude for video -> Claude renders visibly broken AI-slop box output.' },
  { id: 'F07a', frame: 729, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'DARK RED LINEAR', camera: 'Kinetic Slam', vo: '...and you get', note: 'Single giant word "Result" (Geist 700) slamming in letter by letter, tracking snapping tight; nothing else in frame.' },
  { id: 'F07b', frame: 746, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'DARK RED LINEAR', camera: 'C07 Whip-Tilt Down', vo: 'AI slop.', note: 'Camera whip-tilts down to centered "AI slop" (Geist 800, 236px) with a soft white glint sweeping left to right.' },
  { id: 'F07c', frame: 766, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'DARK RED LINEAR', camera: 'Collage Surround', vo: '...AI slop.', note: 'Self-made AI-slop collage (tacky purple gradients, empty SaaS cards, broken copy, emoji, mixed fonts, generic 3D) closes in from the edges around centered "AI slop".' },
  { id: 'F07d', frame: 772, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'RED -> DARK LINEAR', camera: 'C05 Dolly Through Collage', vo: '[transition]', note: 'Camera dollies through the collage; cards fly past the frame edges as red fades to dark linear for F08a.' },
  { id: 'F08a', frame: 816, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'DARK LINEAR', camera: 'Grok 1-Line + addx Dolly', vo: "Tools don't speak the same language.", note: 'ONE centered Geist 64px line built word by word; single accent word "language." (700, lavender); camera then pushes through.' },
  { id: 'F08b', frame: 834, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & FAILURE', theme: 'DARK LINEAR', camera: 'C05 Merge Flash', vo: '...until one canvas connects them.', note: 'Figma + Video chips merge into a purple star; banding-free multi-stop radial glow grows into a soft lavender-white flash into V07.' },
  { id: 'F09a', frame: 855, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'LIGHT LINEAR', camera: 'HeyClicky Opener', vo: 'Meet Tuntunly Canvas.', note: 'Pure frame reveal first (no UI): 2-weight typing + cursor pill + peeking Buddy.' },
  { id: 'F09b', frame: 935, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Spring Assemble', vo: 'Meet Tuntunly Canvas.', note: 'Real Canvas top bar + floating bottom toolbar bounce cleanly into frame.' },
  { id: 'F10a', frame: 1040, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Papan C04 1.08x', vo: 'Notes and sketches to structured design...', note: 'Full-frame real Canvas (no PPT header): cursor wires F01 Cloud Opener -> Storyboard.' },
  { id: 'F10b', frame: 1175, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL MCP DRAWER', camera: 'Papan C03 1.18x', vo: 'Plug in Claude or ChatGPT through MCP. Copy as prompt.', note: 'Real Connect AI drawer (Claude/ChatGPT logos) + cursor clicking Copy as prompt.' },
  { id: 'F10c', frame: 1310, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'CLAUDE + STORYBOARD UI', camera: 'Half-Left Claude Gen', vo: 'Prompt Claude inside Canvas -> Live Storyboard!', note: 'Left panel opens Claude chat prompting Frame 01 -> Storyboard builds live F01 on stage.' },
  { id: 'F11a', frame: 1415, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'janengtran Beat', vo: 'Your process.', note: 'Centered 2-weight "Your process." surrounded by live modular Canvas widgets + Plan buddy.' },
  { id: 'F11b', frame: 1520, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'Snap Widget State', vo: 'Your control.', note: 'Widgets & buddy react live; center snaps to #ECE6FF handled "Your control."' },
  { id: 'F12a', frame: 1620, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Kinetic 2-Weight Type', vo: 'Canvas for Builder...', note: 'PURE 2-weight kinetic typography (no card boxes): cursor selects Builder + inline Buddy.' },
  { id: 'F12b', frame: 1695, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Rapid Word Cycle', vo: '...Educator. Student. Anything.', note: 'Cursor sweeps across pure typographic cycle: Educator | Student | Anything...' },
  { id: 'F12c', frame: 1815, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'C19 Calm Lockup', vo: 'Tuntunly. The work behind your best work. tuntunly.com', note: 'Clean final lockup: celebrate Buddy, Tuntunly wordmark, cursor on tuntunly.com pill.' },
];

export type LinearBgVariant =
  | 'darkBottom'
  | 'darkTop'
  | 'darkRedBottom'
  | 'lightBottom'
  | 'lightTop'
  | 'paper'
  | 'cloudSky';

export const LinearThemeBg: React.FC<{
  variant: LinearBgVariant;
  dotGrid?: boolean;
  dotOpacity?: number;
  noiseOpacity?: number;
  panX?: number;
  panY?: number;
  seedId?: string;
}> = ({
  variant,
  dotGrid = false,
  dotOpacity = 0.85,
  noiseOpacity = 0.032,
  panX = 0,
  panY = 0,
  seedId = 'bg-grain',
}) => {
  const bg =
    variant === 'darkBottom'
      ? GRADIENTS.darkLinearBottom
      : variant === 'darkTop'
        ? GRADIENTS.darkLinearTop
        : variant === 'darkRedBottom'
          ? GRADIENTS.darkRedBottom
          : variant === 'lightBottom'
            ? GRADIENTS.lightLinearBottom
            : variant === 'lightTop'
              ? GRADIENTS.lightLinearTop
              : variant === 'cloudSky'
                ? GRADIENTS.cloudSky
                : COLORS.paper;

  const isDark = variant === 'darkBottom' || variant === 'darkTop' || variant === 'darkRedBottom';
  const dotColor =
    variant === 'darkRedBottom'
      ? 'rgba(252, 165, 165, 0.14)'
      : isDark
        ? 'rgba(196, 179, 250, 0.16)'
        : COLORS.line;

  return (
    <AbsoluteFill style={{ background: bg, overflow: 'hidden' }}>
      {dotGrid && (
        <div
          style={{
            position: 'absolute',
            inset: -80,
            backgroundImage: `radial-gradient(${dotColor} 1.45px, transparent 1.45px)`,
            backgroundSize: '24px 24px',
            backgroundPosition: `${panX * 0.2}px ${panY * 0.2}px`,
            opacity: dotOpacity,
          }}
        />
      )}
      {isDark && noiseOpacity > 0 && (
        <svg
          width="100%"
          height="100%"
          style={{ position: 'absolute', inset: 0, opacity: noiseOpacity, pointerEvents: 'none', mixBlendMode: 'overlay' }}
        >
          <filter id={seedId}>
            <feTurbulence type="fractalNoise" baseFrequency="0.78" numOctaves="2" stitchTiles="stitch" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#${seedId})`} />
        </svg>
      )}
    </AbsoluteFill>
  );
};

export type AppLogoName = 'notion' | 'figma' | 'chatgpt' | 'claude' | 'capcut';

const LOGO_FILES: Record<AppLogoName, string> = {
  notion: 'logos/notion.svg',
  figma: 'logos/figma.svg',
  chatgpt: 'logos/chatgpt.svg',
  claude: 'logos/claude.svg',
  capcut: 'logos/capcut.svg',
};

export const AppLogo: React.FC<{
  name: AppLogoName;
  size?: number;
  badge?: boolean;
  badgeBg?: string;
  padding?: number;
  style?: React.CSSProperties;
}> = ({ name, size = 44, badge = false, badgeBg = '#FFFFFF', padding = 10, style }) => {
  const img = (
    <Img
      src={staticFile(LOGO_FILES[name])}
      style={{
        width: badge ? size - padding * 2 : size,
        height: badge ? size - padding * 2 : size,
        objectFit: 'contain',
        display: 'block',
      }}
    />
  );

  if (!badge) {
    return <div style={{ width: size, height: size, flexShrink: 0, ...style }}>{img}</div>;
  }

  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: Math.round(size * 0.26),
        background: badgeBg,
        boxShadow: SHADOWS.shadow2,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0,
        ...style,
      }}
    >
      {img}
    </div>
  );
};

export const MindsparkleBuddy: React.FC<{
  role?: BuddyRole;
  expression?: BuddyExpression;
  size?: number;
  frame?: number;
  sparkle?: boolean;
  tiltDeg?: number;
  scaleX?: number;
  scaleY?: number;
  style?: React.CSSProperties;
}> = ({
  role = 'plan',
  expression = 'idle',
  size = 128,
  frame: frameProp,
  sparkle = true,
  tiltDeg,
  scaleX = 1,
  scaleY = 1,
  style,
}) => {
  const cur = useCurrentFrame();
  const f = frameProp ?? cur;
  const floatY = Math.sin(f * 0.12) * 8;
  const autoTilt = tiltDeg ?? Math.sin(f * 0.08) * 5;
  const sparkPulse = 0.85 + Math.sin(f * 0.16) * 0.18;
  const sparkRotate = interpolate(f % 120, [0, 120], [0, 90]);

  return (
    <div
      style={{
        position: 'relative',
        width: size * 1.45,
        height: size * 1.35,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        transform: `translateY(${floatY}px) rotate(${autoTilt}deg) scale(${scaleX}, ${scaleY})`,
        transformOrigin: 'center center',
        ...style,
      }}
    >
      {sparkle && (
        <>
          <svg
            width={size * 0.28}
            height={size * 0.28}
            viewBox="0 0 32 32"
            style={{
              position: 'absolute',
              left: 0,
              top: size * 0.12,
              transform: `scale(${sparkPulse}) rotate(${sparkRotate}deg)`,
            }}
          >
            <path d="M16 2 Q18 14 30 16 Q18 18 16 30 Q14 18 2 16 Q14 14 16 2 Z" fill={COLORS.spark} />
          </svg>
          <svg
            width={size * 0.22}
            height={size * 0.22}
            viewBox="0 0 32 32"
            style={{
              position: 'absolute',
              right: 4,
              bottom: size * 0.14,
              transform: `scale(${2 - sparkPulse}) rotate(${-sparkRotate}deg)`,
            }}
          >
            <path d="M16 3 Q18 14 29 16 Q18 18 16 29 Q14 18 3 16 Q14 14 16 3 Z" fill="#FFFFFF" />
          </svg>
        </>
      )}
      <div
        style={{
          filter: 'drop-shadow(0 14px 22px rgba(20, 20, 20, 0.14))',
        }}
      >
        <TuntunlyBuddy role={role} expression={expression} size={size} frame={f} />
      </div>
    </div>
  );
};
