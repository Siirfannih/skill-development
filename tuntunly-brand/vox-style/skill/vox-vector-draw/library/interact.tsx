// library/interact.tsx (2026-11-29): person ↔ person contacts the r11 solvers do not cover (blind test 6: a mother
// holding her child, a doctor's stethoscope on a child's chest). Same contract as lib/interact.tsx: the solver poses
// the hand AND returns a Contact, and the body point is drawn as an invisible anchor so render --check CONTACT can
// measure it. Draw <BodyAnchors list/> anywhere in the frame; give both figures allowTouch.
import React from "react";
import { handPositions } from "../lib/Character";
import { handAt } from "../lib/aim";
import { shoulderAt } from "../lib/grip";
import { RIG } from "../lib/rig";
import type { Contact } from "../lib/interact";
import type { HandShape, Pose } from "../lib/poses";
import type { Person } from "./cast";

type Side = "L" | "R";
type Pt = { x: number; y: number };
export type BodyPoint = { prop: string; anchor: string; x: number; y: number };
const dist = (a: Pt, b: Pt) => Math.hypot(a.x - b.x, a.y - b.y);

const solve = (who: Person, side: Side, p: Pt, hand: HandShape, angle?: number) => {
  let best: { pose: Pose; miss: number } | null = null;
  for (const fore of [1, 0.9, 0.8, 0.7, 0.6]) for (const bend of [undefined, 1, -1] as const) {
    const pose = handAt(who, side, p.x, p.y, { hand, angle, fore, bend });
    const miss = dist(handPositions({ ...who, pose })[side].grip, p);
    if (!best || miss < best.miss - 0.5) best = { pose, miss };
    if (miss < 1.5) return best;
  }
  return best!;
};
const contactOf = (who: Person, side: Side, b: BodyPoint, miss: number): Contact => ({
  who: who.name, side, prop: b.prop, anchor: b.anchor, x: b.x, y: b.y, tol: Math.max(10, 0.025 * (who.height ?? RIG.total)), miss: Math.round(miss),
});

/** Scene point on the top of `of`'s shoulder (side L/R), slightly inside the silhouette. */
export const shoulderTop = (of: Person, side: Side): Pt => {
  const s = shoulderAt(of, side), k = (of.height ?? RIG.total) / RIG.total;
  return { x: s.x, y: s.y - 30 * k * (of.kid ? 0.9 : 1) };
};

/** A hand resting on another person's shoulder (parent behind a child, friend). Side of `who` defaults to the hand
 *  nearer to `of`; side of `of` = the shoulder nearer to `who`. */
export const handOnShoulder = (who: Person, of: Person, o: { side?: Side; ofSide?: Side } = {}) => {
  const ofSide = o.ofSide ?? (Math.abs(shoulderAt(of, "L").x - who.x) < Math.abs(shoulderAt(of, "R").x - who.x) ? "L" : "R");
  const pt = shoulderTop(of, ofSide);
  const side = o.side ?? (Math.abs(shoulderAt(who, "L").x - pt.x) < Math.abs(shoulderAt(who, "R").x - pt.x) ? "L" : "R");
  const r = solve(who, side, pt, "relaxed", (pt.x > who.x ? 1 : -1) * 75);
  const b: BodyPoint = { prop: `Body-${of.name}`, anchor: "shoulder", ...pt };
  return { pose: r.pose, side, body: b, contacts: [contactOf(who, side, b, r.miss)] };
};

/** Two people holding hands (parent + child): both hands meet at a point between them at the shorter person's
 *  hand height + a little lift; the adult reaches down, the child up. Returns both poses and two contacts. */
export const holdHands = (a: Person, b: Person, o: { sideA?: Side; sideB?: Side; lift?: number } = {}) => {
  const sa = o.sideA ?? (Math.abs(shoulderAt(a, "R").x - b.x) < Math.abs(shoulderAt(a, "L").x - b.x) ? "R" : "L");
  const sb = o.sideB ?? (Math.abs(shoulderAt(b, "R").x - a.x) < Math.abs(shoulderAt(b, "L").x - a.x) ? "R" : "L");
  const A = shoulderAt(a, sa), B = shoulderAt(b, sb);
  const low = A.y > B.y ? a : b, lowSh = A.y > B.y ? A : B;
  const reach = (RIG.upper + RIG.fore) * ((low.height ?? RIG.total) / RIG.total);
  // the lowest point BOTH arms reach at the middle (0.94 of the arm, elbows soft), lifted by `lift` of the child's reach
  const mx = (A.x + B.x) / 2;
  const can = (who: Person, sh: Pt) => { const R = 0.94 * (RIG.upper + RIG.fore) * ((who.height ?? RIG.total) / RIG.total), dx = Math.abs(mx - sh.x); return sh.y + Math.sqrt(Math.max(0, R * R - dx * dx)); };
  const meet = { x: mx, y: Math.min(can(a, A), can(b, B), lowSh.y + reach * (1 - (o.lift ?? 0.25))) };
  const ra = solve(a, sa, meet, "fist"), rb = solve(b, sb, meet, "hold");
  const body: BodyPoint = { prop: `Hands-${a.name}-${b.name}`, anchor: "grip", ...meet };
  return { a: ra.pose, b: rb.pose, sideA: sa, sideB: sb, body, contacts: [contactOf(a, sa, body, ra.miss), contactOf(b, sb, body, rb.miss)] };
};

/** Invisible anchors on bodies for render --check CONTACT. */
export const BodyAnchors: React.FC<{ list: BodyPoint[] }> = ({ list }) => (
  <g>{list.map((b, i) => (
    <g key={i} data-vox-prop={b.prop}><circle cx={b.x} cy={b.y} r={0} fill="none" data-vox-anchor={b.anchor} /></g>
  ))}</g>
);

/** Chest point of a person (stethoscope, hand on heart): centre of the torso, 0.12 H below the shoulders. */
export const chestOf = (p: Person): Pt => {
  const l = shoulderAt(p, "L"), r = shoulderAt(p, "R"), k = (p.height ?? RIG.total) / RIG.total;
  return { x: (l.x + r.x) / 2 + (p.pose.view === "side" ? (p.flip ? -1 : 1) * 40 * k : 0), y: (l.y + r.y) / 2 + 110 * k };
};
/** Neck base (collar) of a person, and its half-width in px (stethoscope tube). */
export const neckOf = (p: Person) => {
  const l = shoulderAt(p, "L"), r = shoulderAt(p, "R"), k = (p.height ?? RIG.total) / RIG.total;
  return { x: (l.x + r.x) / 2 + (p.pose.view === "side" ? (p.flip ? -1 : 1) * 10 * k : 0), y: (l.y + r.y) / 2 - 50 * k, w: (p.pose.view === "side" ? 26 : 30) * k };
};
