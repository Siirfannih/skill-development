// prop.tsx (r10): the construction method for props, as code. A prop is DATA (a PropSpec: a list of primitive shapes
// with a role each + named anchors); buildProp() turns it into a component that enforces the look:
//   parts stack in listing order; inside one part: base → ONE shade → ONE highlight → lines/details,
//   and shade/highlight/lines are clipped to the part's base shapes (they can never spill outside the silhouette).
// Anchors are the contract with the hands (lib/grip.tsx): `at="handle"` places the prop so that anchor lands on (x, y);
// propPoint() returns where any anchor ends up in scene px. PropWorksheet renders the construction steps
// (silhouette → primitives → shade → highlight → details → 120 px thumbnail next to a figure bar) for review.
import React from "react";
import type { Tone } from "./color";
import { useTheme, type Theme } from "./theme";
import { safeId } from "./geom";
import { Character } from "./Character";
import { POSES } from "./poses";

export type Role = "base" | "shade" | "light" | "line" | "detail";
export type PropShape = {
  d: string;
  role: Role;
  /** material key in spec.materials (default: the first material) */
  mat?: string;
  /** material piece this shape belongs to (default "body"). Parts stack in order of first appearance. */
  part?: string;
  /** stroke width in drawing units: the shape is stroked, not filled (default for "light" 6, "line" 3, else filled) */
  w?: number;
  /** which tone slot to paint (default: base→base, shade→shade, light→light, line→line, detail→base) or a literal theme colour */
  tone?: keyof Tone;
  color?: string;
  /** detail drawn outside the part clip (e.g. a fish tail poking out of the net). Use rarely. A part with no base of its
   *  own is unclipped unless `clip` names the part whose silhouette clips it. */
  free?: boolean;
  /** clip to ANOTHER part's bases (e.g. net mesh lines in part "mesh", drawn over the fish, clipped to part "net") */
  clip?: string;
  /** one of the 1–2 key details that make the object THAT object (worksheet marks them) */
  key?: boolean;
  evenodd?: boolean;
};
export type Budget = "hero" | "context" | "repeat";
export const BUDGET: Record<Budget, number> = { hero: 25, context: 12, repeat: 4 };

export type PropSpec<V = Record<string, never>> = {
  name: string;
  /** the drawing's reference dimension in its own units; the component's `size` (px) is mapped onto it */
  ref: number;
  /** what `size` measures, e.g. "body height (base to rim)" */
  refNote: string;
  /** recommended size in units of the holder's figure height H: [min, max] (size px = k × H) */
  sizeH: [number, number];
  budget: Budget;
  /** the 3–6 details that name the object, in words (step 1 of the worksheet) */
  keyDetails: string[];
  materials: (t: Theme, v: Partial<V>) => Record<string, Tone>;
  /** shapes in drawing units, origin = bottom-centre, y up is negative */
  shapes: (m: Record<string, Tone>, t: Theme, v: Partial<V>) => PropShape[];
  /** named points in drawing units: grips for hands (handle, grip, rim…), ends for ropes/streams (spout, rope) */
  anchors: Record<string, [number, number]>;
  /** drawing extent [width, height] in drawing units (worksheet framing; default [ref, ref]) */
  box?: [number, number];
  /** default variant values */
  vars?: Partial<V>;
};

export type Step = 1 | 2 | 3 | 4 | 5;
export const STEP_NAMES: Record<Step, string> = { 1: "1 siluet", 2: "2 primitif", 3: "3 + bayangan", 4: "4 + highlight", 5: "5 + detail kunci" };

/** Where a prop goes: (x, y) = scene px of the anchor `at` (default: bottom-centre origin). angle in degrees (+ = clockwise),
 *  size = px of spec.ref, flip mirrors left/right (anchors mirror with it). */
export type PropPlace = { x: number; y: number; size?: number; angle?: number; at?: string; flip?: boolean };

const scaleOf = (spec: PropSpec<any>, p: PropPlace) => (p.size ?? spec.ref) / spec.ref;

/** Scene px of anchor `name` (or an explicit drawing-unit point) for a placed prop. */
export const propPoint = (spec: PropSpec<any>, p: PropPlace, name: string | [number, number]) => {
  const s = scaleOf(spec, p), fx = p.flip ? -1 : 1;
  const a = p.at ? spec.anchors[p.at] : [0, 0];
  const q = typeof name === "string" ? spec.anchors[name] : name;
  if (!a || !q) throw new Error(`${spec.name}: unknown anchor ${String(p.at)} / ${String(name)}`);
  const lx = (q[0] - a[0]) * s * fx, ly = (q[1] - a[1]) * s;
  const r = ((p.angle ?? 0) * Math.PI) / 180;
  return { x: p.x + lx * Math.cos(r) - ly * Math.sin(r), y: p.y + lx * Math.sin(r) + ly * Math.cos(r) };
};

/** SVG transform string for a placement (used by the component and by anything drawn in prop units). */
export const propTransform = (spec: PropSpec<any>, p: PropPlace) => {
  const s = scaleOf(spec, p), a = p.at ? spec.anchors[p.at] : [0, 0];
  return `translate(${p.x} ${p.y}) rotate(${p.angle ?? 0}) scale(${p.flip ? -s : s} ${s}) translate(${-a[0]} ${-a[1]})`;
};

export type PropProps<V> = PropPlace & {
  vars?: Partial<V>;
  /** draw only up to this construction step (worksheet); default 5 = finished */
  step?: Step;
  /** tag for render.mjs --check: HERO fails when a hand/figure covers > 15 % of it */
  hero?: boolean;
  /** tag for --check FOCUS (big prop that figures must not hide) */
  focus?: boolean;
};

const ORDER: Role[] = ["base", "shade", "light", "line", "detail"];

/** Inner renderer, also used by the worksheet (silhouette mode). */
const PropBody: React.FC<{ spec: PropSpec<any>; vars?: Record<string, unknown>; step: Step; uid: string; silhouette?: string }> = ({ spec, vars, step, uid, silhouette }) => {
  const t = useTheme();
  const v = { ...(spec.vars ?? {}), ...(vars ?? {}) };
  const m = spec.materials(t, v);
  const first = Object.keys(m)[0];
  const shapes = spec.shapes(m, t, v);
  const parts: string[] = [];
  for (const s of shapes) { const p = s.part ?? "body"; if (!parts.includes(p)) parts.push(p); }
  const allow: Role[] = step <= 2 ? ["base"] : step === 3 ? ["base", "shade"] : step === 4 ? ["base", "shade", "light"] : ORDER;
  const cid = (part: string) => `${uid}-${part.replace(/[^a-zA-Z0-9_-]/g, "")}`;
  const basesOf = (part: string) => shapes.filter((s) => (s.part ?? "body") === part && s.role === "base");
  const paint = (s: PropShape, i: number) => {
    const tn = m[s.mat ?? first] ?? m[first];
    const slot: keyof Tone = s.tone ?? (s.role === "detail" ? "base" : s.role === "base" ? "base" : s.role);
    const col = silhouette ?? s.color ?? tn[slot];
    // detail lines keep a constant on-screen width (≈ 1.5–3 px at 1080) whatever the prop size
    if (s.role === "line") return <path key={i} d={s.d} fill="none" stroke={col} strokeWidth={s.w ?? 2.6} strokeLinecap="round" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />;
    const w = s.w ?? (s.role === "light" ? 6 : undefined);
    return w ? <path key={i} d={s.d} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />
      : <path key={i} d={s.d} fill={col} fillRule={s.evenodd ? "evenodd" : undefined} />;
  };
  return (
    <>
      {silhouette ? null : (
        <defs>{parts.map((part) => <clipPath key={part} id={cid(part)}>{basesOf(part).map((b, i) => <path key={i} d={b.d} fillRule={b.evenodd ? "evenodd" : undefined} />)}</clipPath>)}</defs>
      )}
      {parts.map((part) => {
        const mine = shapes.filter((s) => (s.part ?? "body") === part);
        const rest = ORDER.slice(1).flatMap((r) => mine.filter((s) => s.role === r && allow.includes(r)));
        const clipped = rest.filter((s) => !s.free), free = rest.filter((s) => s.free);
        return (
          <g key={part}>
            {mine.filter((s) => s.role === "base").map(paint)}
            {silhouette ? null : [...new Set(clipped.map((c) => c.clip ?? part))].map((cp) => (
              <g key={cp} clipPath={basesOf(cp).length ? `url(#${cid(cp)})` : undefined}>{clipped.filter((c) => (c.clip ?? part) === cp).map(paint)}</g>
            ))}
            {silhouette ? null : free.map(paint)}
          </g>
        );
      })}
    </>
  );
};

/** Build a prop component from a spec. The result places itself with PropPlace (x, y, size, angle, at, flip). */
export function buildProp<V = Record<string, never>>(spec: PropSpec<V>) {
  const C: React.FC<PropProps<V>> = (p) => {
    const uid = safeId(React.useId());
    return (
      <g transform={propTransform(spec, p)} data-vox-prop={spec.name} data-vox-hero={p.hero ? spec.name : undefined} data-vox-focus={p.focus ? spec.name : undefined}>
        <PropBody spec={spec} vars={p.vars as Record<string, unknown>} step={p.step ?? 5} uid={uid} />
        {/* r11: invisible anchor markers, read by render --check CONTACT (where each anchor was really drawn) */}
        {Object.entries(spec.anchors).map(([n, a]) => <circle key={n} cx={a[0]} cy={a[1]} r={0} fill="none" data-vox-anchor={n} />)}
      </g>
    );
  };
  C.displayName = spec.name;
  return Object.assign(C, { spec });
}

/** Shape count of a spec (for the budget line of the worksheet). */
export const shapeCount = (spec: PropSpec<any>, t: Theme, vars?: Record<string, unknown>) =>
  (() => { const v = { ...(spec.vars ?? {}), ...(vars ?? {}) }; return spec.shapes(spec.materials(t, v), t, v).length; })();

/** Construction worksheet of one prop: 5 cumulative steps + a 120 px thumbnail beside a figure-height bar.
 *  (x, y) = top-left; each panel is `panel` px square. Read it left to right; every step must read on its own. */
export const PropWorksheet: React.FC<{ spec: PropSpec<any>; vars?: Record<string, unknown>; x: number; y: number; panel?: number }> = ({ spec, vars, x, y, panel = 300 }) => {
  const t = useTheme(), uid = safeId(React.useId());
  const n = shapeCount(spec, t, vars), max = BUDGET[spec.budget];
  // fit the drawing into the panel: measure from anchors + ref (approximate box = ref wide, ref tall)
  const box = spec.box ?? [spec.ref, spec.ref];
  const s = (panel * 0.72) / Math.max(box[0], box[1]);
  const label = (tx: number, ty: number, str: string, size = 22, w = 700, col = t.ink) =>
    <text x={tx} y={ty} fontFamily="Helvetica, Arial, sans-serif" fontSize={size} fontWeight={w} fill={col}>{str}</text>;
  const cell = (i: number, step: Step | "sil") => (
    <g key={i} transform={`translate(${x + i * (panel + 16)} ${y})`}>
      <rect width={panel} height={panel} rx={14} fill={t.paper} />
      {label(14, 30, step === "sil" ? STEP_NAMES[1] : STEP_NAMES[step])}
      <g transform={`translate(${panel / 2} ${panel * 0.9}) scale(${s})`}>
        <PropBody spec={spec} vars={vars} step={step === "sil" ? 2 : step} uid={`${uid}${i}`} silhouette={step === "sil" ? t.ink : undefined} />
      </g>
    </g>
  );
  // 6: thumbnail test, the finished prop with its box height at 120 px. 7: true scale beside a standing figure.
  const k = (spec.sizeH[0] + spec.sizeH[1]) / 2; // prop ref in units of H
  const thumb = 120 / box[1];
  const figPx = panel * 0.8, propS = (k * figPx) / spec.ref;
  const tx = x + 5 * (panel + 16), sx = x + 6 * (panel + 16);
  return (
    <g>
      {label(x, y - 46, `${spec.name}  ·  size = ${spec.refNote}, ${spec.sizeH[0]}–${spec.sizeH[1]} H  ·  ${n}/${max} bentuk (${spec.budget})`, 28, 800)}
      {label(x, y - 14, `detail kunci: ${spec.keyDetails.join(" · ")}`, 20, 400)}
      {cell(0, "sil")}
      {([2, 3, 4, 5] as Step[]).map((st, i) => cell(i + 1, st))}
      <g transform={`translate(${tx} ${y})`}>
        <rect width={panel} height={panel} rx={14} fill={t.paper} />
        {label(14, 30, "6 uji 120 px")}
        <g transform={`translate(${panel / 2} ${panel * 0.5 + 60}) scale(${thumb})`}>
          <PropBody spec={spec} vars={vars} step={5} uid={`${uid}t`} />
        </g>
      </g>
      <clipPath id={`${uid}-sc`}><rect width={panel} height={panel} rx={14} /></clipPath>
      <g transform={`translate(${sx} ${y})`} clipPath={`url(#${uid}-sc)`}>
        <rect width={panel} height={panel} rx={14} fill={t.paper} />
        {label(14, 30, `7 skala: ${k.toFixed(2)} H`)}
        <Character x={panel * 0.32} y={panel * 0.94} height={figPx} pose={POSES.stand} topColor="sky" />
        <g transform={`translate(${panel * 0.72} ${panel * 0.94}) scale(${propS})`}>
          <PropBody spec={spec} vars={vars} step={5} uid={`${uid}s`} />
        </g>
      </g>
      {n > max ? label(x, y + panel + 30, `LEBIH ANGGARAN: ${n} > ${max}`, 22, 800, t.accent.burnt) : null}
    </g>
  );
};
