import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { clamp01, lerp, move } from '../lib/curves';
import { LinearThemeBg, MindsparkleBuddy } from './shared';
import { COLORS, FONTS } from '../components/tokens';

type CloudClusterProps = {
  x: number;
  y: number;
  scale?: number;
  flipX?: boolean;
  lobes: Array<{ cx: number; cy: number; r: number }>;
  baseWidth: number;
  baseHeight: number;
  shadeOffsetX?: number;
  shadeOffsetY?: number;
  opacity?: number;
};

const VectorCloud: React.FC<CloudClusterProps> = ({
  x,
  y,
  scale = 1,
  flipX = false,
  lobes,
  baseWidth,
  baseHeight,
  shadeOffsetX = 14,
  shadeOffsetY = 16,
  opacity = 1,
}) => {
  return (
    <svg
      width={baseWidth}
      height={baseHeight}
      viewBox={`0 0 ${baseWidth} ${baseHeight}`}
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `scale(${flipX ? -scale : scale}, ${scale})`,
        transformOrigin: 'center center',
        overflow: 'visible',
        opacity,
      }}
    >
      {/* Back sunlit pure white rim */}
      <g fill="#FFFFFF">
        {lobes.map((lobe, idx) => (
          <circle key={`rim-${idx}`} cx={lobe.cx} cy={lobe.cy} r={lobe.r} />
        ))}
      </g>
      {/* Soft sky-tinted inner crescent body */}
      <g fill="#E2F4FF">
        {lobes.map((lobe, idx) => (
          <circle
            key={`body-${idx}`}
            cx={lobe.cx + shadeOffsetX}
            cy={lobe.cy + shadeOffsetY}
            r={Math.max(12, lobe.r * 0.94)}
          />
        ))}
      </g>
      {/* Deeper #BCE6FF lower crescent shadow */}
      <g fill="#BCE6FF" opacity={0.62}>
        {lobes.map((lobe, idx) => (
          <circle
            key={`shade-${idx}`}
            cx={lobe.cx + shadeOffsetX * 1.5}
            cy={lobe.cy + shadeOffsetY * 1.65}
            r={Math.max(10, lobe.r * 0.84)}
          />
        ))}
      </g>
    </svg>
  );
};

const FourPointSpark: React.FC<{
  x: number;
  y: number;
  size: number;
  fill: string;
  opacity?: number;
  rotateDeg?: number;
}> = ({ x, y, size, fill, opacity = 1, rotateDeg = 0 }) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 40 40"
    style={{
      position: 'absolute',
      left: x,
      top: y,
      opacity,
      transform: `rotate(${rotateDeg}deg)`,
    }}
  >
    <path
      d="M20 2 L27 16 L38 20 L27 24 L20 38 L13 24 L2 20 L13 16 Z"
      fill={fill}
    />
  </svg>
);

const SpeedPill: React.FC<{
  x: number;
  y: number;
  width: number;
  height: number;
  fill: string;
  rotateDeg?: number;
  opacity?: number;
  scaleY?: number;
}> = ({ x, y, width, height, fill, rotateDeg = 0, opacity = 0.85, scaleY = 1 }) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width,
      height,
      borderRadius: width / 2,
      background: fill,
      opacity,
      transform: `rotate(${rotateDeg}deg) scaleY(${scaleY})`,
      transformOrigin: 'center center',
    }}
  />
);


// R6 (30 Nov 2026, koreksi Irfan): konsep huruf hero diganti KT writing sederhana-elegan.
//  F00  Buddy naik dari bawah, memenuhi frame di depan matahari (makro ala Grok), lalu mengecil ke bawah-tengah.
//  F01a "Every strong idea" ditulis huruf per huruf (naik dari mask + blur→tajam), satu baris Geist, ink di tengah.
//       2 bobot satu keluarga: "Every strong" 500, "idea" 800 + coretan tangan hijau merek tergambar di bawahnya.
//  F01b Buddy TERSEDOT ke matahari; kamera dolly masuk ke matahari (teks lapis depan terlewati) → putih → F02.
export const V01_TIMING = {
  riseStart: 0,
  riseFrames: 20,
  shrinkStart: 30,
  shrinkFrames: 26,
  // R6 (koreksi Irfan): pembuka = KT "writing" sederhana-elegan (acuan lockup OpenAI): satu baris Geist di tengah
  wordStarts: [44, 54, 66] as number[], // Every · strong · idea
  letterStagger: 1.6,
  letterFrames: 14,
  underlineStart: 80, // coretan tangan di bawah "idea"
  underlineFrames: 16,
  diveStart: 100, // Buddy tersedot ke matahari
  diveFrames: 16,
  dollyStart: 106,
  dollyFrames: 28,
  total: 135,
} as const;

// Matahari = tujuan kamera, di celah D|E
const SUN = { x: 903, y: 548, r: 72 };
const DOLLY_TARGET = { x: SUN.x, y: SUN.y };
const DOLLY_MAX_ZOOM = 17;

const BUDDY_BASE = 360;
const BUDDY_REST = { x: 960, y: 880, scale: 1.0 };
const BUDDY_FULL = { x: 960, y: 1010, scale: 5.0 }; // makro ala Grok: hanya kepala + mata

// KT writing: satu baris, 2 bobot Geist, ink (kontras tenang di langit biru, acuan lockup OpenAI)
const LINE = { x: 960, y: 400, size: 152 };
const LINE_K = 1.7; // lapis depan: membesar lebih cepat saat dolly (kamera melewati teks)
const WORDS: Array<{ text: string; weight: number }> = [
  { text: 'Every', weight: 500 },
  { text: 'strong', weight: 500 },
  { text: 'idea', weight: 800 },
];
const ACCENT_GREEN = '#7EBB3C';

const CloudWorld: React.FC<{ frame: number }> = ({ frame }) => (
  <>
    <VectorCloud
      x={1290}
      y={440}
      baseWidth={185}
      baseHeight={170}
      shadeOffsetX={-10}
      shadeOffsetY={12}
      lobes={[
        { cx: 92, cy: 84, r: 68 },
        { cx: 64, cy: 98, r: 44 },
      ]}
    />
    <VectorCloud
      x={300}
      y={560}
      baseWidth={240}
      baseHeight={200}
      shadeOffsetX={12}
      shadeOffsetY={14}
      lobes={[
        { cx: 118, cy: 98, r: 76 },
        { cx: 158, cy: 112, r: 58 },
      ]}
    />
    <FourPointSpark
      x={1455}
      y={235 - frame * 0.18}
      size={42}
      fill="#EFE8FF"
      opacity={0.82}
      rotateDeg={-Math.sin(frame * 0.08) * 10}
    />
    <FourPointSpark
      x={250}
      y={815 + frame * 0.12}
      size={52}
      fill="#D4C5F9"
      opacity={0.76}
      rotateDeg={Math.cos(frame * 0.06) * 8}
    />

    {/* Awan tepi (lapis belakang-depan dunia), posisi tetap */}
    <VectorCloud
      x={-130}
      y={-70}
      baseWidth={540}
      baseHeight={680}
      shadeOffsetX={-18}
      shadeOffsetY={18}
      lobes={[
        { cx: 190, cy: 230, r: 175 },
        { cx: 295, cy: 365, r: 155 },
        { cx: 145, cy: 430, r: 185 },
        { cx: 65, cy: 290, r: 140 },
      ]}
    />
    <VectorCloud
      x={315}
      y={-135}
      baseWidth={540}
      baseHeight={290}
      shadeOffsetX={14}
      shadeOffsetY={16}
      lobes={[
        { cx: 145, cy: 130, r: 115 },
        { cx: 295, cy: 105, r: 95 },
        { cx: 410, cy: 90, r: 78 },
      ]}
    />
    <VectorCloud
      x={1245}
      y={-115}
      baseWidth={760}
      baseHeight={460}
      shadeOffsetX={18}
      shadeOffsetY={16}
      lobes={[
        { cx: 175, cy: 140, r: 138 },
        { cx: 345, cy: 175, r: 150 },
        { cx: 525, cy: 175, r: 188 },
        { cx: 635, cy: 255, r: 165 },
      ]}
    />
    <VectorCloud
      x={1485}
      y={220}
      baseWidth={520}
      baseHeight={480}
      shadeOffsetX={18}
      shadeOffsetY={14}
      lobes={[
        { cx: 165, cy: 150, r: 118 },
        { cx: 185, cy: 285, r: 118 },
        { cx: 295, cy: 235, r: 145 },
        { cx: 350, cy: 345, r: 110 },
      ]}
    />
    <VectorCloud
      x={15}
      y={825}
      baseWidth={740}
      baseHeight={340}
      shadeOffsetX={16}
      shadeOffsetY={16}
      lobes={[
        { cx: 225, cy: 195, r: 195 },
        { cx: 430, cy: 220, r: 145 },
        { cx: 585, cy: 255, r: 120 },
      ]}
    />
    <VectorCloud
      x={930}
      y={730}
      baseWidth={780}
      baseHeight={430}
      shadeOffsetX={18}
      shadeOffsetY={18}
      lobes={[
        { cx: 140, cy: 310, r: 148 },
        { cx: 345, cy: 225, r: 175 },
        { cx: 540, cy: 265, r: 178 },
      ]}
    />
  </>
);



// Matahari halus: inti krem + cahaya radial bertingkat banyak (tanpa cincin keras / banding) → aman jadi flash
const Sun: React.FC = () => {
  const glowR = SUN.r * 3.6;
  const coreR = SUN.r * 1.55;
  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: SUN.x - glowR,
          top: SUN.y - glowR,
          width: glowR * 2,
          height: glowR * 2,
          borderRadius: '50%',
          background:
            'radial-gradient(circle, rgba(255,253,248,0.8) 0%, rgba(255,253,248,0.64) 15%, rgba(255,253,248,0.48) 26%, rgba(255,253,248,0.34) 37%, rgba(255,253,248,0.23) 48%, rgba(255,253,248,0.14) 59%, rgba(255,253,248,0.08) 70%, rgba(255,253,248,0.04) 80%, rgba(255,253,248,0.015) 90%, rgba(255,253,248,0) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: SUN.x - coreR,
          top: SUN.y - coreR,
          width: coreR * 2,
          height: coreR * 2,
          borderRadius: '50%',
          // inti padat lalu tepi lembut (bukan lingkaran keras) → saat kamera masuk terasa flash halus, bukan wipe lingkaran
          background:
            'radial-gradient(circle, #FFFDF8 0%, #FFFDF8 52%, rgba(255,253,248,0.94) 62%, rgba(255,253,248,0.78) 72%, rgba(255,253,248,0.52) 81%, rgba(255,253,248,0.26) 90%, rgba(255,253,248,0.08) 96%, rgba(255,253,248,0) 100%)',
        }}
      />
    </>
  );
};

export const V01CloudOpener: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const T = V01_TIMING;

  // ---------- KAMERA ----------
  const breathe = 1 + Math.sin((frame / fps) * 0.6) * 0.006;
  const dollyT = move(frame, T.dollyStart, T.dollyFrames, 'heavy');
  const camRoll = Math.sin((frame / fps) * 0.45) * 0.35 * (1 - dollyT);
  const zoomAt = (k: number) => breathe * Math.pow(DOLLY_MAX_ZOOM, dollyT * k);
  const camLayer = (k: number): React.CSSProperties => ({
    transform: `scale(${zoomAt(k)}) rotate(${camRoll}deg)`,
    transformOrigin: `${DOLLY_TARGET.x}px ${DOLLY_TARGET.y}px`,
    pointerEvents: 'none',
  });

  // ---------- BUDDY: naik → penuh frame → mengecil → menyelam ke matahari ----------
  const riseT = move(frame, T.riseStart, T.riseFrames, 'land');
  const shrinkT = move(frame, T.shrinkStart, T.shrinkFrames, 'heavy');
  const diveT = move(frame, T.diveStart, T.diveFrames, 'leave'); // tersedot: makin cepat
  const riseOffsetY = lerp(1500, 0, riseT);
  const diveArcY = 0;
  const restX = lerp(BUDDY_FULL.x, BUDDY_REST.x, shrinkT);
  const restY = lerp(BUDDY_FULL.y, BUDDY_REST.y, shrinkT) + riseOffsetY;
  const buddyX = lerp(restX, SUN.x, diveT);
  const buddyY = lerp(restY, SUN.y, diveT) + diveArcY;
  const buddyScale = lerp(BUDDY_FULL.scale, BUDDY_REST.scale, shrinkT) * lerp(1, 0.1, diveT);
  const riseStretch = (1 - riseT) * 0.12;
  const landSquash =
    Math.sin(clamp01((frame - T.riseFrames) / 10) * Math.PI) * 0.06 * (frame >= T.riseFrames ? 1 : 0);
  const idleSq = Math.sin(frame * 0.14) * 0.03 * shrinkT * (1 - diveT);
  const diveStretch = Math.sin(clamp01(diveT * 1.1) * Math.PI * 0.85) * 0.28; // memanjang ke arah sedotan
  const buddySx = 1 - riseStretch * 0.5 + landSquash + idleSq * 0.6 - diveStretch * 0.5;
  const buddySy = 1 + riseStretch - landSquash - idleSq + diveStretch;
  const buddyExpr = frame < T.riseFrames ? 'idle' : frame >= T.diveStart - 4 ? 'surprised' : 'proud';
  const buddyTilt = shrinkT < 1 ? 0 : lerp(0, -10, diveT);
  const buddyVisible = diveT < 0.98;

  const cutBloomOpacity = interpolate(frame, [T.total - 7, T.total - 1], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // teks lapis depan memudar saat kamera melewatinya
  const textOpacity = 1 - clamp01((dollyT - 0.3) / 0.3);

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <LinearThemeBg variant="cloudSky" />

      {/* DUNIA (k=1): langit, matahari, awan, Buddy — digerakkan HANYA oleh kamera */}
      <AbsoluteFill style={camLayer(1)}>
        <svg
          width={1920}
          height={1080}
          viewBox="0 0 1920 1080"
          style={{ position: 'absolute', inset: 0, pointerEvents: 'none', overflow: 'visible' }}
        >
          <polygon points={`${SUN.x},${SUN.y} 1920,760 1920,1080 1460,1080`} fill="rgba(255, 255, 255, 0.09)" />
          <polygon points={`${SUN.x},${SUN.y} 380,1080 760,1080`} fill="rgba(255, 255, 255, 0.07)" />
        </svg>

        <CloudWorld frame={frame} />
        <Sun />

        {buddyVisible && (
          <div
            style={{
              position: 'absolute',
              left: buddyX - (BUDDY_BASE * 1.45) / 2,
              top: buddyY - (BUDDY_BASE * 1.35) / 2,
              transform: `scale(${buddyScale})`,
              transformOrigin: 'center center',
            }}
          >
            <MindsparkleBuddy
              role="plan"
              expression={buddyExpr}
              size={BUDDY_BASE}
              frame={frame}
              sparkle={false}
              tiltDeg={buddyTilt}
              scaleX={buddySx}
              scaleY={buddySy}
            />
          </div>
        )}
      </AbsoluteFill>

      {/* KT WRITING: "Every strong idea" — lapis depan, ditulis huruf per huruf */}
      <AbsoluteFill style={{ ...camLayer(LINE_K), opacity: textOpacity }}>
        <div
          style={{
            position: 'absolute',
            left: LINE.x,
            top: LINE.y,
            transform: 'translate(-50%, -50%)',
            display: 'flex',
            alignItems: 'baseline',
            gap: LINE.size * 0.26,
            fontFamily: FONTS.sans,
            fontSize: LINE.size,
            lineHeight: 1.1,
            letterSpacing: '-0.045em',
            color: COLORS.ink,
            whiteSpace: 'nowrap',
          }}
        >
          {WORDS.map((w, wi) => {
            const isAccent = wi === WORDS.length - 1;
            const underT = move(frame, T.underlineStart, T.underlineFrames, 'reveal');
            return (
              <span key={w.text} style={{ position: 'relative', display: 'inline-flex', fontWeight: w.weight }}>
                {w.text.split('').map((ch, ci) => {
                  const t = move(frame, T.wordStarts[wi] + ci * T.letterStagger, T.letterFrames, 'reveal');
                  return (
                    <span key={ci} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: '0.12em', marginBottom: '-0.12em' }}>
                      <span
                        style={{
                          display: 'inline-block',
                          transform: `translateY(${(1 - t) * 70}%)`,
                          opacity: clamp01(t * 1.6),
                        }}
                      >
                        {ch}
                      </span>
                    </span>
                  );
                })}
                {isAccent && underT > 0 && (
                  <svg
                    viewBox="0 0 300 40"
                    preserveAspectRatio="none"
                    style={{ position: 'absolute', left: '-4%', top: '96%', width: '108%', height: LINE.size * 0.2, overflow: 'visible' }}
                  >
                    <path
                      d="M6 26 C 60 14, 120 30, 170 20 S 260 10, 294 18"
                      fill="none"
                      stroke={ACCENT_GREEN}
                      strokeWidth={16}
                      vectorEffect="non-scaling-stroke"
                      strokeLinecap="round"
                      pathLength={1}
                      strokeDasharray={1}
                      strokeDashoffset={1 - underT}
                    />
                  </svg>
                )}
              </span>
            );
          })}
        </div>
      </AbsoluteFill>

      {cutBloomOpacity > 0 && (
        <AbsoluteFill style={{ background: '#FFFDF8', opacity: cutBloomOpacity, pointerEvents: 'none' }} />
      )}
    </AbsoluteFill>
  );
};
