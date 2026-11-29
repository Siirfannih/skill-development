// room.tsx (r8): whiteboard, piggy bank, kitchen counter. Same object recipe as objects.tsx:
// origin bottom-centre, base → ONE flat shade (right/bottom) → ONE highlight (lit upper-left edge) → thin details.
// Each component exports a slot helper (scene px) so hands and pointers can be aimed at it (aim.ts).
import React from "react";
import { useTheme, type ClothName } from "./theme";
import { rrect, capsule } from "./geom";

const LW = 2.6;

// ---------------------------------------------------------------- whiteboard
type BoardGeo = { x: number; y: number; size?: number; tall?: number };
/** Writing area of a Whiteboard in scene px + `at(u, v)`: u 0..1 left→right, v 0..1 bottom→top (chart coordinates).
 *  `point(points, i)` = scene px of chart point i drawn by <Whiteboard points> (aim pointAt here). */
export const whiteboardSlot = ({ x, y, size = 760, tall }: BoardGeo) => {
  const W = size, H = tall ?? size * 0.66, f = Math.max(14, W * 0.026), tray = f * 1.3;
  const x0 = x - W / 2 + f, y0 = y - tray - H + f, w = W - 2 * f, h = H - 2 * f;
  const at = (u: number, v: number) => ({ x: x0 + u * w, y: y0 + (1 - v) * h });
  const point = (points: number[], i: number) => at(0.08 + (0.84 * i) / Math.max(1, points.length - 1), 0.12 + points[i] * 0.74);
  return { x0, y0, w, h, at, point };
};

/** Wall whiteboard. size = outer width, tall = outer height (default 0.66 × width). Origin = bottom-centre of the pen tray.
 *  `points` (0..1 values) draws a marker line chart that fills the writing area; its last point is the hero dot.
 *  Find any spot on the board with whiteboardSlot({...same x/y/size/tall}).at(u, v) — e.g. to pointAt() it.
 *  `children` are drawn over the writing area in scene px. The writing area is tagged as the frame's focus for the check. */
export const Whiteboard: React.FC<BoardGeo & { points?: number[]; hero?: number; color?: ClothName; children?: React.ReactNode }> = ({ x, y, size = 760, tall, points, hero, color = "sky", children }) => {
  const t = useTheme(), fr = t.cloth[color], s = whiteboardSlot({ x, y, size, tall });
  const W = size, H = tall ?? size * 0.66, f = Math.max(14, W * 0.026), tray = f * 1.3;
  const top = y - tray - H;
  const pts = points?.map((_, i) => s.point(points, i));
  const mark = Math.max(6, W * 0.011);
  return (
    <g>
      {/* frame + one shade on the right/bottom */}
      <path d={rrect(x - W / 2, top, W, H, 12)} fill={fr.base} />
      <rect x={x + W / 2 - f} y={top + 8} width={f} height={H - 8} rx={6} fill={fr.shade} />
      {/* writing surface + one flat shade band on the right, one glint */}
      <rect x={s.x0} y={s.y0} width={s.w} height={s.h} fill={t.white} data-vox-focus="board" />
      <path d={`M ${s.x0 + s.w * 0.86} ${s.y0} L ${s.x0 + s.w} ${s.y0} L ${s.x0 + s.w} ${s.y0 + s.h} L ${s.x0 + s.w * 0.7} ${s.y0 + s.h} Z`} fill={t.cloth.cream.base} />
      <path d={`M ${s.x0 + 24} ${s.y0 + 22} L ${s.x0 + 24 + s.w * 0.12} ${s.y0 + 22}`} stroke={t.cloth.cream.shade} strokeWidth={mark * 0.8} strokeLinecap="round" />
      {pts ? (
        <g>
          {/* axes in ink, area in a tint, line in the brand dark green, hero dot in burnt */}
          <path d={`M ${s.at(0.05, 0.96).x} ${s.at(0.05, 0.96).y} L ${s.at(0.05, 0.06).x} ${s.at(0.05, 0.06).y} L ${s.at(0.96, 0.06).x} ${s.at(0.96, 0.06).y}`} stroke={t.ink} strokeWidth={mark * 0.7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          <path d={`M ${pts.map((p) => `${p.x} ${p.y}`).join(" L ")} L ${pts[pts.length - 1].x} ${s.at(0, 0.08).y} L ${pts[0].x} ${s.at(0, 0.08).y} Z`} fill={t.tint.green} />
          <path d={`M ${pts.map((p) => `${p.x} ${p.y}`).join(" L ")}`} stroke={t.accent.forest} strokeWidth={mark * 1.4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          <circle cx={pts[hero ?? pts.length - 1].x} cy={pts[hero ?? pts.length - 1].y} r={mark * 2.4} fill={t.accent.burnt} />
        </g>
      ) : null}
      {children}
      {/* pen tray + one marker */}
      <path d={rrect(x - W * 0.32, y - tray, W * 0.64, tray, 6)} fill={fr.base} />
      <rect x={x - W * 0.32} y={y - tray * 0.4} width={W * 0.64} height={tray * 0.4} rx={4} fill={fr.shade} />
      <path d={capsule(x - W * 0.2, y - tray - 6, x - W * 0.08, y - tray - 6, 12)} fill={t.accent.blue} />
      <path d={`M ${x - W / 2 + 12} ${top + 14} L ${x - W / 2 + 12} ${top + H * 0.45}`} stroke={fr.light} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
};

// ---------------------------------------------------------------- piggy bank
/** Coin slot on top of a PiggyBank (scene px): aim placeInto() here. */
export const piggySlot = ({ x, y, size = 220, facing = 1 }: { x: number; y: number; size?: number; facing?: 1 | -1 }) =>
  ({ x: x - facing * size * 0.03, y: y - size * 0.873 });

/** Piggy bank, side view (snout toward `facing`). size = body length. Origin = bottom-centre (feet on the surface).
 *  Hero-prop size: ≈ 0.18–0.22 × figure height, i.e. about a head-and-a-half wide next to the person who feeds it. */
export const PiggyBank: React.FC<{ x: number; y: number; size?: number; color?: ClothName; facing?: 1 | -1 }> = ({ x, y, size = 220, color = "pink", facing = 1 }) => {
  const t = useTheme(), c = t.cloth[color], k = size / 300;
  return (
    <g transform={`translate(${x} ${y}) scale(${facing * k} ${k})`} data-vox-focus="piggy">
      {/* far legs (shade), body, near legs */}
      <path d={rrect(-96, -50, 40, 50, 12)} fill={c.shade} /><path d={rrect(58, -50, 40, 50, 12)} fill={c.shade} />
      <path d="M -150 -150 C -150 -232 -70 -268 10 -268 C 100 -268 152 -214 152 -146 C 152 -84 104 -44 30 -44 L -50 -44 C -112 -44 -150 -86 -150 -150 Z" fill={c.base} />
      {/* one flat shade: lower right belly */}
      <path d="M 152 -146 C 152 -84 104 -44 30 -44 L -50 -44 C -100 -44 -134 -70 -146 -110 C -90 -80 40 -76 110 -120 C 134 -136 146 -150 152 -170 Z" fill={c.shade} />
      <path d={rrect(-70, -56, 40, 56, 12)} fill={c.base} /><path d={rrect(84, -56, 40, 56, 12)} fill={c.base} />
      {/* snout + nostrils, ear, eye, tail */}
      <path d={rrect(136, -196, 46, 76, 18)} fill={c.shade} />
      <circle cx={164} cy={-170} r={5} fill={t.ink} /><circle cx={164} cy={-146} r={5} fill={t.ink} />
      <path d="M 56 -248 L 92 -300 L 112 -236 Z" fill={c.shade} />
      <circle cx={96} cy={-196} r={8} fill={t.ink} />
      <path d="M -150 -168 Q -196 -174 -186 -214 Q -176 -232 -164 -214" stroke={c.shade} strokeWidth={10} fill="none" strokeLinecap="round" />
      {/* coin slot on the back (piggySlot) + highlight on the lit back */}
      <path d={capsule(-42, -262, 24, -262, 12)} fill={t.ink} />
      <path d="M -116 -214 Q -86 -246 -50 -252" stroke={c.light} strokeWidth={10} fill="none" strokeLinecap="round" />
    </g>
  );
};

// ---------------------------------------------------------------- kitchen counter
/** Kitchen counter for a STANDING person, front view: stone top, drawer row, two cabinet doors with bar handles, toe kick.
 *  size = width, tall = top-surface height above the floor (from standingBehind(...).tall, ≈ 0.47 × figure height).
 *  Origin = bottom-centre. Use it for home scenes; Counter = warung etalase, DeskFront = a seated desk. */
export const KitchenCounter: React.FC<{ x: number; y: number; size?: number; tall: number; color?: ClothName; top?: ClothName; shelf?: boolean }> = ({ x, y, size = 900, tall, color = "sky", top = "cream", shelf = true }) => {
  const t = useTheme(), c = t.cloth[color], st = t.cloth[top];
  const W = size, slab = Math.max(26, tall * 0.06), kick = Math.max(26, tall * 0.07), drawer = tall * 0.2;
  // shelf (default): an open shelf under the drawers with jars and a pot = reads "kitchen", and keeps a big cabinet
  // face from becoming a dead single-colour band in a 9:16 frame (kosong.py)
  const shelfH = shelf ? tall * 0.3 : 0;
  const bodyTop = -tall + slab, doorTop = bodyTop + drawer + 10 + shelfH, doorH = -kick - 10 - doorTop, dw = (W - 60) / 2;
  const sy = bodyTop + drawer + 6, jarCol = [t.accent.yellow, t.accent.burnt, t.accent.green];
  return (
    <g transform={`translate(${x} ${y})`}>
      {/* toe kick (recessed, shade) */}
      <rect x={-W / 2 + 30} y={-kick} width={W - 60} height={kick} fill={c.shade} />
      {/* carcass + one shade strip on the right */}
      <path d={rrect(-W / 2 + 10, bodyTop, W - 20, -kick - bodyTop, 6)} fill={c.base} />
      <rect x={W / 2 - 10 - W * 0.05} y={bodyTop} width={W * 0.05} height={-kick - bodyTop} fill={c.shade} />
      {shelf ? (
        <g>
          <rect x={-W / 2 + 30} y={sy} width={W - 60} height={shelfH} fill={c.shade} />
          <rect x={-W / 2 + 30} y={sy + shelfH - 14} width={W - 60} height={14} fill={c.base} />
          {[-0.36, -0.2, -0.05].map((u, i) => {
            const jx = u * W, jw = W * 0.09, jh = shelfH * (0.62 - i * 0.08);
            return <g key={i}>
              <path d={rrect(jx - jw / 2, sy + shelfH - 14 - jh, jw, jh, 10)} fill={t.cloth.cream.base} />
              <path d={rrect(jx - jw * 0.4, sy + shelfH - 14 - jh * 0.62, jw * 0.8, jh * 0.5, 6)} fill={jarCol[i]} />
              <path d={rrect(jx - jw * 0.55, sy + shelfH - 14 - jh - 14, jw * 1.1, 18, 6)} fill={t.accent.burnt} />
            </g>;
          })}
          {/* pot: body, one shade, two handles */}
          <path d={rrect(W * 0.12, sy + shelfH - 14 - shelfH * 0.5, W * 0.24, shelfH * 0.5, 14)} fill={t.cloth.orange.base} />
          <rect x={W * 0.3} y={sy + shelfH - 14 - shelfH * 0.5} width={W * 0.06} height={shelfH * 0.5} rx={6} fill={t.cloth.orange.shade} />
          <path d={capsule(W * 0.1, sy + shelfH * 0.55, W * 0.38, sy + shelfH * 0.55, 10)} fill={t.ink} />
          <path d={rrect(W * 0.19, sy + shelfH - 14 - shelfH * 0.5 - 12, W * 0.1, 14, 6)} fill={t.ink} />
        </g>
      ) : null}
      {/* drawer row + doors: thin seams in the material's line tone, bar handles in ink */}
      <path d={`M ${-W / 2 + 30} ${bodyTop + drawer} L ${W / 2 - 30} ${bodyTop + drawer} M 0 ${bodyTop + 14} L 0 ${bodyTop + drawer} M 0 ${doorTop} L 0 ${-kick - 10}`} stroke={c.line} strokeWidth={LW * 1.4} strokeLinecap="round" />
      {[-1, 1].map((sgn) => (
        <g key={sgn}>
          <path d={capsule(sgn * dw * 0.5 - 44, bodyTop + drawer * 0.5, sgn * dw * 0.5 + 44, bodyTop + drawer * 0.5, 12)} fill={t.ink} />
          <path d={capsule(sgn * 26, doorTop + 30, sgn * 26, doorTop + 30 + Math.min(110, doorH * 0.35), 12)} fill={t.ink} />
          <path d={rrect(sgn > 0 ? 14 : -dw - 14 + 14, doorTop, dw - 14, doorH, 6)} fill="none" stroke={c.line} strokeWidth={LW} />
        </g>
      ))}
      {/* stone top: wider than the carcass, one shade band, one highlight */}
      <path d={rrect(-W / 2 - 14, -tall, W + 28, slab, 8)} fill={st.base} />
      <rect x={-W / 2 - 14} y={-tall + slab * 0.6} width={W + 28} height={slab * 0.4} rx={4} fill={st.shade} />
      <path d={`M ${-W / 2} ${-tall + 6} L ${W / 2 - 40} ${-tall + 6}`} stroke={t.white} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

/** r9: fraction pie for a board or a card. (x, y) = CENTRE (it lives on a surface, not on the ground). r = radius px,
 *  `filled` of `parts` wedges in the accent colour, the rest in its pale tint, ink dividers (inner detail lines). */
export const Pie: React.FC<{ x: number; y: number; r?: number; parts: number; filled: number; color?: "orange" | "yellow" | "pink" | "green" | "blue" | "burnt" }> = ({ x, y, r = 100, parts, filled, color = "orange" }) => {
  const t = useTheme();
  const at = (i: number) => { const a = (i / parts) * 2 * Math.PI - Math.PI / 2; return [x + r * Math.cos(a), y + r * Math.sin(a)]; };
  const wedge = (i: number) => { const [ax, ay] = at(i), [bx, by] = at(i + 1); return `M ${x} ${y} L ${ax} ${ay} A ${r} ${r} 0 ${parts === 1 ? 1 : 0} 1 ${bx} ${by} Z`; };
  return (
    <g>
      <circle cx={x} cy={y} r={r} fill={t.tint[color]} />
      {Array.from({ length: filled }, (_, i) => <path key={i} d={parts === 1 ? `M ${x - r} ${y} A ${r} ${r} 0 1 1 ${x + r} ${y} A ${r} ${r} 0 1 1 ${x - r} ${y} Z` : wedge(i)} fill={t.accent[color]} />)}
      {parts > 1 ? Array.from({ length: parts }, (_, i) => { const [ax, ay] = at(i); return <path key={"l" + i} d={`M ${x} ${y} L ${ax} ${ay}`} stroke={t.ink} strokeWidth={3} strokeLinecap="round" />; }) : null}
      <path d={`M ${x - r * 0.7} ${y - r * 0.38} A ${r * 0.8} ${r * 0.8} 0 0 1 ${x - r * 0.38} ${y - r * 0.7}`} stroke={t.white} strokeWidth={Math.max(4, r * 0.06)} fill="none" strokeLinecap="round" />
    </g>
  );
};
