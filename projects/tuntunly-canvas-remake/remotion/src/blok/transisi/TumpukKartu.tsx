// TumpukKartu · stack / slide kartu: B datang sebagai kartu dari sisi berlawanan `arah`, didahului 0–2 kartu pendamping
// berwarna merek (jeda tidak rata, react() toolkit), menumpuk di atas A. A mundur (skala turun + tergeser searah dorongan,
// bukan memudar). Setelah mendarat, kartu B melebar ke frame penuh dan radiusnya ke 0.
import React from "react";
import { useVideoConfig } from "remotion";
import { react } from "../../toolkit/gerak/curves";
import { TOKENS } from "../../ui/tokens";
import { CURVE, PENUH, geserPenuh, lerp, sub, useWaktu, type TransisiProps } from "./waktu";

export type TumpukKartuProps = TransisiProps & {
  /** warna kartu pendamping (urut dari paling bawah); [] = tanpa pendamping */
  pendamping?: string[];
  /** skala kartu saat meluncur sebelum melebar */
  skalaKartu?: number;
  radius?: number;
  /** porsi progres untuk meluncur; sisanya melebar */
  porsiLuncur?: number;
  /** skala akhir A yang mundur */
  mundurA?: number;
  /** warna ruang di belakang A yang mundur */
  latar?: string;
};

export const TumpukKartu: React.FC<TumpukKartuProps> = ({
  a, b, arah = "atas", pendamping = [TOKENS.colors.accentTint, TOKENS.colors.accent], skalaKartu = 0.82, radius = 32,
  porsiLuncur = 0.66, mundurA = 0.9, latar = TOKENS.colors.surfaceSunk, ...w
}) => {
  const { fps } = useVideoConfig();
  const { W, H, D, lf, t, k } = useWaktu(w, 16, "land");
  if (lf <= 0) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;
  const g = geserPenuh(arah, W, H);
  const n = pendamping.length;
  // kartu ke-i (0 = pendamping terbawah, n = B) berangkat lebih awal sebanyak jeda react; B paling akhir
  const jeda = (i: number) => react(n - i, fps, 0.8);
  const kartu = (i: number) => {
    const ti = Math.min(1, Math.max(0, (lf + jeda(i)) / D));
    const ql = k(sub(ti, 0, porsiLuncur));
    const qx = i === n ? CURVE.land(sub(ti, porsiLuncur, 1)) : 0;
    const s = lerp(skalaKartu - 0.03 * (n - i), 1, qx);
    return { x: -g.x * (1 - ql), y: -g.y * (1 - ql), s, r: lerp(radius, 0, qx) / s, q: ql };
  };
  const qA = k(sub(t, 0, porsiLuncur));
  const sA = lerp(1, mundurA, qA);
  const tA = { x: g.x * 0.06 * qA, y: g.y * 0.06 * qA };
  const kotak = (k: ReturnType<typeof kartu>): React.CSSProperties => ({
    ...PENUH, transformOrigin: "50% 50%", transform: `translate(${k.x}px, ${k.y}px) scale(${k.s})`,
    borderRadius: k.r, overflow: "hidden",
  });
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: latar }}>
      <div style={{ ...PENUH, transform: `translate(${tA.x}px, ${tA.y}px) scale(${sA})`, borderRadius: radius * sub(1 - sA, 0, 1 - mundurA), overflow: "hidden" }}>{a}</div>
      {pendamping.map((c, i) => (
        <div key={i} style={{ ...kotak(kartu(i)), background: c, boxShadow: TOKENS.shadows.s2 }} />
      ))}
      <div style={{ ...kotak(kartu(n)), background: TOKENS.colors.surface, boxShadow: TOKENS.shadows.s2 }}>{b}</div>
    </div>
  );
};
