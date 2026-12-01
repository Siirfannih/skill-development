import React from 'react';
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS, RADII, SHADOWS } from '../components/tokens';
import { InteractiveCursor } from '../components/InteractiveCursor';
import { TuntunlyBuddy } from '../components/TuntunlyBuddy';
import { TuntunlyWordmark } from '../components/PaperCanvas';
import { LinearThemeBg, MindsparkleBuddy } from './shared';
import { buttonPress, clamp01, drift, lerp, move, tactileArc } from '../lib/curves';
import { NarrationLine, type NarrWord } from './narrationLine';

// R7b · VO megan v5 (words_v5.json), frame lokal V10 (global = V2_TIMELINE.V10.from + lokal), 329 frame:
//   "A canvas for" 0 (mendarat dari push-through V09: thumbnail render = frame ini)
//   "builders." 24 · "Educators." 44 · "Students." 79 · "Anyone." 93
//   "Tuntunly." 123 (lockup) · "The work behind your best work." 155 / 166 / 175 / 187 / 192 / 202
//   "Try it now at tuntunly.com." 219 (pil masuk) · tuntunly.com 256 (klik) · tahan end card sampai 328.
// at = frame kata VO; kata mulai masuk ANTIC frame lebih awal supaya sudah terbaca saat kata diucapkan.
// w = lebar kata aktif + buddy (diukur dari still), dipakai agar grup tetap di tengah.
const WORDS = [
  { word: 'builders.', at: 24, role: 'build' as const, w: 492 },
  { word: 'educators.', at: 44, role: 'plan' as const, w: 580 },
  { word: 'students.', at: 79, role: 'research' as const, w: 530 },
  { word: 'anyone.', at: 93, role: 'plan' as const, w: 456 },
];
const ANTIC = 3;
// Tengah optis (arahan Irfan R7b): pusat huruf di y ≈ 507. Harus sama dengan V10_KIN_DY di V09 (thumbnail match cut).
const KIN_DY = -31;
const LOCK_DY = -40;
const STEP = 112; // jarak antar baris kata
const T_EXIT = 110; // tipografi kinetik keluar ke atas (7 f)
const T_LOCK = 117; // lockup masuk sesudah kata keluar; wordmark terbaca di 123
const TAGLINE_WORDS: NarrWord[] = [
  { text: 'The', at: 153 },
  { text: 'work', at: 164 },
  { text: 'behind', at: 173 },
  { text: 'your', at: 185 },
  { text: 'best', at: 190, accent: true },
  { text: 'work.', at: 200, accent: true },
];
const T_CTA = 219;
const T_TAG = 155; // "The work behind your best work." (VO)

const T_CLICK = 256;

export const V10ClosingTypographyAndCta: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Pendaratan push-through dari V09 (C04: lanjutan kecepatan puncak, expo-out tanpa overshoot)
  const land = move(frame, 0, 18, 'land');
  const landScale = lerp(1.14, 1, land);
  const landBlur = frame < 6 ? (1 - frame / 6) * 8 : 0;
  // napas kamera di end card (C19 drift, 3,5 %)
  const lockPush = interpolate(frame, [T_LOCK, 328], [1, 1.035], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // ---------- Tipografi kinetik ----------
  const open = move(frame, 16, 12, 'heavy'); // kolom kata membuka, "A canvas for" geser ke kiri
  const firstIn = move(frame, WORDS[0].at - ANTIC, 8, 'land');
  let stackShift = 0;
  let stackW = WORDS[0].w;
  for (let i = 1; i < WORDS.length; i++) {
    const p = move(frame, WORDS[i].at - ANTIC, 8, 'land');
    stackShift += p;
    stackW += (WORDS[i].w - WORDS[i - 1].w) * p;
  }
  const activeIdx = WORDS.reduce((acc, w, i) => (frame >= w.at - ANTIC ? i : acc), -1); // kata terbaru yang sudah mulai masuk
  const exitA = move(frame, T_EXIT, 7, 'leave');

  const cursorAB = tactileArc(frame, 8, 26, { x: 1500, y: 820 }, { x: 1330, y: 640 }, -45);
  const driftAB = drift(frame, fps, 3, 2);

  // ---------- Lockup ----------
  const fC = frame - T_LOCK;
  const buddyIn = spring({ frame: Math.max(0, fC), fps, config: { damping: 14, stiffness: 180, mass: 0.85 } });
  const markIn = spring({ frame: Math.max(0, fC - 3), fps, config: { damping: 16, stiffness: 200, mass: 0.85 } });
  const ctaIn = spring({ frame: Math.max(0, frame - T_CTA), fps, config: { damping: 15, stiffness: 200, mass: 0.85 } });
  const beatAOut = move(frame, T_TAG - 6, 7, 'leave'); // logo keluar ke atas sebelum tagline
  const beatBOut = move(frame, T_CTA - 6, 7, 'leave'); // tagline keluar ke atas sebelum CTA
  const cursorC = tactileArc(frame, T_CTA + 8, 26, { x: 1420, y: 960 }, { x: 1030, y: 615 }, -48);
  const ctaPress = buttonPress(frame, T_CLICK);
  const clickC = ctaPress.ring;
  const ctaPressed = frame >= T_CLICK && frame <= T_CLICK + 10 ? 1 - 0.04 * Math.sin(((frame - T_CLICK) / 10) * Math.PI) : 1;
  const ctaLive = frame >= T_CLICK;

  return (
    <AbsoluteFill style={{ fontFamily: FONTS.sans, overflow: 'hidden' }}>
      <LinearThemeBg variant="lightBottom" dotGrid dotOpacity={0.52} />

      <AbsoluteFill
        style={{
          transform: `scale(${landScale * lockPush})`,
        }}
      >
        {/* A: tipografi kinetik 2 bobot, kata berganti mengikuti VO */}
        {exitA < 1 && (
          <AbsoluteFill
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              transform: `translateY(${KIN_DY - exitA * 150}px)`,
              opacity: 1 - exitA,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center' }}>
              <div
                style={{
                  fontSize: 92,
                  fontWeight: 500,
                  letterSpacing: '-0.036em',
                  lineHeight: 1.05,
                  color: COLORS.ink,
                  whiteSpace: 'nowrap',
                }}
              >
                A canvas for
              </div>
              <div
                style={{
                  position: 'relative',
                  width: (stackW + 26) * open,
                  height: 120,
                  overflow: 'visible',
                }}
              >
                <div
                  style={{
                    position: 'absolute',
                    left: 26,
                    top: 0,
                    transform: `translateY(${(1 - firstIn) * STEP - stackShift * STEP}px)`,
                  }}
                >
                  {WORDS.map((item, i) => {
                    if (frame < item.at - ANTIC) return null;
                    // keaktifan kontinu: naik saat kata ini masuk, turun saat kata berikutnya masuk (tanpa frame kosong)
                    const rise = i === 0 ? firstIn : move(frame, item.at - ANTIC, 5, 'land');
                    const next = WORDS[i + 1];
                    const fall = next ? move(frame, next.at - ANTIC, 5, 'land') : 0;
                    const next2 = WORDS[i + 2];
                    const gone = next2 ? move(frame, next2.at - ANTIC, 5, 'land') : 0;
                    const act = rise * (1 - fall);
                    const isActive = act > 0.5;
                    const opacity = fall > 0 ? (1 - fall) * (1 - gone) : rise;
                    return (
                      <div
                        key={item.word}
                        style={{
                          position: 'absolute',
                          left: 0,
                          top: i * STEP,
                          height: 120,
                          display: 'flex',
                          alignItems: 'center',
                          gap: 20,
                          opacity,
                          transform: `scale(${lerp(0.86, 1, 1 - fall)})`,
                          transformOrigin: 'left center',
                        }}
                      >
                        <div
                          style={{
                            fontSize: 92,
                            fontWeight: 800,
                            letterSpacing: '-0.036em',
                            lineHeight: 1.04,
                            padding: isActive ? '4px 22px 8px' : '4px 0',
                            borderRadius: 14,
                            background: isActive ? COLORS.tint : 'transparent',
                            color: isActive ? COLORS.accentInk : COLORS.ink3,
                            display: 'inline-flex',
                            alignItems: 'center',
                            whiteSpace: 'nowrap',
                          }}
                        >
                          {item.word}
                        </div>
                        {isActive && <TuntunlyBuddy role={item.role} expression="proud" size={76} frame={frame} />}
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          </AbsoluteFill>
        )}

        {/* B: penutup — R8b (koreksi Irfan): satu frame satu pesan, maks 2 lapis. Tiga beat berurutan, slot swap T07
            (lama keluar ke atas, baru masuk dari bawah), bukan ditumpuk: (1) Buddy + logo "Tuntunly." (2) tagline
            "The work behind your best work." (3) pil tuntunly.com + kursor. */}
        {frame >= T_LOCK && frame < T_TAG + 4 && (
          <AbsoluteFill style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', paddingBottom: 76, transform: `translateY(${-beatAOut * 160}px)`, opacity: 1 - beatAOut }}>
            <div
              style={{
                opacity: clamp01(buddyIn * 1.4),
                transform: `translateY(${interpolate(buddyIn, [0, 1], [60, 0])}px) scale(${interpolate(buddyIn, [0, 1], [0.85, 1])})`,
                marginBottom: 28,
              }}
            >
              <MindsparkleBuddy role="plan" expression="celebrate" size={176} frame={frame} />
            </div>
            <div style={{ opacity: clamp01(markIn * 1.4), transform: `translateY(${interpolate(markIn, [0, 1], [70, 0])}px)` }}>
              <TuntunlyWordmark scale={2.5} />
            </div>
          </AbsoluteFill>
        )}

        {frame >= T_TAG - 4 && frame < T_CTA + 4 && (
          <AbsoluteFill style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', paddingBottom: 76, transform: `translateY(${-beatBOut * 160}px)`, opacity: 1 - beatBOut }}>
            <NarrationLine
              frame={frame}
              words={TAGLINE_WORDS}
              fontSize={86}
              color={COLORS.ink2}
              accentColor={COLORS.ink}
              weight={500}
              accentWeight={800}
              tracking={-0.032}
              enter={8}
            />
          </AbsoluteFill>
        )}

        {frame >= T_CTA && (
          <AbsoluteFill style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 40, paddingBottom: 40 }}>
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, opacity: clamp01(ctaIn * 1.3), transform: `translateY(${interpolate(ctaIn, [0, 1], [70, 0])}px)` }}>
              <MindsparkleBuddy role="plan" expression="celebrate" size={112} frame={frame} />
              <TuntunlyWordmark scale={1.85} />
            </div>
            <div
              style={{
                position: 'relative',
                opacity: clamp01(ctaIn * 1.4),
                transform: `translateY(${interpolate(ctaIn, [0, 1], [110, 0])}px) scale(${ctaPressed})`,
              }}
            >
              <div
                style={{
                  padding: '26px 76px',
                  borderRadius: RADII.pill,
                  background: COLORS.ink,
                  color: '#FFFFFF',
                  fontSize: 60,
                  fontWeight: 700,
                  letterSpacing: '-0.025em',
                  boxShadow: ctaLive
                    ? `0 0 0 ${6 + 8 * (1 - clickC)}px rgba(123, 92, 225, ${0.18 + 0.3 * (1 - clickC)}), ${SHADOWS.shadow2}`
                    : SHADOWS.shadow2,
                }}
              >
                tuntunly.com
              </div>
            </div>
          </AbsoluteFill>
        )}
      </AbsoluteFill>

      {/* kursor A: ikut tipografi, keluar bersama */}
      {exitA < 1 && (
        <InteractiveCursor
          x={cursorAB.x + driftAB.x}
          y={cursorAB.y + driftAB.y + KIN_DY - exitA * 150}
          tiltDeg={cursorAB.tiltDeg}
          scale={1.08}
          opacity={interpolate(frame, [4, 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) * (1 - exitA)}
        />
      )}
      {frame >= T_CTA && (
        <InteractiveCursor
          x={cursorC.x}
          y={cursorC.y}
          tiltDeg={cursorC.tiltDeg}
          pillBg={COLORS.accent}
          clickProgress={clickC}
          scale={1.1 * ctaPress.scale}
          opacity={interpolate(frame, [T_CTA + 6, T_CTA + 14], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}
        />
      )}
    </AbsoluteFill>
  );
};
