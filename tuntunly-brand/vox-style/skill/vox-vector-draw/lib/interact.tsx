// interact.tsx (r11): interaction solvers. One call places the object AND poses every hand involved, then MEASURES the
// result: each assigned hand produces a Contact (who, side, prop, anchor, miss in px). Render the contacts with
// <Contacts list/>; `render.mjs --check` then fails CONTACT when a hand that has a job does not touch its anchor in the
// drawn geometry (and warns FREE for a hand with no job). Never pose a hand around an object by eye.
//   exchange(spec, giver, receiver, …)  object between two people, both hands on it (serah-terima)
//   use(who, tool, target, …)           tool tip on the work point, fist on the handle, angle solved from the shoulder
//   carryIt / pourIt / holdIt / touch    the r10 grip helpers + contacts
//   rest(who, side, x, y)                free hand flat on a surface (counts as a job)
// Side: L/R are SCREEN sides. Leave `side` out and the solver takes the hand nearer to the object (sideToward).
import React from "react";
import { handPositions, RIG, type CharacterProps } from "./Character";
import { handAt } from "./aim";
import { carry, pour, restOn, shoulderAt } from "./grip";
import { propPoint, type PropPlace, type PropSpec } from "./prop";
import type { HandShape, Pose } from "./poses";

type Placed = Pick<CharacterProps, "x" | "y" | "height" | "pose" | "anchor" | "flip" | "build" | "kid">;
export type Actor = Placed & { name: string };
export type Side = "L" | "R";
type Pt = { x: number; y: number };
type HandOpt = { hand?: HandShape; angle?: number; fore?: number; bend?: 1 | -1 };
/** One assigned hand: the hand `side` of figure `who` must touch `prop` at `anchor` (scene px x, y) within `tol` px.
 *  `miss` = distance measured on the solved pose (0 = the solver reached it). prop "surface" = a rest on furniture. */
export type Contact = { who: string; side: Side; prop: string; anchor: string; x: number; y: number; tol: number; miss: number };

const H = (c: Placed) => c.height ?? RIG.total;
const dist = (a: Pt, b: Pt) => Math.hypot(a.x - b.x, a.y - b.y);
const other = (s: Side): Side => (s === "L" ? "R" : "L");

/** The hand whose shoulder is nearer to screen x (side view: the near arm R unless the target is clearly behind). */
export const sideToward = (c: Placed, X: number): Side => {
  const l = shoulderAt(c, "L"), r = shoulderAt(c, "R");
  if (c.pose.view === "side") return (X - c.x) * (c.flip ? -1 : 1) > -0.05 * H(c) ? "R" : "L";
  return Math.abs(l.x - X) < Math.abs(r.x - X) ? "L" : "R";
};

/** Put the grip of `side` on point p; tries the given forearm first, then shorter forearms / the other elbow side,
 *  and keeps the pose with the smallest miss. */
const solveTo = (c: Placed, side: Side, p: Pt, o: HandOpt & { hand: HandShape }) => {
  let best: { pose: Pose; miss: number } | null = null;
  for (const fore of [o.fore ?? 1, 1, 0.9, 0.8, 0.7]) for (const bend of o.bend ? [o.bend] : [undefined, 1, -1] as const) {
    const pose = handAt(c, side, p.x, p.y, { hand: o.hand, angle: o.angle, fore, bend });
    const miss = dist(handPositions({ ...c, pose })[side].grip, p);
    if (!best || miss < best.miss - 0.5) best = { pose, miss };
    if (miss < 1.5) return best;
  }
  return best!;
};
const contact = (who: Actor, side: Side, spec: PropSpec<any> | string, anchor: string, p: Pt, miss: number): Contact => ({
  who: who.name, side, prop: typeof spec === "string" ? spec : spec.name, anchor, x: p.x, y: p.y, tol: Math.max(10, 0.025 * H(who)), miss: Math.round(miss),
});

/** HOLD / TOUCH: hand `side` on `anchor` of a placed prop (prop gives the anchor, hand follows). */
export const touch = (who: Actor, spec: PropSpec<any>, place: PropPlace, anchor: string, o: HandOpt & { side?: Side } = {}) => {
  const p = propPoint(spec, place, anchor), side = o.side ?? sideToward(who, p.x);
  const r = solveTo(who, side, p, { ...o, hand: o.hand ?? "fist" });
  return { pose: r.pose, side, contacts: [contact(who, side, spec, anchor, p, r.miss)] };
};

/** EXCHANGE (serah-terima): the object floats between the two people at chest height (or `at`), the giver's hand on
 *  `from`, the receiver's on `to`. `giver2` / `receiver2` = an anchor for the OTHER hand too (e.g. "under": the
 *  receiver cups the bottom). Placement: the midpoint of the from/to anchors lands on `at`
 *  (default: halfway between the two near shoulders, 0.24 H below them). Move the people, not the hands, if a CONTACT fails. */
export const exchange = (spec: PropSpec<any>, giver: Actor, receiver: Actor, o: {
  from: string; to: string; at?: Pt; size?: number; drop?: number; giver2?: string; receiver2?: string;
  giverHand?: HandOpt; receiverHand?: HandOpt; giverSide?: Side; receiverSide?: Side;
}) => {
  const mid = (giver.x + receiver.x) / 2;
  const gs = o.giverSide ?? sideToward(giver, mid), rs = o.receiverSide ?? sideToward(receiver, mid);
  const a = shoulderAt(giver, gs), b = shoulderAt(receiver, rs);
  const at = o.at ?? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 + (o.drop ?? 0.24) * (H(giver) + H(receiver)) / 2 };
  const s = (o.size ?? spec.ref) / spec.ref, A = spec.anchors[o.from], B = spec.anchors[o.to];
  if (!A || !B) throw new Error(`${spec.name}: unknown anchor ${o.from}/${o.to}`);
  const place: PropPlace = { x: at.x - ((A[0] + B[0]) / 2) * s, y: at.y - ((A[1] + B[1]) / 2) * s, size: o.size };
  const contacts: Contact[] = [];
  const grip = (who: Actor, side: Side, anchor: string, hand: HandShape, ho: HandOpt = {}, base?: Pose) => {
    const p = propPoint(spec, place, anchor), c = base ? { ...who, pose: base } : who;
    const r = solveTo(c, side, p, { ...ho, hand: ho.hand ?? hand });
    contacts.push(contact(who, side, spec, anchor, p, r.miss));
    return r.pose;
  };
  // side views facing each other hold the object close to the chest: a foreshortened forearm (0.75) keeps the elbow
  // under the shoulder instead of poking out behind the back
  const sideFore = (c: Actor, ho?: HandOpt): HandOpt => (c.pose.view === "side" && ho?.fore === undefined ? { fore: 0.75, ...ho } : ho ?? {});
  let gp = grip(giver, gs, o.from, "hold", sideFore(giver, o.giverHand));
  if (o.giver2) gp = grip(giver, other(gs), o.giver2, "hold", {}, gp);
  let rp = grip(receiver, rs, o.to, "hold", sideFore(receiver, o.receiverHand));
  if (o.receiver2) rp = grip(receiver, other(rs), o.receiver2, "cup", {}, rp);
  return { place, giver: gp, receiver: rp, giverSide: gs, receiverSide: rs, contacts };
};

/** USE a tool on a work point: the tool's `tip` anchor goes on `target`, the tool turns so its handle points back
 *  toward the shoulder (+ `spin` degrees), the fist closes on `handle`. Returns pose, place and the contact. */
export const use = (who: Actor, spec: PropSpec<any>, target: Pt, o: { tip: string; handle: string; size?: number; spin?: number; side?: Side } & HandOpt) => {
  const side = o.side ?? sideToward(who, target.x), sh = shoulderAt(who, side);
  const T = spec.anchors[o.tip], Hd = spec.anchors[o.handle];
  if (!T || !Hd) throw new Error(`${spec.name}: unknown anchor ${o.tip}/${o.handle}`);
  const want = Math.atan2(sh.y - target.y, sh.x - target.x), have = Math.atan2(Hd[1] - T[1], Hd[0] - T[0]);
  const angle = ((want - have) * 180) / Math.PI + (o.spin ?? 0);
  const place: PropPlace = { x: target.x, y: target.y, at: o.tip, size: o.size, angle };
  const p = propPoint(spec, place, o.handle);
  const r = solveTo(who, side, p, { ...o, hand: o.hand ?? "fist" });
  return { pose: r.pose, place, side, contacts: [contact(who, side, spec, o.handle, p, r.miss)] };
};

/** CARRY (bag, basket) hanging plumb from a closed fist at the side, + its contact. */
export const carryIt = (who: Actor, side: Side, spec: PropSpec<any>, o: { size?: number; anchor?: string; out?: number; lean?: number } = {}) => {
  const r = carry(who, side, spec, o), anchor = o.anchor ?? "grip";
  const p = propPoint(spec, r.place, anchor), miss = dist(handPositions({ ...who, pose: r.pose })[side].grip, p);
  return { ...r, contacts: [contact(who, side, spec, anchor, p, miss)] };
};

/** POUR from a vessel into a target point (spout above it), fist on the handle, + contact and stream ends. */
export const pourIt = (who: Actor, side: Side, spec: PropSpec<any>, o: Parameters<typeof pour>[3]) => {
  const r = pour(who, side, spec, o), anchor = o.handle ?? "handle";
  const p = propPoint(spec, r.place, anchor), miss = dist(handPositions({ ...who, pose: r.pose })[side].grip, p);
  return { ...r, contacts: [contact(who, side, spec, anchor, p, miss)] };
};

/** HOLD UP (umbrella, sign, torch): the hand goes to `hand` (scene px), the prop hangs from it by `anchor`, upright
 *  unless `angle`. Hand gives, prop follows. */
export const holdIt = (who: Actor, side: Side, spec: PropSpec<any>, handPt: Pt, o: { anchor: string; size?: number; angle?: number } & HandOpt) => {
  const r = solveTo(who, side, handPt, { ...o, hand: o.hand ?? "fist" });
  const g = handPositions({ ...who, pose: r.pose })[side].grip;
  const place: PropPlace = { x: g.x, y: g.y, at: o.anchor, size: o.size, angle: o.angle ?? 0 };
  return { pose: r.pose, place, contacts: [contact(who, side, spec, o.anchor, g, 0)] };
};

/** REST: the free hand lies flat on a surface top at (X, Y). Counts as a job (prop "surface"). */
export const rest = (who: Actor, side: Side, X: number, Y: number, o: { fore?: number } = {}) => {
  let best = { pose: restOn(who, side, X, Y, o), miss: 1e9 };
  for (const fore of [o.fore ?? 0.6, 0.8, 1, 0.5]) {
    const pose = restOn(who, side, X, Y, { fore });
    const miss = dist(handPositions({ ...who, pose })[side].grip, { x: X, y: Y });
    if (miss < best.miss) best = { pose, miss };
    if (miss < 1.5) break;
  }
  return { pose: best.pose, contacts: [contact(who, side, "surface", "top", { x: X, y: Y }, best.miss)] };
};

/** Chain solvers on one person: later poses keep the arm the earlier ones set. `then(who, pose)` = who with that pose. */
export const withPose = <T extends Placed>(who: T, pose: Pose): T => ({ ...who, pose });

/** Invisible markers that render.mjs --check reads (CONTACT / FREE). Put it anywhere inside the <svg>. */
export const Contacts: React.FC<{ list: Contact[] }> = ({ list }) => (
  <g data-vox-contacts="1">
    {list.map((c, i) => (
      <circle key={i} cx={c.x} cy={c.y} r={0} fill="none" data-vox-contact={`${c.who}|${c.side}|${c.prop}|${c.anchor}|${c.tol}`} />
    ))}
  </g>
);
