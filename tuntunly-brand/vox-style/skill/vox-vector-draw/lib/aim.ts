// aim.ts (r8): scene coordinates → arm pose. Place a hand, a fingertip or a held coin at a point on screen
// instead of guessing shoulder/elbow angles. All helpers take the SAME placement you give <Character>
// (x, y, height, pose, anchor, flip, build) and return a new Pose; check the result with handPositions().
import { RIG, reach } from "./rig";
import { BUILD, torsoFrame, type CharacterProps } from "./Character";
import { HAND_GRIP } from "./parts";
import type { HandShape, Pose } from "./poses";

type Placed = Pick<CharacterProps, "x" | "y" | "height" | "pose" | "anchor" | "flip" | "build" | "kid">;
type Side = "L" | "R";
const D = 180 / Math.PI;

/** Fingertip of the "point" hand in the hand frame (unmirrored), for pointAt. */
const TIP: [number, number] = [-12 * RIG.hand, 90 * RIG.hand];

const shoulderOf = (c: Placed, which: Side): [number, number] => {
  const side = c.pose.view === "side";
  const bw = side ? 1 : BUILD[c.build ?? "regular"].w;
  const sx = side ? (which === "L" ? -14 : RIG.shoulderXSide) : (which === "L" ? -RIG.shoulderX : RIG.shoulderX) * bw;
  return [sx, RIG.shoulderY];
};

/** Core solver: put the hand-frame point `g` (unmirrored hand units) at torso point (tx, ty), hand angle `ha`
 *  (deg, 0 = fingers straight down, + = fingers swing to screen-right). ha undefined = the hand continues the forearm. */
const solve = (c: Placed, which: Side, tx: number, ty: number, g: [number, number], shape: HandShape,
  o: { angle?: number; fore?: number; bend?: 1 | -1 }) => {
  const P = c.pose, mirror = P.view !== "side" && which === "R";
  const gx = mirror ? -g[0] : g[0], gy = g[1];
  const [sx, sy] = shoulderOf(c, which);
  const fore = o.fore ?? 1;
  // default bend: the elbow goes to the LOWER side of the shoulder→hand line (elbows hang; a raised elbow at shoulder
  // height reads as a chicken wing). Pass bend to force a side.
  const pick = (wx: number, wy: number) => {
    if (o.bend) return reach(sx, sy, wx, wy, o.bend, RIG.upper, RIG.fore * fore);
    const a = reach(sx, sy, wx, wy, 1, RIG.upper, RIG.fore * fore), b = reach(sx, sy, wx, wy, -1, RIG.upper, RIG.fore * fore);
    return Math.cos((a.shoulder * Math.PI) / 180) >= Math.cos((b.shoulder * Math.PI) / 180) ? a : b;
  };
  let ha = o.angle ?? (Math.atan2(tx - sx, ty - sy) * D);
  let r = { shoulder: 0, elbow: 0 };
  const at = (h: number) => {
    const ra = (-h * Math.PI) / 180;
    return pick(tx - (gx * Math.cos(ra) - gy * Math.sin(ra)), ty - (gx * Math.sin(ra) + gy * Math.cos(ra)));
  };
  r = at(ha);
  // free hand angle: the hand continues the forearm; damped fixed-point iteration (folded arms oscillate undamped)
  if (o.angle === undefined) for (let i = 0; i < 24; i++) {
    const next = r.shoulder + r.elbow;
    if (Math.abs(next - ha) < 0.3) break;
    ha += 0.5 * (next - ha);
    r = at(ha);
  }
  const wrist = ha - r.shoulder - r.elbow;
  return which === "L"
    ? { ...P, shoulderL: r.shoulder, elbowL: r.elbow, wristL: wrist, handL: shape, foreL: fore }
    : { ...P, shoulderR: r.shoulder, elbowR: r.elbow, wristR: wrist, handR: shape, foreR: fore };
};

/** Put a hand's GRIP point (HAND_GRIP of its shape: pinch = fingertips, cup = palm, else hand centre) at scene px (X, Y).
 *  angle = hand angle in degrees (0 = fingers down); fore < 1 = forearm toward the camera (reaching forward over a counter).
 *  Out of reach: the arm stretches straight toward the point; check with handPositions(...).grip. */
export const handAt = (c: Placed, which: Side, X: number, Y: number,
  o: { hand?: HandShape; angle?: number; fore?: number; bend?: 1 | -1 } = {}): Pose => {
  const f = torsoFrame(c), t = f.toTorso(X, Y);
  const shape = o.hand ?? (which === "L" ? c.pose.handL : c.pose.handR);
  return solve(c, which, t.x, t.y, HAND_GRIP[shape], shape, o);
};

/** Point the index finger at scene px (X, Y). The fingertip stops `gap` px short of the target (default 0.03 × height)
 *  when it can reach; otherwise the arm is straight and aims at it. Also turns the head and eyes toward the target. */
export const pointAt = (c: Placed, X: number, Y: number, which: Side = "R", o: { gap?: number } = {}): Pose => {
  const f = torsoFrame(c), t = f.toTorso(X, Y), [sx, sy] = shoulderOf(c, which);
  const gap = (o.gap ?? 0.03 * (c.height ?? RIG.total)) / f.s;
  const dx = t.x - sx, dy = t.y - sy, d = Math.hypot(dx, dy) || 1;
  const aim = Math.atan2(dx, dy) * D;
  const k = Math.max(0, d - gap) / d;
  const p = solve(c, which, sx + dx * k, sy + dy * k, TIP, "point", { angle: aim });
  const right = (t.x > 0) !== !!c.flip;
  return { ...p, turn: right ? 1 : -1, look: right ? 1 : -1, eyes: p.eyes === "closed" ? "dots" : p.eyes };
};

/** Drop something into a container: the pinch grip sits `above` px over the slot (default = half a coin, 0.03 × height),
 *  fingers down, forearm slightly toward the camera. Pair with holdR={<Coin size={…}/>} and PiggyBank's slot (piggySlot). */
export const placeInto = (c: Placed, slot: { x: number; y: number }, which: Side = "R", o: { above?: number; fore?: number; angle?: number } = {}): Pose =>
  handAt(c, which, slot.x, slot.y - (o.above ?? 0.03 * (c.height ?? RIG.total)), { hand: "pinch", angle: o.angle ?? 0, fore: o.fore ?? 0.7 });
