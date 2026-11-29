// scene.tsx: backdrops, architecture, light, and layout helpers (r7). Same object recipe as objects.tsx:
// origin bottom-centre, base → ONE flat shade (right/bottom) → ONE highlight (lit upper-left edge) → thin details.
// Frames, sills, counters are FILLED material shapes (theme scene roles), never ink outlines.
import React from "react";
import { useTheme, useScene, type SceneMode, type ClothName } from "./theme";
import { rrect, capsule, safeId } from "./geom";
import { Character, RIG, handPositions, seatedHipY, seatHeightFor, type CharacterProps } from "./Character";
import type { Pose } from "./poses";

const LW = 2.6;

// ---------------------------------------------------------------- composition (9:16)
/** Vertical 1080×1920 frame zones (px). See SKILL.md §11. */
export const FRAME_9x16 = {
  w: 1080, h: 1920,
  textBottom: 380,            // 0–380: calm field kept for a caption/title (wall or sky, no story element needed)
  focus: [620, 1300] as const, // face + hands + hero prop live here
  ground: [1400, 1700] as const, // floor/ground line between these
};

// ---------------------------------------------------------------- backdrops
/** Full-frame backdrop: wall (indoor) or sky (outdoor) down to `ground`, floor/street below.
 *  indoor adds a skirting strip in the trim material; outdoor adds a far kerb band. */
export const Backdrop: React.FC<{ width: number; height: number; ground: number; mode?: SceneMode; outdoor?: boolean }> = ({ width, height, ground, mode = "day", outdoor }) => {
  const S = useScene()[mode];
  return (
    <g>
      <rect width={width} height={ground} fill={outdoor ? S.sky : S.wall} />
      <rect y={ground} width={width} height={height - ground} fill={S.floor} />
      {outdoor
        ? <rect y={ground} width={width} height={18} fill={S.floorShade} />
        : <g><rect y={ground - 34} width={width} height={34} fill={S.trim.base} /><rect y={ground - 10} width={width} height={10} fill={S.trim.shade} /></g>}
    </g>
  );
};

/** Flat pool of light on a wall: two solid concentric steps (scene glow roles). Centre (x, y). */
export const LightPool: React.FC<{ x: number; y: number; rx: number; ry?: number; mode?: SceneMode }> = ({ x, y, rx, ry, mode = "night" }) => {
  const S = useScene()[mode], r2 = ry ?? rx;
  return (
    <g>
      <ellipse cx={x} cy={y} rx={rx} ry={r2} fill={S.glow[0]} />
      <ellipse cx={x} cy={y} rx={rx * 0.64} ry={r2 * 0.64} fill={S.glow[1]} />
    </g>
  );
};

/** Sun: disc + one shade crescent + highlight arc; halo = two solid glow steps of the day sky; optional short rays. size = disc diameter. Centre (x, y). */
export const Sun: React.FC<{ x: number; y: number; size?: number; rays?: boolean; halo?: boolean }> = ({ x, y, size = 200, rays, halo = true }) => {
  const sc = useScene(), sun = sc.sun, S = sc.day, r = size / 2;
  return (
    <g transform={`translate(${x} ${y})`}>
      {halo ? <><circle r={r * 1.9} fill={S.glow[0]} /><circle r={r * 1.42} fill={S.glow[1]} /></> : null}
      {rays ? Array.from({ length: 12 }, (_, i) => (
        <g key={i} transform={`rotate(${i * 30 + 15})`}><path d={capsule(0, -r * 1.18, 0, -r * 1.42, r * 0.12)} fill={sun.base} /></g>
      )) : null}
      <circle r={r} fill={sun.base} />
      <path d={`M ${r * 0.94} ${-r * 0.34} A ${r} ${r} 0 0 1 ${-r * 0.34} ${r * 0.94} A ${r * 1.15} ${r * 1.15} 0 0 0 ${r * 0.94} ${-r * 0.34} Z`} fill={sun.shade} />
      <path d={`M ${-r * 0.62} ${-r * 0.2} A ${r * 0.66} ${r * 0.66} 0 0 1 ${-r * 0.2} ${-r * 0.62}`} stroke={sun.light} strokeWidth={r * 0.1} fill="none" strokeLinecap="round" />
    </g>
  );
};

/** Crescent moon (a real crescent path, not a disc covered by a sky-coloured disc). size = diameter. Centre (x, y). */
export const Moon: React.FC<{ x: number; y: number; size?: number; rotate?: number }> = ({ x, y, size = 90, rotate = -20 }) => {
  const m = useScene().moon, r = size / 2;
  // outer circle r at 0, cut by a circle r at (0.5r, -0.15r); intersections (-0.027, -1.0) and (0.527, 0.849).
  const d = `M ${-0.027 * r} ${-r} A ${r} ${r} 0 1 0 ${0.527 * r} ${0.849 * r} A ${r} ${r} 0 0 1 ${-0.027 * r} ${-r} Z`;
  return <g transform={`translate(${x} ${y}) rotate(${rotate})`}><path d={d} fill={m.base} /></g>;
};

/** Wall window. size = outer width (height = 1.3 × width unless `tall`). Origin = bottom-centre of the sill.
 *  Frame and mullions are filled trim material with one flat shade; panes show the sky of `mode`;
 *  `children` (Moon, Sun, stars, rooftops) are drawn inside the panes, in window-local px (origin = bottom-centre of the glass). */
export const Window: React.FC<{ x: number; y: number; size?: number; tall?: number; mode?: SceneMode; panes?: 1 | 2 | 4; stars?: boolean; dawn?: boolean; children?: React.ReactNode }> = ({ x, y, size = 360, tall, mode = "day", panes = 4, stars, dawn, children }) => {
  const sc = useScene(), S = sc[mode], tr = S.trim, id = safeId(React.useId());
  const W = size, H = tall ?? size * 1.3, f = Math.max(16, W * 0.07), sill = f * 1.1;
  const gx = -W / 2 + f, gy = -sill - H + f, gw = W - 2 * f, gh = H - 2 * f;
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={rrect(-W / 2, -sill - H, W, H, 10)} fill={tr.base} />
      <clipPath id={id}><rect x={gx} y={gy} width={gw} height={gh} /></clipPath>
      <rect x={gx} y={gy} width={gw} height={gh} fill={S.sky} />
      <g clipPath={`url(#${id})`}>
        {/* dawn (r8): morning/evening = two solid warm steps low in the sky (theme horizon roles), drawn behind the sun */}
        {dawn ? (() => { const hz = S.horizon ?? sc.day.horizon ?? [S.glow[0], S.glow[1]]; return <g><rect x={gx} y={gy + gh * 0.58} width={gw} height={gh * 0.42} fill={hz[0]} /><rect x={gx} y={gy + gh * 0.8} width={gw} height={gh * 0.2} fill={hz[1]} /></g>; })() : null}
        <g transform={`translate(0 ${-sill - f})`}>
          {stars ? [[-0.3, -0.8], [0.28, -0.62], [-0.12, -0.36], [0.34, -0.22], [-0.36, -0.14]].map(([a, b], i) => (
            <circle key={i} cx={a * gw} cy={b * gh} r={Math.max(3, W * 0.011)} fill={sc.star} />)) : null}
          {children}
        </g>
        {/* inner shade of the frame: right jamb + under the head, falls on the glass */}
        <rect x={gx + gw - f * 0.5} y={gy} width={f * 0.5} height={gh} fill={S.wallShade} />
        <rect x={gx} y={gy} width={gw} height={f * 0.45} fill={S.wallShade} />
      </g>
      {panes >= 2 ? <rect x={-f * 0.35} y={gy} width={f * 0.7} height={gh} fill={tr.base} /> : null}
      {panes === 4 ? <rect x={gx} y={gy + gh * 0.48} width={gw} height={f * 0.7} fill={tr.base} /> : null}
      {/* sill: wider, one shade band, one highlight */}
      <path d={rrect(-W / 2 - f * 0.6, -sill, W + f * 1.2, sill, 6)} fill={tr.base} />
      <rect x={-W / 2 - f * 0.6} y={-sill * 0.4} width={W + f * 1.2} height={sill * 0.4} rx={4} fill={tr.shade} />
      <path d={`M ${-W / 2 + 10} ${-sill - H + 8} L ${-W / 2 + 10} ${-sill - H * 0.55}`} stroke={tr.light} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
};

/** Wall clock. size = diameter, origin = bottom-centre. time = hours (e.g. 23.25 = quarter past eleven): story props must say something. */
export const WallClock: React.FC<{ x: number; y: number; size?: number; time?: number; color?: ClothName }> = ({ x, y, size = 160, time = 10.1, color = "burnt" }) => {
  const t = useTheme(), c = t.cloth[color], r = size / 2;
  const hA = ((time % 12) / 12) * 360, mA = ((time % 1) * 360);
  const hand = (a: number, len: number, w: number) => <g transform={`rotate(${a})`}><path d={capsule(0, r * 0.08, 0, -len, w)} fill={t.ink} /></g>;
  return (
    <g transform={`translate(${x} ${y - r})`}>
      <circle r={r} fill={c.base} />
      <path d={`M ${r * 0.94} ${-r * 0.34} A ${r} ${r} 0 0 1 ${-r * 0.34} ${r * 0.94} A ${r * 1.2} ${r * 1.2} 0 0 0 ${r * 0.94} ${-r * 0.34} Z`} fill={c.shade} />
      <circle r={r * 0.8} fill={t.white} />
      {[0, 90, 180, 270].map((a) => <g key={a} transform={`rotate(${a})`}><path d={capsule(0, -r * 0.66, 0, -r * 0.56, r * 0.06)} fill={t.ink} /></g>)}
      {hand(hA, r * 0.38, r * 0.085)}
      {hand(mA, r * 0.6, r * 0.06)}
      <circle r={r * 0.07} fill={c.base} />
      <path d={`M ${-r * 0.72} ${-r * 0.5} A ${r * 0.88} ${r * 0.88} 0 0 1 ${-r * 0.3} ${-r * 0.83}`} stroke={c.light} strokeWidth={r * 0.07} fill="none" strokeLinecap="round" />
    </g>
  );
};

/** Interior door with frame. size = door height (frame adds ≈ 6 %). Origin = bottom-centre. */
export const Door: React.FC<{ x: number; y: number; size?: number; color?: ClothName; mode?: SceneMode }> = ({ x, y, size = 900, color = "burnt", mode = "day" }) => {
  const t = useTheme(), S = useScene()[mode], c = t.cloth[color], tr = S.trim;
  const H = size, W = size * 0.44, f = size * 0.04;
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={rrect(-W / 2 - f, -H - f, W + 2 * f, H + f, 8)} fill={tr.base} />
      <rect x={W / 2} y={-H - f} width={f} height={H + f} fill={tr.shade} />
      <path d={rrect(-W / 2, -H, W, H, 4)} fill={c.base} />
      <rect x={W / 2 - W * 0.12} y={-H} width={W * 0.12} height={H} fill={c.shade} />
      {[0.08, 0.52].map((k) => <path key={k} d={rrect(-W * 0.36, -H + H * k, W * 0.62, H * 0.38, 6)} fill="none" stroke={c.line} strokeWidth={LW * 1.4} />)}
      <circle cx={W * 0.32} cy={-H * 0.47} r={W * 0.045} fill={t.accent.yellow} />
      <path d={`M ${-W / 2 + 10} ${-H + 14} L ${-W / 2 + 10} ${-H * 0.6}`} stroke={c.light} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
};

// ---------------------------------------------------------------- furniture for people seen from the front
/** Desk seen from the front with a modesty panel: hides a seated front-view figure below the desk top.
 *  size = width, tall = surface height above the floor (px; get it from seatedFront). Origin = bottom-centre. */
export const DeskFront: React.FC<{ x: number; y: number; size?: number; tall: number; color?: ClothName }> = ({ x, y, size = 820, tall, color = "sand" }) => {
  const t = useTheme(), c = t.cloth[color];
  const W = size, top = Math.max(26, tall * 0.07), leg = Math.max(24, W * 0.035);
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect x={-W / 2 + 26} y={-tall} width={leg} height={tall} rx={6} fill={c.shade} />
      <rect x={W / 2 - 26 - leg} y={-tall} width={leg} height={tall} rx={6} fill={c.shade} />
      <path d={rrect(-W / 2 + 26, -tall + top, W - 52, tall * 0.62, 8)} fill={c.base} />
      <rect x={W / 2 - 26 - W * 0.07} y={-tall + top} width={W * 0.07} height={tall * 0.62} fill={c.shade} />
      <path d={`M ${-W * 0.18} ${-tall + top + tall * 0.2} L ${W * 0.18} ${-tall + top + tall * 0.2}`} stroke={c.line} strokeWidth={LW * 1.5} strokeLinecap="round" />
      <path d={rrect(-W * 0.06, -tall + top + tall * 0.08, W * 0.12, 12, 6)} fill={c.line} />
      <path d={rrect(-W / 2, -tall, W, top, 10)} fill={c.base} />
      <rect x={-W / 2} y={-tall + top * 0.62} width={W} height={top * 0.38} rx={5} fill={c.shade} />
      <path d={`M ${-W / 2 + 14} ${-tall + 6} L ${W / 2 - 40} ${-tall + 6}`} stroke={c.light} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

/** Warung counter / etalase seen from the front: wooden top, glass case with goods (jars + packets), plank base.
 *  size = width, tall = top surface height above the floor (px). Origin = bottom-centre. */
export const Counter: React.FC<{ x: number; y: number; size?: number; tall: number; color?: ClothName; goods?: boolean }> = ({ x, y, size = 900, tall, color = "burnt", goods = true }) => {
  const t = useTheme(), c = t.cloth[color], glass = t.cloth.sky, wood = t.cloth.sand;
  const W = size, top = Math.max(24, tall * 0.06), caseH = tall * 0.46, base = tall - top - caseH;
  const jars = 5, jw = (W - 120) / jars;
  const goodsCol = [t.accent.orange, t.accent.green, t.accent.pink, t.accent.yellow, t.accent.burnt];
  return (
    <g transform={`translate(${x} ${y})`}>
      {/* plank base + one shade on the right */}
      <path d={rrect(-W / 2 + 10, -base, W - 20, base, 6)} fill={c.base} />
      <rect x={W / 2 - 10 - W * 0.08} y={-base} width={W * 0.08} height={base} fill={c.shade} />
      {Array.from({ length: 5 }, (_, i) => -W / 2 + 10 + ((W - 20) / 6) * (i + 1)).map((px) => <path key={px} d={`M ${px} ${-base + 12} L ${px} -12`} stroke={c.line} strokeWidth={LW * 1.3} strokeLinecap="round" />)}
      {/* glass case: tinted pane, two shelves of goods, one diagonal glint */}
      <path d={rrect(-W / 2 + 18, -base - caseH, W - 36, caseH, 6)} fill={wood.base} />
      <path d={rrect(-W / 2 + 34, -base - caseH + 14, W - 68, caseH - 28, 4)} fill={glass.base} />
      {goods ? Array.from({ length: jars }, (_, i) => {
        const cx = -W / 2 + 60 + jw * i + jw / 2, jh = caseH * 0.5, jy = -base - 22;
        return (
          <g key={i}>
            <path d={rrect(cx - jw * 0.34, jy - jh, jw * 0.68, jh, 10)} fill={glass.light} />
            <path d={rrect(cx - jw * 0.28, jy - jh * 0.72, jw * 0.56, jh * 0.68, 6)} fill={goodsCol[i % goodsCol.length]} />
            <path d={rrect(cx - jw * 0.38, jy - jh - 16, jw * 0.76, 22, 6)} fill={t.accent.burnt} />
          </g>
        );
      }) : null}
      <rect x={W / 2 - 34 - W * 0.06} y={-base - caseH + 14} width={W * 0.06} height={caseH - 28} fill={glass.shade} />
      <path d={`M ${W / 2 - 60 - W * 0.06} ${-base - caseH + 26} L ${W / 2 - 92 - W * 0.06} ${-base - caseH + 86}`} stroke={t.white} strokeWidth={8} strokeLinecap="round" />
      {/* top slab */}
      <path d={rrect(-W / 2 - 12, -tall, W + 24, top, 8)} fill={wood.base} />
      <rect x={-W / 2 - 12} y={-tall + top * 0.6} width={W + 24} height={top * 0.4} rx={4} fill={wood.shade} />
      <path d={`M ${-W / 2} ${-tall + 6} L ${W / 2 - 30} ${-tall + 6}`} stroke={wood.light} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

/** One coin, face-on (for hands: pinch / holdUp), or `edge` = lying flat (an ellipse). size = diameter in the units of its parent. Origin = centre. */
export const Coin: React.FC<{ x?: number; y?: number; size?: number; edge?: boolean; rotate?: number }> = ({ x = 0, y = 0, size = 60, edge, rotate = 0 }) => {
  const t = useTheme(), g = t.cloth.yellow, o = t.cloth.orange, r = size / 2;
  if (edge) return (
    <g transform={`translate(${x} ${y}) rotate(${rotate})`}>
      <ellipse cx={0} cy={r * 0.12} rx={r} ry={r * 0.34} fill={o.base} />
      <ellipse cx={0} cy={0} rx={r} ry={r * 0.3} fill={g.base} />
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) rotate(${rotate})`}>
      <circle cx={r * 0.08} cy={0} r={r} fill={o.shade} />
      <circle r={r} fill={g.base} />
      <circle r={r * 0.66} fill="none" stroke={g.line} strokeWidth={Math.max(1.6, r * 0.07)} />
      <path d={`M ${-r * 0.52} ${-r * 0.4} Q ${-r * 0.62} ${-r * 0.06} ${-r * 0.5} ${r * 0.2}`} stroke={t.white} strokeWidth={Math.max(2, r * 0.12)} fill="none" strokeLinecap="round" />
    </g>
  );
};

/** Pencil, for a pinching hand (holdR). size = length. Origin = centre; points down-left (tip at the paper). */
export const Pencil: React.FC<{ x?: number; y?: number; size?: number; rotate?: number }> = ({ x = 0, y = 0, size = 120, rotate = 25 }) => {
  const t = useTheme(), w = size * 0.09, L = size / 2;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rotate})`}>
      <path d={rrect(-w / 2, -L, w, L * 1.6, w * 0.3)} fill={t.accent.yellow} />
      <rect x={w * 0.1} y={-L} width={w * 0.4} height={L * 1.6} fill={t.cloth.yellow.shade} />
      <path d={rrect(-w / 2, -L - w * 0.9, w, w * 1.1, w * 0.35)} fill={t.accent.pink} />
      <path d={`M ${-w / 2} ${L * 0.6} L ${w / 2} ${L * 0.6} L 0 ${L} Z`} fill={t.cloth.sand.base} />
      <path d={`M ${-w * 0.16} ${L * 0.87} L ${w * 0.16} ${L * 0.87} L 0 ${L} Z`} fill={t.ink} />
    </g>
  );
};

/** Sheet of paper lying on a desk (flattened). size = width. Origin = bottom-centre. */
export const PaperSheet: React.FC<{ x: number; y: number; size?: number; lines?: number }> = ({ x, y, size = 200, lines = 4 }) => {
  const t = useTheme(), p = t.cloth.cream, W = size, H = size * 0.24;
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={`M ${-W * 0.44} ${-H} L ${W * 0.44} ${-H} L ${W / 2} 0 L ${-W / 2} 0 Z`} fill={p.base} />
      <path d={`M ${W * 0.3} ${-H} L ${W * 0.44} ${-H} L ${W / 2} 0 L ${W * 0.34} 0 Z`} fill={p.shade} />
      {Array.from({ length: lines }, (_, i) => { const yy = -H + (H / (lines + 1)) * (i + 1); const k = 0.44 + (0.06 * (H + yy)) / H; return <path key={i} d={`M ${-W * k + 18} ${yy} L ${W * (k - 0.2)} ${yy}`} stroke={p.line} strokeWidth={LW} strokeLinecap="round" />; })}
    </g>
  );
};

// ---------------------------------------------------------------- layout helpers (fit furniture to the pose, not by eye)
type Fit = { x: number; floor: number; height: number; pose: Pose; build?: CharacterProps["build"]; gap?: number };

/** Front-view figure seated behind a desk/table. Returns Character props (anchor hip) + the surface y and its height
 *  above the floor (pass `tall` to DeskFront). The surface sits just under the LOWER hand. */
export const seatedFront = ({ x, floor, height, pose, build, gap = 16 }: Fit) => {
  const k = height / RIG.total;
  const y = seatedHipY(floor - seatHeightFor(height), height);
  const c = { x, y, height, pose, build, anchor: "hip" as const };
  const h = handPositions(c);
  const surface = Math.max(h.L.y, h.R.y) + gap * k;
  return { character: c, hands: h, surface, tall: floor - surface };
};

/** Front-view figure standing behind a counter. `rest` = the hand that lies ON the counter (its lowest point sets the surface). */
export const standingBehind = ({ x, floor, height, pose, build, gap = 16, rest = "L" }: Fit & { rest?: "L" | "R" }) => {
  const k = height / RIG.total;
  const c = { x, y: floor, height, pose, build, anchor: "feet" as const };
  const h = handPositions(c);
  const surface = h[rest].y + gap * k;
  return { character: c, hands: h, surface, tall: floor - surface };
};

/** Side-view figure on a chair at a desk (the harness SeatedAt recipe, now in the lib). Draw: Chair → Character → Desk (overhang) → props on `surface`. */
export const seatedSide = ({ x, floor, height, pose, build, gap = 22 }: Fit) => {
  const k = height / RIG.total, seat = seatHeightFor(height);
  const c = { x, y: seatedHipY(floor - seat, height), height, pose, build, anchor: "hip" as const };
  const h = handPositions(c);
  const surface = Math.max(h.L.y, h.R.y) + gap * k;
  const deskSize = ((floor - surface) * 700) / 370;
  const deskX = Math.min(h.L.x, h.R.x) - 30 * k + (350 * deskSize) / 700;
  const kneeFront = x + (RIG.hipXSide + RIG.thigh + RIG.thighW[1] / 2 + 24) * k;
  const overhang = Math.max(0, ((kneeFront - deskX) * 700) / deskSize + 330);
  return { character: c, hands: h, surface, chair: { x: x + 20 * k, y: floor, size: (seat * 250) / 266 }, desk: { x: deskX, y: floor, size: deskSize, overhang } };
};

/** A Character placed by one of the fit helpers. Every other Character prop passes through and wins over the fit:
 *  `<Fitted fit={fit} layer="body" holdR={<Coin size={56}/>} top="sweater" />` then the furniture, then the same with layer="hands". */
export const Fitted: React.FC<{ fit: { character: CharacterProps } } & Partial<CharacterProps>> = ({ fit, ...rest }) => <Character {...fit.character} {...rest} />;

// ---------------------------------------------------------------- figure size per scene type (9:16, 1080 × 1920)
/** Figure `height` (px, standing-figure units even when seated) per scene type, measured on rendered r8 scenes.
 *  The limit is the 1080 px WIDTH, not the height: a front figure with arms down is ≈ 0.36 × height wide, a seated side
 *  figure plus desk and lamp ≈ 0.95 × height. Scale the furniture from the helpers, crop walls/buildings at the edge. */
export const FIG_9x16 = {
  seatedFront: 1280,      // one person behind a front desk (seatedFront + DeskFront ≈ 1000 wide)
  seatedSide: 1100,       // one person in side view at a desk with a lamp (seatedSide): the desk runs sideways
  standCounter: 1220,     // one person standing behind a counter / kitchen counter (standingBehind)
  standObject: 1150,      // one person standing beside a hero object on the floor or a table (piggy bank, plant)
  pairBoard: [1000, 900], // two people at a board: front figure, back figure (pairAtBoard)
  crowd: 720,             // 3–5 people: overlap in two depth rows, back row 0.85 × and 40–80 px higher feet
} as const;

/** Composition recipe: two people at a wall board in 9:16. Front figure (`front`, the one who points) stands at one side,
 *  the back figure (`back`, 0.9 ×, feet `depth` px higher = further from the camera) at the other; neither crosses the
 *  frame edge; the board's writing area sits ABOVE the shoulders between them so a point gesture never crosses a body.
 *  Draw: Backdrop → Whiteboard(board) → back figure → front figure. Aim with pointAt(front, slot.point(...)).
 *  side = which side the front figure stands on. */
export const pairAtBoard = ({ floor = 1700, height = FIG_9x16.pairBoard[0], side = "L" as "L" | "R", w = 1080, depth = 60 } = {}) => {
  const hb = height * 0.9, k = side === "L" ? 1 : -1;
  const frontX = w / 2 - k * (w * 0.5 - height * 0.22 - 16), backX = w / 2 + k * (w * 0.5 - hb * 0.25 - 16);
  // board bottom (pen tray) at the back figure's shoulder line: the writing area stays above both bodies
  const boardW = w * 0.84, boardTall = boardW * 0.56, boardY = floor - depth - hb * 0.74;
  return {
    front: { x: frontX, y: floor, height, anchor: "feet" as const, flip: side === "R" },
    back: { x: backX, y: floor - depth, height: hb, anchor: "feet" as const, flip: side === "L" },
    board: { x: w / 2 + k * w * 0.02, y: boardY, size: boardW, tall: boardTall },
  };
};
