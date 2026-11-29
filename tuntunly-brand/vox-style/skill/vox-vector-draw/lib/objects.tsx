// objects.tsx: education-topic props. Each object: origin = bottom-centre (it stands on y), `size` = px of its
// reference dimension (noted per object). Layer order inside every object:
//   1 base shapes  →  2 ONE flat shade on the side away from the light (light comes from upper-left)
//   3 ONE flat highlight on the lit edge  →  4 small details (thin lines, dots). No outlines, no gradients.
import React from "react";
import { useTheme, useScene, type ClothName, type SceneMode } from "./theme";
import { rrect, roundPoly, capsule } from "./geom";

type Obj = { x: number; y: number; size?: number; color?: ClothName; rotate?: number };
const LW = 2.6;

const Place: React.FC<{ x: number; y: number; s: number; rotate?: number; children: React.ReactNode }> = ({ x, y, s, rotate, children }) => (
  <g transform={`translate(${x} ${y}) rotate(${rotate ?? 0}) scale(${s})`}>{children}</g>
);

/** Book. size = cover width. open: open, pages fanned (held up). lying (with open): flat on a desk, seen from the front-top (squashed). */
export const Book: React.FC<Obj & { open?: boolean; lying?: boolean }> = ({ x, y, size = 200, color = "orange", rotate, open, lying }) => {
  const t = useTheme(), c = t.cloth[color], paper = t.cloth.cream;
  const s = size / 200;
  if (open) {
    return (
      <Place x={x} y={y} s={s} rotate={rotate}><g transform={lying ? "scale(1 0.5)" : undefined}>
        <path d="M -210 -10 L -206 -150 Q -100 -168 0 -140 Q 100 -168 206 -150 L 210 -10 Q 100 -24 0 0 Q -100 -24 -210 -10 Z" fill={c.base} />
        <path d="M -196 -22 L -194 -156 Q -96 -176 0 -146 L 0 -10 Q -96 -38 -196 -22 Z" fill={paper.base} />
        <path d="M 196 -22 L 194 -156 Q 96 -176 0 -146 L 0 -10 Q 96 -38 196 -22 Z" fill={paper.shade} />
        {[0, 1, 2, 3, 4].map((i) => (
          <path key={i} d={`M -170 ${-130 + i * 22} Q -96 ${-146 + i * 22} -26 ${-124 + i * 22}`} stroke={paper.line} strokeWidth={LW} fill="none" strokeLinecap="round" opacity={i === 4 ? 0 : 1} />
        ))}
        <path d="M 30 -128 Q 96 -146 160 -134 M 30 -106 Q 80 -120 120 -114" stroke={paper.line} strokeWidth={LW} fill="none" strokeLinecap="round" />
        <rect x={40} y={-88} width={100} height={50} rx={6} fill={t.accent.yellow} transform="skewY(-6)" />
        <path d="M 0 -146 L 0 -10" stroke={paper.line} strokeWidth={LW} />
      </g></Place>
    );
  }
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      {/* page block (visible on the right and bottom) */}
      <path d={rrect(-92, -270, 196, 270, 10)} fill={paper.base} />
      {[-220, -160, -100, -40].map((yy) => <path key={yy} d={`M 88 ${yy} L 100 ${yy}`} stroke={paper.line} strokeWidth={LW} strokeLinecap="round" />)}
      {/* cover */}
      <path d={rrect(-100, -284, 186, 272, 14)} fill={c.base} />
      <path d={rrect(-100, -284, 34, 272, 14)} fill={c.shade} />
      <path d="M -66 -284 L -66 -12" stroke={c.line} strokeWidth={LW} />
      <path d={rrect(-40, -230, 100, 56, 8)} fill={paper.base} />
      <path d="M -24 -210 L 44 -210 M -24 -194 L 20 -194" stroke={paper.line} strokeWidth={LW} strokeLinecap="round" />
      {/* ribbon */}
      <path d="M 50 -14 L 50 30 L 62 20 L 74 30 L 74 -14 Z" fill={t.accent.burnt} />
      <path d="M -94 -270 L -94 -40" stroke={c.light} strokeWidth={5} strokeLinecap="round" />
    </Place>
  );
};

/** Phone held upright. size = phone height. */
/** Phone. size = height. r9: `screen` = the real screen content, drawn in the glass rect x −56..56, y −246..−14 (pass it
 *  in a real scene: a generic dashboard is slop). `hero` tags the glass for `render.mjs --check` (HERO: a hand drawn over
 *  more than 15 % of it fails). Held: `holdR={<Phone x={-44} y={36} size={150} hero screen={…}/>}` with `hand: "hold"`:
 *  the thumb overlaps the right bezel only and the screen stays clear (see references/new-object.md, phone in hand). */
export const Phone: React.FC<Obj & { screen?: React.ReactNode; hero?: boolean }> = ({ x, y, size = 260, rotate, color = "blue", screen, hero }) => {
  const t = useTheme(), s = size / 260, a = t.cloth[color];
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      <path d={rrect(-66, -260, 132, 260, 22)} fill={t.ink} />
      <g data-vox-hero={hero ? "layar ponsel" : undefined}>
      <path d={rrect(-56, -246, 112, 232, 14)} fill={t.white} />
      {screen ? <g>{screen}<path d="M 46 -236 L 46 -200" stroke={t.white} strokeWidth={4} strokeLinecap="round" /></g> : <>
      <rect x={-18} y={-240} width={36} height={8} rx={4} fill={t.ink} />
      {/* simple app: one card with a bar chart + one accent button (shapes the scene can animate) */}
      <path d={rrect(-44, -214, 88, 96, 10)} fill={a.base} />
      {[0, 1, 2].map((i) => <rect key={i} x={-28 + i * 22} y={-140 - [20, 40, 58][i]} width={14} height={[20, 40, 58][i]} rx={3} fill={t.white} />)}
      <path d={rrect(-44, -104, 88, 18, 9)} fill={t.paperShade} />
      <path d={rrect(-44, -78, 60, 18, 9)} fill={t.paperShade} />
      <path d={rrect(-44, -48, 88, 26, 13)} fill={t.accent.yellow} />
      </>}
      </g>
      <path d="M 56 -236 L 56 -170" stroke={t.cloth.ink.light} strokeWidth={4} strokeLinecap="round" />
    </Place>
  );
};

/** Light bulb (idea). size = bulb height. lit: draws short flat rays. */
export const Bulb: React.FC<Obj & { lit?: boolean }> = ({ x, y, size = 220, rotate, lit = true }) => {
  const t = useTheme(), s = size / 220, g = t.cloth.yellow, metal = t.hair.grey;
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      {lit ? [-60, -30, 0, 30, 60, -90, 90].map((a) => (
        <g key={a} transform={`translate(0 -150) rotate(${a})`}><path d="M 0 -96 L 0 -120" stroke={t.ink} strokeWidth={4} strokeLinecap="round" /></g>
      )) : null}
      <path d="M -62 -150 C -62 -228 62 -228 62 -150 C 62 -112 34 -98 30 -64 L -30 -64 C -34 -98 -62 -112 -62 -150 Z" fill={lit ? g.base : t.cloth.cream.base} />
      <path d="M 18 -206 C 50 -196 60 -160 46 -124 C 40 -110 32 -100 30 -80 L 12 -80 Z" fill={lit ? g.shade : t.cloth.cream.shade} />
      <path d="M -40 -168 Q -40 -196 -14 -204" stroke={t.white} strokeWidth={9} fill="none" strokeLinecap="round" />
      <path d="M -14 -64 L -14 -118 Q -14 -136 -2 -124 Q 8 -112 14 -130 L 14 -64" stroke={g.line} strokeWidth={LW} fill="none" strokeLinejoin="round" />
      <path d={rrect(-34, -66, 68, 46, 8)} fill={metal.base} />
      <path d={rrect(10, -66, 24, 46, 8)} fill={metal.shade} />
      {[-52, -38].map((yy) => <path key={yy} d={`M -34 ${yy} L 34 ${yy}`} stroke={metal.line} strokeWidth={LW} />)}
      <path d="M -20 -20 L 20 -20 L 12 0 L -12 0 Z" fill={t.ink} />
    </Place>
  );
};

/** Coin stack. size = coin DIAMETER (px), count = coins in this one stack (each adds 0.15 × size of height).
 *  loose (default true) adds one coin standing on its edge to the right of the stack (+0.73 × size). For several
 *  stacks draw several <Coins/>; a stack about 0.05–0.06 × figure height wide reads at phone size. */
export const Coins: React.FC<Obj & { count?: number; loose?: boolean }> = ({ x, y, size = 150, count = 5, rotate, loose = true }) => {
  const t = useTheme(), s = size / 150, g = t.cloth.yellow, o = t.cloth.orange;
  const H = 22;
  const coin = (cy: number, k: number) => (
    <g key={k}>
      <path d={`M -75 ${cy} L -75 ${cy - H} A 75 22 0 0 1 75 ${cy - H} L 75 ${cy} A 75 22 0 0 1 -75 ${cy} Z`} fill={o.base} />
      <path d={`M 30 ${cy + 18} A 75 22 0 0 0 75 ${cy} L 75 ${cy - H} A 75 22 0 0 1 30 ${cy - H + 18} Z`} fill={o.shade} />
      <ellipse cx={0} cy={cy - H} rx={75} ry={22} fill={g.base} />
    </g>
  );
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      {Array.from({ length: count }, (_, i) => coin(-22 - i * H, i))}
      <ellipse cx={0} cy={-22 - (count - 1) * H - H} rx={44} ry={12} fill="none" stroke={g.line} strokeWidth={LW} />
      {/* one coin standing in front */}
      {loose ? <g transform="translate(110 0)">
        <ellipse cx={4} cy={-62} rx={58} ry={62} fill={o.shade} />
        <ellipse cx={-4} cy={-62} rx={56} ry={62} fill={g.base} />
        <ellipse cx={-4} cy={-62} rx={38} ry={44} fill="none" stroke={g.line} strokeWidth={LW} />
        <path d="M -30 -100 Q -40 -80 -38 -58" stroke={t.white} strokeWidth={6} fill="none" strokeLinecap="round" />
      </g> : null}
    </Place>
  );
};

/** Bar chart with trend arrow. size = chart width. */
export const BarChart: React.FC<Obj & { values?: number[] }> = ({ x, y, size = 320, values = [0.35, 0.55, 0.48, 0.85], rotate, color = "blue" }) => {
  const t = useTheme(), s = size / 320, c = t.cloth[color];
  const n = values.length, bw = 52, gap = (300 - n * bw) / (n - 1);
  const tops = values.map((v, i) => [-150 + i * (bw + gap) + bw / 2, -v * 300] as [number, number]);
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      {values.map((v, i) => {
        const bx = -150 + i * (bw + gap), h = v * 300;
        return (
          <g key={i}>
            <path d={rrect(bx, -h, bw, h, 8)} fill={i === n - 1 ? t.accent.burnt : c.base} />
            <rect x={bx + bw - 14} y={-h + 6} width={14} height={h - 6} fill={i === n - 1 ? t.cloth.burnt.shade : c.shade} />
          </g>
        );
      })}
      <path d="M -170 2 L 170 2" stroke={t.ink} strokeWidth={6} strokeLinecap="round" />
      <path d={`M ${tops.map(([a, b]) => `${a} ${b - 40}`).join(" L ")}`} stroke={t.ink} strokeWidth={5} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      {(() => { const [ax, ay] = tops[n - 1]; return <path d={`M ${ax - 18} ${ay - 58} L ${ax + 6} ${ay - 44} L ${ax - 14} ${ay - 26}`} stroke={t.ink} strokeWidth={5} fill="none" strokeLinejoin="round" strokeLinecap="round" transform={`rotate(-30 ${ax} ${ay - 40})`} />; })()}
      {tops.slice(0, -1).map(([a, b], i) => <circle key={i} cx={a} cy={b - 40} r={8} fill={t.paper} stroke={t.ink} strokeWidth={4} />)}
    </Place>
  );
};

/** Line chart on a card. size = card width. */
export const LineChart: React.FC<Obj & { points?: number[] }> = ({ x, y, size = 320, points = [0.2, 0.45, 0.3, 0.62, 0.55, 0.85], rotate }) => {
  const t = useTheme(), s = size / 320, card = t.cloth.cream;
  const pts = points.map((v, i) => [-120 + (i * 240) / (points.length - 1), -40 - v * 150] as [number, number]);
  const line = pts.map(([a, b]) => `${a} ${b}`).join(" L ");
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      <path d={rrect(-160, -230, 320, 230, 18)} fill={card.shade} transform="translate(10 10)" />
      <path d={rrect(-160, -230, 320, 230, 18)} fill={card.base} />
      {[-80, -130, -180].map((yy) => <path key={yy} d={`M -130 ${yy} L 130 ${yy}`} stroke={t.paperShade} strokeWidth={3} />)}
      <path d={`M ${line} L ${pts[pts.length - 1][0]} -30 L -120 -30 Z`} fill={t.tint.green} />
      <path d={`M ${line}`} stroke={t.accent.forest} strokeWidth={7} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <circle cx={pts[pts.length - 1][0]} cy={pts[pts.length - 1][1]} r={11} fill={t.accent.burnt} />
    </Place>
  );
};

/** Open laptop, front view. size = base width. */
export const Laptop: React.FC<Obj & { screen?: React.ReactNode }> = ({ x, y, size = 420, rotate, screen, color = "sky" }) => {
  const t = useTheme(), s = size / 420, body = t.hair.grey, sc = t.cloth[color];
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      <path d={roundPoly([[-170, -40], [170, -40], [176, -300], [-176, -300]], 16)} fill={t.ink} />
      <path d={rrect(-158, -286, 316, 232, 6)} fill={sc.base} />
      {screen ?? (
        <g>
          <path d={rrect(-134, -262, 120, 84, 8)} fill={t.white} />
          <path d={rrect(0, -262, 134, 84, 8)} fill={sc.shade} />
          <path d={rrect(-134, -162, 268, 86, 8)} fill={t.white} />
          <path d="M -116 -100 L -60 -130 L -10 -112 L 60 -146 L 110 -126" stroke={t.accent.burnt} strokeWidth={6} fill="none" strokeLinejoin="round" strokeLinecap="round" />
        </g>
      )}
      <circle cx={0} cy={-293} r={3.5} fill={body.shade} />
      {/* deck */}
      <path d={roundPoly([[-180, -42], [180, -42], [210, 0], [-210, 0]], 8)} fill={body.base} />
      <path d="M -210 0 L 210 0 L 206 8 Q 0 14 -206 8 Z" fill={body.shade} />
      <path d="M -40 -12 L 40 -12" stroke={body.line} strokeWidth={4} strokeLinecap="round" />
      <path d="M -150 -34 L 150 -34 M -164 -24 L 164 -24" stroke={body.light} strokeWidth={3} strokeLinecap="round" strokeDasharray="10 7" />
    </Place>
  );
};

/** Desk. overhang (units) moves the left leg inward so seated knees fit under the top. size = desk width; surface height = 0.52 × size (fits a 1000-unit character scaled to the same s). */
export const Desk: React.FC<Obj & { overhang?: number }> = ({ x, y, size = 700, rotate, color = "sand", overhang = 0 }) => {
  const t = useTheme(), s = size / 700, c = t.cloth[color];
  const H = 370;
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      <path d={rrect(-330 + overhang, -H + 30, 22, H - 30, 6)} fill={c.shade} />
      <path d={rrect(120, -H + 30, 200, 240, 10)} fill={c.base} />
      <path d={rrect(286, -H + 30, 34, 240, 10)} fill={c.shade} />
      {[0, 1].map((i) => (
        <g key={i}>
          <path d={`M 130 ${-H + 150 + i * 120} L 280 ${-H + 150 + i * 120}`} stroke={c.line} strokeWidth={LW} />
          <path d={rrect(186, -H + 80 + i * 116, 40, 10, 5)} fill={c.line} />
        </g>
      ))}
      <path d={rrect(300, -H + 270, 22, H - 270, 6)} fill={c.shade} />
      <path d={rrect(-350, -H, 700, 34, 10)} fill={c.base} />
      <path d={rrect(-350, -H + 20, 700, 14, 6)} fill={c.shade} />
      <path d="M -336 -364 L 320 -364" stroke={c.light} strokeWidth={4} strokeLinecap="round" />
    </Place>
  );
};

/** Office chair, side view facing +x. size = seat height (put a seated character's hip at y - size*1.06). */
export const Chair: React.FC<Obj> = ({ x, y, size = 250, rotate, color = "ink" }) => {
  const t = useTheme(), s = size / 250, c = t.cloth[color], metal = t.hair.grey;
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      <path d={rrect(-8, -230, 16, 190, 6)} fill={metal.shade} />
      <path d="M -110 -26 L 110 -26" stroke={metal.base} strokeWidth={14} strokeLinecap="round" />
      {[-104, 0, 104].map((cx) => <circle key={cx} cx={cx} cy={-12} r={12} fill={t.ink} />)}
      <path d={roundPoly([[-120, -266], [120, -266], [112, -226], [-112, -226]], 14)} fill={c.base} />
      <path d={rrect(-120, -238, 240, 12, 6)} fill={c.shade} />
      <path d={capsule(-116, -250, -150, -500, 26)} fill={metal.shade} />
      <path d={roundPoly([[-190, -560], [-126, -560], [-110, -340], [-150, -330]], 22)} fill={c.base} />
      <path d={roundPoly([[-150, -548], [-128, -548], [-114, -350], [-134, -346]], 10)} fill={c.light} />
    </Place>
  );
};

/** Desk lamp (bent arm, cone head). size = total height. on: draws a flat light shape. mode "night" uses the night scene light colour.
 *  facing -1 mirrors the lamp so it shines toward screen-left.
 *  part (r8): the cone must sit BEHIND what it lights, or it paints over the book. Draw <DeskLamp part="light"/> before the
 *  props on the desk and <DeskLamp part="lamp"/> after them (same x/y/size/facing). Default "all" = cone + lamp together. */
export const DeskLamp: React.FC<Obj & { on?: boolean; mode?: SceneMode; facing?: 1 | -1; part?: "all" | "light" | "lamp" }> = ({ x, y, size = 300, rotate, color = "ink", on, mode, facing = 1, part = "all" }) => {
  const t = useTheme(), sc = useScene(), s = size / 300, c = t.cloth[color];
  const cone = on && part !== "lamp" ? <path d="M 63 -170 L 173 -256 L 330 0 L 110 0 Z" fill={mode ? sc[mode].light : t.tint.yellow} /> : null;
  if (part === "light") return <Place x={x} y={y} s={s} rotate={rotate}><g transform={facing < 0 ? "scale(-1 1)" : undefined}>{cone}</g></Place>;
  return (
    <Place x={x} y={y} s={s} rotate={rotate}><g transform={facing < 0 ? "scale(-1 1)" : undefined}>
      {cone}
      <path d={rrect(-70, -22, 140, 22, 11)} fill={c.base} />
      <path d={rrect(20, -22, 50, 22, 11)} fill={c.shade} />
      <path d={capsule(-20, -20, -50, -180, 16)} fill={c.base} />
      <path d={capsule(-50, -180, 70, -270, 16)} fill={c.base} />
      <circle cx={-50} cy={-180} r={14} fill={c.shade} />
      <circle cx={-20} cy={-20} r={12} fill={c.shade} />
      <g transform="translate(80 -262) rotate(-38)">
        <path d="M -30 -20 L 30 -20 L 70 60 L -70 60 Z" fill={c.base} />
        <path d="M -30 -20 L -12 -20 L -34 60 L -70 60 Z" fill={c.shade} />
        <ellipse cx={0} cy={62} rx={70} ry={12} fill={c.line} />
        <ellipse cx={0} cy={64} rx={32} ry={10} fill={on ? t.accent.yellow : t.cloth.cream.base} />
        <path d="M 40 30 L 22 -12" stroke={c.light} strokeWidth={5} strokeLinecap="round" />
      </g>
    </g></Place>
  );
};

/** Potted plant. size = total height. */
export const Plant: React.FC<Obj> = ({ x, y, size = 300, rotate, color = "burnt" }) => {
  const t = useTheme(), s = size / 300, pot = t.cloth[color], g1 = t.cloth.green, g2 = t.cloth.forest;
  const leaf = (a: number, len: number, w: number, tone: { base: string; line: string }, k: number) => (
    <g key={k} transform={`translate(0 -120) rotate(${a})`}>
      <path d={`M 0 0 C ${w} ${-len * 0.3} ${w * 0.8} ${-len * 0.8} 0 ${-len} C ${-w * 0.8} ${-len * 0.8} ${-w} ${-len * 0.3} 0 0 Z`} fill={tone.base} />
      <path d={`M 0 -6 Q ${w * 0.15} ${-len * 0.5} 0 ${-len * 0.88}`} stroke={tone.line} strokeWidth={LW} fill="none" strokeLinecap="round" />
    </g>
  );
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      {leaf(-48, 150, 46, g2, 1)}
      {leaf(40, 160, 46, g2, 2)}
      {leaf(-18, 190, 50, g1, 3)}
      {leaf(16, 150, 40, g1, 4)}
      {leaf(-70, 110, 36, g1, 5)}
      <path d="M -70 -120 L 70 -120 L 54 -6 Q 52 0 44 0 L -44 0 Q -52 0 -54 -6 Z" fill={pot.base} />
      <path d="M 26 -120 L 70 -120 L 54 -6 Q 52 0 44 0 L 14 0 Z" fill={pot.shade} />
      <path d={rrect(-80, -142, 160, 30, 8)} fill={pot.base} />
      <path d={rrect(40, -142, 40, 30, 8)} fill={pot.shade} />
      <path d="M -66 -130 L 20 -130" stroke={pot.light} strokeWidth={5} strokeLinecap="round" />
    </Place>
  );
};

/** Small shop / warung. size = building width. */
export const Shop: React.FC<Obj> = ({ x, y, size = 520, rotate, color = "burnt" }) => {
  const t = useTheme(), s = size / 520, wall = t.cloth.cream, aw = t.cloth[color], roof = t.cloth.ink;
  const stripes = 8;
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      {/* wall + flat shade on the right side wall */}
      <path d={rrect(-250, -420, 500, 420, 6)} fill={wall.base} />
      <path d="M 196 -420 L 250 -420 L 250 0 L 196 0 Z" fill={wall.shade} />
      <path d={rrect(-270, -470, 540, 56, 10)} fill={roof.base} />
      {/* sign */}
      <path d={rrect(-150, -458, 300, 34, 8)} fill={t.accent.yellow} />
      <circle cx={-120} cy={-441} r={9} fill={aw.base} />
      <path d="M -96 -441 L 60 -441" stroke={t.cloth.yellow.line} strokeWidth={6} strokeLinecap="round" />
      {/* awning: N stripes, each stripe a trapezoid ending in its own scallop, colours alternate */}
      {Array.from({ length: stripes }, (_, i) => {
        const x0t = -280 + (560 / stripes) * i, x1t = x0t + 560 / stripes;
        const x0b = -296 + (592 / stripes) * i, x1b = x0b + 592 / stripes;
        const f = i % 2 === 0 ? aw.base : wall.base;
        return <path key={i} d={`M ${x0t} -414 L ${x1t} -414 L ${x1b} -334 A ${(x1b - x0b) / 2} 24 0 0 1 ${x0b} -334 Z`} fill={f} />;
      })}
      <path d="M -280 -414 L 280 -414 L 284 -398 L -284 -398 Z" fill={aw.shade} />
      {/* window with shelves of goods */}
      <path d={rrect(-220, -280, 250, 190, 8)} fill={t.cloth.sky.base} />
      {[-226, -160].map((yy, r) => (
        <g key={yy}>
          <rect x={-220} y={yy + 50} width={250} height={8} fill={t.cloth.sky.shade} />
          {[0, 1, 2, 3, 4, 5].map((i) => {
            const cols = [t.accent.burnt, t.accent.yellow, t.accent.green, t.accent.pink, t.accent.orange, t.accent.blue];
            const h = [36, 26, 40, 30, 22, 34][(i + r) % 6];
            return <path key={i} d={rrect(-206 + i * 38, yy + 50 - h, 26, h, 5)} fill={cols[(i + r * 2) % 6]} />;
          })}
        </g>
      ))}
      <path d="M -210 -270 L -150 -270" stroke={t.white} strokeWidth={5} strokeLinecap="round" />
      {/* door */}
      <path d={rrect(70, -270, 130, 270, 8)} fill={aw.shade} />
      <path d={rrect(86, -250, 98, 120, 6)} fill={t.cloth.sky.base} />
      <circle cx={176} cy={-120} r={7} fill={t.accent.yellow} />
      {/* step */}
      <path d={rrect(-270, -14, 540, 18, 6)} fill={t.paperShade} />
    </Place>
  );
};

/** Chair `size` that puts the seat top at `seatTop` px above the floor (see seatHeightFor in Character.tsx). */
export const chairSizeFor = (seatTop: number) => (seatTop * 250) / 266;
/** Desk surface height (px above the floor) for a Desk of `size`. */
export const deskTop = (size: number) => (370 * size) / 700;

/** Laptop seen from the side (for side-view characters typing). Faces screen-left (user on the left).
 *  size = base length. Origin = bottom-centre of the base. */
export const LaptopSide: React.FC<Obj & { open?: number }> = ({ x, y, size = 220, rotate, open = 104 }) => {
  const t = useTheme(), s = size / 220, body = t.hair.grey;
  return (
    <Place x={x} y={y} s={s} rotate={rotate}>
      <g transform={`translate(104 -12) rotate(${open - 90})`}>
        <path d={rrect(-6, -200, 14, 204, 7)} fill={body.shade} />
        <path d={rrect(-10, -192, 5, 184, 2)} fill={t.cloth.sky.base} />
      </g>
      <path d={rrect(-110, -16, 222, 16, 6)} fill={body.base} />
      <path d={rrect(-110, -6, 222, 6, 3)} fill={body.shade} />
    </Place>
  );
};
