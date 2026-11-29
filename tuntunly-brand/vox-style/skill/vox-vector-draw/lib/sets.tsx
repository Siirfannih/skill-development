// sets.tsx (r11): set pieces for shot templates (the bg / counter slots). Every colour goes through the active mood
// (useBgTone / bgColor), so a set piece is always calmer than the hero and follows the weather. Same object recipe:
// origin bottom-centre (or top-left for wall panels), base → one shade → one highlight → a few key details.
import React from "react";
import { useTheme, type ClothName } from "./theme";
import { useMood, bgTone, bgColor, type Plane } from "./mood";
import { rrect, capsule } from "./geom";

/** Street-food cart (gerobak) seen from the front, as the COUNTER of an Exchange shot: top board at `top`, body down
 *  past the frame bottom, a sign panel, optional wheel (only when `bottom` is inside the frame). `x0..x1` = its width (crop it at the frame edge). */
export const Cart: React.FC<{ x0: number; x1: number; top: number; bottom: number; color?: ClothName; sign?: string; signX?: number; plane?: Plane; wheel?: boolean }> = ({ x0, x1, top, bottom, color = "sky", sign, signX, plane = 0, wheel = false }) => {
  const t = useTheme(), m = useMood();
  const body = bgTone(m, t.cloth[color], plane), wood = bgTone(m, t.cloth.sand, plane), sg = bgTone(m, t.cloth.yellow, plane);
  const w = x1 - x0, bt = top + 34, sx = signX ?? x0 + w * 0.5;
  return (
    <g data-vox-set="cart">
      <rect x={x0} y={bt} width={w} height={bottom - bt} fill={body.base} />
      <rect x={x0} y={bt} width={w} height={26} fill={body.shade} />
      <path d={`M ${x0} ${bt + 120} L ${x1} ${bt + 120}`} stroke={body.line} strokeWidth={3} />
      <rect x={x1 - w * 0.12} y={bt} width={w * 0.12} height={bottom - bt} fill={body.shade} />
      {sign ? (
        <g>
          <path d={rrect(sx - 190, bt + 160, 380, 150, 18)} fill={sg.base} />
          <path d={`M ${sx - 160} ${bt + 178} L ${sx + 40} ${bt + 178}`} stroke={sg.light} strokeWidth={6} strokeLinecap="round" />
          <text x={sx} y={bt + 268} textAnchor="middle" fontFamily="Helvetica, Arial, sans-serif" fontWeight={800} fontSize={96} fill={t.ink}>{sign}</text>
        </g>
      ) : null}
      {wheel ? <g><circle cx={x0 + 150} cy={bottom - 100} r={90} fill={t.cloth.ink.base} /><circle cx={x0 + 150} cy={bottom - 100} r={34} fill={wood.shade} /></g> : null}
      <path d={rrect(x0 - 16, top, w + 32, 40, 10)} fill={wood.base} />
      <rect x={x0 - 16} y={top + 26} width={w + 32} height={14} fill={wood.shade} />
      <path d={`M ${x0 + 10} ${top + 9} L ${x0 + w * 0.6} ${top + 9}`} stroke={wood.light} strokeWidth={6} strokeLinecap="round" />
    </g>
  );
};

/** Workshop wall panel (pegboard) from x0 to x1, top y0 to y1: hole grid + hanging tool silhouettes (wrenches,
 *  hammer, coiled tube) + one spare tyre on a hook. Middle plane: muted, low-contrast, it explains "bengkel". */
export const Pegboard: React.FC<{ x0: number; x1: number; y0: number; y1: number; plane?: Plane; tyre?: number }> = ({ x0, x1, y0, y1, plane = 1, tyre }) => {
  const t = useTheme(), m = useMood();
  const board = bgTone(m, t.cloth.sand, plane), tool = bgColor(m, t.hair.grey.shade, plane), red = bgTone(m, t.cloth.burnt, plane);
  const dark = bgColor(m, t.cloth.ink.light, plane);
  const holes: React.ReactNode[] = [];
  for (let y = y0 + 40; y < y1 - 20; y += 84) for (let x = x0 + 40; x < x1 - 20; x += 84) holes.push(<circle key={`${x},${y}`} cx={x} cy={y} r={5} fill={board.shade} />);
  const W = x1 - x0, ty = tyre ?? x0 + W * 0.8;
  return (
    <g data-vox-set="pegboard">
      <rect x={x0} y={y0} width={W} height={y1 - y0} fill={board.base} />
      <rect x={x0} y={y1 - 22} width={W} height={22} fill={board.shade} />
      {holes}
      {[0.08, 0.15, 0.21].map((u, i) => (
        <g key={i} transform={`translate(${x0 + W * u} ${y0 + 70})`}>
          <path d={capsule(0, 0, 0, 200 - i * 30, 14)} fill={tool} />
          <circle cx={0} cy={0} r={24} fill={tool} /><rect x={-8} y={-26} width={16} height={22} fill={board.base} />
        </g>
      ))}
      <g transform={`translate(${x0 + W * 0.34} ${y0 + 60})`}>
        <path d={capsule(0, 0, 0, 190, 12)} fill={red.base} />
        <path d={rrect(-46, -14, 92, 36, 8)} fill={tool} />
      </g>
      <g transform={`translate(${x0 + W * 0.52} ${y0 + 150})`}>
        <circle r={74} fill="none" stroke={dark} strokeWidth={14} />
        <circle r={50} fill="none" stroke={dark} strokeWidth={10} />
      </g>
      <g transform={`translate(${ty} ${y0 + 60})`}>
        <rect x={-6} y={-30} width={12} height={40} fill={tool} />
        <circle cy={130} r={130} fill={dark} />
        <circle cy={130} r={96} fill={board.base} />
        <path d={`M -108 80 A 118 118 0 0 1 -40 18`} stroke={bgColor(m, t.cloth.ink.base, 0)} strokeWidth={6} fill="none" strokeLinecap="round" />
      </g>
    </g>
  );
};

/** Low workshop shelf with cans on the floor line (middle plane). x = centre, y = floor. */
export const CanShelf: React.FC<{ x: number; y: number; w?: number; plane?: Plane }> = ({ x, y, w = 360, plane = 1 }) => {
  const t = useTheme(), m = useMood();
  const wood = bgTone(m, t.cloth.burnt, plane), cans = [bgTone(m, t.cloth.blue, plane), bgTone(m, t.cloth.green, plane), bgTone(m, t.cloth.yellow, plane)];
  const h = w * 0.62;
  return (
    <g data-vox-set="shelf">
      <rect x={x - w / 2} y={y - h} width={w} height={h} fill={wood.shade} />
      <rect x={x - w / 2 + 14} y={y - h + 14} width={w - 28} height={h / 2 - 20} fill={wood.line} />
      <rect x={x - w / 2 + 14} y={y - h / 2 + 8} width={w - 28} height={h / 2 - 22} fill={wood.line} />
      {[0, 1, 2].map((i) => {
        const cx = x - w / 2 + 56 + i * (w - 112) / 2, cy = y - h / 2 + 2, c = cans[i];
        return <g key={i}><rect x={cx - 34} y={cy - 84} width={68} height={84} rx={6} fill={c.base} /><rect x={cx + 10} y={cy - 84} width={24} height={84} fill={c.shade} /><rect x={cx - 36} y={cy - 92} width={72} height={12} rx={4} fill={c.light} /></g>;
      })}
    </g>
  );
};
