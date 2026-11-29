// outdoor.tsx (r9): landscape, street and vehicle parts. Same object recipe as objects.tsx (origin bottom-centre,
// base → ONE flat shade on the right/bottom → ONE highlight on the lit upper-left edge → a few key details), plus DEPTH:
// every backdrop part takes `depth` 0 (near) | 1 (middle) | 2 (far). Depth mixes all its colours toward the sky and
// flattens the shade, so far layers are pale and low-contrast and never compete with the hero (references/outdoor.md).
// How each part was designed (silhouette → shape budget → primitives → key details): references/new-object.md.
import React from "react";
import { useTheme, useScene, type ClothName } from "./theme";
import { rrect, roundPoly, capsule, safeId } from "./geom";
import { mix, type Tone } from "./color";
import { useMoodName, useMood, bgColor, bgTone, type Mood } from "./mood";

export type Depth = 0 | 1 | 2;
const FADE = [0, 0.38, 0.62];
/** A colour pushed back by depth: mixed toward the sky (aerial perspective). Depth 0 = unchanged. */
export const fade = (c: string, sky: string, d: Depth = 0) => (d ? mix(c, sky, FADE[d]) : c);
/** A whole Tone pushed back: base/light faded, shade moved toward the base first (less contrast far away). */
export const fadeTone = (t: Tone, sky: string, d: Depth = 0): Tone => d === 0 ? t : {
  base: fade(t.base, sky, d), light: fade(t.light, sky, d), line: fade(mix(t.line, t.base, 0.4 * d), sky, d),
  shade: fade(mix(t.shade, t.base, d === 2 ? 0.5 : 0.25), sky, d),
};
// r11: inside a MoodProvider (Shot) far planes fade into the mood's haze (grey in rain, warm at dusk), not the day sky.
// Depth 1/2 then also desaturates (bgColor), so a rainy street is grey-blue, never a saturated postcard behind the hero.
type Sky = string | Mood;
const useSky = (): Sky => { const n = useMoodName(), m = useMood(), d = useScene().day.sky; return n ? m : d; };
const fm = (c: string, sky: Sky, d: Depth = 0) => typeof sky === "string" ? fade(c, sky, d) : d ? bgColor(sky, c, d) : c;
const ftm = (t: Tone, sky: Sky, d: Depth = 0): Tone => typeof sky === "string" ? fadeTone(t, sky, d) : d ? bgTone(sky, t, d) : t;

// ---------------------------------------------------------------- landscape
/** One peak: x offset from the range centre (px), height (px), half width (px). */
export type Peak = [number, number, number];
/** A mountain or hill range standing on y (x = range centre; `size` is accepted but unused: peaks set the width). kind: "hill" = rounded bell tops,
 *  "volcano" = concave flanks + flat crater top + gully lines (reads as a Javanese/Balinese volcano), "ridge" = soft
 *  asymmetric peaks. Shade = the right flank of each peak, highlight = a short stroke on the tallest left shoulder.
 *  Draw back to front: far range (depth 2) → middle (1) → near hills (0). */
export const Mountains: React.FC<{ x: number; y: number; size?: number; peaks: Peak[]; kind?: "hill" | "volcano" | "ridge"; depth?: Depth; color?: ClothName }> = ({ x, y, peaks, kind = "hill", depth = 1, color = "forest" }) => {
  const t = useTheme(), c = ftm(t.cloth[color], useSky(), depth);
  const outline = ([px, h, hw]: Peak) => {
    const cx = x + px;
    if (kind === "volcano") return `M ${cx - hw} ${y} C ${cx - hw * 0.45} ${y - h * 0.2} ${cx - hw * 0.22} ${y - h * 0.86} ${cx - hw * 0.13} ${y - h} L ${cx + hw * 0.11} ${y - h} C ${cx + hw * 0.2} ${y - h * 0.86} ${cx + hw * 0.45} ${y - h * 0.2} ${cx + hw} ${y} Z`;
    if (kind === "ridge") return `M ${cx - hw} ${y} C ${cx - hw * 0.6} ${y - h * 0.5} ${cx - hw * 0.25} ${y - h} ${cx + hw * 0.05} ${y - h} C ${cx + hw * 0.3} ${y - h} ${cx + hw * 0.55} ${y - h * 0.45} ${cx + hw} ${y} Z`;
    return `M ${cx - hw} ${y} C ${cx - hw * 0.5} ${y} ${cx - hw * 0.5} ${y - h} ${cx} ${y - h} C ${cx + hw * 0.5} ${y - h} ${cx + hw * 0.5} ${y} ${cx + hw} ${y} Z`;
  };
  const shade = ([px, h, hw]: Peak) => {
    const cx = x + px, top = kind === "volcano" ? cx + hw * 0.11 : kind === "ridge" ? cx + hw * 0.05 : cx;
    if (kind === "volcano") return `M ${top} ${y - h} C ${cx + hw * 0.2} ${y - h * 0.86} ${cx + hw * 0.45} ${y - h * 0.2} ${cx + hw} ${y} L ${cx + hw * 0.28} ${y} C ${cx + hw * 0.24} ${y - h * 0.4} ${cx + hw * 0.12} ${y - h * 0.8} ${top} ${y - h} Z`;
    return `M ${top} ${y - h} C ${cx + hw * 0.5} ${y - h} ${cx + hw * 0.5} ${y} ${cx + hw} ${y} L ${cx + hw * 0.3} ${y} C ${cx + hw * 0.3} ${y - h * 0.5} ${top + hw * 0.08} ${y - h * 0.85} ${top} ${y - h} Z`;
  };
  const tallest = peaks.reduce((a, b) => (b[1] > a[1] ? b : a), peaks[0]);
  const [tx, th, thw] = tallest;
  return (
    <g>
      {peaks.map((p, i) => <g key={i}><path d={outline(p)} fill={c.base} /><path d={shade(p)} fill={c.shade} /></g>)}
      {kind === "volcano" ? [-0.06, 0.04].map((g, i) => (
        <path key={i} d={`M ${x + tx + thw * g} ${y - th + 6} Q ${x + tx + thw * (g * 3)} ${y - th * 0.6} ${x + tx + thw * (g * 5)} ${y - th * 0.35}`} stroke={i ? c.line : c.shade} strokeWidth={depth === 2 ? 4 : 6} fill="none" strokeLinecap="round" />
      )) : null}
      <path d={`M ${x + tx - thw * 0.34} ${y - th * 0.62} Q ${x + tx - thw * 0.2} ${y - th * 0.9} ${x + tx - thw * 0.05} ${y - th * 0.97}`} stroke={c.light} strokeWidth={depth === 2 ? 5 : 8} fill="none" strokeLinecap="round" />
    </g>
  );
};

/** A tree standing on y. size = total height. kind: "round" (three-lobe canopy, trunk), "palm" (coconut: leaning trunk with
 *  rings, 7 drooping fronds, coconuts). Far trees (depth 2) are one flat silhouette: use `simple`. lean = palm lean (deg). */
export const Tree: React.FC<{ x: number; y: number; size?: number; kind?: "round" | "palm"; depth?: Depth; color?: ClothName; lean?: number; simple?: boolean }> = ({ x, y, size = 400, kind = "round", depth = 0, color = "forest", lean = 8, simple }) => {
  const t = useTheme(), sky = useSky(), leaf = ftm(t.cloth[color], sky, depth), bark = ftm(t.cloth.burnt, sky, depth);
  const uid = safeId(React.useId()), s = size / 400;
  if (kind === "palm") {
    const r = (lean * Math.PI) / 180, top: [number, number] = [Math.sin(r) * 320 + 20, -320];
    const fronds = [-150, -110, -70, -30, 15, 60, 105];
    return (
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        <path d={`M -16 0 Q ${top[0] * 0.2} -170 ${top[0] - 9} ${top[1]} L ${top[0] + 9} ${top[1]} Q ${top[0] * 0.2 + 26} -170 16 0 Z`} fill={bark.base} />
        <path d={`M 4 0 Q ${top[0] * 0.2 + 16} -170 ${top[0] + 2} ${top[1]} L ${top[0] + 9} ${top[1]} Q ${top[0] * 0.2 + 26} -170 16 0 Z`} fill={bark.shade} />
        {simple ? null : [-60, -120, -180, -240].map((yy) => <path key={yy} d={`M ${(top[0] * -yy) / 320 - 12} ${yy} l 24 -4`} stroke={bark.line} strokeWidth={3} strokeLinecap="round" />)}
        {fronds.map((a, i) => {
          const ar = (a * Math.PI) / 180, L = 150 - Math.abs(a + 20) * 0.25;
          const ex = top[0] + Math.sin(ar + Math.PI / 2) * L, ey = top[1] - Math.cos(ar + Math.PI / 2) * L * 0.5 + 40;
          const mx = (top[0] + ex) / 2, my = Math.min(top[1], ey) - 40;
          const back = i === 0 || i === fronds.length - 1 || i === 3;
          return <path key={i} d={`M ${top[0]} ${top[1]} Q ${mx} ${my - 14} ${ex} ${ey} Q ${mx} ${my + 18} ${top[0]} ${top[1] + 10} Z`} fill={back ? leaf.shade : leaf.base} />;
        })}
        {simple ? null : [[-12, 8], [10, 12], [0, 22]].map(([cx, cy], i) => <circle key={i} cx={top[0] + cx} cy={top[1] + cy} r={13} fill={bark.shade} />)}
        {simple ? null : <path d={`M ${top[0] - 30} ${top[1] - 34} Q ${top[0] - 80} ${top[1] - 50} ${top[0] - 112} ${top[1] - 26}`} stroke={leaf.light} strokeWidth={6} fill="none" strokeLinecap="round" />}
      </g>
    );
  }
  const lobes: [number, number, number][] = [[-82, -190, 92], [80, -196, 90], [0, -282, 108]];
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M -22 0 L -14 -170 L 14 -170 L 22 0 Z" fill={bark.base} />
      <path d="M 4 0 L 8 -170 L 14 -170 L 22 0 Z" fill={bark.shade} />
      {simple ? null : <path d="M 0 -150 L -40 -200 M 4 -160 L 44 -208" stroke={bark.base} strokeWidth={14} strokeLinecap="round" />}
      <clipPath id={uid}>{lobes.map(([cx, cy, r], i) => <circle key={i} cx={cx} cy={cy} r={r} />)}</clipPath>
      {lobes.map(([cx, cy, r], i) => <circle key={i} cx={cx} cy={cy} r={r} fill={leaf.base} />)}
      {simple ? null : <g clipPath={`url(#${uid})`}>{lobes.map(([cx, cy, r], i) => <circle key={i} cx={cx + r * 0.5} cy={cy + r * 0.45} r={r * 0.9} fill={leaf.shade} />)}{lobes.map(([cx, cy, r], i) => <circle key={"b" + i} cx={cx - r * 0.12} cy={cy - r * 0.1} r={r * 0.74} fill={leaf.base} />)}</g>}
      {simple ? null : <path d="M -60 -320 Q -30 -370 20 -372" stroke={leaf.light} strokeWidth={9} fill="none" strokeLinecap="round" />}
    </g>
  );
};

/** A street facade (shophouse / ruko) standing on y. size = width. floors ≥ 1, each ≈ 0.46 × width tall (a door ≈ 0.75 H of
 *  the figure in front: size the facade from the figure, crop it at the frame edge instead of shrinking it). Ground floor =
 *  rolling shutter half open + shop window + sign band; upper floors = window pairs with filled sills. Muted by depth. */
export const Facade: React.FC<{ x: number; y: number; size?: number; floors?: number; color?: ClothName; depth?: Depth; sign?: ClothName; shop?: boolean }> = ({ x, y, size = 520, floors = 3, color = "cream", depth = 1, sign = "yellow", shop = true }) => {
  const t = useTheme(), sky = useSky(), w = size, fh = w * 0.46, H = fh * floors;
  const wall = ftm(t.cloth[color], sky, depth), trim = ftm(t.cloth.sand, sky, depth), glass = fm(t.cloth.sky.base, sky, depth);
  const glassShade = fm(t.cloth.sky.shade, sky, depth), dark = fm(t.cloth.ink.light, sky, depth), sg = ftm(t.cloth[sign], sky, depth);
  const L = x - w / 2;
  return (
    <g>
      <path d={rrect(L, y - H, w, H, 4)} fill={wall.base} />
      <path d={`M ${L + w * 0.9} ${y - H} L ${L + w} ${y - H} L ${L + w} ${y} L ${L + w * 0.9} ${y} Z`} fill={wall.shade} />
      <path d={rrect(L - w * 0.03, y - H - 26, w * 1.06, 30, 6)} fill={trim.shade} />
      <path d={`M ${L + 10} ${y - H - 14} L ${L + w * 0.5} ${y - H - 14}`} stroke={trim.light} strokeWidth={5} strokeLinecap="round" />
      {Array.from({ length: floors - (shop ? 1 : 0) }, (_, f) => {
        const top = y - H + f * fh + fh * 0.2;
        return [0.08, 0.53].map((u, i) => (
          <g key={`${f}-${i}`}>
            <path d={rrect(L + w * u, top, w * 0.34, fh * 0.52, 6)} fill={glass} />
            <path d={`M ${L + w * u} ${top} h ${w * 0.34} v ${fh * 0.12} h ${-w * 0.34} Z`} fill={glassShade} />
            <path d={`M ${L + w * (u + 0.17)} ${top} v ${fh * 0.52}`} stroke={trim.base} strokeWidth={8} />
            <path d={rrect(L + w * u - 8, top + fh * 0.52, w * 0.34 + 16, 16, 4)} fill={trim.base} />
          </g>
        ));
      })}
      {shop ? (
        <g>
          <path d={rrect(L + w * 0.06, y - fh * 0.98, w * 0.84, fh * 0.17, 6)} fill={sg.base} />
          <path d={`M ${L + w * 0.12} ${y - fh * 0.9} h ${w * 0.4}`} stroke={sg.line} strokeWidth={6} strokeLinecap="round" />
          <path d={rrect(L + w * 0.08, y - fh * 0.72, w * 0.4, fh * 0.72, 4)} fill={dark} />
          <path d={rrect(L + w * 0.08, y - fh * 0.72, w * 0.4, fh * 0.34, 4)} fill={trim.shade} />
          {[0.1, 0.2, 0.3].map((u) => <path key={u} d={`M ${L + w * 0.08} ${y - fh * 0.72 + fh * u} h ${w * 0.4}`} stroke={trim.line} strokeWidth={3} />)}
          <path d={rrect(L + w * 0.54, y - fh * 0.62, w * 0.3, fh * 0.4, 6)} fill={glass} />
          <path d={`M ${L + w * 0.54} ${y - fh * 0.62} h ${w * 0.3} v ${fh * 0.1} h ${-w * 0.3} Z`} fill={glassShade} />
        </g>
      ) : null}
    </g>
  );
};

// ---------------------------------------------------------------- vehicle
/** Step-through motor scooter (side view, faces screen-right), standing on its wheels at y. size = overall length px
 *  (≈ 1.0–1.1 × figure height H for a real scale: wheels ≈ 0.12 H radius, seat ≈ 0.42 H, mirror ≈ 0.85 H).
 *  Key details that make it read (each one tested by removing it, references/new-object.md): two small wheels with
 *  fenders, step-through floorboard, front apron, long seat, handlebar head with headlight + ONE mirror, tail light,
 *  number plate. `box` = delivery box on the rear rack. color = body. */
export const Scooter: React.FC<{ x: number; y: number; size?: number; color?: ClothName; box?: ClothName; flip?: boolean }> = ({ x, y, size = 1000, color = "sky", box, flip }) => {
  const t = useTheme(), b = t.cloth[color], ink = t.cloth.ink, metal = t.cloth.cream, s = size / 1000;
  const R = 112;
  const wheel = (cx: number) => (
    <g>
      <circle cx={cx} cy={-R} r={R} fill={t.ink} />
      <circle cx={cx} cy={-R} r={R * 0.52} fill={metal.shade} />
      <circle cx={cx} cy={-R} r={R * 0.2} fill={ink.light} />
      <path d={`M ${cx - R * 0.78} ${-R - R * 0.4} A ${R * 0.86} ${R * 0.86} 0 0 1 ${cx - R * 0.2} ${-R - R * 0.86}`} stroke={ink.light} strokeWidth={9} fill="none" strokeLinecap="round" />
    </g>
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {box ? (
        <g>
          <path d={rrect(-500, -660, 270, 260, 18)} fill={t.cloth[box].base} />
          <path d={rrect(-300, -660, 70, 260, 18)} fill={t.cloth[box].shade} />
          <path d="M -470 -632 L -330 -632" stroke={t.cloth[box].light} strokeWidth={8} strokeLinecap="round" />
          <path d={rrect(-450, -560, 120, 50, 10)} fill={t.white} />
          <path d={rrect(-520, -404, 310, 22, 8)} fill={ink.base} />
        </g>
      ) : null}
      {/* exhaust + kickstand (behind the body) */}
      <path d={capsule(-470, -120, -250, -104, 40)} fill={metal.shade} />
      <path d={capsule(-470, -108, -260, -94, 14)} fill={ink.light} />
      {wheel(-330)}
      {/* tail body with a wheel arch, floorboard, apron: one material, one shade along the bottom */}
      <path d={`M -520 -280 Q -526 -330 -470 -338 L -90 -352 Q -40 -352 -30 -310 L -30 -176 L -170 -160 Q -190 -244 -330 -250 Q -446 -246 -470 -168 L -500 -176 Q -520 -200 -520 -280 Z`} fill={b.base} />
      <path d={`M -500 -176 Q -520 -200 -518 -236 L -446 -220 Q -460 -200 -470 -168 Z M -170 -160 Q -180 -206 -220 -228 L -30 -228 L -30 -176 Z`} fill={b.shade} />
      {/* step-through floorboard: a body-colour slab with a dark rubber mat on top */}
      <path d={roundPoly([[-60, -214], [240, -214], [260, -120], [-50, -112]], 20)} fill={b.base} />
      <path d={roundPoly([[-56, -150], [256, -150], [260, -120], [-50, -112]], 14)} fill={b.shade} />
      <path d={rrect(-40, -226, 260, 22, 10)} fill={ink.base} />
      {/* broad leg shield (apron) from the floorboard up to the handlebar */}
      <path d={roundPoly([[170, -200], [300, -118], [372, -250], [396, -560], [318, -572], [280, -380]], 40)} fill={b.base} />
      <path d={roundPoly([[318, -150], [372, -250], [396, -560], [360, -566], [344, -300]], 30)} fill={b.shade} />
      <path d="M 300 -520 Q 286 -420 250 -330" stroke={b.light} strokeWidth={8} strokeLinecap="round" fill="none" />
      {/* front fork, fender, wheel */}
      <path d={capsule(338, -118, 352, -330, 26)} fill={t.ink} />
      {wheel(330)}
      <path d={`M 222 -186 Q 330 -292 446 -190 L 430 -172 Q 330 -256 240 -170 Z`} fill={b.base} />
      <path d={`M 340 -246 Q 400 -238 446 -190 L 430 -172 Q 396 -206 344 -224 Z`} fill={b.shade} />
      {/* seat */}
      <path d={roundPoly([[-470, -340], [-110, -372], [-50, -350], [-80, -322], [-450, -318]], 26)} fill={t.ink} />
      <path d="M -430 -344 L -160 -364" stroke={ink.light} strokeWidth={7} strokeLinecap="round" />
      {/* steering column + handlebar head, grip, headlight, one mirror */}
      <path d={capsule(350, -520, 340, -630, 40)} fill={b.base} />
      <path d={capsule(260, -662, 310, -658, 30)} fill={t.ink} />
      <path d={roundPoly([[290, -700], [420, -704], [436, -660], [410, -628], [300, -630]], 22)} fill={b.base} />
      <path d={roundPoly([[360, -702], [420, -704], [436, -660], [410, -628], [372, -630]], 18)} fill={b.shade} />
      <path d={roundPoly([[418, -694], [446, -690], [450, -656], [424, -650]], 10)} fill={t.accent.yellow} />
      <path d="M 432 -684 L 440 -664" stroke={t.white} strokeWidth={5} strokeLinecap="round" />
      <path d="M 306 -688 L 372 -692" stroke={b.light} strokeWidth={7} strokeLinecap="round" />
      <path d={capsule(318, -700, 290, -800, 10)} fill={t.ink} />
      <ellipse cx={284} cy={-818} rx={34} ry={22} fill={t.ink} transform="rotate(-14 284 -818)" />
      <ellipse cx={280} cy={-820} rx={20} ry={11} fill={t.cloth.sky.base} transform="rotate(-14 280 -820)" />
      {/* tail light + number plate */}
      <path d={roundPoly([[-526, -300], [-500, -306], [-496, -270], [-522, -264]], 8)} fill={t.accent.burnt} />
      <path d={rrect(-540, -232, 84, 46, 8)} fill={t.ink} />
      <path d="M -528 -210 L -470 -210" stroke={t.white} strokeWidth={6} strokeLinecap="round" strokeDasharray="12 8" />
      {/* body highlight along the tail top */}
      <path d="M -480 -312 Q -460 -326 -380 -328" stroke={b.light} strokeWidth={8} strokeLinecap="round" fill="none" />
    </g>
  );
};

// ---------------------------------------------------------------- tools and crops (held props are in rig units)
/** Sickle (arit) as a held prop, rig units, origin = the grip point (pass as holdR with hand "fist" or "hold").
 *  size = blade reach (default 170 ≈ 0.18 H). The blade curls forward from the top of a wooden handle; key details:
 *  metal ferrule ring, the pale cutting edge on the INSIDE of the curve. rotate to aim the blade. */
export const Sickle: React.FC<{ size?: number; rotate?: number }> = ({ size = 170, rotate = 0 }) => {
  const t = useTheme(), wood = t.cloth.burnt, s = size / 170;
  return (
    <g transform={`rotate(${rotate}) scale(${s})`}>
      <path d={capsule(0, -26, 0, 70, 26)} fill={wood.base} />
      <path d={capsule(6, -20, 6, 66, 9)} fill={wood.shade} />
      <path d={rrect(-16, -48, 32, 22, 6)} fill={t.cloth.ink.light} />
      <path d="M -6 -46 C -14 -150 110 -214 178 -150 C 196 -132 196 -110 184 -98 C 160 -150 70 -158 12 -46 Z" fill={t.paperShade} />
      <path d="M 12 -46 C 70 -158 160 -150 184 -98 C 170 -126 110 -150 50 -112" stroke={t.white} strokeWidth={6} fill="none" strokeLinecap="round" />
      <path d="M -2 -80 C 10 -150 80 -186 140 -178" stroke={t.cloth.ink.light} strokeWidth={5} fill="none" strokeLinecap="round" />
    </g>
  );
};

/** A bundle of cut rice (ikat padi), rig units, origin = the tie (where a hand holds it). size = height ≈ 0.2–0.25 H so
 *  it reads in a hand. Stalks fan up from the tie, heavy golden panicles droop outward, a short stub below the tie. */
export const RiceBundle: React.FC<{ size?: number; rotate?: number }> = ({ size = 230, rotate = 0 }) => {
  const t = useTheme(), st = t.cloth.green, gr = t.cloth.yellow, s = size / 230;
  const fan = [-3, -2, -1, 0, 1, 2, 3];
  return (
    <g transform={`rotate(${rotate}) scale(${s})`}>
      <path d={roundPoly([[-18, 0], [18, 0], [14, 60], [-14, 60]], 6)} fill={t.cloth.sand.shade} />
      {fan.map((d) => <path key={d} d={`M ${d * 4} 0 Q ${d * 10} -80 ${d * 22} -150`} stroke={Math.abs(d) === 3 ? st.shade : st.base} strokeWidth={9} fill="none" strokeLinecap="round" />)}
      {fan.map((d) => {
        const tx = d * 22, ty = -150, dx = d === 0 ? 20 : Math.sign(d) * 38;
        return <path key={"p" + d} d={`M ${tx} ${ty} Q ${tx + dx * 0.6} ${ty - 30} ${tx + dx} ${ty + 24}`} stroke={d % 2 ? gr.shade : gr.base} strokeWidth={20} fill="none" strokeLinecap="round" />;
      })}
      <path d="M -40 -184 Q -24 -196 -8 -190" stroke={gr.light} strokeWidth={6} fill="none" strokeLinecap="round" />
      <path d={rrect(-22, -14, 44, 18, 6)} fill={t.cloth.burnt.base} />
    </g>
  );
};

/** One rice clump standing on y (ground cover): 5 stalks fanning, golden panicles drooping to one side. size = height.
 *  depth 2 → drawn as one simple tuft (3 strokes, no panicle detail): far repeats must be simpler than near ones. */
export const RiceClump: React.FC<{ x: number; y: number; size?: number; depth?: Depth; ripe?: boolean; flip?: boolean }> = ({ x, y, size = 200, depth = 0, ripe = true, flip }) => {
  const t = useTheme(), sky = useSky(), st = ftm(t.cloth.green, sky, depth), gr = ftm(ripe ? t.cloth.yellow : t.cloth.green, sky, depth);
  const h = size, w = Math.max(3, h * 0.05), f = flip ? -1 : 1;
  const fan = depth === 2 ? [-1, 0, 1] : [-2, -1, 0, 1, 2];
  return (
    <g transform={`translate(${x} ${y}) scale(${f} 1)`}>
      {fan.map((d) => {
        const tx = d * h * 0.14, ty = -h * (1 - Math.abs(d) * 0.1);
        return (
          <g key={d}>
            <path d={`M ${d * h * 0.03} 0 Q ${d * h * 0.08} ${-h * 0.55} ${tx} ${ty}`} stroke={Math.abs(d) === 2 ? st.shade : st.base} strokeWidth={w} fill="none" strokeLinecap="round" />
            {depth < 2 ? <path d={`M ${tx} ${ty} Q ${tx + h * 0.16} ${ty - h * 0.06} ${tx + h * 0.2} ${ty + h * 0.16}`} stroke={d % 2 ? gr.shade : gr.base} strokeWidth={w * 2.4} fill="none" strokeLinecap="round" /> : null}
          </g>
        );
      })}
      {depth === 0 ? <path d={`M ${-h * 0.02} ${-h * 1.02} Q ${h * 0.08} ${-h * 1.06} ${h * 0.12} ${-h * 0.98}`} stroke={gr.light} strokeWidth={w * 0.8} fill="none" strokeLinecap="round" /> : null}
    </g>
  );
};

/** Paddy field from the horizon to `bottom`, ripe (golden) by default. Built with a REPEAT BUDGET (references/outdoor.md):
 *  far = flat bands only, middle = ≤ 2 rows of simple tufts, near = ≤ `near` big clumps at the frame sides (they frame the
 *  figure), and NO repeats inside `quiet` = [x0, x1] (the figure's zone). Terrace dykes = thin flat bands, not lines. */
export const RiceField: React.FC<{ width?: number; horizon: number; bottom: number; quiet?: [number, number]; near?: number; ripe?: boolean }> = ({ width = 1080, horizon, bottom, quiet = [0, 0], near = 4, ripe = true }) => {
  const t = useTheme(), sky = useSky(), base = ripe ? t.cloth.yellow : t.cloth.green, dyke = t.cloth.sand;
  const H = bottom - horizon, rows = [0.06, 0.16, 0.3, 0.5, 0.76].map((u) => horizon + u * H);
  const bands = [fm(base.base, sky, 2), fm(base.shade, sky, 2), fm(base.base, sky, 1), fm(base.shade, sky, 1), base.base];
  const out = (x: number) => x < quiet[0] || x > quiet[1];
  const tufts = (yy: number, gap: number, hh: number, row: number) =>
    Array.from({ length: Math.ceil(width / gap) + 1 }, (_, j) => -gap / 3 + j * gap + (row % 2 ? gap / 2 : 0)).filter(out).slice(0, 8)
      .map((x) => <RiceClump key={`${row}-${x}`} x={x} y={yy} size={hh} depth={row === 0 ? 2 : 1} ripe={ripe} />);
  const nearX = [40, width - 30, 150, width - 150].slice(0, near);
  return (
    <g>
      <rect x={0} y={horizon} width={width} height={H} fill={bands[0]} />
      {rows.map((yy, i) => <rect key={i} x={0} y={yy} width={width} height={bottom - yy} fill={bands[i]} />)}
      {rows.slice(1).map((yy, i) => <rect key={"d" + i} x={0} y={yy - 3 - i * 2} width={width} height={6 + i * 3} fill={fm(dyke.base, sky, i < 2 ? 1 : 0)} />)}
      {tufts(rows[2] + 6, 150, 46, 0)}
      {tufts(rows[3] + 10, 210, 80, 1)}
      {nearX.map((x, i) => <RiceClump key={"n" + i} x={x} y={bottom - (i < 2 ? 10 : 90)} size={i < 2 ? 330 : 250} flip={x > width / 2} ripe={ripe} />)}
    </g>
  );
};
