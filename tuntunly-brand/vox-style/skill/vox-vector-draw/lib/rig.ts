// rig.ts: proportions of the person rig, in rig units. A standing figure measures RIG.total units
// from shoe sole to hair top; Character scales it so `height` px = RIG.total units.
// Ratios that matter (checked against the reference crops):
//   face width 100 → torso width at the shoulders 300 (3.0×), hips 248;
//   pelvis at 0.48 of the height; head (face + hair) ≈ 1/6.4 of the height;
//   hand length ≈ 0.6 × face height; forearm shorter than upper arm.
export const RIG = {
  total: 930,
  hipY: 10, hipX: 56, hipXSide: 12,
  thigh: 206, shin: 200, foot: 34,
  thighW: [114, 88], shinW: [88, 68],
  shoulderY: -258, shoulderX: 100, shoulderXSide: 0,
  upper: 168, fore: 146, upperW: [64, 52], foreW: [52, 42],
  neckTop: -322,
  hand: 1.22, // hand scale (hand length ≈ 0.6 × face height; gesturing hands read big because they are open)
} as const;

const deg = (r: number) => (r * 180) / Math.PI;

/** Two-bone IK in the torso frame: angles that put the wrist at (tx, ty).
 *  bend = +1 bends the elbow toward screen-right, -1 toward screen-left. Returns {shoulder, elbow}. */
export const reach = (sx: number, sy: number, tx: number, ty: number, bend: 1 | -1, u: number = RIG.upper, f: number = RIG.fore) => {
  const dx = tx - sx, dy = ty - sy;
  const d = Math.min(Math.hypot(dx, dy), u + f - 0.5);
  const at = deg(Math.atan2(dx, dy));
  const alpha = deg(Math.acos(Math.max(-1, Math.min(1, (u * u + d * d - f * f) / (2 * u * d)))));
  const shoulder = at + bend * alpha;
  const r = (shoulder * Math.PI) / 180;
  const ex = sx + u * Math.sin(r), ey = sy + u * Math.cos(r);
  const fore = deg(Math.atan2(tx - ex, ty - ey));
  let elbow = fore - shoulder;
  while (elbow > 180) elbow -= 360;
  while (elbow < -180) elbow += 360;
  return { shoulder, elbow };
};
