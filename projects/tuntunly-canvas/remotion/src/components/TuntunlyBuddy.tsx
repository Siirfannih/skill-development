import React from 'react';

export type BuddyRole = 'plan' | 'research' | 'build' | 'review';
export type BuddyExpression =
  | 'idle'
  | 'thinking'
  | 'checking'
  | 'surprised'
  | 'proud'
  | 'pointing'
  | 'working'
  | 'celebrate';

export type TuntunlyBuddyProps = {
  role?: BuddyRole;
  expression?: BuddyExpression;
  size?: number;
  /** Optional Remotion frame number for deterministic idle breath & blink */
  frame?: number;
  /** Wrap inside a crisp #FFFFFF circular badge (avatar mode) */
  badge?: boolean;
  style?: React.CSSProperties;
};

const ROLE_CONFIG: Record<
  BuddyRole,
  { fill: string; ink: string; accent: string; path: string }
> = {
  plan: {
    fill: '#7B5CE1',
    ink: '#FEFCF6',
    accent: '#FFE14D',
    path: 'M58 14 C64 6, 74 10, 69 20 C88 22, 102 40, 102 74 C102 96, 90 106, 60 106 C30 106, 18 96, 18 74 C18 38, 34 20, 56 20 C54 17, 55 15, 58 14 Z',
  },
  research: {
    fill: '#7EBB3C',
    ink: '#141414',
    accent: '#FEFCF6',
    path: 'M22 76 C22 40, 38 20, 62 20 C76 20, 86 12, 92 14 C94 22, 90 30, 95 36 C101 44, 102 60, 102 76 C102 98, 90 106, 60 106 C30 106, 22 98, 22 76 Z',
  },
  build: {
    fill: '#E85D2A',
    ink: '#141414',
    accent: '#FEFCF6',
    path: 'M18 76 C18 34, 30 16, 60 16 C90 16, 102 34, 102 76 C102 98, 90 106, 60 106 C30 106, 18 98, 18 76 Z',
  },
  review: {
    fill: '#141414',
    ink: '#FEFCF6',
    accent: '#7EBB3C',
    path: 'M20 62 C20 26, 28 18, 60 18 C92 18, 100 26, 100 62 C100 98, 92 106, 60 106 C28 106, 20 98, 20 62 Z',
  },
};

export const TuntunlyBuddy: React.FC<TuntunlyBuddyProps> = ({
  role = 'build',
  expression = 'idle',
  size = 120,
  frame,
  badge = false,
  style,
}) => {
  const cfg = ROLE_CONFIG[role];
  const breath = frame !== undefined ? Math.sin(frame * 0.1) * 0.025 : 0;
  const isBlink = frame !== undefined ? frame % 96 >= 92 : false;

  const renderFace = () => {
    if (isBlink) {
      return (
        <g>
          <path d="M42 57 L53 57" stroke={cfg.ink} strokeWidth="4.5" strokeLinecap="round" />
          <path d="M67 57 L78 57" stroke={cfg.ink} strokeWidth="4.5" strokeLinecap="round" />
          <path d="M52 76 Q60 82 68 76" stroke={cfg.ink} strokeWidth="4.2" strokeLinecap="round" fill="none" />
        </g>
      );
    }

    switch (expression) {
      case 'thinking':
        return (
          <g>
            {/* Eyes shifted slightly up-right */}
            <circle cx="50" cy="52" r="4.8" fill={cfg.ink} />
            <circle cx="74" cy="52" r="4.8" fill={cfg.ink} />
            {/* One raised brow */}
            <path d="M43 42 Q50 38 56 42" stroke={cfg.ink} strokeWidth="3.5" strokeLinecap="round" fill="none" />
            {/* Flat pensive mouth */}
            <path d="M54 74 L68 72" stroke={cfg.ink} strokeWidth="4.2" strokeLinecap="round" />
            {/* Minimal thinking question mark accent */}
            <path
              d="M97 22 C97 16, 107 16, 107 22 C107 26, 102 27, 102 31"
              stroke={cfg.fill === '#141414' ? '#E85D2A' : '#141414'}
              strokeWidth="3.5"
              strokeLinecap="round"
              fill="none"
            />
            <circle cx="102" cy="37" r="2.2" fill={cfg.fill === '#141414' ? '#E85D2A' : '#141414'} />
          </g>
        );

      case 'checking':
        return (
          <g>
            {/* Focused narrowed eyes */}
            <path d="M42 55 L54 55" stroke={cfg.ink} strokeWidth="4.5" strokeLinecap="round" />
            <path d="M66 55 L78 55" stroke={cfg.ink} strokeWidth="4.5" strokeLinecap="round" />
            <path d="M41 46 L55 48" stroke={cfg.ink} strokeWidth="3.5" strokeLinecap="round" />
            <path d="M79 46 L65 48" stroke={cfg.ink} strokeWidth="3.5" strokeLinecap="round" />
            {/* Small steady mouth */}
            <path d="M53 75 L67 75" stroke={cfg.ink} strokeWidth="4.2" strokeLinecap="round" />
            {/* Check badge */}
            <circle cx="95" cy="27" r="13" fill={cfg.fill === '#7EBB3C' ? '#141414' : '#7EBB3C'} />
            <path
              d="M89 27 L93.5 31.5 L101 22.5"
              stroke="#FEFCF6"
              strokeWidth="3.2"
              strokeLinecap="round"
              strokeLinejoin="round"
              fill="none"
            />
          </g>
        );

      case 'surprised':
        return (
          <g>
            <circle cx="48" cy="52" r="5.8" fill={cfg.ink} />
            <circle cx="72" cy="52" r="5.8" fill={cfg.ink} />
            <ellipse cx="60" cy="75" rx="6.5" ry="8.5" fill={cfg.ink} />
            {/* Exclamation accent */}
            <path
              d="M99 16 L99 30"
              stroke="#E85D2A"
              strokeWidth="4.2"
              strokeLinecap="round"
            />
            <circle cx="99" cy="37" r="2.4" fill="#E85D2A" />
          </g>
        );

      case 'proud':
        return (
          <g>
            {/* Happy closed > < arcs */}
            <path d="M42 58 Q48 48 54 58" stroke={cfg.ink} strokeWidth="4.5" strokeLinecap="round" fill="none" />
            <path d="M66 58 Q72 48 78 58" stroke={cfg.ink} strokeWidth="4.5" strokeLinecap="round" fill="none" />
            {/* Big D grin */}
            <path d="M47 70 Q60 72 73 70 C73 84, 47 84, 47 70 Z" fill={cfg.ink} />
            {/* Sparkles */}
            <path d="M16 32 L16 42 M11 37 L21 37" stroke="#FFE14D" strokeWidth="3.2" strokeLinecap="round" />
            <path d="M104 34 L104 42 M100 38 L108 38" stroke="#FFE14D" strokeWidth="3.2" strokeLinecap="round" />
          </g>
        );

      case 'pointing':
        return (
          <g>
            {/* Left eye open, right eye wink */}
            <rect x="44" y="49" width="7.5" height="15" rx="3.75" fill={cfg.ink} />
            <path d="M66 56 Q72 50 78 56" stroke={cfg.ink} strokeWidth="4.2" strokeLinecap="round" fill="none" />
            <path d="M51 76 Q60 83 70 75" stroke={cfg.ink} strokeWidth="4.2" strokeLinecap="round" fill="none" />
            {/* Minimal directional arrow pill on right */}
            <path
              d="M95 58 L108 58 M102 52 L108 58 L102 64"
              stroke={cfg.fill === '#141414' ? '#E85D2A' : '#141414'}
              strokeWidth="4"
              strokeLinecap="round"
              strokeLinejoin="round"
              fill="none"
            />
          </g>
        );

      case 'working':
        return (
          <g>
            {/* Cool shades / visor */}
            <rect x="38" y="47" width="19" height="12" rx="4" fill={cfg.fill === '#141414' ? '#FEFCF6' : '#141414'} />
            <rect x="63" y="47" width="19" height="12" rx="4" fill={cfg.fill === '#141414' ? '#FEFCF6' : '#141414'} />
            <path d="M57 52 L63 52" stroke={cfg.fill === '#141414' ? '#FEFCF6' : '#141414'} strokeWidth="3.5" />
            <path d="M51 75 Q60 82 69 75" stroke={cfg.ink} strokeWidth="4.2" strokeLinecap="round" fill="none" />
          </g>
        );

      case 'celebrate':
        return (
          <g>
            {/* Star eyes */}
            <circle cx="48" cy="54" r="5.5" fill={cfg.ink} />
            <circle cx="72" cy="54" r="5.5" fill={cfg.ink} />
            <path d="M46 69 C46 86, 74 86, 74 69 Z" fill={cfg.ink} />
            {/* Confetti dots */}
            <circle cx="16" cy="24" r="4" fill="#E85D2A" />
            <circle cx="104" cy="22" r="4" fill="#7B5CE1" />
            <circle cx="106" cy="46" r="3.5" fill="#7EBB3C" />
          </g>
        );

      case 'idle':
      default:
        return (
          <g>
            <rect x="44" y="48" width="8.5" height="18" rx="4.25" fill={cfg.ink} />
            <rect x="67.5" y="48" width="8.5" height="18" rx="4.25" fill={cfg.ink} />
            <path d="M50 77 Q60 85 70 77" stroke={cfg.ink} strokeWidth="4.5" strokeLinecap="round" fill="none" />
          </g>
        );
    }
  };

  const svg = (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 120"
      fill="none"
      style={{
        display: 'block',
        transform: `scale(${1 + breath}, ${1 - breath * 0.6})`,
        transformOrigin: 'center bottom',
      }}
    >
      <path d={cfg.path} fill={cfg.fill} />
      {renderFace()}
    </svg>
  );

  if (!badge) {
    return <div style={{ width: size, height: size, flexShrink: 0, ...style }}>{svg}</div>;
  }

  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: '50%',
        background: '#FFFFFF',
        border: '2px solid rgba(20, 20, 20, 0.08)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        overflow: 'hidden',
        flexShrink: 0,
        ...style,
      }}
    >
      <div style={{ width: size * 0.84, height: size * 0.84 }}>{svg}</div>
    </div>
  );
};
