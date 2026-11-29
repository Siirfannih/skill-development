// poses.ts: pose data + animation helpers. No React, no hex.
//
// ANGLE CONVENTION (degrees), one rule for the whole rig:
//   limbs (arms, legs, hands) hang down at 0; a POSITIVE angle swings the lower end toward SCREEN-RIGHT.
//   torso and head stand up at 0; a POSITIVE angle leans the top toward SCREEN-RIGHT.
//   child joints (elbow, knee, wrist) are RELATIVE to their parent.
// L / R always mean SCREEN-left / SCREEN-right, never the character's own left/right.
// In view "side" the character faces screen-right; L limbs are the FAR ones (drawn behind, shaded).

import { RIG, reach } from "./rig";

export type HandShape = "relaxed" | "fist" | "point" | "open" | "hold" | "pinch" | "cup"; // pinch: thumb + index meet (coin, pen); cup: palm up, prop sits ON the palm
export type View = "front" | "side";
export type Eyes = "dots" | "closed" | "none" | "down"; // down: lowered, squashed dots = looking at something on a desk/counter

export type Pose = {
  view: View;
  torso: number; head: number;
  shoulderL: number; elbowL: number; wristL: number;
  shoulderR: number; elbowR: number; wristR: number;
  hipL: number; kneeL: number; hipR: number; kneeR: number;
  footL: number; footR: number; // absolute foot angle; 0 = flat on the ground
  handL: HandShape; handR: HandShape;
  look: number;   // -1 .. 1, pupils shift
  turn?: -1 | 0 | 1; // head: 0 = front, 1 = three-quarter toward screen-right, -1 toward screen-left (side view forces 1)
  eyes: Eyes;
  smile?: boolean;
  armLBehind?: boolean; armRBehind?: boolean; // draw that arm behind the torso
  lift?: number;  // extra lift of the pelvis (units), e.g. floating
  foreL?: number; foreR?: number; // forearm length factor (default 1). < 1 = forearm pointing at the camera (foreshortened)
  legs?: "rig" | "crossed" | "seated"; // "crossed" = drawn cross-legged lap; "seated" = front view on a chair: thighs toward the camera, shins hang to the floor (anchor "hip")
};

const base: Pose = {
  view: "front", torso: 0, head: 0,
  shoulderL: -7, elbowL: 5, wristL: 0, shoulderR: 7, elbowR: -5, wristR: 0,
  hipL: -3, kneeL: 0, hipR: 3, kneeR: 0, footL: 0, footR: 0,
  handL: "relaxed", handR: "relaxed", look: 0, eyes: "dots", turn: 1,
};

// IK helpers: wrist targets in the torso frame (pelvis = 0,0; shoulders at ±RIG.shoulderX, RIG.shoulderY)
const armR = (tx: number, ty: number, bend: 1 | -1) => { const r = reach(RIG.shoulderX, RIG.shoulderY, tx, ty, bend); return { shoulderR: r.shoulder, elbowR: r.elbow }; };
const armL = (tx: number, ty: number, bend: 1 | -1) => { const r = reach(-RIG.shoulderX, RIG.shoulderY, tx, ty, bend); return { shoulderL: r.shoulder, elbowL: r.elbow }; };
// same with a foreshortened forearm (fore < 1: the forearm points at the camera, e.g. resting on a desk in front)
const armRf = (tx: number, ty: number, bend: 1 | -1, fore: number) => { const r = reach(RIG.shoulderX, RIG.shoulderY, tx, ty, bend, RIG.upper, RIG.fore * fore); return { shoulderR: r.shoulder, elbowR: r.elbow, foreR: fore }; };
const armLf = (tx: number, ty: number, bend: 1 | -1, fore: number) => { const r = reach(-RIG.shoulderX, RIG.shoulderY, tx, ty, bend, RIG.upper, RIG.fore * fore); return { shoulderL: r.shoulder, elbowL: r.elbow, foreL: fore }; };

export const POSES = {
  stand: base,
  point: { ...base, torso: -2, head: 2, shoulderR: 84, elbowR: 4, wristR: -2, handR: "point", look: 1, shoulderL: -6, elbowL: 6 },
  wave: { ...base, head: -3, smile: true, ...armR(205, -470, -1), wristR: -8, handR: "open", look: 0.3 },
  think: { ...base, head: 7, look: 0.6, turn: 1, ...armR(34, -236, 1), wristR: 6, handR: "fist", ...armL(70, -146, -1), wristL: -6, handL: "relaxed" },
  // read: upper arms hang, forearms come toward the camera (foreshortened to 0.5) and meet at the chest
  read: { ...base, head: 12, look: 0.2, turn: 1, shoulderL: 4, elbowL: 128, foreL: 0.5, wristL: 50, handL: "hold", shoulderR: -4, elbowR: -128, foreR: 0.5, wristR: -50, handR: "hold" },
  meditate: {
    ...base, eyes: "closed", lift: 40, legs: "crossed", turn: 0,
    shoulderL: -38, elbowL: -78, wristL: -30, handL: "open",
    shoulderR: 38, elbowR: 78, wristR: 30, handR: "open",
  },
  sitType: {
    ...base, view: "side", torso: 7, head: 6, look: 1,
    ...armL(222, -128, -1), wristL: -10, handL: "relaxed",
    ...armR(242, -118, -1), wristR: -10, handR: "relaxed",
    hipL: 88, kneeL: -86, hipR: 92, kneeR: -92,
  },
  sitRead: {
    ...base, view: "side", torso: -4, head: 12, look: 1,
    ...armL(120, -170, -1), handL: "hold", ...armR(130, -170, -1), handR: "hold",
    hipL: 86, kneeL: -82, hipR: 92, kneeR: -96,
  },
  walk: { ...base, view: "side", look: 1 }, // use walk(phase) for the cycle
  // ---- action poses with a prop (r7). Fit the surface with seatedFront / standingBehind (lib/scene.tsx), never by eye.
  /** front, seated behind a desk: both forearms on the desk, hands on the edges of a lying open book (holdBoth). */
  deskRead: { ...base, legs: "seated", head: 8, eyes: "down", look: 0.3, ...armLf(-112, -66, -1, 0.62), wristL: -40, handL: "hold", ...armRf(112, -66, 1, 0.62), wristR: 40, handR: "hold" },
  /** front, seated behind a desk: R hand writes (pinch + pen via holdR), L hand flat on the paper. */
  deskWrite: { ...base, legs: "seated", head: 10, eyes: "down", look: 0.5, ...armLf(-96, -62, -1, 0.6), wristL: -70, handL: "relaxed", ...armRf(84, -76, 1, 0.66), wristR: 30, handR: "pinch" },
  /** front, standing behind a counter: L hand flat on the counter, R hand pinches a coin above a stack (holdR = <Coin/>). */
  countCoins: { ...base, head: 9, eyes: "down", look: 0.6, smile: true, ...armLf(-122, -30, -1, 0.62), wristL: -74, handL: "relaxed", ...armRf(70, -70, 1, 0.55), wristR: -10, handR: "pinch" },
  /** front: counting into the palm. L hand cups a few coins at the waist (holdL), R hand pinches one above it (holdR). */
  countPalm: { ...base, head: 10, eyes: "down", look: 0.2, smile: true, ...armLf(-20, -96, -1, 0.62), wristL: -78, handL: "cup", ...armRf(36, -168, 1, 0.6), wristR: 14, handR: "pinch" },
  /** front: holds a small object up beside the face to show it (holdR = coin, card, phone). */
  holdUp: { ...base, head: -4, look: 0.8, smile: true, ...armR(196, -402, 1), wristR: -6, handR: "pinch", shoulderL: -6, elbowL: 6 },
  /** r11, side view: squatting at floor work (bike wheel, tyre, plant): near knee up, far knee lower, torso leaning in.
   *  Crouched height ≈ 0.66 H. Use with HeroAtWork crouch + use()/touch() for the hands. */
  crouch: { ...base, view: "side", torso: 26, head: 12, look: 1, eyes: "down", hipL: 98, kneeL: -108, hipR: 106, kneeR: -112, footL: 0, footR: 0 },
  /** side view, standing bow: leaning over a counter or toward someone shorter. */
  bow: { ...base, view: "side", torso: 26, head: 12, look: 1, shoulderL: -6, elbowL: 18, shoulderR: -10, elbowR: 22, handL: "relaxed", handR: "relaxed" },
} satisfies Record<string, Pose>;

export type PoseName = keyof typeof POSES;

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const NUM: (keyof Pose)[] = ["foreL", "foreR", "torso", "head", "shoulderL", "elbowL", "wristL", "shoulderR", "elbowR", "wristR", "hipL", "kneeL", "hipR", "kneeR", "footL", "footR", "look", "lift"];

/** Blend two poses. Discrete fields (view, hands, eyes) switch at t = 0.5: hide that frame behind fast motion. */
export const blendPose = (a: Pose, b: Pose, t: number): Pose => {
  const o: Pose = { ...(t < 0.5 ? a : b) };
  for (const k of NUM) {
    const d = k === "foreL" || k === "foreR" ? 1 : 0;
    (o as Record<string, unknown>)[k] = lerp((a[k] as number) ?? d, (b[k] as number) ?? d, t);
  }
  return o;
};

/** Critically-damped-ish spring 0 → 1 (closed form, no dependency). frames since start, at fps. */
export const spring = (frame: number, fps = 30, o: { stiffness?: number; damping?: number } = {}): number => {
  if (frame <= 0) return 0;
  const k = o.stiffness ?? 170, c = o.damping ?? 18, t = frame / fps;
  const w0 = Math.sqrt(k), z = c / (2 * Math.sqrt(k));
  if (z >= 1) return 1 - (1 + w0 * t) * Math.exp(-w0 * t);
  const wd = w0 * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + ((z * w0) / wd) * Math.sin(wd * t));
};

/** Idle life on top of any pose: breathing + tiny head/arm sway. Amplitudes stay under 3 degrees. */
export const idle = (p: Pose, frame: number, fps = 30, seed = 0): Pose & { breath: number } => {
  const t = frame / fps + seed * 1.7;
  const b = Math.sin(t * Math.PI * 2 * 0.25);
  const s = Math.sin(t * Math.PI * 2 * 0.17 + 1.3);
  return {
    ...p,
    head: p.head + 1.4 * s,
    shoulderL: p.shoulderL - 1.6 * b, shoulderR: p.shoulderR + 1.6 * b,
    breath: b,
  };
};

/** Walk cycle (side view). phase 0..1 = one full stride (two steps). */
export const walk = (phase: number, strength = 1): Pose => {
  const a = Math.sin(phase * Math.PI * 2), c = Math.cos(phase * Math.PI * 2);
  const k = strength;
  return {
    ...POSES.walk,
    torso: 3,
    hipR: 18 * a * k, kneeR: -Math.max(0, -c) * 34 * k - 6,
    hipL: -18 * a * k, kneeL: -Math.max(0, c) * 34 * k - 6,
    footR: 6 * a * k, footL: -6 * a * k,
    shoulderR: -16 * a * k, elbowR: 22, shoulderL: 16 * a * k, elbowL: 22,
    lift: Math.abs(Math.sin(phase * Math.PI * 2)) * 8 * k,
  };
};
