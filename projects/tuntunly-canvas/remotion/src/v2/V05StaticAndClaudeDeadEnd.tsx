import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { COLORS, FONTS, RADII, SHADOWS } from '../components/tokens';
import { InteractiveCursor } from '../components/InteractiveCursor';
import { AppLogo, LinearThemeBg } from './shared';
import { CURVE, buttonPress, drift, lerp, move, tactileArc } from '../lib/curves';
import { NarrationLine, type NarrWord } from './narrationLine';
import { WhipIn, WhipOut } from './whip';

// R8 sinkron VO: V05 mulai global 302 ("Most"), F06a selesai di lokal 114 = "Ask" (global 416), F06b 100 f.
const F06A_END = 114;
const F06B_RATE = 1.2;

// F06a (R7-D, evaluasi F06 vs naskah v5): VO "Most canvases leave you with a pile of disconnected boxes."
// Visual memperjelas pesan, bukan menyalin VO: kanvas generik (grid titik + toolbar alat) yang kejatuhan kartu kerja
// nyata (sticky, dokumen, referensi gambar, frame video, checklist, palet, prompt) sampai jadi TUMPUKAN berantakan,
// lalu di "disconnected" konektor ditarik dari port kartu tapi tidak menyambung ke apa pun (ujung menjuntai, satu putus).
// Teks: teknik Grokbot SATU baris Geist, dipendekkan "A pile of disconnected boxes." (aksen "disconnected"), di ruang
// kosong atas; teks + tumpukan dibuat seimbang di tengah optis (bbox gabungan ±y 510).
// Gerak (adaptasi addx): 4 kartu jatuh dari atas (dari arah kamera, skala 1,35→1) saat "Most canvases leave you with",
// 6 kartu dilempar dari samping saat "a pile of" (busur + rotasi + guncangan kecil saat mendarat), kamera dolly pelan
// 0,96→1,04, keluar = dorong 1,1× + blur → potong ke F06b yang mendarat dari 1,1× (sambungan tidak diubah).
// Satu material kartu: kertas terang, radius sama, satu bayangan (cahaya dari atas) yang memanjang saat kartu terangkat.
const F06A_WORDS: NarrWord[] = [
  // R8: V05 mulai di "Most" (global 302). VO lokal: a 54, pile 57, of 68, disconnected 71, boxes 92, Ask 114 (whip ke F06b).
  { text: 'A', at: 51 },
  { text: 'pile', at: 56 },
  { text: 'of', at: 66 },
  { text: 'disconnected', at: 70, accent: true },
  { text: 'boxes.', at: 90 },
];

type PileKind = 'doc' | 'video' | 'image' | 'sticky' | 'todo' | 'palette' | 'prompt';
type PileCard = {
  id: string;
  kind: PileKind;
  x: number; // pusat akhir (px layout 1920×1080)
  y: number;
  w: number;
  h: number;
  rot: number; // derajat, akhir
  t0: number; // frame mulai jatuh/dilempar
  dx: number; // asal relatif ke posisi akhir
  dy: number;
  rot0: number; // rotasi tambahan saat di udara
  drop: boolean; // true = jatuh dari arah kamera (skala besar), false = dilempar dari samping (busur)
  text?: string;
  tint?: string;
};

const STICKY_YELLOW = COLORS.spark;
const STICKY_PINK = COLORS.redSoft;
const STICKY_LILAC = COLORS.lavenderSoft;
const PILE_DY = 18; // geser tumpukan ke bawah agar tidak menabrak NarrationLine atas

const PILE: PileCard[] = [
  // "Most canvases leave you with": jatuh dari atas, berurutan makin rapat
  { id: 'doc', kind: 'doc', x: 738, y: 560, w: 370, h: 232, rot: -6, t0: 4, dx: -40, dy: -720, rot0: -16, drop: true },
  { id: 'video', kind: 'video', x: 1200, y: 628, w: 410, h: 286, rot: 5, t0: 14, dx: 90, dy: -760, rot0: 14, drop: true },
  { id: 'hook', kind: 'sticky', x: 850, y: 762, w: 232, h: 208, rot: 8, t0: 26, dx: -140, dy: -780, rot0: 18, drop: true, text: 'hook idea?', tint: STICKY_YELLOW },
  { id: 'ref', kind: 'image', x: 1000, y: 470, w: 330, h: 262, rot: -3, t0: 38, dx: 60, dy: -700, rot0: -12, drop: true },
  // "a pile of": dilempar dari samping, cepat, menumpuk
  { id: 'todo', kind: 'todo', x: 1455, y: 770, w: 320, h: 222, rot: -9, t0: 52, dx: 1000, dy: 140, rot0: 38, drop: false },
  { id: 'palette', kind: 'palette', x: 405, y: 622, w: 300, h: 196, rot: 10, t0: 56, dx: -1050, dy: -140, rot0: -30, drop: false },
  { id: 'cta', kind: 'sticky', x: 585, y: 800, w: 220, h: 200, rot: -12, t0: 59, dx: -1100, dy: 220, rot0: -42, drop: false, text: 'fix the CTA!!', tint: STICKY_PINK },
  { id: 'font', kind: 'sticky', x: 1460, y: 465, w: 216, h: 196, rot: 7, t0: 62, dx: 1050, dy: -220, rot0: 34, drop: false, text: 'which font?', tint: STICKY_LILAC },
  { id: 'prompt', kind: 'prompt', x: 1150, y: 858, w: 350, h: 142, rot: 3, t0: 65, dx: 260, dy: 760, rot0: 22, drop: false },
  { id: 'who', kind: 'sticky', x: 1240, y: 440, w: 210, h: 190, rot: -5, t0: 68, dx: 1000, dy: 140, rot0: 30, drop: false, text: "who's it for?", tint: STICKY_YELLOW },
];

const cardLand = (c: PileCard) => c.t0 + (c.drop ? 4 : 5);

const cardState = (c: PileCard, frame: number) => {
  const D = c.drop ? 9 : 11;
  const p = move(frame, c.t0, D, 'land');
  const tl = cardLand(c);
  const since = frame - tl;
  const settle = since >= 0 ? Math.sin(since * 0.95) * Math.exp(-since / 4) : 0;
  const arcLift = c.drop ? 0 : -150 * Math.sin(Math.PI * p);
  const lift = c.drop ? 1 - p : (1 - p) * 0.35; // 0 = di kanvas
  return {
    visible: frame >= c.t0,
    x: c.x + c.dx * (1 - p),
    y: c.y + PILE_DY + c.dy * (1 - p) + arcLift,
    rot: c.rot + c.rot0 * (1 - p) + 2.2 * settle,
    scale: 1 + 0.35 * lift,
    lift,
  };
};

// Satu sistem bayangan: cahaya dari atas; makin terangkat makin panjang dan lembut.
const pileShadow = (lift: number) =>
  `0 ${16 + lift * 46}px ${36 + lift * 50}px -12px rgba(3, 2, 8, ${0.72 - lift * 0.3}), 0 2px 5px rgba(3, 2, 8, ${0.32 * (1 - lift)})`;

const CARD_BORDER = '1px solid rgba(20, 20, 20, 0.08)';

const CardBody: React.FC<{ c: PileCard }> = ({ c }) => {
  if (c.kind === 'sticky') {
    return (
      <div style={{ width: '100%', height: '100%', background: c.tint, borderRadius: 6, padding: '24px 22px', boxSizing: 'border-box' }}>
        <div style={{ fontFamily: FONTS.sans, fontSize: 34, fontWeight: 600, color: COLORS.ink, letterSpacing: '-0.02em', lineHeight: 1.12 }}>{c.text}</div>
      </div>
    );
  }
  const paper: React.CSSProperties = {
    width: '100%',
    height: '100%',
    background: COLORS.surface,
    borderRadius: RADII.lg,
    border: CARD_BORDER,
    overflow: 'hidden',
    boxSizing: 'border-box',
  };
  if (c.kind === 'doc') {
    return (
      <div style={{ ...paper, padding: '22px 26px' }}>
        <div style={{ fontFamily: FONTS.mono, fontSize: 17, fontWeight: 600, color: COLORS.ink3, letterSpacing: '0.12em' }}>DOC · SCRIPT</div>
        <div style={{ fontFamily: FONTS.sans, fontSize: 34, fontWeight: 700, color: COLORS.ink, letterSpacing: '-0.02em', marginTop: 8 }}>Scene 2 — ???</div>
        {['VO: tbd', 'B-roll: find something', 'Length: 0:15?'].map((r) => (
          <div key={r} style={{ fontFamily: FONTS.sans, fontSize: 25, fontWeight: 500, color: COLORS.ink2, marginTop: 7, whiteSpace: 'nowrap' }}>{r}</div>
        ))}
      </div>
    );
  }
  if (c.kind === 'video') {
    return (
      <div style={{ ...paper, display: 'flex', flexDirection: 'column' }}>
        <div style={{ position: 'relative', flex: 1, background: 'linear-gradient(180deg, #2B2150 0%, #7A3F5C 58%, #E08A5A 100%)', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', left: 250, top: 70, width: 70, height: 70, borderRadius: 999, background: '#FFD27A' }} />
          <svg style={{ position: 'absolute', left: 0, bottom: 0 }} width={410} height={130} viewBox="0 0 410 130">
            <path d="M0 130 L0 70 L70 28 L130 72 L200 18 L290 80 L350 46 L410 76 L410 130 Z" fill="#251A3F" />
            <path d="M0 130 L0 100 L90 74 L170 104 L260 80 L410 110 L410 130 Z" fill="#160F27" />
          </svg>
          <div style={{ position: 'absolute', left: '50%', top: '46%', width: 62, height: 62, marginLeft: -31, marginTop: -31, borderRadius: 999, background: 'rgba(255,255,255,0.92)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <svg width={24} height={24} viewBox="0 0 24 24"><path d="M7 4 L20 12 L7 20 Z" fill={COLORS.ink} /></svg>
          </div>
          <div style={{ position: 'absolute', right: 14, bottom: 22, fontFamily: FONTS.mono, fontSize: 20, fontWeight: 600, color: '#FFFFFF' }}>00:12 / 00:30</div>
          <div style={{ position: 'absolute', left: 14, right: 14, bottom: 10, height: 5, borderRadius: 3, background: 'rgba(255,255,255,0.3)' }}>
            <div style={{ width: '40%', height: '100%', borderRadius: 3, background: '#FFFFFF' }} />
          </div>
        </div>
        <div style={{ height: 52, padding: '0 18px', display: 'flex', alignItems: 'center', gap: 10, borderTop: CARD_BORDER }}>
          <svg width={22} height={22} viewBox="0 0 22 22">
            <rect x={1} y={4} width={20} height={14} rx={3} fill="none" stroke={COLORS.ink2} strokeWidth={2} />
            <path d="M9 8 L14 11 L9 14 Z" fill={COLORS.ink2} />
          </svg>
          <span style={{ fontFamily: FONTS.mono, fontSize: 24, fontWeight: 600, color: COLORS.ink }}>v3_final_FINAL.mp4</span>
        </div>
      </div>
    );
  }
  if (c.kind === 'image') {
    const tile = (bg: string, child: React.ReactNode) => (
      <div style={{ position: 'relative', background: bg, overflow: 'hidden', borderRadius: 6 }}>{child}</div>
    );
    return (
      <div style={{ ...paper, padding: 12, display: 'flex', flexDirection: 'column', gap: 10 }}>
        <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '1.25fr 1fr', gridTemplateRows: '1fr 1fr', gap: 6 }}>
          <div style={{ gridRow: '1 / span 2', position: 'relative', background: 'linear-gradient(180deg, #F3C9A8 0%, #D97757 100%)', borderRadius: 6, overflow: 'hidden' }}>
            <div style={{ position: 'absolute', left: 46, top: 40, width: 72, height: 72, borderRadius: 999, background: '#FFF1DC' }} />
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 52, background: '#7A3F2C' }} />
          </div>
          {tile('#1F3B57', <div style={{ position: 'absolute', left: 16, right: 16, top: 26, height: 8, borderRadius: 4, background: '#8CC4F0', boxShadow: '0 18px 0 #8CC4F0, 0 36px 0 #5D93C2' }} />)}
          {tile('#E9E2D3', <div style={{ position: 'absolute', left: 30, top: 14, width: 54, height: 54, borderRadius: 10, background: '#237A55', transform: 'rotate(12deg)' }} />)}
        </div>
        <div style={{ fontFamily: FONTS.mono, fontSize: 24, fontWeight: 600, color: COLORS.ink2, whiteSpace: 'nowrap', paddingLeft: 4 }}>ref: moodboard.png</div>
      </div>
    );
  }
  if (c.kind === 'todo') {
    const rows: [string, boolean][] = [['script draft', false], ['voice take 2', false], ['logo', true]];
    return (
      <div style={{ ...paper, padding: '20px 24px' }}>
        <div style={{ fontFamily: FONTS.sans, fontSize: 30, fontWeight: 700, color: COLORS.ink, letterSpacing: '-0.02em' }}>To do</div>
        {rows.map(([label, done]) => (
          <div key={label} style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 10 }}>
            <svg width={24} height={24} viewBox="0 0 24 24">
              <rect x={2} y={2} width={20} height={20} rx={5} fill={done ? COLORS.accent : 'none'} stroke={done ? COLORS.accent : COLORS.lineStrong} strokeWidth={2.5} />
              {done ? <path d="M7 12.5 L10.5 16 L17 8.5" fill="none" stroke="#FFFFFF" strokeWidth={2.8} strokeLinecap="round" strokeLinejoin="round" /> : null}
            </svg>
            <span style={{ fontFamily: FONTS.sans, fontSize: 26, fontWeight: 500, color: done ? COLORS.ink3 : COLORS.ink, textDecoration: done ? 'line-through' : undefined }}>{label}</span>
          </div>
        ))}
      </div>
    );
  }
  if (c.kind === 'palette') {
    return (
      <div style={{ ...paper, padding: '20px 22px' }}>
        <div style={{ fontFamily: FONTS.sans, fontSize: 28, fontWeight: 700, color: COLORS.ink, letterSpacing: '-0.02em' }}>brand colors?</div>
        <div style={{ display: 'flex', gap: 10, marginTop: 18 }}>
          {['#7B5CE1', '#FFDA4E', '#E85D2A', '#7EBB3C'].map((s) => (
            <div key={s} style={{ width: 54, height: 72, borderRadius: 8, background: s, border: CARD_BORDER }} />
          ))}
        </div>
      </div>
    );
  }
  // prompt
  return (
    <div style={{ ...paper, padding: '18px 22px' }}>
      <div style={{ fontFamily: FONTS.mono, fontSize: 17, fontWeight: 600, color: COLORS.ink3, letterSpacing: '0.12em' }}>PROMPT</div>
      <div style={{ fontFamily: FONTS.sans, fontSize: 26, fontWeight: 500, color: COLORS.ink, marginTop: 6, lineHeight: 1.25 }}>
        warm, cinematic, 9:16…
        <br />
        make it pop
      </div>
    </div>
  );
};

// Toolbar kanvas generik (bukan produk mana pun): pilih, kotak, sticky, konektor, teks, gambar.
const ToolIcon: React.FC<{ i: number; color: string }> = ({ i, color }) => {
  const s = { fill: 'none', stroke: color, strokeWidth: 2.2, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const };
  return (
    <svg width={28} height={28} viewBox="0 0 28 28">
      {i === 0 ? <path d="M7 4 L7 22 L12 17 L16 25 L19 23.5 L15 15.5 L22 15.5 Z" {...s} /> : null}
      {i === 1 ? <rect x={5} y={6} width={18} height={16} rx={3} {...s} /> : null}
      {i === 2 ? <path d="M5 5 H23 V16 L16 23 H5 Z M16 23 V16 H23" {...s} /> : null}
      {i === 3 ? (
        <>
          <circle cx={7} cy={21} r={3} {...s} />
          <path d="M9.5 18.5 L19 9" {...s} />
          <path d="M14 8 H20 V14" {...s} />
        </>
      ) : null}
      {i === 4 ? <path d="M6 7 V5 H22 V7 M14 5 V23 M10 23 H18" {...s} /> : null}
      {i === 5 ? (
        <>
          <rect x={4} y={5} width={20} height={18} rx={3} {...s} />
          <circle cx={10} cy={11} r={2} {...s} />
          <path d="M5 21 L12 15 L17 19 L24 13" {...s} />
        </>
      ) : null}
    </svg>
  );
};

const CanvasToolbar: React.FC<{ frame: number }> = ({ frame }) => {
  const inP = move(frame, 0, 10, 'land');
  const connectorOn = frame >= 72;
  return (
    <div
      style={{
        position: 'absolute',
        left: 56,
        top: 540 + PILE_DY,
        transform: `translate(${-140 * (1 - inP)}px, -50%)`,
        background: '#15121E',
        border: '1px solid rgba(196, 179, 250, 0.16)',
        borderRadius: 18,
        padding: 10,
        display: 'flex',
        flexDirection: 'column',
        gap: 8,
        boxShadow: pileShadow(0),
      }}
    >
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const active = connectorOn ? i === 3 : i === 0;
        return (
          <div key={i} style={{ width: 48, height: 48, borderRadius: 12, display: 'flex', alignItems: 'center', justifyContent: 'center', background: active ? COLORS.accent : 'transparent' }}>
            <ToolIcon i={i} color={active ? '#FFFFFF' : 'rgba(212, 197, 249, 0.72)'} />
          </div>
        );
      })}
    </div>
  );
};

// ---- konektor yang tidak menyambung ----
type Pt = { x: number; y: number };
const portOf = (id: string, side: 'l' | 'r' | 't' | 'b', along = 0): Pt => {
  const c = PILE.find((k) => k.id === id)!;
  const lx = side === 'l' ? -c.w / 2 : side === 'r' ? c.w / 2 : along;
  const ly = side === 't' ? -c.h / 2 : side === 'b' ? c.h / 2 : along;
  const a = (c.rot * Math.PI) / 180;
  return { x: c.x + lx * Math.cos(a) - ly * Math.sin(a), y: c.y + PILE_DY + lx * Math.sin(a) + ly * Math.cos(a) };
};
const bez = (p0: Pt, p1: Pt, p2: Pt, p3: Pt, t: number): Pt => {
  const u = 1 - t;
  return {
    x: u * u * u * p0.x + 3 * u * u * t * p1.x + 3 * u * t * t * p2.x + t * t * t * p3.x,
    y: u * u * u * p0.y + 3 * u * u * t * p1.y + 3 * u * t * t * p2.y + t * t * t * p3.y,
  };
};
const bezPath = (pts: [Pt, Pt, Pt, Pt], t0: number, t1: number) => {
  if (t1 <= t0) return '';
  const n = 28;
  let d = '';
  for (let i = 0; i <= n; i++) {
    const p = bez(pts[0], pts[1], pts[2], pts[3], t0 + ((t1 - t0) * i) / n);
    d += `${i === 0 ? 'M' : 'L'}${p.x.toFixed(1)} ${p.y.toFixed(1)} `;
  }
  return d;
};

const LINE = COLORS.lavenderSoft;
const LOOSE = COLORS.redSoft;

const DeadConnectors: React.FC<{ frame: number }> = ({ frame }) => {
  const portsIn = move(frame, 71, 6, 'land');
  if (portsIn <= 0) return null;
  // ujung menjuntai: osilasi teredam setelah tarikan selesai
  const dangle = (start: number, amp: number) => {
    const s = frame - start;
    return s > 0 ? amp * Math.sin(s * 0.55) * Math.exp(-s / 14) + Math.sin(frame * 0.16 + start) * (amp * 0.45) : 0;
  };
  const a0 = portOf('font', 'r', 10);
  const A: [Pt, Pt, Pt, Pt] = [a0, { x: a0.x + 90, y: a0.y + 10 }, { x: a0.x + 90, y: a0.y - 120 }, { x: a0.x + 150 + dangle(81, 8), y: a0.y - 150 + dangle(81, 14) }];
  const b0 = portOf('video', 'r', -40);
  const B: [Pt, Pt, Pt, Pt] = [b0, { x: b0.x + 120, y: b0.y + 10 }, { x: b0.x + 170, y: b0.y + 90 }, { x: b0.x + 255 + dangle(83, 10), y: b0.y + 40 + dangle(83, 14) }];
  // konektor yang PUTUS: dari referensi gambar ke palet, patah di tengah dan ujungnya tak sampai port palet
  const c0 = portOf('ref', 'l', 20);
  const cEnd = portOf('palette', 't', 40);
  const C: [Pt, Pt, Pt, Pt] = [c0, { x: c0.x - 170, y: c0.y - 30 }, { x: cEnd.x + 60, y: cEnd.y - 170 }, cEnd];
  const drawA = move(frame, 72, 8, 'reveal');
  const drawB = move(frame, 74, 8, 'reveal');
  const drawC = move(frame, 75, 7, 'reveal');
  const snap = move(frame, 82, 5, 'whip');
  const gap = 0.075 * snap;
  const cMax = 0.86 * drawC; // tidak pernah mencapai port palet
  const cSplit = 0.5;
  const tipA = bez(A[0], A[1], A[2], A[3], drawA);
  const tipB = bez(B[0], B[1], B[2], B[3], drawB);
  const brk1 = bez(C[0], C[1], C[2], C[3], Math.min(cMax, cSplit - gap));
  const brk2 = bez(C[0], C[1], C[2], C[3], cSplit + gap);
  const tipC = bez(C[0], C[1], C[2], C[3], cMax);
  const stroke = { fill: 'none', strokeWidth: 4.5, strokeLinecap: 'round' as const };
  const ring = (p: Pt, color: string, r = 10, fill = '#15121E') => (
    <circle cx={p.x} cy={p.y} r={r * portsIn} fill={fill} stroke={color} strokeWidth={3.5} />
  );
  // port kosong di kartu lain (tidak dipakai siapa pun)
  const empty = [portOf('hook', 'r', 0), portOf('todo', 't', -40), portOf('prompt', 'l', 0), portOf('cta', 't', 30)];
  return (
    <svg style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }} width={1920} height={1080}>
      <path d={bezPath(A, 0, drawA)} stroke={LINE} {...stroke} />
      <path d={bezPath(B, 0, drawB)} stroke={LINE} {...stroke} />
      <path d={bezPath(C, 0, snap > 0 ? cSplit - gap : cMax)} stroke={LINE} {...stroke} />
      {snap > 0 ? <path d={bezPath(C, cSplit + gap, cMax)} stroke={LINE} {...stroke} /> : null}
      {empty.map((p, i) => (
        <React.Fragment key={i}>{ring(p, LINE, 9)}</React.Fragment>
      ))}
      {ring(a0, LINE)}
      {ring(b0, LINE)}
      {ring(c0, LINE)}
      {ring(cEnd, LINE, 9)}
      {/* ujung lepas: cincin merah kosong (tidak menempel apa pun) */}
      {drawA > 0.9 ? ring(tipA, LOOSE, 9) : null}
      {drawB > 0.9 ? ring(tipB, LOOSE, 9) : null}
      {drawC > 0.9 ? ring(tipC, LOOSE, 9) : null}
      {snap > 0.2 ? (
        <>
          {ring(brk1, LOOSE, 7 * snap)}
          {ring(brk2, LOOSE, 7 * snap)}
        </>
      ) : null}
    </svg>
  );
};

const NarrationStaticSubBeat: React.FC<{ frame: number }> = ({ frame }) => {
  const { fps } = useVideoConfig();
  const dolly = interpolate(frame, [0, F06A_END], [1, 1.08], {
    easing: CURVE.drift,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const exitP = 0; // R8: keluar lewat WhipOut (bukan blur + fade)
  const camDrift = drift(frame, fps, 4, 1.8);
  // guncangan kecil saat kartu mendarat (sebab: berat kartu), teredam cepat
  let bump = 0;
  for (const c of PILE) {
    const s = frame - cardLand(c);
    if (s >= 0) bump += (c.drop ? 2.6 : 1.8) * Math.sin(s * 1.4) * Math.exp(-s / 3);
  }
  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: frame >= F06A_END - 7 ? COLORS.claudeCream : '#0B0A12' }}>
     <WhipOut frame={frame} start={F06A_END - 7} frames={7}>
      <LinearThemeBg variant="darkBottom" dotGrid dotOpacity={0.08} seedId="v05-dark-line" />
      <AbsoluteFill
        style={{
          transform: `scale(${1 + exitP * 1.1})`,
          opacity: 1 - exitP,
          filter: exitP > 0.02 ? `blur(${exitP * 10}px)` : undefined,
        }}
      >
        {/* kanvas: kartu + konektor ikut dolly kamera */}
        <AbsoluteFill
          style={{
            transform: `translate(${camDrift.x}px, ${camDrift.y + bump}px) scale(${dolly})`,
            transformOrigin: '960px 560px',
          }}
        >
          {PILE.map((c) => {
            const st = cardState(c, frame);
            if (!st.visible) return null;
            return (
              <div
                key={c.id}
                style={{
                  position: 'absolute',
                  left: st.x - c.w / 2,
                  top: st.y - c.h / 2,
                  width: c.w,
                  height: c.h,
                  transform: `rotate(${st.rot}deg) scale(${st.scale})`,
                  boxShadow: pileShadow(st.lift),
                  borderRadius: c.kind === 'sticky' ? 6 : RADII.lg,
                }}
              >
                <CardBody c={c} />
              </div>
            );
          })}
          <DeadConnectors frame={frame} />
        </AbsoluteFill>
        <CanvasToolbar frame={frame} />
        {/* satu baris Grok di ruang kosong atas */}
        <div style={{ position: 'absolute', left: 0, right: 0, top: 196, display: 'flex', justifyContent: 'center' }}>
          <NarrationLine frame={frame} words={F06A_WORDS} fontSize={60} />
        </div>
      </AbsoluteFill>
     </WhipOut>
    </AbsoluteFill>
  );
};

// ---------- F06b (R7-A) ----------
// UI_PROOF: the whole Claude window is only the establishing shot (prompt readable), then the camera pushes in fast
// until the generated video card fills the frame (≥ 60 % height) so the slop reads: generic template, broken layout,
// wrong brand. Exit = dive into the slop viewport → cut on the dark frame to F07a "Result" (V06, dark red).
// Camera = layout point (cx, cy) placed at frame centre with scale s (all values in window layout px).
const SLOP_CARD_W = 900;
const SLOP_VIEW_H = 300;
// Layout centres measured on a still with the camera at identity (out/qc-r7-A/f06b-measure).
const CAM_WIDE = { cx: 960, cy: 540 };
const CAM_PROMPT = { cx: 1220, cy: 263 };
const CAM_CARD = { cx: 1071, cy: 669 };
const CAM_VIEW = { cx: 900, cy: 750 };
const S_CARD = 1.78;

const f06bCamera = (local: number) => {
  const seam = move(local, 0, 10, 'land');
  const toPrompt = move(local, 6, 22, 'heavy');
  const push = move(local, 30, 15, 'heavy');
  const dive = move(local, 108, 11, 'leave');
  const hold = interpolate(local, [45, 108], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: CURVE.drift });
  const ax = lerp(CAM_WIDE.cx, CAM_PROMPT.cx, toPrompt * 0.25);
  const ay = lerp(CAM_WIDE.cy, CAM_PROMPT.cy, toPrompt * 0.25);
  let cx = lerp(ax, CAM_CARD.cx, push);
  let cy = lerp(ay, CAM_CARD.cy, push);
  // log-space zoom so the push feels constant in speed
  let logS = Math.log(lerp(1.1, 1, seam) * (1 + 0.06 * toPrompt));
  logS = lerp(logS, Math.log(S_CARD), push) + Math.log(1 + 0.05 * hold);
  cx = lerp(cx, CAM_VIEW.cx, dive);
  cy = lerp(cy, CAM_VIEW.cy, dive);
  logS += Math.log(9) * dive;
  const s = Math.exp(logS);
  return { cx, cy, s, dive, push };
};

const toScreen = (lx: number, ly: number, cam: { cx: number; cy: number; s: number }) => ({
  x: 960 + (lx - cam.cx) * cam.s,
  y: 540 + (ly - cam.cy) * cam.s,
});

const SlopResultCard: React.FC<{ local: number; pop: number; playP: number }> = ({ local, pop, playP }) => {
  const secs = Math.floor(2 + playP * 4);
  const wobble = Math.sin(local * 0.5) * 1.6;
  const clipBlink = Math.floor(local / 5) % 2 === 0;
  return (
    <div
      style={{
        width: SLOP_CARD_W,
        background: '#1E1A2B',
        border: '1.5px solid rgba(196, 179, 250, 0.24)',
        borderRadius: 16,
        overflow: 'hidden',
        boxShadow: SHADOWS.shadow2,
        transform: `scale(${0.95 + 0.05 * pop})`,
        transformOrigin: 'left top',
      }}
    >
      {/* player chrome */}
      <div
        style={{
          background: '#1E1D24',
          padding: '9px 16px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          color: '#D6D2CA',
          fontFamily: FONTS.mono,
          fontSize: 16,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <svg width={14} height={14} viewBox="0 0 14 14">
            {playP > 0 ? (
              <path d="M2 1 H5.5 V13 H2 Z M8.5 1 H12 V13 H8.5 Z" fill="#C6FF00" />
            ) : (
              <path d="M2 1 L13 7 L2 13 Z" fill="#C6FF00" />
            )}
          </svg>
          <span style={{ fontWeight: 700, color: '#FFFFFF' }}>launch_video_FINAL_v1.mp4</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <span style={{ color: '#FF5BF5', fontWeight: 700 }}>4:3 CROP</span>
          <span>00:0{secs} / 00:08</span>
        </div>
      </div>

      {/* the generated video frame */}
      <div
        style={{
          position: 'relative',
          height: SLOP_VIEW_H,
          background: 'linear-gradient(125deg, #2D1B4E 0%, #594433 48%, #213A1F 100%)',
          overflow: 'hidden',
        }}
      >
        {/* clashing neon diagonal bar */}
        <div style={{ position: 'absolute', left: -40, top: 40, width: 430, height: 54, transform: 'rotate(-7deg)', background: '#FF2EF5', opacity: 0.72 }} />

        {/* untouched template title, low contrast, overflowing its box */}
        <div
          style={{
            position: 'absolute',
            left: 48,
            top: 72,
            width: 470,
            height: 132,
            background: '#68594B',
            border: '3px solid #C6FF00',
            padding: '10px 14px',
            boxSizing: 'border-box',
          }}
        >
          <div style={{ fontFamily: FONTS.sans, fontSize: 58, fontWeight: 800, color: '#86766A', letterSpacing: '0.02em', lineHeight: 0.96, whiteSpace: 'nowrap' }}>
            YOUR TITLE HERE
          </div>
          <div style={{ fontFamily: FONTS.mono, fontSize: 19, fontWeight: 700, color: '#D5E848', marginTop: 8, transform: 'translateX(46px) rotate(1.8deg)', whiteSpace: 'nowrap' }}>
            INSERT SUBTITLE TEXT 01...
          </div>
        </div>

        {/* crooked badge crashing into the title */}
        <div
          style={{
            position: 'absolute',
            left: 372,
            top: 30,
            transform: `rotate(${11 + wobble}deg)`,
            background: '#C6FF00',
            color: '#141414',
            fontFamily: FONTS.mono,
            fontSize: 19,
            fontWeight: 800,
            padding: '6px 14px',
            borderRadius: 4,
            border: '2px solid #141414',
          }}
        >
          LOREM IPSUM 2024
        </div>

        {/* wrong brand: stock logo instead of Tuntunly */}
        <div
          style={{
            position: 'absolute',
            right: 40,
            top: 40,
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            background: '#FF7A00',
            padding: '10px 18px',
            borderRadius: 999,
            transform: 'rotate(-4deg)',
            boxShadow: '4px 4px 0 #00F0FF',
          }}
        >
          <svg width={26} height={26} viewBox="0 0 24 24">
            <path d="M12 2 L14.9 8.6 L22 9.3 L16.6 14 L18.2 21 L12 17.3 L5.8 21 L7.4 14 L2 9.3 L9.1 8.6 Z" fill="#FFE600" stroke="#141414" strokeWidth={1.5} strokeLinejoin="round" />
          </svg>
          <span style={{ fontFamily: FONTS.sans, fontSize: 26, fontWeight: 900, fontStyle: 'italic', color: '#00F0FF', letterSpacing: '0.04em' }}>
            YourBrand™
          </span>
        </div>

        {/* missing stock footage */}
        <div
          style={{
            position: 'absolute',
            right: 40,
            top: 124,
            width: 270,
            height: 118,
            background: 'rgba(198,255,0,0.16)',
            border: '3px solid #00F0FF',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 8,
            opacity: clipBlink ? 1 : 0.55,
          }}
        >
          <svg width={44} height={36} viewBox="0 0 44 36" fill="none" stroke="#00F0FF" strokeWidth={3} strokeLinejoin="round">
            <rect x={2} y={2} width={40} height={32} rx={3} />
            <path d="M6 28 L17 16 L25 24 L31 18 L38 28" />
            <path d="M4 34 L40 2" stroke="#FF2EF5" />
          </svg>
          <span style={{ fontFamily: FONTS.mono, fontSize: 17, fontWeight: 700, color: '#00F0FF' }}>[STOCK_CLIP_MISSING]</span>
        </div>

        {/* scrub bar */}
        <div style={{ position: 'absolute', left: 22, right: 22, bottom: 16, height: 9, borderRadius: 5, background: 'rgba(255,255,255,0.18)' }}>
          <div style={{ width: `${27 + playP * 38}%`, height: '100%', borderRadius: 5, background: '#C6FF00' }} />
        </div>
      </div>

      {/* verdict strip */}
      <div
        style={{
          background: 'rgba(239, 68, 68, 0.14)',
          borderTop: '1px solid rgba(239, 68, 68, 0.32)',
          padding: '11px 18px',
          display: 'flex',
          alignItems: 'center',
          gap: 10,
          fontFamily: FONTS.mono,
          fontSize: 18,
          fontWeight: 700,
          color: '#FCA5A5',
          letterSpacing: '0.01em',
        }}
      >
        <span>⚠</span>
        <span>Generic template · Layout broken · Wrong brand</span>
      </div>
    </div>
  );
};

const ClaudeAiSlopSubBeat: React.FC<{ frame: number }> = ({ frame }) => {
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - 75);

  // F06a ends on a push-in + blur; F06b lands from 1.1× with a short blur (seam on motion, no fade).
  const seamBlur = 0; // R8: pendaratan dari WhipIn
  const userMsgIn = move(local, 2, 10, 'land');
  const claudeReplyIn = move(local, 12, 12, 'reveal');
  const slopPreviewPop = spring({
    frame: Math.max(0, local - 18),
    fps,
    config: { damping: 14, stiffness: 210, mass: 0.8 },
  });
  // cursor presses play on the generated video right after the push lands; it plays on, broken
  const playP = interpolate(local, [52, 108], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const cam = f06bCamera(local);
  const diveBlur = cam.dive > 0.55 ? (cam.dive - 0.55) * 14 : 0;
  // last 2 frames only: micro-blend into F07a's dark red-black (peak of a ≥ 3× dive)
  const toDark = interpolate(local, [117, 119], [0, 0.9], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // cursor path in window layout px (curved tactileArc -> play button -> verdict strip)
  const curA = local < 52
    ? tactileArc(local, 6, 42, { x: 1150, y: 330 }, { x: 642, y: 494 }, -60)
    : tactileArc(local, 58, 22, { x: 642, y: 494 }, { x: 820, y: 846 }, 28);
  const cur = toScreen(curA.x, curA.y, cam);
  const playPress = buttonPress(local, 50);
  const clickRipple = playPress.ring;
  const cursorOpacity = interpolate(local, [4, 8, 104, 110], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ background: '#13111B', overflow: 'hidden' }}>
      <AbsoluteFill
        style={{
          transform: `translate(${960 - cam.cx * cam.s}px, ${540 - cam.cy * cam.s}px) scale(${cam.s})`,
          transformOrigin: '0 0',
          filter: seamBlur + diveBlur > 0.05 ? `blur(${seamBlur + diveBlur}px)` : undefined,
          display: 'flex',
          flexDirection: 'row',
        }}
      >
        {/* Left Sidebar (authentic Claude warm cream #F4F3EE, ZERO Invideo) */}
        <div
          style={{
            width: 300,
            height: '100%',
            background: '#1B1826',
            borderRight: '1px solid rgba(196, 179, 250, 0.14)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            padding: '30px 22px',
            boxSizing: 'border-box',
            flexShrink: 0,
          }}
        >
          <div>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                marginBottom: 34,
                padding: '0 6px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <AppLogo name="claude" size={30} />
                <span
                  style={{
                    fontFamily: FONTS.sans,
                    fontSize: 24,
                    fontWeight: 600,
                    color: '#F4F2EE',
                    letterSpacing: '-0.02em',
                  }}
                >
                  Claude
                </span>
              </div>
              <svg width={20} height={20} viewBox="0 0 24 24" fill="none" stroke="#8A8892" strokeWidth={1.8}>
                <rect x={3} y={4} width={18} height={16} rx={3} />
                <path d="M9 4V20" />
              </svg>
            </div>

            <div
              style={{
                fontFamily: FONTS.sans,
                fontSize: 11,
                fontWeight: 700,
                letterSpacing: '0.09em',
                color: '#8A8892',
                padding: '0 10px',
                marginBottom: 12,
              }}
            >
              WORKSPACE
            </div>

            <div
              style={{
                background: '#FFFFFF',
                border: '1px solid #E4E1D9',
                borderRadius: 12,
                padding: '12px 14px',
                fontFamily: FONTS.sans,
                fontSize: 16,
                fontWeight: 600,
                color: '#F4F2EE',
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                boxShadow: '0 1px 2px rgba(20,20,20,0.04)',
                marginBottom: 14,
              }}
            >
              <span style={{ fontSize: 18, fontWeight: 500 }}>+</span>
              <span>New chat</span>
            </div>

            {[
              { label: 'Search', icon: 'search' },
              { label: 'Projects', icon: 'folder' },
              { label: 'Artifacts', icon: 'grid' },
            ].map((nav) => (
              <div
                key={nav.label}
                style={{
                  padding: '10px 12px',
                  fontFamily: FONTS.sans,
                  fontSize: 16,
                  fontWeight: 500,
                  color: '#A8A4B8',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 12,
                }}
              >
                <svg width={18} height={18} viewBox="0 0 24 24" fill="none" stroke="#6E6B66" strokeWidth={1.8}>
                  {nav.icon === 'search' && (
                    <>
                      <circle cx={11} cy={11} r={7} />
                      <path d="M20 20L16.5 16.5" strokeLinecap="round" />
                    </>
                  )}
                  {nav.icon === 'folder' && (
                    <path d="M3 6.5A2 2 0 0 1 5 4.5H9.5L11.5 7H19A2 2 0 0 1 21 9V17.5A2 2 0 0 1 19 19.5H5A2 2 0 0 1 3 17.5V6.5Z" />
                  )}
                  {nav.icon === 'grid' && (
                    <>
                      <rect x={4} y={4} width={7} height={7} rx={1.5} />
                      <rect x={13} y={4} width={7} height={7} rx={1.5} />
                      <rect x={4} y={13} width={7} height={7} rx={1.5} />
                      <rect x={13} y={13} width={7} height={7} rx={1.5} />
                    </>
                  )}
                </svg>
                <span>{nav.label}</span>
              </div>
            ))}

            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0 10px',
                marginTop: 28,
                marginBottom: 12,
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 11,
                  fontWeight: 700,
                  letterSpacing: '0.09em',
                  color: '#8A8892',
                }}
              >
                CHATS
              </span>
              <svg width={15} height={15} viewBox="0 0 24 24" fill="none" stroke="#8A8892" strokeWidth={1.8}>
                <circle cx={11} cy={11} r={7} />
                <path d="M20 20L16.5 16.5" strokeLinecap="round" />
              </svg>
            </div>

            <div
              style={{
                background: '#28243A',
                borderRadius: 11,
                padding: '12px 14px',
                fontFamily: FONTS.sans,
                fontSize: 15,
                fontWeight: 600,
                color: '#F4F2EE',
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                marginBottom: 6,
              }}
            >
              <svg width={16} height={16} viewBox="0 0 24 24" fill="none" stroke="#5C5A63" strokeWidth={1.8}>
                <path d="M4 5H20V16H8L4 20V5Z" strokeLinejoin="round" />
              </svg>
              <span>Launch Video Draft</span>
            </div>

            {['Asset Exports', 'Storyboard Notes'].map((chat) => (
              <div
                key={chat}
                style={{
                  padding: '10px 14px',
                  fontFamily: FONTS.sans,
                  fontSize: 15,
                  fontWeight: 500,
                  color: '#8D899E',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                }}
              >
                <svg width={15} height={15} viewBox="0 0 24 24" fill="none" stroke="#9B9890" strokeWidth={1.7}>
                  <path d="M4 5H20V16H8L4 20V5Z" strokeLinejoin="round" />
                </svg>
                <span>{chat}</span>
              </div>
            ))}
          </div>

          <div
            style={{
              borderTop: '1px solid rgba(196, 179, 250, 0.14)',
              paddingTop: 18,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              color: '#9B96B0',
              fontFamily: FONTS.sans,
              fontSize: 14,
              fontWeight: 500,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 9 }}>
              <span
                style={{
                  width: 20,
                  height: 20,
                  borderRadius: '50%',
                  border: '1.5px solid #9B9890',
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 12,
                }}
              >
                ?
              </span>
              <span>Help &amp; settings</span>
            </div>
            <svg width={17} height={17} viewBox="0 0 24 24" fill="none" stroke="#8A8892" strokeWidth={1.8}>
              <path d="M4 8H20M4 16H20" strokeLinecap="round" />
              <circle cx={9} cy={8} r={2.2} fill="#1B1826" />
              <circle cx={15} cy={16} r={2.2} fill="#1B1826" />
            </svg>
          </div>
        </div>

        {/* Main Chat Workspace Area */}
        <div
          style={{
            flex: 1,
            height: '100%',
            background: '#161420',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            padding: '28px 88px 36px',
            boxSizing: 'border-box',
          }}
        >
          {/* Top Header */}
          <div
            style={{
              display: 'flex',
              alignItems: 'flex-start',
              justifyContent: 'space-between',
              paddingBottom: 18,
              borderBottom: '1px solid rgba(196, 179, 250, 0.14)',
            }}
          >
            <div>
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 12,
                  fontWeight: 700,
                  letterSpacing: '0.1em',
                  color: '#8A8892',
                  marginBottom: 4,
                }}
              >
                CHAT WORKSPACE
              </div>
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 26,
                  fontWeight: 600,
                  color: '#F4F2EE',
                  letterSpacing: '-0.02em',
                }}
              >
                Launch Video Draft · Claude Sonnet <span style={{ color: '#8A8892', fontSize: 18 }}>▾</span>
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: 18, paddingTop: 10 }}>
              <svg width={20} height={20} viewBox="0 0 24 24" fill="none" stroke="#8A8892" strokeWidth={1.8}>
                <path d="M12 15V3M12 3L8 7M12 3L16 7" strokeLinecap="round" strokeLinejoin="round" />
                <path d="M4 14V19A2 2 0 0 0 6 21H18A2 2 0 0 0 20 19V14" strokeLinecap="round" />
              </svg>
              <span style={{ color: '#8A8892', fontSize: 20, letterSpacing: 2 }}>•••</span>
            </div>
          </div>

          {/* Center Conversation Column */}
          <div
            style={{
              width: '100%',
              maxWidth: 980,
              margin: '0 auto',
              display: 'flex',
              flexDirection: 'column',
              gap: 26,
            }}
          >
            {/* User Prompt Pill */}
            <div
              style={{
                alignSelf: 'flex-end',
                width: 760,
                background: '#252136',
                border: '1px solid rgba(196, 179, 250, 0.22)',
                borderRadius: 16,
                padding: '20px 24px',
                transform: `translateY(${(1 - userMsgIn) * 18}px)`,
                opacity: userMsgIn,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 28,
                  fontWeight: 500,
                  color: '#F4F2EE',
                  lineHeight: 1.34,
                  marginBottom: 14,
                }}
              >
                Claude, turn my Launch_Design.fig into an animated launch video.
              </div>

              <div
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 10,
                  background: '#191625',
                  border: '1px solid rgba(196, 179, 250, 0.24)',
                  borderRadius: 10,
                  padding: '8px 14px',
                }}
              >
                <AppLogo name="figma" size={24} />
                <span style={{ fontFamily: FONTS.sans, fontSize: 20, fontWeight: 600, color: '#1E1D1A' }}>
                  Launch_Design.fig
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 12,
                    color: '#8A8892',
                    paddingLeft: 8,
                    borderLeft: '1px solid rgba(196, 179, 250, 0.24)',
                  }}
                >
                  FIGMA · 4.2 MB
                </span>
              </div>
            </div>

            {/* Claude Response + Embedded Visible AI SLOP Preview Box */}
            <div
              style={{
                width: '100%',
                transform: `translateY(${(1 - claudeReplyIn) * 18}px)`,
                opacity: claudeReplyIn,
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 12 }}>
                <AppLogo name="claude" size={28} />
                <span style={{ fontFamily: FONTS.sans, fontSize: 20, fontWeight: 600, color: '#1E1D1A' }}>
                  Claude
                </span>
              </div>

              <div
                style={{
                  fontFamily: FONTS.sans,
                  fontSize: 26,
                  fontWeight: 500,
                  color: '#DFDCE8',
                  lineHeight: 1.4,
                  marginBottom: 18,
                }}
              >
                Here&apos;s the generated video draft from your Figma frames:
              </div>

              {/* Embedded AI SLOP result: the generated "launch video" (generic template, broken layout, wrong brand) */}
              <SlopResultCard local={local} pop={slopPreviewPop} playP={playP} />
            </div>
          </div>

          {/* Bottom Prompt Bar */}
          <div
            style={{
              width: '100%',
              maxWidth: 980,
              margin: '0 auto',
              background: '#221E31',
              border: '1px solid rgba(196, 179, 250, 0.22)',
              borderRadius: 20,
              padding: '16px 22px 14px',
              boxShadow: '0 8px 28px -10px rgba(20, 20, 20, 0.08)',
              display: 'flex',
              flexDirection: 'column',
              gap: 12,
            }}
          >
            <div style={{ fontFamily: FONTS.sans, fontSize: 17, color: '#9C9990' }}>Reply to Claude...</div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 18, color: '#6E6B66' }}>
                <span style={{ fontSize: 24, lineHeight: 1 }}>+</span>
                <svg width={18} height={18} viewBox="0 0 24 24" fill="none" stroke="#6E6B66" strokeWidth={1.8}>
                  <path d="M4 8H20M4 16H20" strokeLinecap="round" />
                  <circle cx={9} cy={8} r={2.2} fill="#221E31" />
                  <circle cx={15} cy={16} r={2.2} fill="#221E31" />
                </svg>
              </div>
              <div
                style={{
                  width: 38,
                  height: 38,
                  borderRadius: 11,
                  background: COLORS.claudeAccent,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <svg width={18} height={18} viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth={2.4}>
                  <path d="M12 19V5M12 5L6 11M12 5L18 11" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              </div>
            </div>
          </div>
        </div>
      </AbsoluteFill>

      <InteractiveCursor x={cur.x} y={cur.y} tiltDeg={curA.tiltDeg} scale={playPress.scale} clickProgress={clickRipple} pillBg={COLORS.danger} size={34} opacity={cursorOpacity} />
      {toDark > 0 && <AbsoluteFill style={{ background: '#0B0506', opacity: toDark }} />}
    </AbsoluteFill>
  );
};

export const V05StaticAndClaudeDeadEnd: React.FC = () => {
  const frame = useCurrentFrame();
  if (frame < F06A_END) {
    return <NarrationStaticSubBeat frame={frame} />;
  }
  const w = frame - F06A_END;
  return (
    <AbsoluteFill style={{ background: '#13111B' }}>
      <WhipIn frame={w} frames={9}>
        <ClaudeAiSlopSubBeat frame={75 + w * F06B_RATE} />
      </WhipIn>
    </AbsoluteFill>
  );
};
