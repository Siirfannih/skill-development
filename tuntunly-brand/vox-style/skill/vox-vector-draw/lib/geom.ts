// geom.ts: shape primitives shared by the rig and the objects.

/** Tapered capsule hanging from (0,0) down to (0,len): width w0 at the top joint, w1 at the bottom joint.
 *  Both ends are full half-circles, so a child segment rotating at the bottom joint never shows a gap. */
export const taper = (len: number, w0: number, w1: number): string => {
  const a = w0 / 2, b = w1 / 2;
  return `M ${-a} 0 L ${-b} ${len} A ${b} ${b} 0 0 0 ${b} ${len} L ${a} 0 A ${a} ${a} 0 0 0 ${-a} 0 Z`;
};

/** Capsule between two points with width w (fingers, straps, cables). */
export const capsule = (x1: number, y1: number, x2: number, y2: number, w: number): string => {
  const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1;
  const nx = (-dy / L) * (w / 2), ny = (dx / L) * (w / 2), r = w / 2;
  return `M ${x1 + nx} ${y1 + ny} L ${x2 + nx} ${y2 + ny} A ${r} ${r} 0 0 0 ${x2 - nx} ${y2 - ny} L ${x1 - nx} ${y1 - ny} A ${r} ${r} 0 0 0 ${x1 + nx} ${y1 + ny} Z`;
};

/** Rounded rectangle as a path (so it can be clipped / combined). */
export const rrect = (x: number, y: number, w: number, h: number, r: number): string => {
  const q = Math.min(r, w / 2, h / 2);
  return `M ${x + q} ${y} H ${x + w - q} Q ${x + w} ${y} ${x + w} ${y + q} V ${y + h - q} Q ${x + w} ${y + h} ${x + w - q} ${y + h} H ${x + q} Q ${x} ${y + h} ${x} ${y + h - q} V ${y + q} Q ${x} ${y} ${x + q} ${y} Z`;
};

/** Polygon with every corner rounded by r (quadratic corners). The workhorse for "geometric but soft" objects. */
export const roundPoly = (pts: [number, number][], r: number): string => {
  const n = pts.length;
  let d = "";
  for (let i = 0; i < n; i++) {
    const [px, py] = pts[(i - 1 + n) % n], [cx, cy] = pts[i], [nx, ny] = pts[(i + 1) % n];
    const l1 = Math.hypot(cx - px, cy - py), l2 = Math.hypot(nx - cx, ny - cy);
    const q = Math.min(r, l1 / 2, l2 / 2);
    const ax = cx + ((px - cx) / l1) * q, ay = cy + ((py - cy) / l1) * q;
    const bx = cx + ((nx - cx) / l2) * q, by = cy + ((ny - cy) / l2) * q;
    d += `${i === 0 ? "M" : "L"} ${ax} ${ay} Q ${cx} ${cy} ${bx} ${by} `;
  }
  return d + "Z";
};

/** Direction of a limb hanging at angle a (deg, 0 = straight down, + = lower end swings to screen-right). */
export const dir = (a: number, len: number): [number, number] => {
  const r = (a * Math.PI) / 180;
  return [len * Math.sin(r), len * Math.cos(r)];
};

/** Stable, SVG-safe id from React.useId(). */
export const safeId = (id: string) => "v" + id.replace(/[^a-zA-Z0-9_-]/g, "");
