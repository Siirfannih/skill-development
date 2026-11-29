// parts.tsx: hands, heads, hair, shoes. All drawn in local frames, all colours from the Tone passed in.
import React from "react";
import type { Tone } from "./color";
import type { HandShape, View, Eyes } from "./poses";
import { capsule } from "./geom";
import { RIG } from "./rig";

const LW = 2.6; // detail line width in rig units (≈ 1.4 px when the figure is 540 px tall)

// ---------- HANDS ----------
// Frame: origin = wrist, +y = toward the fingertips, thumb on +x (mirror = thumb on -x).
export const Hand: React.FC<{ shape: HandShape; skin: Tone; mirror?: boolean }> = ({ shape, skin, mirror }) => {
  const f = skin.base, l = skin.line;
  const line = { stroke: l, strokeWidth: LW / RIG.hand + 0.4, strokeLinecap: "round" as const, fill: "none" };
  let body: React.ReactNode;
  if (shape === "open") {
    body = (
      <>
        <path d={capsule(17, 12, 40, -8, 15)} fill={f} />
        {[-17, -6, 5, 15].map((a, i) => {
          const len = [36, 44, 42, 34][i], x0 = [-14, -5, 4, 12][i];
          const r = (a * Math.PI) / 180;
          return <path key={i} d={capsule(x0, 30, x0 + len * Math.sin(r), 30 + len * Math.cos(r), 12.5)} fill={f} />;
        })}
        <path d="M -21 4 Q -23 34 -4 40 Q 16 42 21 22 Q 22 4 14 -2 Z" fill={f} />
        <path d="M -8 28 Q 2 18 10 8" {...line} />
      </>
    );
  } else if (shape === "point") {
    body = (
      <>
        <path d="M -20 0 Q -23 38 -6 42 L 12 42 Q 22 38 21 20 Q 20 2 12 -2 Z" fill={f} />
        <path d={capsule(-11, 34, -12, 84, 13)} fill={f} />
        <path d={capsule(18, 16, 4, 34, 12)} fill={f} />
        <path d="M -3 30 L -3 42 M 8 30 L 8 40" {...line} />
        <path d="M 4 34 Q 12 30 18 18" {...line} />
      </>
    );
  } else if (shape === "fist") {
    body = (
      <>
        <path d="M -21 0 Q -24 44 -4 46 L 12 46 Q 23 42 22 20 Q 21 2 12 -2 Z" fill={f} />
        <path d="M -12 32 L -12 44 M -1 34 L -1 46 M 10 32 L 10 44" {...line} />
        <path d={capsule(19, 10, 2, 26, 12)} fill={f} />
        <path d="M 2 26 Q 12 22 19 12" {...line} />
      </>
    );
  } else if (shape === "hold") {
    // gripping an edge: palm + thumb in FRONT of the prop; the fingers are behind it (not drawn)
    body = (
      <>
        <path d="M -17 -2 Q -20 26 -10 36 L 8 36 Q 18 30 17 14 Q 16 0 9 -3 Z" fill={f} />
        <path d={capsule(13, 14, 4, 46, 12)} fill={f} />
        <path d="M -8 30 Q 0 36 6 30" {...line} />
      </>
    );
  } else if (shape === "pinch") {
    // thumb tip meets the curled index finger at (6, 56): the grip point (HAND_GRIP.pinch). Other fingers curled like a fist.
    body = (
      <>
        <path d="M -20 0 Q -23 34 -10 42 L 6 42 Q 18 38 19 18 Q 19 2 11 -2 Z" fill={f} />
        <path d={capsule(-8, 34, 3, 64, 12.5)} fill={f} />
        <path d={capsule(17, 10, 8, 62, 12)} fill={f} />
        <path d="M -13 30 L -12 40" {...line} />
        <path d="M 6 46 Q 9 54 6 60" {...line} />
      </>
    );
  } else if (shape === "cup") {
    // palm up, seen from the front: wide shallow palm, short curled finger row on top, thumb on +x. The prop is drawn ON it.
    body = (
      <>
        <path d="M -18 -2 Q -26 22 -24 40 Q -10 52 10 50 Q 26 44 24 22 Q 20 2 10 -2 Z" fill={f} />
        <path d={capsule(-22, 38, 22, 40, 13)} fill={skin.shade} />
        <path d={capsule(20, 14, 28, 34, 11)} fill={f} />
        <path d="M -10 39 L -9 44 M 2 40 L 3 45 M 13 39 L 13 44" {...line} />
      </>
    );
  } else {
    // relaxed: slim palm, fingers gently curled, thumb forward
    body = (
      <>
        <path d="M -16 -2 Q -18 28 -14 46 Q -6 58 4 56 Q 14 50 16 30 Q 17 4 10 -2 Z" fill={f} />
        <path d={capsule(14, 10, 20, 32, 10)} fill={f} />
        <path d="M -6 32 L -4 50 M 4 32 L 6 48" {...line} />
      </>
    );
  }
  return <g transform={`scale(${mirror ? -RIG.hand : RIG.hand} ${RIG.hand})`}>{body}</g>;
};

/** Where a held prop sits in the hand frame (already scaled). */
export const HAND_CENTER: [number, number] = [0, 30 * RIG.hand];
/** Grip point per hand shape (hand frame, scaled): where holdL/holdR props sit. pinch = fingertips, cup = on the palm. */
export const HAND_GRIP: Record<HandShape, [number, number]> = {
  relaxed: HAND_CENTER, fist: HAND_CENTER, point: HAND_CENTER, open: HAND_CENTER, hold: HAND_CENTER,
  pinch: [5 * RIG.hand, 66 * RIG.hand], cup: [0, 30 * RIG.hand],
};

// ---------- SHOES ----------
// Frame: origin = ankle; the shoe is level with the ground; toe points toward +x.
export const Shoe: React.FC<{ tone: Tone; view: View }> = ({ tone, view }) =>
  view === "side" ? (
    <g>
      <path d="M -30 -8 Q -34 30 -22 36 L 84 36 Q 98 32 88 16 Q 74 2 40 -2 L 26 -10 Z" fill={tone.base} />
      <rect x={-28} y={30} width={118} height={10} rx={5} fill={tone.shade} />
      <path d="M 14 2 L 26 12 M 4 4 L 16 14" stroke={tone.light} strokeWidth={4} strokeLinecap="round" />
    </g>
  ) : (
    <g>
      <path d="M -30 -8 Q -34 28 -22 36 L 58 36 Q 72 32 64 16 Q 52 2 24 -2 L 16 -10 Z" fill={tone.base} />
      <rect x={-28} y={30} width={92} height={10} rx={5} fill={tone.shade} />
    </g>
  );

// ---------- HEAD ----------
// Frame: origin = top of the neck; the face grows upward (y negative). Face ≈ 96 wide, 128 tall.
// turn 0 = front, 1 = three-quarter toward +x (mirror for -1). Three-quarter is the default: the reference
// shows almost every head turned, a frontal symmetric face reads as an emoji.
export type HairStyle = "short" | "curly" | "wavy" | "long" | "bun" | "hijab" | "buzz";

const FACE = "M -48 -72 C -50 -132 48 -132 48 -72 L 46 -44 C 42 -14 22 4 0 4 C -22 4 -42 -14 -46 -44 Z";
const FACE34 = "M -50 -74 C -52 -134 46 -134 50 -78 C 52 -64 57 -58 55 -50 C 53 -46 49 -46 48 -42 C 44 -14 30 4 8 4 C -20 4 -40 -12 -46 -36 C -50 -48 -50 -60 -50 -74 Z";

const HAIR_FRONT: Record<Exclude<HairStyle, "hijab">, string> = {
  short: "M -52 -64 C -60 -96 -56 -122 -40 -136 C -38 -150 -20 -158 -8 -150 C 2 -164 26 -162 34 -150 C 50 -152 64 -136 58 -118 C 66 -104 60 -80 54 -66 C 50 -84 44 -96 34 -102 C 30 -94 22 -88 10 -86 C 14 -96 10 -102 4 -104 C -12 -98 -30 -100 -40 -104 C -46 -94 -50 -80 -52 -64 Z",
  wavy: "M -50 -62 C -64 -110 -52 -150 -16 -160 C -2 -184 40 -180 54 -158 C 72 -150 74 -120 64 -104 C 68 -90 62 -76 54 -64 C 52 -86 42 -100 28 -102 C 24 -90 8 -86 -4 -98 C -20 -88 -36 -90 -42 -98 C -48 -88 -50 -76 -50 -62 Z",
  buzz: "M -50 -74 C -52 -134 50 -134 50 -74 C 44 -98 30 -108 0 -110 C -30 -108 -44 -98 -50 -74 Z",
  long: "M -56 -30 C -66 -120 -34 -150 0 -148 C 40 -148 66 -118 58 -30 C 54 -64 48 -88 30 -102 C 18 -98 4 -100 -6 -110 C -20 -94 -44 -78 -56 -30 Z",
  bun: "M -52 -68 C -58 -136 56 -136 52 -68 C 46 -96 26 -108 2 -108 C -20 -108 -44 -98 -52 -68 Z",
  curly: "",
};
const CURLS: [number, number, number][] = [[-52, -72, 17], [-50, -100, 21], [-34, -124, 23], [-10, -138, 24], [16, -140, 23], [40, -128, 22], [56, -104, 19], [58, -80, 14], [-20, -112, 20], [12, -116, 20], [36, -106, 16], [-38, -98, 14]];

export const hairBack = (style: HairStyle, hair: Tone, turn: number, cloth?: Tone): React.ReactNode => {
  const dx = turn * -8;
  switch (style) {
    case "long":
      return <path transform={`translate(${dx} 0)`} d="M -62 -76 C -70 -160 66 -160 62 -76 C 64 -10 74 50 60 92 Q 0 104 -60 92 C -74 50 -64 -10 -62 -76 Z" fill={hair.shade} />;
    case "bun":
      return <circle cx={dx + turn * -30} cy={turn ? -126 : -146} r={30} fill={hair.base} />;
    case "hijab":
      return cloth ? <path transform={`translate(${dx * 0.5} 0)`} d="M -66 -76 C -72 -164 72 -164 66 -76 C 70 -20 88 30 118 92 Q 0 130 -118 92 C -88 30 -70 -20 -66 -76 Z" fill={cloth.shade} /> : null;
    default:
      return null;
  }
};

export const hairFront = (style: HairStyle, hair: Tone, turn: number, cloth?: Tone, ink?: string): React.ReactNode => {
  const dx = turn * -6;
  const hl = hair.light;
  const glint = (d: string, w = 5) => <path d={d} stroke={hl} strokeWidth={w} strokeLinecap="round" fill="none" />;
  if (style === "hijab") {
    return cloth ? (
      <g transform={`translate(${dx * 0.5} 0)`}>
        <path fillRule="evenodd" d={`M -64 -72 C -68 -158 68 -158 64 -72 C 68 -10 96 40 112 92 Q 0 122 -112 92 C -96 40 -68 -10 -64 -72 Z M -44 -76 C -46 -120 46 -120 44 -76 C 44 -38 28 -10 ${turn * 6} -10 C -28 -10 -44 -38 -44 -76 Z`} fill={cloth.base} />
        <path d="M -40 -134 Q 0 -150 40 -134" stroke={cloth.light} strokeWidth={6} strokeLinecap="round" fill="none" />
        <path d="M -62 30 Q -20 60 40 44 M 50 10 Q 76 50 90 80" stroke={ink ?? cloth.line} strokeWidth={3} fill="none" strokeLinecap="round" />
      </g>
    ) : null;
  }
  if (style === "curly") {
    return (
      <g transform={`translate(${dx} 0)`}>
        <path d="M -52 -68 C -50 -100 -20 -108 0 -106 C 26 -108 50 -98 56 -70 L 60 -112 L -56 -112 Z" fill={hair.base} />
        {CURLS.map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r} fill={hair.base} />)}
        {glint("M -24 -146 Q -8 -154 8 -150")}
        {glint("M 28 -130 Q 38 -134 46 -126", 4)}
      </g>
    );
  }
  const glints: Record<string, string> = {
    short: "M -24 -142 Q 2 -154 30 -142",
    wavy: "M -8 -158 Q 20 -170 44 -152 M 14 -134 Q 30 -140 44 -130",
    long: "M -28 -134 Q -6 -146 18 -140",
    bun: "M -26 -124 Q 0 -134 26 -124",
    buzz: "",
  };
  return (
    <g transform={`translate(${dx} 0)`}>
      {turn !== 0 && style !== "long" && style !== "buzz" ? <ellipse cx={-34} cy={-96} rx={24} ry={34} fill={hair.base} /> : null}
      <path d={HAIR_FRONT[style]} fill={hair.base} />
      {glints[style] ? glint(glints[style]) : null}
    </g>
  );
};

// ---------- HEADGEAR (r9) ----------
// Hats and helmets live in the HEAD frame (same pivot as the face), so they turn and tilt with the head and never float.
// Built-ins: "helmet" (open-face motorbike helmet: shell + ear flap, peak, strap; hides front hair), "caping" (conical
// farmer's hat; its brim throws a flat shade band on the forehead). Any other node is drawn in the head frame after the
// hair: face ≈ x −50..55, y −132..4, hair top ≈ −160, eyes at y −56, ear at (−36, −58) in three-quarter (face looks to +x).
export type Headgear = "helmet" | "caping";
const FACE_CLIP = (t34: boolean) => (t34 ? FACE34 : FACE);
export const headgearHidesHair = (g: unknown) => g === "helmet";

const helmet = (t34: boolean, c: Tone, ink: string) => t34 ? (
  <g>
    <path d="M -68 -38 C -80 -112 -60 -172 2 -174 C 56 -174 74 -136 68 -96 L 22 -94 C 2 -94 -12 -86 -20 -68 L -28 -34 Q -50 -26 -68 -38 Z" fill={c.base} />
    <path d="M 30 -170 C 62 -158 74 -130 68 -96 L 42 -95 C 48 -124 46 -150 30 -170 Z" fill={c.shade} />
    <path d="M -66 -60 Q -50 -50 -30 -54" stroke={c.shade} strokeWidth={10} strokeLinecap="round" fill="none" />
    <path d={"M 8 -106 L 82 -104 Q 90 -103 88 -96 L 84 -90 L 12 -92 Q 4 -94 8 -106 Z"} fill={ink} />
    <path d="M -46 -132 Q -30 -160 2 -164" stroke={c.light} strokeWidth={8} strokeLinecap="round" fill="none" />
    <path d="M -24 -42 Q -12 -10 12 2" stroke={ink} strokeWidth={3} strokeLinecap="round" fill="none" />
  </g>
) : (
  <g>
    <path d="M -68 -40 C -76 -122 -50 -174 0 -174 C 50 -174 76 -122 68 -40 Q 56 -30 46 -44 L 46 -90 Q 0 -102 -46 -90 L -46 -44 Q -56 -30 -68 -40 Z" fill={c.base} />
    <path d="M 26 -170 C 60 -156 76 -110 68 -40 Q 56 -30 46 -44 L 46 -90 Q 40 -140 26 -170 Z" fill={c.shade} />
    <path d="M -52 -104 Q 0 -116 52 -104 L 54 -94 Q 0 -106 -54 -94 Z" fill={ink} />
    <path d="M -44 -132 Q -30 -160 0 -166" stroke={c.light} strokeWidth={8} strokeLinecap="round" fill="none" />
    <path d="M -46 -44 Q -30 0 0 4 Q 30 0 46 -44" stroke={ink} strokeWidth={3} strokeLinecap="round" fill="none" />
  </g>
);

const caping = (t34: boolean, c: Tone, skin: Tone, id: string) => {
  const ax = t34 ? -8 : 0;
  return (
    <g>
      {/* brim shadow on the forehead: the hat sits ON the head */}
      <clipPath id={id}><path d={FACE_CLIP(t34)} /></clipPath>
      <rect x={-60} y={-140} width={130} height={34} fill={skin.shade} clipPath={`url(#${id})`} />
      <path d={`M -176 -118 L ${ax} -254 L 168 -122 Q 0 -94 -176 -118 Z`} fill={c.base} />
      <path d={`M ${ax} -254 L 168 -122 Q 100 -108 44 -104 Z`} fill={c.shade} />
      <path d="M -176 -118 Q 0 -94 168 -122 Q 0 -84 -176 -118 Z" fill={c.line} />
      <path d={`M -118 -150 Q -2 -132 112 -152 M -62 -194 Q -4 -184 56 -196`} stroke={c.line} strokeWidth={3} fill="none" strokeLinecap="round" />
      <path d={`M -132 -146 L ${ax - 40} -222`} stroke={c.light} strokeWidth={8} strokeLinecap="round" />
    </g>
  );
};

export const headgearNode = (g: Headgear | React.ReactNode, t34: boolean, c: Tone, skin: Tone, ink: string, id: string): React.ReactNode =>
  g === "helmet" ? helmet(t34, c, ink) : g === "caping" ? caping(t34, c, skin, id) : g;

export const Head: React.FC<{
  turn: number; skin: Tone; hair: Tone; hairStyle: HairStyle; headwear?: Tone;
  eyes: Eyes; look: number; glasses?: boolean; smile?: boolean; ink: string; noBack?: boolean;
  headgear?: Headgear | React.ReactNode; gearTone?: Tone; gearId?: string;
}> = ({ turn, skin, hair, hairStyle, headwear, eyes, look, glasses, smile, ink, noBack, headgear, gearTone, gearId }) => {
  const t34 = turn !== 0;
  const ex = t34 ? [6, 32] : [-17, 17];
  const eyeY = -56;
  const lx = look * 4;
  const hijab = hairStyle === "hijab";
  const face = (
    <g>
      {noBack || headgearHidesHair(headgear) && hairStyle !== "long" ? null : hairBack(hairStyle, hair, t34 ? 1 : 0, headwear)}
      {!hijab && (t34 ? <ellipse cx={-36} cy={-58} rx={9} ry={13} fill={skin.base} /> : (
        <>
          <ellipse cx={-48} cy={-58} rx={7} ry={12} fill={skin.base} />
          <ellipse cx={48} cy={-58} rx={7} ry={12} fill={skin.base} />
        </>
      ))}
      <path d={t34 ? FACE34 : FACE} fill={skin.base} />
      {t34 && !hijab ? <path d="M -36 -64 Q -31 -58 -36 -52" stroke={skin.line} strokeWidth={LW} fill="none" strokeLinecap="round" /> : null}
      {eyes === "dots" && ex.map((x, i) => <ellipse key={i} cx={x + lx} cy={eyeY} rx={4.2} ry={5} fill={ink} />)}
      {eyes === "down" && ex.map((x, i) => <ellipse key={i} cx={x + lx} cy={eyeY + 5} rx={4.4} ry={2.6} fill={ink} />)}
      {eyes === "closed" && ex.map((x, i) => <path key={i} d={`M ${x - 7} ${eyeY - 1} Q ${x} ${eyeY + 5} ${x + 7} ${eyeY - 1}`} stroke={ink} strokeWidth={3} fill="none" strokeLinecap="round" />)}
      {smile ? <path d={t34 ? "M 14 -28 Q 24 -21 32 -29" : "M -8 -28 Q 0 -21 8 -28"} stroke={ink} strokeWidth={3} fill="none" strokeLinecap="round" /> : null}
      {headgearHidesHair(headgear) ? null : hairFront(hairStyle, hair, t34 ? 1 : 0, headwear, ink)}
      {glasses ? (
        <g stroke={ink} strokeWidth={3} fill="none">
          {ex.map((x, i) => <circle key={i} cx={x} cy={eyeY} r={t34 && i === 0 ? 12 : 14} />)}
          <path d={`M ${ex[0] + (t34 ? 12 : 14)} ${eyeY - 2} Q ${(ex[0] + ex[1]) / 2} ${eyeY - 7} ${ex[1] - 14} ${eyeY - 2}`} />
          {t34 ? <path d={`M ${ex[0] - 12} ${eyeY - 2} L -34 -62`} /> : <path d={`M ${ex[0] - 14} ${eyeY - 2} L -47 -62 M ${ex[1] + 14} ${eyeY - 2} L 47 -62`} />}
        </g>
      ) : null}
      {headgear ? headgearNode(headgear, t34, gearTone ?? hair, skin, ink, gearId ?? "vgear") : null}
    </g>
  );
  return turn < 0 ? <g transform="scale(-1 1)">{face}</g> : face;
};
