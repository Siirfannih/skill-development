// grip.tsx (r10): the hand ↔ prop contract. A prop (lib/prop.tsx) carries named anchors (handle, grip, spout, rope…);
// these helpers return a Pose whose hand lands exactly on an anchor (prop gives the anchor, hand follows) or a PropPlace
// that hangs from the hand (hand gives, prop follows). Never rotate a held prop by hand or nudge it by eye.
// Draw with <Held>: body → props → hands, so the fingers close OVER the handle/rope.
import React from "react";
import { handAt, pointAt } from "./aim";
import { Character, handPositions, torsoFrame, BUILD, RIG, type CharacterProps } from "./Character";
import { propPoint, type PropPlace, type PropSpec } from "./prop";
import type { HandShape, Pose } from "./poses";

type Placed = Pick<CharacterProps, "x" | "y" | "height" | "pose" | "anchor" | "flip" | "build" | "kid">;
type Side = "L" | "R";
type Pt = { x: number; y: number };
type HandOpt = { hand?: HandShape; angle?: number; fore?: number; bend?: 1 | -1 };

const H = (c: Placed) => c.height ?? RIG.total;
/** Scene px of a shoulder pivot. */
export const shoulderAt = (c: Placed, side: Side): Pt => {
  const f = torsoFrame(c), sv = c.pose.view === "side";
  const bw = sv ? 1 : BUILD[c.build ?? "regular"].w;
  const sx = sv ? (side === "L" ? -14 : RIG.shoulderXSide) : (side === "L" ? -RIG.shoulderX : RIG.shoulderX) * bw;
  return f.toScene(sx, RIG.shoulderY);
};

/** HOLD — prop gives the anchor, hand follows: the hand's grip point goes to `anchor` of the placed prop.
 *  Default hand "fist" (fingers around a handle). Use "hold" for an edge (thumb in front), "pinch" for small things. */
export const gripOn = (c: Placed, side: Side, spec: PropSpec<any>, place: PropPlace, anchor: string, o: HandOpt = {}): Pose => {
  const p = propPoint(spec, place, anchor);
  return handAt(c, side, p.x, p.y, { hand: o.hand ?? "fist", angle: o.angle, fore: o.fore, bend: o.bend });
};
export const hold = gripOn;

/** Hand gives, prop follows: a PropPlace whose `anchor` sits on the hand's grip point of the given pose. */
export const inHand = (c: Placed, side: Side, anchor: string, o: { size?: number; angle?: number; flip?: boolean } = {}): PropPlace => {
  const g = handPositions(c)[side].grip;
  return { x: g.x, y: g.y, at: anchor, size: o.size, angle: o.angle ?? 0, flip: o.flip };
};

/** CARRY — a bag/basket hanging at the side: arm almost straight, fist closed on the handle, prop hanging plumb.
 *  out = hand offset sideways from the shoulder in H (default 0.08: clears the hip), lean = torso lean away from the load. */
export const carry = (c: Placed, side: Side, spec: PropSpec<any>, o: { size?: number; anchor?: string; out?: number; lean?: number } = {}) => {
  const lean = o.lean ?? 3, s = H(c) / RIG.total;
  if (!spec.anchors[o.anchor ?? "grip"]) throw new Error(`${spec.name}: no anchor "${o.anchor ?? "grip"}" to carry by`);
  const sideSign = (shoulderAt(c, side).x - c.x) >= 0 ? 1 : -1;
  const c1 = { ...c, pose: { ...c.pose, torso: c.pose.torso - sideSign * lean * (c.flip ? -1 : 1) } };
  const sh = shoulderAt(c1, side);
  const arm = (RIG.upper + RIG.fore) * s;
  const pose = handAt(c1, side, sh.x + sideSign * (o.out ?? 0.08) * H(c), sh.y + 0.97 * arm, { hand: "fist", angle: -sideSign * 6 });
  const place = inHand({ ...c1, pose }, side, o.anchor ?? "grip", { size: o.size });
  return { pose, place };
};

/** POUR — put the spout `gap` px above the target, tilt the vessel, hand on its handle.
 *  tilt in degrees toward the spout side; the spout faces +x in the spec (flip it to pour to screen-left). */
export const pour = (c: Placed, side: Side, spec: PropSpec<any>, o: { target: Pt; size?: number; tilt?: number; gap?: number; flip?: boolean; handle?: string; spout?: string } & HandOpt) => {
  const tilt = o.tilt ?? 38;
  const place: PropPlace = { x: o.target.x, y: o.target.y - (o.gap ?? 0.06 * H(c)), at: o.spout ?? "spout", size: o.size, angle: o.flip ? -tilt : tilt, flip: o.flip };
  const pose = gripOn(c, side, spec, place, o.handle ?? "handle", { hand: o.hand ?? "fist", angle: o.angle, fore: o.fore, bend: o.bend });
  return { pose, place, stream: { from: propPoint(spec, place, o.spout ?? "spout"), to: o.target } };
};

/** PULL — side view, hauling a rope toward the body: torso leans back, front leg braced, both fists on the rope line
 *  from the shoulder toward the load. Returns the pose and the rope points (load → near hand → far hand → tail). */
export const pull = (c: Placed, load: Pt, o: { lean?: number; front?: number; back?: number; tail?: Pt } = {}) => {
  const fl = c.flip ? -1 : 1;
  const base: Pose = {
    ...c.pose, view: "side", torso: -(o.lean ?? 22), head: 16, look: 1, eyes: "dots",
    hipR: 30, kneeR: -4, footR: 0, hipL: -4, kneeL: -26, footL: 0,
  };
  const c1 = { ...c, pose: base };
  const sh = shoulderAt(c1, "R");
  const dx = load.x - sh.x, dy = load.y - sh.y, d = Math.hypot(dx, dy) || 1;
  const arm = (RIG.upper + RIG.fore) * (H(c) / RIG.total);
  const front = { x: sh.x + (dx / d) * arm * (o.front ?? 0.96), y: sh.y + (dy / d) * arm * (o.front ?? 0.96) };
  const back = { x: sh.x + (dx / d) * arm * (o.back ?? 0.6) - fl * 0.01 * H(c), y: sh.y + (dy / d) * arm * (o.back ?? 0.6) + 0.05 * H(c) };
  let pose = handAt(c1, "R", front.x, front.y, { hand: "fist" });
  pose = handAt({ ...c1, pose }, "L", back.x, back.y, { hand: "fist" });
  const g = handPositions({ ...c1, pose });
  const tail = o.tail ?? { x: g.L.grip.x - fl * 0.12 * H(c), y: g.L.grip.y + 0.32 * H(c) };
  return { pose, rope: [load, g.R.grip, g.L.grip, tail] };
};

/** GIVE / RECEIVE — two people on one prop: the giver's hand on `from` (default "hold" on an edge), the receiver's on `to`
 *  (default open palm "cup" under it). The prop stays where you place it, between them, above any counter. */
export const give = (giver: Placed & { side: Side }, receiver: Placed & { side: Side }, spec: PropSpec<any>, place: PropPlace,
  o: { from: string; to: string; giverHand?: HandOpt; receiverHand?: HandOpt }) => ({
  giver: gripOn(giver, giver.side, spec, place, o.from, { hand: "hold", ...o.giverHand }),
  receiver: gripOn(receiver, receiver.side, spec, place, o.to, { hand: "cup", ...o.receiverHand }),
});

/** TYPE — both hands on a keyboard strip centred at (x, y), `w` px wide. Side view (the readable one: the screen faces
 *  the typist, use LaptopSide): far hand a little behind, fingers forward. Front view: forearms foreshortened toward a
 *  desk seen from the front (the screen then faces away from the camera; show its lid, never its UI). */
export const typeOn = (c: Placed, keys: { x: number; y: number; w: number }, o: { fore?: number } = {}): Pose => {
  if (c.pose.view === "side") {
    const fl = c.flip ? -1 : 1;
    let pose = handAt(c, "L", keys.x - fl * keys.w * 0.05, keys.y, { hand: "relaxed", angle: fl * 78, fore: o.fore ?? 1 });
    pose = handAt({ ...c, pose }, "R", keys.x + fl * keys.w * 0.2, keys.y, { hand: "relaxed", angle: fl * 78, fore: o.fore ?? 1 });
    return { ...pose, eyes: "down", look: 1 };
  }
  const fore = o.fore ?? 0.62;
  let pose = handAt(c, "L", keys.x - keys.w * 0.24, keys.y, { hand: "relaxed", angle: -62, fore });
  pose = handAt({ ...c, pose }, "R", keys.x + keys.w * 0.24, keys.y, { hand: "relaxed", angle: 62, fore });
  return { ...pose, eyes: "down" };
};

/** REST — the free hand lies flat on a counter/desk top at (X, Y) (the other hand is busy). Without it a hanging hand is
 *  drawn over the furniture by the hands layer. */
export const restOn = (c: Placed, side: Side, X: number, Y: number, o: { fore?: number } = {}): Pose => {
  const sg = (shoulderAt(c, side).x - c.x) >= 0 ? 1 : -1;
  return handAt(c, side, X, Y, { hand: "relaxed", angle: sg * 74, fore: o.fore ?? 0.6 });
};

/** POINT — re-exported from aim.ts so the whole grip vocabulary lives in one import. */
export const point = pointAt;

/** Body → children (props in scene px) → hands. Every Character prop passes through. */
export const Held: React.FC<CharacterProps & { children?: React.ReactNode }> = ({ children, ...p }) => (
  <>
    <Character {...p} layer="body" />
    {children}
    <Character {...p} layer="hands" />
  </>
);
