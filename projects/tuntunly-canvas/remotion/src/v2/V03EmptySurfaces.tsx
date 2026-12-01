import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { COLORS, FONTS, RADII, SHADOWS } from '../components/tokens';
import { CURVE, buttonPress, clamp01, drift, lerp, move } from '../lib/curves';
import { DirectionalBlur } from '../lib/ae-primitives/inti/DirectionalBlur';
import { LinearThemeBg } from './shared';

// V03 (R7-A, 30 Nov 2026): tiga permukaan kosong, ukuran shot bervariasi, potongan cepat bersebab.
// F03a WIDE  : artboard ±73 % lebar, sketsa tangan nyata (bingkai video + play + panah + frame kedua) digambar cepat.
//              Masuk = seam dari dorongan keluar V02 (skala 1,12 → 1, kurva land). Keluar = whip ke kiri.
// F03b MEDIUM: dokumen besar terpotong tepi kiri + bawah, catatan kasar sungguhan diketik + caret. Judul di ruang
//              negatif kanan. Masuk = whip dari kanan. Keluar = dorong masuk ke caret (cut zoom).
// F03c MACRO : bar prompt ±89 % lebar, caret + "Ask anything…" 100 px. Masuk = landing dari skala 1,3.
//              Keluar = zoom-through ke caret hitam → potong ke V04 gelap (warna latar baru = warna objek).
// Judul tetap: "A quick sketch." / "A rough note." / "An empty prompt." (Geist 500 + 800, 76 px).

const W = 1920;
const H = 1080;

// F03a → F03b: one continuous whip pan (both surfaces on one strip, no empty frame). Blur follows speed.
const WHIP_START = 33;
const WHIP_LEN = 11;
const whipP = (f: number) => move(f, WHIP_START, WHIP_LEN, 'whip');
const whipBlur = (f: number) => Math.min(34, ((whipP(f + 1) - whipP(f - 1)) / 2) * W * 0.06);

const Title: React.FC<{ setup: string; punch: string; progress: number; size?: number; align?: 'left' | 'center' | 'right' }> = ({
  setup,
  punch,
  progress,
  size = 76,
  align = 'left',
}) => (
  <div style={{ overflow: 'hidden', padding: '6px 4px 14px', textAlign: align }}>
    <div
      style={{
        fontFamily: FONTS.sans,
        fontSize: size,
        letterSpacing: '-0.035em',
        lineHeight: 1.05,
        color: COLORS.ink,
        whiteSpace: 'nowrap',
        transform: `translateY(${(1 - progress) * 105}%)`,
      }}
    >
      <span style={{ fontWeight: 500 }}>{setup}</span>
      <span style={{ fontWeight: 800 }}>{punch}</span>
    </div>
  </div>
);

// ---------- hand-drawn strokes (deterministic wobble, drawn progressively) ----------
type Pt = [number, number];

const wobbly = (corners: Pt[], seed: number, amp = 3.2, step = 12): Pt[] => {
  const out: Pt[] = [];
  let k = 0;
  for (let i = 0; i < corners.length - 1; i++) {
    const [x0, y0] = corners[i];
    const [x1, y1] = corners[i + 1];
    const len = Math.hypot(x1 - x0, y1 - y0);
    const n = Math.max(2, Math.round(len / step));
    const nx = -(y1 - y0) / (len || 1);
    const ny = (x1 - x0) / (len || 1);
    for (let j = 0; j < n; j++) {
      const t = j / n;
      const w = amp * (Math.sin(k * 0.55 + seed) * 0.7 + Math.sin(k * 0.21 + seed * 3.1) * 0.6) * Math.sin(Math.PI * t);
      out.push([x0 + (x1 - x0) * t + nx * w, y0 + (y1 - y0) * t + ny * w]);
      k++;
    }
  }
  out.push(corners[corners.length - 1]);
  return out;
};

const partial = (pts: Pt[], p: number): { d: string; tip: Pt } => {
  if (p <= 0) return { d: '', tip: pts[0] };
  const seg: number[] = [];
  let total = 0;
  for (let i = 1; i < pts.length; i++) {
    const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    seg.push(l);
    total += l;
  }
  const target = total * Math.min(1, p);
  let acc = 0;
  let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  let tip: Pt = pts[0];
  for (let i = 1; i < pts.length; i++) {
    if (acc + seg[i - 1] >= target) {
      const r = (target - acc) / (seg[i - 1] || 1);
      tip = [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * r, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * r];
      d += ` L ${tip[0].toFixed(1)} ${tip[1].toFixed(1)}`;
      return { d, tip };
    }
    acc += seg[i - 1];
    d += ` L ${pts[i][0].toFixed(1)} ${pts[i][1].toFixed(1)}`;
    tip = pts[i];
  }
  return { d, tip };
};

// Artboard local coords (1400 × 740). A rough storyboard of the launch video idea.
const STROKES: { pts: Pt[]; from: number; to: number; width: number; color: string }[] = [
  // main video frame (16:9), loop with a small overshoot
  { pts: wobbly([[150, 196], [770, 188], [776, 546], [146, 552], [150, 184], [190, 194]], 1.3), from: 1, to: 10, width: 8, color: COLORS.ink },
  // play triangle
  { pts: wobbly([[400, 288], [398, 454], [546, 370], [396, 284]], 2.2, 2.4), from: 10, to: 14, width: 8, color: COLORS.ink },
  // arrow shaft
  { pts: wobbly([[836, 374], [930, 356], [1020, 370]], 3.7, 4), from: 14, to: 18, width: 7, color: COLORS.accent },
  // arrow head
  { pts: wobbly([[982, 334], [1024, 370], [978, 406]], 4.1, 1.6), from: 18, to: 20, width: 7, color: COLORS.accent },
  // second, smaller frame (next shot)
  { pts: wobbly([[1066, 264], [1272, 260], [1276, 480], [1062, 484], [1066, 256]], 5.4, 2.6), from: 20, to: 26, width: 8, color: COLORS.ink },
  // launch spark inside the next shot
  { pts: wobbly([[1169, 308], [1185, 350], [1230, 352], [1195, 380], [1207, 424], [1169, 399], [1131, 424], [1143, 380], [1108, 352], [1153, 350], [1169, 308]], 6.2, 1.2, 8), from: 26, to: 30, width: 7, color: COLORS.accent },
];

const ART = { x: 260, y: 238, w: 1400, h: 740 };

const PencilCursor: React.FC<{ x: number; y: number; opacity: number }> = ({ x, y, opacity }) => (
  // tip of the pencil sits exactly at (x, y)
  <svg
    width={92}
    height={92}
    viewBox="0 0 92 92"
    style={{ position: 'absolute', left: x - 6, top: y - 86, opacity }}
  >
    <g transform="rotate(45 46 46)">
      <rect x={36} y={-6} width={20} height={70} rx={3} fill={COLORS.accent} stroke={COLORS.ink} strokeWidth={2.5} />
      <rect x={36} y={-6} width={20} height={12} rx={3} fill={COLORS.tint} stroke={COLORS.ink} strokeWidth={2.5} />
      <path d="M36 64 L46 92 L56 64 Z" fill="#F3D9B1" stroke={COLORS.ink} strokeWidth={2.5} strokeLinejoin="round" />
      <path d="M42.5 82 L46 92 L49.5 82 Z" fill={COLORS.ink} />
    </g>
  </svg>
);

const SketchBeat: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
  const land = move(frame, 0, 10, 'land');
  const exit = whipP(frame);
  const scale = interpolate(land, [0, 1], [1.12, 1]) * (1 + Math.min(frame, WHIP_START) * 0.0011);
  const micro = drift(frame, fps, 3, 2);
  const titleIn = move(frame, 1, 9, 'reveal');

  const drawn = STROKES.map((s) => partial(s.pts, interpolate(frame, [s.from, s.to], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })));
  const active = STROKES.findIndex((s) => frame >= s.from && frame < s.to);
  const lastIdx = active >= 0 ? active : frame >= STROKES[STROKES.length - 1].to ? STROKES.length - 1 : 0;
  const tip = drawn[lastIdx].tip;
  const pencilOpacity = interpolate(frame, [0, 2, 30, 33], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const majors = [0, 200, 400, 600, 800, 1000, 1200, 1400];
  const morphFade = 1 - clamp01((frame - WHIP_START) / 7);
  return (
    <DirectionalBlur angle={180} amount={whipBlur(frame)}>
      <AbsoluteFill
        style={{
          transform: `translate(${-exit * W * 0.45 + micro.x}px, ${micro.y}px) scale(${scale * (1 - exit * 0.06)})`,
          transformOrigin: `${W / 2}px ${H / 2}px`,
          opacity: morphFade,
        }}
      >
        <div style={{ position: 'absolute', left: ART.x - 4, top: 92 }}>
          <Title setup="A quick " punch="sketch." progress={titleIn} />
        </div>

        <div style={{ position: 'absolute', left: ART.x, top: ART.y, width: ART.w, height: ART.h }}>
          {/* frame name above the artboard, like a design tool */}
          <div
            style={{
              position: 'absolute',
              right: 0,
              top: -44,
              fontFamily: FONTS.mono,
              fontSize: 24,
              fontWeight: 600,
              color: COLORS.accentInk,
              letterSpacing: '0.01em',
            }}
          >
            Frame 01 · launch-video
          </div>

          {/* ruler ticks: texture only */}
          <svg
            width={ART.w + 40}
            height={ART.h + 40}
            viewBox={`-20 -20 ${ART.w + 40} ${ART.h + 40}`}
            style={{ position: 'absolute', left: -20, top: -20, pointerEvents: 'none' }}
          >
            {Array.from({ length: 36 }).map((_, i) => (
              <line key={`h${i}`} x1={i * 40} y1={-4} x2={i * 40} y2={i % 5 === 0 ? -16 : -9} stroke={COLORS.ink3} strokeWidth={i % 5 === 0 ? 1.6 : 1} opacity={0.6} />
            ))}
            {Array.from({ length: 19 }).map((_, i) => (
              <line key={`v${i}`} x1={-4} y1={i * 40} x2={i % 5 === 0 ? -16 : -9} y2={i * 40} stroke={COLORS.ink3} strokeWidth={i % 5 === 0 ? 1.6 : 1} opacity={0.6} />
            ))}
            {majors.map((m) => (
              <line key={`m${m}`} x1={m} y1={-4} x2={m} y2={-16} stroke={COLORS.ink3} strokeWidth={1.6} opacity={0.6} />
            ))}
          </svg>

          <div
            style={{
              position: 'absolute',
              inset: 0,
              borderRadius: RADII.md,
              background: COLORS.surface,
              border: `1.5px solid ${COLORS.lineStrong}`,
              boxShadow: SHADOWS.shadow2,
              overflow: 'hidden',
            }}
          >
            <svg width={ART.w} height={ART.h} viewBox={`0 0 ${ART.w} ${ART.h}`} style={{ position: 'absolute', inset: 0 }}>
              {drawn.map((d, i) =>
                d.d ? (
                  <path
                    key={i}
                    d={d.d}
                    fill="none"
                    stroke={STROKES[i].color}
                    strokeWidth={STROKES[i].width}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                ) : null,
              )}
            </svg>
          </div>

          <PencilCursor x={tip[0]} y={tip[1]} opacity={pencilOpacity} />
        </div>
      </AbsoluteFill>
    </DirectionalBlur>
  );
};

// ---------- F03b: a real rough note being typed ----------
const NOTE_L1 = 'launch video??';
const NOTE_L2 = '– open on the messy canvas';
const NOTE_L3 = '– then make it move… but how?';
const DOC = { x: -80, y: 236, w: 1330, h: 980 };
// caret end of line 3, in frame coords (checked on still): used as camera origin for the cut zoom
const NOTE_CARET: Pt = [998, 636];

const RoughNoteBeat: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
  const local = frame - 40;
  const enter = whipP(frame);
  const push = move(local, 33, 7, 'leave');
  const tx = (1 - enter) * W;
  const enterBlur = whipBlur(frame);
  const micro = drift(Math.max(0, local), fps, 3, 5);
  const titleIn = move(local, 3, 9, 'reveal');
  const typed = Math.floor(interpolate(local, [5, 27], [0, NOTE_L3.length], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const caretOn = local < 28 || local >= 31 || frame % 16 < 10;
  const s = (1 + Math.max(0, local) * 0.0012) * Math.exp(Math.log(2.6) * push);

  const enterOpacity = clamp01((frame - 35) / 7);
  const morphOutFade = 1 - clamp01((local - 33) / 4);
  return (
    <DirectionalBlur angle={180} amount={enterBlur}>
      <AbsoluteFill
        style={{
          transform: `translate(${tx * 0.45 + micro.x}px, ${micro.y}px) scale(${s})`,
          transformOrigin: `${NOTE_CARET[0]}px ${NOTE_CARET[1]}px`,
          opacity: enterOpacity * morphOutFade,
          filter: push > 0.55 ? `blur(${(push - 0.55) * 10}px)` : undefined,
        }}
      >
        <div
          style={{
            position: 'absolute',
            left: DOC.x,
            top: DOC.y,
            width: DOC.w,
            height: DOC.h,
            borderRadius: 22,
            background: COLORS.surface,
            border: `1.5px solid ${COLORS.lineStrong}`,
            boxShadow: SHADOWS.shadow2,
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              height: 84,
              borderBottom: `1px solid ${COLORS.line}`,
              background: COLORS.paper,
              padding: '0 44px 0 200px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}>
              {['B', 'I', 'U', 'H1'].map((fmt) => (
                <span
                  key={fmt}
                  style={{
                    fontFamily: FONTS.sans,
                    fontStyle: fmt === 'I' ? 'italic' : 'normal',
                    textDecoration: fmt === 'U' ? 'underline' : 'none',
                    fontSize: 26,
                    fontWeight: 700,
                    color: COLORS.ink2,
                    padding: '4px 10px',
                    borderRadius: 8,
                    background: fmt === 'H1' ? COLORS.tint : 'transparent',
                  }}
                >
                  {fmt}
                </span>
              ))}
            </div>
            <span style={{ fontFamily: FONTS.mono, fontSize: 24, fontWeight: 600, color: COLORS.ink2 }}>launch-idea.md</span>
          </div>

          <div style={{ padding: '64px 0 0 200px', fontFamily: FONTS.sans, color: COLORS.ink }}>
            <div style={{ fontSize: 84, fontWeight: 700, letterSpacing: '-0.035em', lineHeight: 1.2 }}>{NOTE_L1}</div>
            <div style={{ fontSize: 62, fontWeight: 500, letterSpacing: '-0.02em', lineHeight: 1.45, marginTop: 18 }}>{NOTE_L2}</div>
            <div style={{ fontSize: 62, fontWeight: 500, letterSpacing: '-0.02em', lineHeight: 1.45, display: 'flex', alignItems: 'center' }}>
              <span style={{ whiteSpace: 'pre' }}>{NOTE_L3.slice(0, typed)}</span>
              <span
                style={{
                  display: 'inline-block',
                  width: 6,
                  height: 74,
                  marginLeft: 4,
                  borderRadius: 2,
                  background: COLORS.accent,
                  opacity: caretOn ? 1 : 0.1,
                }}
              />
            </div>
          </div>
        </div>

        <div style={{ position: 'absolute', left: DOC.x + DOC.w + 56, top: DOC.y + 28 }}>
          <Title setup="A rough " punch="note." progress={titleIn} />
        </div>
      </AbsoluteFill>
    </DirectionalBlur>
  );
};

// ---------- F03c: macro on an empty prompt ----------
const BAR = { x: 140, y: 452, w: 1640, h: 244 };
const PROMPT_CARET: Pt = [BAR.x + 2 + 92 + 5, BAR.y + BAR.h / 2];
// caret carry: F03c lands with its caret where F03b's caret was on screen, then settles (camera keeps moving right)
const CARRY: Pt = [NOTE_CARET[0] - PROMPT_CARET[0], NOTE_CARET[1] - PROMPT_CARET[1]];
// R8b (koreksi Irfan): prompt tidak kosong — diketik permintaan bikin video, lalu kamera menyelam ke caret di ujung teks
const PROMPT_TEXT = 'Make me a launch video';
const PROMPT_TEXT_W = 910; // lebar teks @82 px Inter 500 (diukur agar selalu di dalam zona aman 5 %)

const EmptyPromptBeat: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
  const local = frame - 80;
  const land = move(local, 0, 10, 'land');
  const hold = interpolate(local, [0, 31], [1, 1.03], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const dive = move(local, 30, 9, 'leave');
  const s = interpolate(land, [0, 1], [1.22, 1]) * hold * Math.exp(Math.log(220) * dive);
  const landBlur = interpolate(local, [0, 3], [7, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const micro = drift(local, fps, 2.5, 9);
  const titleIn = move(local, 2, 9, 'reveal');
  const typedN = Math.floor(interpolate(local, [7, 26], [0, PROMPT_TEXT.length], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const typedP = typedN / PROMPT_TEXT.length;
  const caretX = PROMPT_CARET[0] + (PROMPT_TEXT_W + 22) * typedP;
  const ox = lerp(W / 2, caretX, clamp01(dive * 6));
  const oy = lerp(H / 2, PROMPT_CARET[1], clamp01(dive * 6));
  const caretOn = (local >= 7 && local < 28) || local >= 28 || frame % 18 < 11;
  const sendPress = buttonPress(local, 27);
  const enterOpacity = clamp01(local / 4);

  return (
    <>
      <AbsoluteFill
        style={{
          transform: `translate(${micro.x * (1 - dive) + CARRY[0] * (1 - land) + (W / 2 - caretX) * dive}px, ${micro.y * (1 - dive) + CARRY[1] * (1 - land) + (H / 2 - PROMPT_CARET[1]) * dive}px) scale(${s})`,
          transformOrigin: `${ox}px ${oy}px`,
          opacity: enterOpacity,
          filter: landBlur > 0.05 ? `blur(${landBlur * 0.6}px)` : undefined,
        }}
      >
        <div style={{ position: 'absolute', left: 0, width: W, top: 286 }}>
          {/* R8b: judul pergi saat permintaan mulai diketik (satu frame satu pesan) */}
          <Title setup="An empty " punch="prompt." progress={titleIn * (1 - move(local, 7, 6, 'leave'))} align="center" />
        </div>

        <div
          style={{
            position: 'absolute',
            left: BAR.x,
            top: BAR.y,
            width: BAR.w,
            height: BAR.h,
            borderRadius: BAR.h / 2,
            background: COLORS.surface,
            border: `2px solid ${COLORS.lineStrong}`,
            boxShadow: SHADOWS.shadow2,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 40px 0 92px',
            boxSizing: 'border-box',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
            {typedN === 0 && <div style={{ width: 9, height: 110, borderRadius: 4, background: COLORS.ink, opacity: caretOn ? 1 : 0.08 }} />}
            <span style={{ fontFamily: FONTS.sans, fontSize: 82, fontWeight: 500, letterSpacing: '-0.03em', color: typedN ? COLORS.ink : COLORS.ink2, whiteSpace: 'nowrap' }}>
              {typedN ? PROMPT_TEXT.slice(0, typedN) : 'Ask anything…'}
            </span>
            {typedN > 0 && <div style={{ width: 9, height: 110, borderRadius: 4, background: COLORS.ink, marginLeft: -10, opacity: caretOn ? 1 : 0.08 }} />}
          </div>
          <div
            style={{
              width: 172,
              height: 172,
              borderRadius: RADII.pill,
              background: local >= 28 ? COLORS.accent : typedN === PROMPT_TEXT.length ? COLORS.ink : COLORS.lineStrong,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
              transform: `scale(${sendPress.scale})`,
            }}
          >
            <svg width={78} height={78} viewBox="0 0 24 24" fill="none">
              <path d="M12 19V5M12 5L6 11M12 5L18 11" stroke={COLORS.surface} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>
        </div>
      </AbsoluteFill>

    </>
  );
};

export const V03EmptySurfaces: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Paper dot grid shares the camera: slow drift, whip with F03a→F03b, scale with the pushes.
  const bgPanX =
    frame < WHIP_START ? -frame * 1.5 : -49.5 - whipP(frame) * 680 - Math.max(0, frame - 44) * 1.2;
  let bgScale = 1;
  let bgOrigin: Pt = [W / 2, H / 2];
  let bgShift: Pt = [0, 0];
  if (frame < 44) {
    bgScale = interpolate(move(frame, 0, 10, 'land'), [0, 1], [1.12, 1]);
  } else if (frame < 80) {
    bgScale = Math.exp(Math.log(2.6) * move(frame - 40, 33, 7, 'leave'));
    bgOrigin = NOTE_CARET;
  } else {
    const l = frame - 80;
    bgScale = interpolate(move(l, 0, 10, 'land'), [0, 1], [1.3, 1]) * Math.exp(Math.log(220) * move(l, 30, 9, 'leave'));
    bgOrigin = [PROMPT_CARET[0] + PROMPT_TEXT_W + 22, PROMPT_CARET[1]]; // R8b: selam ke caret di ujung teks
    const dv = move(l, 30, 9, 'leave');
    bgShift = [CARRY[0] * (1 - move(l, 0, 10, 'land')) + (W / 2 - (PROMPT_CARET[0] + PROMPT_TEXT_W + 22)) * dv, CARRY[1] * (1 - move(l, 0, 10, 'land')) + (H / 2 - PROMPT_CARET[1]) * dv];
  }

  const m1Active = frame >= WHIP_START - 1 && frame <= WHIP_START + WHIP_LEN;
  const m1T = m1Active
    ? interpolate(frame, [WHIP_START - 1, WHIP_START + WHIP_LEN], [0, 1], { easing: CURVE.whip, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
    : 0;
  const m2Active = frame >= 72 && frame <= 85;
  const m2T = m2Active
    ? interpolate(frame, [72, 85], [0, 1], { easing: CURVE.whip, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })
    : 0;

  const morphRect = m1Active
    ? {
        x: lerp(ART.x, DOC.x, m1T),
        y: lerp(ART.y, DOC.y, m1T),
        w: lerp(ART.w, DOC.w, m1T),
        h: lerp(ART.h, DOC.h, m1T),
        r: lerp(16, 22, m1T),
        op: Math.sin(Math.PI * clamp01((frame - (WHIP_START - 1)) / (WHIP_LEN + 1))),
      }
    : m2Active
      ? {
          x: lerp(DOC.x, BAR.x, m2T),
          y: lerp(DOC.y, BAR.y, m2T),
          w: lerp(DOC.w, BAR.w, m2T),
          h: lerp(DOC.h, BAR.h, m2T),
          r: lerp(22, BAR.h / 2, m2T),
          op: Math.sin(Math.PI * clamp01((frame - 72) / 13)),
        }
      : null;

  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: COLORS.paper }}>
      <AbsoluteFill style={{ transform: `translate(${bgShift[0]}px, ${bgShift[1]}px) scale(${bgScale})`, transformOrigin: `${bgOrigin[0]}px ${bgOrigin[1]}px` }}>
        <LinearThemeBg variant="paper" dotGrid panX={bgPanX} />
      </AbsoluteFill>
      {morphRect && (
        <div
          style={{
            position: 'absolute',
            left: morphRect.x,
            top: morphRect.y,
            width: morphRect.w,
            height: morphRect.h,
            borderRadius: morphRect.r,
            background: 'rgba(255, 255, 255, 0.55)',
            border: `2px solid ${COLORS.accent}`,
            boxShadow: SHADOWS.shadow2,
            opacity: clamp01(morphRect.op * 1.15),
            pointerEvents: 'none',
          }}
        />
      )}
      {frame < WHIP_START + WHIP_LEN && <SketchBeat frame={frame} fps={fps} />}
      {frame > WHIP_START && frame < 78 && <RoughNoteBeat frame={frame} fps={fps} />}
      {frame >= 79 && <EmptyPromptBeat frame={frame} fps={fps} />}
    </AbsoluteFill>
  );
};
