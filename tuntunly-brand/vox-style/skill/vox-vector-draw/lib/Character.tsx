// Character.tsx: flat-vector person rig (Vox / editorial explainer look).
// `height` = px from shoe sole to hair top of a standing figure. Proportions live in rig.ts.
// Every body part is its own <g> with the pivot at its joint. Angle convention: see poses.ts.
import React from "react";
import type { Tone } from "./color";
import { useTheme, type ClothName, type HairColor, type SkinName } from "./theme";
import { taper, dir, safeId, capsule } from "./geom";
import type { Pose } from "./poses";
import { RIG } from "./rig";
import { Hand, HAND_CENTER, HAND_GRIP, Head, Shoe, hairBack, type HairStyle, type Headgear } from "./parts";

export { RIG };
export type Top = "tee" | "hoodie" | "shirt" | "sweater";
export type Bottom = "pants" | "skirt" | "longSkirt";
export type Build = "slim" | "regular" | "broad";
/** Body width per build: torso/hip width factor and limb thickness factor. Vary builds inside one cast. */
export const BUILD: Record<Build, { w: number; limb: number }> = { slim: { w: 0.84, limb: 0.86 }, regular: { w: 1, limb: 1 }, broad: { w: 1.14, limb: 1.1 } };

export type CharacterProps = {
  x: number; y: number;
  height?: number;              // px of the standing figure (default RIG.total = 1 unit per px)
  pose: Pose & { breath?: number };
  skin?: SkinName; hair?: HairColor; hairStyle?: HairStyle; build?: Build;
  top?: Top; topColor?: ClothName; collarColor?: ClothName;
  bottom?: Bottom; bottomColor?: ClothName; shoeColor?: ClothName;
  headwearColor?: ClothName;    // hijab colour (hairStyle "hijab")
  /** r9: hat/helmet drawn in the head frame (turns and tilts with the head). "helmet" | "caping" | any node in head units
   *  (see parts.tsx HEADGEAR). Colour = headgearColor (default yellow helmet, sand caping). */
  headgear?: Headgear | React.ReactNode; headgearColor?: ClothName;
  glasses?: boolean; smile?: boolean;
  flip?: boolean;               // mirror (side view then faces screen-left)
  anchor?: "feet" | "hip";      // feet: lowest shoe touches y. hip: pelvis sits at y (chairs)
  shadow?: boolean;             // flat contact shadow under the feet
  holdL?: React.ReactNode; holdR?: React.ReactNode; // levelled props at the hand centre, drawn under the fingers
  holdBoth?: React.ReactNode;   // one prop between both hands (e.g. an open book), drawn under the hands
  /** Draw only part of the figure, for layering with furniture: render "body" → desk/counter + props on it → "hands"
   *  (same props both times). The hands then sit ON the surface instead of being cut by it. Default "all". */
  layer?: "all" | "body" | "hands";
  /** r8, for the scene check (harness/render.mjs --check): a stable name for this person (default from x/y),
   *  `cropOk` = this figure is meant to be cut by the frame edge (crowd extra), `allowTouch` = its hands may touch others (handshake, hug). */
  name?: string; cropOk?: boolean; allowTouch?: boolean;
  /** r9: a deliberately small background person (far in a landscape, crowd filler): skipped by the SCALE check. */
  extra?: boolean;
  /** r11: where the FAR hand (side view, or an arm drawn behind) is painted when layering. "hands" (default) = with the
   *  near hands, over the props; "body" = with the body, so a prop held on the far side (drawn BEFORE the body: a bag in
   *  the far hand) stays behind the figure and the far fist still closes over its handle. */
  farHand?: "body" | "hands";
  /** library (2026-11-29): child proportions. Head × KID.head, legs × KID.leg (head ≈ 1/4.6 of the drawn height, short
   *  legs). `height` keeps its meaning (px of RIG.total units); the drawn child is ≈ 0.95 × height tall. Default false. */
  kid?: boolean;
};
/** Child proportions used by `kid` (library/cast.tsx Dika, Ayu). */
export const KID = { head: 1.36, leg: 0.76 } as const;

/** A copy of a tone whose base is the shade: far limbs in side view, the shaded arm in front view. */
const darker = (t: Tone): Tone => ({ base: t.shade, shade: t.line, light: t.base, line: t.line });

const TORSO_FRONT = "M -124 8 L 124 8 C 120 -80 122 -160 136 -226 C 144 -262 150 -290 120 -306 L 40 -324 Q 0 -314 -40 -324 L -120 -306 C -150 -290 -144 -262 -136 -226 C -122 -160 -120 -80 -124 8 Z";
const TORSO_SIDE = "M -76 8 L 80 8 C 86 -80 96 -180 86 -262 C 80 -306 52 -326 16 -330 L -24 -330 C -62 -324 -84 -296 -84 -246 C -80 -170 -76 -80 -76 8 Z";

// ---------- forward kinematics (exported helpers let scenes place desks/props at the hands) ----------
type Arm = { sh: number; el: number; wr: number; fl: number; sx: number; sy: number; wx: number; wy: number; ha: number };
const armFK = (P: Pose, which: "L" | "R", bw = 1): Arm => {
  const side = P.view === "side";
  const sh = which === "L" ? P.shoulderL : P.shoulderR, el = which === "L" ? P.elbowL : P.elbowR, wr = which === "L" ? P.wristL : P.wristR;
  const sx = side ? (which === "L" ? -14 : RIG.shoulderXSide) : (which === "L" ? -RIG.shoulderX : RIG.shoulderX) * bw;
  const fl = RIG.fore * ((which === "L" ? P.foreL : P.foreR) ?? 1);
  const e = dir(sh, RIG.upper), w = dir(sh + el, fl);
  return { sh, el, wr, fl, sx, sy: RIG.shoulderY, wx: sx + e[0] + w[0], wy: RIG.shoulderY + e[1] + w[1], ha: sh + el + wr };
};
const legBottom = (hip: number, knee: number, k = 1) => RIG.hipY + dir(hip, RIG.thigh * k)[1] + dir(hip + knee, RIG.shin * k)[1] + RIG.foot;
const rootOffset = (P: Pose, anchor?: "feet" | "hip", kid?: boolean) => {
  const k = kid ? KID.leg : 1;
  const lowest = P.legs === "crossed" ? 196 : P.legs === "seated" ? RIG.hipY + 30 + RIG.shin * k + RIG.foot : Math.max(legBottom(P.hipL, P.kneeL, k), legBottom(P.hipR, P.kneeR, k));
  return anchor === "hip" ? -(P.lift ?? 0) : -lowest - (P.lift ?? 0);
};

/** Torso frame of a placed character: toScene(hx, hy) maps torso units → scene px; toTorso(X, Y) is the inverse
 *  (used by handAt / pointAt in aim.ts). Breathing scale is ignored (< 1 %). */
export const torsoFrame = (p: Pick<CharacterProps, "x" | "y" | "height" | "pose" | "anchor" | "flip" | "kid">) => {
  const s = (p.height ?? RIG.total) / RIG.total, P = p.pose, r = (P.torso * Math.PI) / 180, root = rootOffset(P, p.anchor, p.kid);
  const toScene = (hx: number, hy: number) => {
    const x = hx * Math.cos(r) - hy * Math.sin(r), y = hx * Math.sin(r) + hy * Math.cos(r) + root;
    return { x: p.x + (p.flip ? -x : x) * s, y: p.y + y * s };
  };
  const toTorso = (X: number, Y: number) => {
    const x = ((X - p.x) / s) * (p.flip ? -1 : 1), y = (Y - p.y) / s - root;
    return { x: x * Math.cos(r) + y * Math.sin(r), y: -x * Math.sin(r) + y * Math.cos(r) };
  };
  return { s, toScene, toTorso };
};

/** Hand centres in scene px for a character drawn with the same x, y, height, pose, anchor, flip. */
export const handPositions = (p: Pick<CharacterProps, "x" | "y" | "height" | "pose" | "anchor" | "flip" | "build" | "kid">) => {
  const s = (p.height ?? RIG.total) / RIG.total, P = p.pose, r = (P.torso * Math.PI) / 180, root = rootOffset(P, p.anchor, p.kid);
  const toScene = (hx: number, hy: number) => {
    const x = hx * Math.cos(r) - hy * Math.sin(r), y = hx * Math.sin(r) + hy * Math.cos(r) + root;
    return { x: p.x + (p.flip ? -x : x) * s, y: p.y + y * s };
  };
  const at = (which: "L" | "R") => {
    const a = armFK(P, which, P.view === "side" ? 1 : BUILD[p.build ?? "regular"].w);
    const c = dir(a.ha, HAND_CENTER[1]);
    // grip point of the current hand shape (pinch = fingertips), rotated like the hand
    const g = HAND_GRIP[which === "L" ? P.handL : P.handR] ?? HAND_CENTER;
    const gx = P.view !== "side" && which === "R" ? -g[0] : g[0], ra = (-a.ha * Math.PI) / 180;
    const grip = toScene(a.wx + gx * Math.cos(ra) - g[1] * Math.sin(ra), a.wy + gx * Math.sin(ra) + g[1] * Math.cos(ra));
    return { ...toScene(a.wx + c[0], a.wy + c[1]), grip };
  };
  return { L: at("L"), R: at("R") };
};

/** Pelvis y for a character of `height` px sitting (thighs level) on a seat whose top is at seatTopY. */
export const seatedHipY = (seatTopY: number, height: number = RIG.total) => seatTopY - (RIG.thighW[0] / 2 + RIG.hipY) * (height / RIG.total);
/** Seat-top height (px above the floor) that lets a seated character of `height` px keep both feet on the floor. */
export const seatHeightFor = (height: number = RIG.total) => (RIG.shin + RIG.foot - RIG.thighW[0] / 2) * (height / RIG.total);

export const Character: React.FC<CharacterProps> = (p) => {
  const t = useTheme();
  const uid = safeId(React.useId());
  const P = p.pose;
  const side = P.view === "side";
  const turn = side ? 1 : P.turn ?? 1;
  const skin = t.skin[p.skin ?? "tan"];
  const hair = t.hair[p.hair ?? "black"];
  const top = t.cloth[p.topColor ?? "blue"];
  const bot = t.cloth[p.bottomColor ?? "ink"];
  const shoe = t.cloth[p.shoeColor ?? "ink"];
  const collar = t.cloth[p.collarColor ?? "ink"];
  const headwear = t.cloth[p.headwearColor ?? "forest"];
  const topKind: Top = p.top ?? "tee";
  const longSleeve = topKind !== "tee";
  const ribbed = topKind === "hoodie" || topKind === "sweater";
  const bottom: Bottom = p.bottom ?? "pants";
  const crossed = P.legs === "crossed";
  const seatedF = P.legs === "seated" && P.view !== "side";
  const layer = p.layer ?? "all", bodyOn = layer !== "hands", handsOn = layer !== "body";
  const s = (p.height ?? RIG.total) / RIG.total;
  const lift = P.lift ?? 0;
  const rootY = rootOffset(P, p.anchor, p.kid);
  const LK = p.kid ? KID.leg : 1, thighL = RIG.thigh * LK, shinL = RIG.shin * LK;
  const B = BUILD[p.build ?? "regular"], bw = side ? 1 : B.w, lw = B.limb;
  const INK = { stroke: t.ink, strokeWidth: 3, fill: "none", strokeLinecap: "round" as const, strokeLinejoin: "round" as const };

  // ---- LEGS
  const leg = (which: "L" | "R") => {
    const hip = which === "L" ? P.hipL : P.hipR, knee = which === "L" ? P.kneeL : P.kneeR;
    const foot = which === "L" ? P.footL : P.footR;
    const far = side && which === "L";
    const bare = bottom === "skirt" && !side;
    const legTone = bare ? skin : bot;
    const cloth = far ? darker(legTone) : legTone;
    const sh = far ? darker(shoe) : shoe;
    const hx = side ? (which === "L" ? -RIG.hipXSide : RIG.hipXSide) : (which === "L" ? -RIG.hipX : RIG.hipX) * bw;
    const slim = bare ? -34 : 0;
    const toe = side ? 1 : which === "L" ? -1 : 1;
    return (
      <g key={which} transform={`translate(${hx} ${RIG.hipY}) rotate(${-hip})`}>
        <path d={taper(thighL, (RIG.thighW[0] + slim) * lw, (RIG.thighW[1] + slim) * lw)} fill={cloth.base} />
        <g transform={`translate(0 ${thighL}) rotate(${-knee})`}>
          <path d={taper(shinL, (RIG.shinW[0] + slim) * lw, (RIG.shinW[1] + slim + (bare ? -6 : 8)) * lw)} fill={cloth.base} />
          {Math.abs(knee) > 25 && !bare ? <path d="M -20 8 Q 0 18 20 8" {...INK} /> : null}
          <g transform={`translate(0 ${shinL}) rotate(${hip + knee - foot * toe}) scale(${toe} 1)`}>
            <Shoe tone={sh} view={P.view} />
          </g>
        </g>
      </g>
    );
  };

  const crossedLegs = () => (
    <g>
      <path d="M -300 66 C -310 -4 -160 -30 0 -22 C 160 -30 310 -4 300 66 C 296 124 246 142 196 136 L -196 136 C -246 142 -296 124 -300 66 Z" fill={bot.base} />
      <path d={capsule(-236, 100, 64, 150, 84)} fill={bot.shade} />
      <path d={capsule(240, 96, -58, 156, 84)} fill={bot.base} />
      <path d="M -262 62 Q -272 84 -256 102 M 262 62 Q 272 84 256 102" {...INK} />
      <path d="M 36 140 L 8 188" {...INK} />
      <g transform="translate(-92 160) rotate(24) scale(-1 1)"><Shoe tone={shoe} view="front" /></g>
      <g transform="translate(92 162) rotate(-24)"><Shoe tone={shoe} view="front" /></g>
    </g>
  );

  // front view on a chair: thighs point at the camera (a lap shape), shins hang straight to the floor
  const seatedLegs = () => (
    <g>
      {(["L", "R"] as const).map((w) => {
        const hx = (w === "L" ? -RIG.hipX - 6 : RIG.hipX + 6) * bw;
        return (
          <g key={w} transform={`translate(${hx} ${RIG.hipY + 30})`}>
            <path d={taper(shinL, RIG.shinW[0] * lw, (RIG.shinW[1] + 8) * lw)} fill={w === "R" ? bot.shade : bot.base} />
            <g transform={`translate(0 ${shinL}) scale(${w === "L" ? -1 : 1} 1)`}><Shoe tone={shoe} view="front" /></g>
          </g>
        );
      })}
      <path d={`M ${-136 * bw} -20 L ${136 * bw} -20 Q ${148 * bw} 40 ${120 * bw} 66 L ${-120 * bw} 66 Q ${-148 * bw} 40 ${-136 * bw} -20 Z`} fill={bot.base} />
      <path d={`M 0 4 L 0 60`} {...INK} />
    </g>
  );
  const pelvis = seatedF ? null : side ? (
    <ellipse cx={4} cy={10} rx={82} ry={54} fill={bot.base} />
  ) : bottom !== "pants" ? null : (
    <g>
      <path d="M -122 -30 L 122 -30 L 124 24 Q 122 54 94 56 L -94 56 Q -122 54 -124 24 Z" fill={bot.base} transform={`scale(${bw} 1)`} />
      <path d="M 0 12 L 0 54" {...INK} />
    </g>
  );
  const skirtFront = !side && !crossed && bottom !== "pants" ? (<g transform={`scale(${bw} 1)`}>{
    bottom === "longSkirt"
      ? <g><path d="M -124 -30 L 124 -30 C 136 120 160 300 168 418 Q 0 432 -168 418 C -160 300 -136 120 -124 -30 Z" fill={bot.base} />
          <path d="M 80 -20 L 124 -30 C 136 120 160 300 168 418 Q 140 422 112 424 Z" fill={bot.shade} />
          <path d="M -40 120 Q -50 260 -60 410 M 46 200 Q 54 300 58 414" {...INK} /></g>
      : <g><path d="M -124 -30 L 124 -30 C 138 70 158 170 168 236 Q 0 252 -168 236 C -158 170 -138 70 -124 -30 Z" fill={bot.base} />
          <path d="M 80 -20 L 124 -30 C 138 70 158 170 168 236 Q 140 240 112 242 Z" fill={bot.shade} />
          <path d="M -36 90 Q -44 160 -52 236" {...INK} /></g>
  }</g>) : null;

  // ---- ARMS (segments only; hands are drawn separately so a prop can sit between arm and fingers)
  const arm = (which: "L" | "R") => {
    const k = armFK(P, which, bw);
    // across = the forearm lies on the torso (front view): same colour would make it vanish, so it takes the shade tone
    const across = !side && Math.abs(k.wx) < RIG.shoulderX * bw * 0.85 && k.wy > RIG.shoulderY && k.wy < 0;
    const shaded = side ? which === "L" : which === "R" || across; // far arm (side) / shade-side arm (front) / arm across the body
    // r11: side view, the NEAR arm bent in front of the torso (holding something at the chest) vanished into the same
    // colour; it takes the light tone instead (nearer the camera and the light), so the arm reads as its own volume.
    const sideAcross = side && which === "R" && k.wx > -90 && k.wx < 100 && k.wy > RIG.shoulderY + 40 && k.wy < 10;
    const lighter = (tn: typeof top) => ({ base: tn.light, shade: tn.base, light: tn.light, line: tn.line });
    const cl = shaded ? darker(top) : sideAcross ? lighter(top) : top;
    const sk = shaded && side ? darker(skin) : skin;
    const wide = longSleeve ? 14 : 0;
    const u0 = (RIG.upperW[0] + wide) * lw, u1 = (RIG.upperW[1] + wide) * lw, f0 = (RIG.foreW[0] + wide * 0.7) * lw, f1 = (RIG.foreW[1] + wide * 0.5) * lw;
    const FL = k.fl;
    // r8 sleeve cap: a front arm whose colour differs from the torso under its pivot (the shaded R arm, or an arm across
    // the body) would show its round cap as a disc ("shoulder pad"). Clip the cap's inner half: keep the outer side of the
    // pivot + everything farther than the cap radius, so the arm meets the torso shade panel seamlessly at any rotation.
    const capClip = !side && ((which === "R" && Math.abs(k.sh) > 20) || across); // hanging arms (< 20°) keep the full cap: it reads as a shoulder
    const cid = `${uid}-cap${which}`, sgn = which === "R" ? 1 : -1, capR = u0 / 2 + 3;
    const inner = k.sx - sgn * 10;
    const armG = (
      <g transform={`translate(${k.sx} ${k.sy}) rotate(${-k.sh})`}>
        <path d={taper(RIG.upper, u0, u1)} fill={longSleeve ? cl.base : sk.base} />
        <g transform={`translate(0 ${RIG.upper}) rotate(${-k.el})`}>
          <path d={taper(FL, f0 + (longSleeve ? 4 : 0), f1 + (longSleeve ? 6 : 0))} fill={longSleeve ? cl.base : sk.base} />
          {longSleeve ? (
            <g>
              <path d={`M ${-f1 / 2 - 4} ${FL - 28} L ${f1 / 2 + 4} ${FL - 28} L ${f1 / 2 + 4} ${FL + 4} Q 0 ${FL + 10} ${-f1 / 2 - 4} ${FL + 4} Z`} fill={topKind === "shirt" ? cl.base : cl.shade} />
              {ribbed ? [-12, -4, 4, 12].map((x) => <path key={x} d={`M ${x} ${FL - 22} L ${x} ${FL}`} {...INK} strokeWidth={2.4} />) : <path d={`M ${-f1 / 2 - 2} ${FL - 28} L ${f1 / 2 + 2} ${FL - 28}`} {...INK} />}
            </g>
          ) : null}
          {longSleeve && Math.abs(k.el) > 40 && !across ? <path d={`M ${-14 * Math.sign(k.el)} 14 Q 0 4 ${14 * Math.sign(k.el)} 18`} {...INK} /> : null}
        </g>
        {!longSleeve ? (
          <g>
            <path d={taper(RIG.upper * 0.52, u0 + 16, u0 + 8)} fill={cl.base} />
            <path d={`M ${-(u0 + 6) / 2} ${RIG.upper * 0.52} L ${(u0 + 6) / 2} ${RIG.upper * 0.52}`} {...INK} />
          </g>
        ) : null}
      </g>
    );
    if (!capClip) return <g key={"arm" + which} data-vox-part={"arm" + which}>{armG}</g>;
    return (
      <g key={"arm" + which} data-vox-part={"arm" + which}>
        <clipPath id={cid}>
          <rect x={sgn > 0 ? inner : inner - 2000} y={-2000} width={2000} height={4000} />
          <path fillRule="evenodd" d={`M -2000 -2000 H 2000 V 2000 H -2000 Z M ${k.sx - capR} ${k.sy} A ${capR} ${capR} 0 1 0 ${k.sx + capR} ${k.sy} A ${capR} ${capR} 0 1 0 ${k.sx - capR} ${k.sy} Z`} />
        </clipPath>
        <g clipPath={`url(#${cid})`}>{armG}</g>
      </g>
    );
  };
  const hand = (which: "L" | "R", prop?: React.ReactNode) => {
    const k = armFK(P, which, bw);
    const sk = side && which === "L" ? darker(skin) : skin;
    const mirror = !side && which === "R";
    const shape = which === "L" ? P.handL : P.handR;
    const g = HAND_GRIP[shape] ?? HAND_CENTER;
    const held = prop ? <g transform={`translate(${mirror ? -g[0] : g[0]} ${g[1]}) rotate(${k.ha})`}>{prop}</g> : null;
    return (
      <g key={"hand" + which} data-vox-part={"hand" + which} transform={`translate(${k.wx} ${k.wy}) rotate(${-k.ha})`}>
        {shape === "cup" ? null : held}
        <Hand shape={shape} skin={sk} mirror={mirror} />
        {shape === "cup" ? held : null}
      </g>
    );
  };
  const both = () => {
    if (!p.holdBoth) return null;
    const a = armFK(P, "L", bw), b = armFK(P, "R", bw);
    const ca = dir(a.ha, HAND_CENTER[1]), cb = dir(b.ha, HAND_CENTER[1]);
    return <g data-vox-part="handBoth" transform={`translate(${(a.wx + ca[0] + b.wx + cb[0]) / 2} ${(a.wy + ca[1] + b.wy + cb[1]) / 2})`}>{p.holdBoth}</g>;
  };

  // ---- TORSO
  const torsoPath = side ? TORSO_SIDE : TORSO_FRONT;
  const clip = `${uid}-torso`;
  const garment = () => {
    const shadePanel = side
      ? "M -100 12 L -48 12 C -56 -100 -56 -200 -36 -300 L -100 -300 Z"
      : "M 72 12 C 86 -100 78 -200 102 -292 L 170 -292 L 170 12 Z";
    const rib = ribbed ? (
      <g>
        <rect x={-140} y={-30} width={280} height={40} fill={top.shade} />
        {Array.from({ length: 21 }, (_, i) => -130 + i * 13).map((x) => <path key={x} d={`M ${x} -24 L ${x} 4`} {...INK} strokeWidth={2.2} />)}
      </g>
    ) : null;
    let detail: React.ReactNode = null;
    if (topKind === "tee") detail = side
      ? <path d="M -8 -330 Q 18 -300 40 -324 Q 16 -316 -8 -330 Z" fill={top.shade} />
      : (
        <g>
          <path d="M -40 -324 Q 0 -278 40 -324 Q 0 -306 -40 -324 Z" fill={top.shade} />
          <path d="M -100 -200 Q -88 -176 -94 -150" {...INK} />
        </g>
      );
    if (topKind === "hoodie") detail = side
      ? <path d="M 64 -40 L 66 -140 L 0 -140" {...INK} />
      : (
        <g>
          <path d="M -16 -306 L -20 -232 M 18 -306 L 22 -238" stroke={top.light} strokeWidth={6} strokeLinecap="round" />
          <path d="M -78 -32 L -62 -132 L 62 -132 L 78 -32" {...INK} />
          <path d="M -40 -324 L 0 -280 L 40 -324" {...INK} />
        </g>
      );
    if (topKind === "shirt") detail = side ? (
      <g>
        <path d="M 8 -332 L 48 -322 L 30 -288 Z" fill={collar.base} />
        <path d="M 54 -310 L 62 -30" {...INK} />
      </g>
    ) : (
      <g>
        <path d="M 0 -318 L 0 8" {...INK} />
        {[-270, -195, -120, -45].map((y) => <circle key={y} cx={10} cy={y} r={4.5} fill={t.ink} />)}
        <path d="M -94 -226 L -48 -226 L -48 -184 Q -71 -174 -94 -184 Z" {...INK} />
        <path d="M -2 -326 L -48 -326 L -30 -282 Z M 2 -326 L 48 -326 L 30 -282 Z" fill={collar.base} />
      </g>
    );
    if (topKind === "sweater") detail = side
      ? <path d="M -10 -332 Q 16 -308 40 -326 L 38 -312 Q 14 -296 -10 -320 Z" fill={top.shade} />
      : <g><path d="M -44 -326 Q 0 -276 44 -326 L 40 -310 Q 0 -262 -40 -310 Z" fill={top.shade} /><path d="M -100 -200 Q -88 -176 -94 -150" {...INK} /></g>;
    return (
      <g>
        <clipPath id={clip}><path d={torsoPath} /></clipPath>
        <g clipPath={`url(#${clip})`}>
          <path d={shadePanel} fill={top.shade} />
          {rib}
        </g>
        {detail}
      </g>
    );
  };
  const hood = topKind === "hoodie" ? (
    side
      ? <path d="M -56 -310 C -82 -350 -50 -384 -12 -372 C 10 -362 4 -334 -6 -322 Z" fill={top.shade} />
      : <path d="M -80 -312 C -88 -366 88 -366 80 -312 C 60 -292 -60 -292 -80 -312 Z" fill={top.shade} />
  ) : null;

  const backHair = p.hairStyle === "long" || (p.hairStyle === "bun" && p.headgear !== "helmet");
  const headT = `translate(${side ? 8 : 0} ${RIG.neckTop}) rotate(${P.head})${p.kid ? ` scale(${KID.head})` : ""}`;
  const breath = 1 + 0.008 * (P.breath ?? 0);
  const contact = p.shadow && p.anchor !== "hip" ? (
    <ellipse cx={0} cy={4} rx={crossed ? 250 : side ? 140 : 160} ry={crossed ? 20 : 15} fill={t.paperShade} transform={`scale(${1 - Math.min(lift, 200) / 400} 1)`} />
  ) : null;
  const frontArm = (w: "L" | "R") => !side && !(w === "L" ? P.armLBehind : P.armRBehind);

  return (
    <g transform={`translate(${p.x} ${p.y}) scale(${p.flip ? -s : s} ${s})`} data-vox-char={p.name ?? `fig@${Math.round(p.x)},${Math.round(p.y)}`}
      data-vox-crop={p.cropOk ? "1" : undefined} data-vox-touch={p.allowTouch ? "1" : undefined} data-vox-extra={p.extra ? "1" : undefined}>
      {bodyOn ? contact : null}
      <g transform={`translate(0 ${rootY})`}>
        <g transform={`rotate(${P.torso})`}>
          {bodyOn && backHair ? <g transform={headT}>{hairBack(p.hairStyle!, hair, turn, headwear)}</g> : null}
          {side || P.armLBehind ? <>{bodyOn ? arm("L") : null}{(p.farHand === "body" ? bodyOn : handsOn) ? hand("L", p.holdL) : null}</> : null}
          {!side && P.armRBehind ? <>{bodyOn ? arm("R") : null}{(p.farHand === "body" ? bodyOn : handsOn) ? hand("R", p.holdR) : null}</> : null}
        </g>
        <g data-vox-part="legs">
        {!bodyOn ? null : crossed ? null : seatedF ? seatedLegs() : <>{leg("L")}{leg("R")}</>}
        {bodyOn ? skirtFront : null}
        {bodyOn ? pelvis : null}
        {bodyOn && crossed ? crossedLegs() : null}
        </g>
        <g transform={`rotate(${P.torso}) scale(1 ${breath})`}>
          {bodyOn ? <>
          <rect x={side ? -8 : -19} y={RIG.neckTop - 12} width={side ? 36 : 38} height={56} rx={8} fill={skin.shade} />
          <g transform={`scale(${bw} 1)`} data-vox-part="torso">
            <path d={torsoPath} fill={top.base} />
            {garment()}
            {hood}
          </g>
          <g transform={headT} data-vox-part="head">
            <Head turn={turn} skin={skin} hair={hair} hairStyle={p.hairStyle ?? "short"} headwear={headwear}
              eyes={P.eyes} look={P.look} glasses={p.glasses} smile={p.smile ?? P.smile} ink={t.ink} noBack={backHair}
              headgear={p.headgear} gearTone={t.cloth[p.headgearColor ?? (p.headgear === "caping" ? "sand" : "yellow")]} gearId={`${uid}-gear`} />
          </g>
          {frontArm("L") ? arm("L") : null}
          {side || frontArm("R") ? arm("R") : null}
          </> : null}
          {handsOn ? both() : null}
          {handsOn && frontArm("L") ? hand("L", p.holdL) : null}
          {handsOn && (side || frontArm("R")) ? hand("R", p.holdR) : null}
        </g>
      </g>
    </g>
  );
};
