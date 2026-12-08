// RuangNegatif · reveal dari negative space (X15 mask shrink → titik → ledak).
// Fase (pada waktu yang dibengkokkan `kurva`): A mengecil ke titik sambil sudutnya membulat jadi lingkaran (CURVE.leave,
// makin cepat) → titik merek diam sejenak di ruang kosong → B meledak keluar dari titik lewat iris (CURVE.land) dengan
// cincin pendamping yang memimpin, B mengendap 1,08 → 1. Pertukaran A → titik terjadi saat A ≤ ukuran titik (match bentuk).
import React from "react";
import { TOKENS } from "../../ui/tokens";
import { CURVE, PENUH, radiusPenuh, sub, useWaktu, type Titik, type TransisiProps } from "./waktu";

export type RuangNegatifProps = TransisiProps & {
  /** titik kumpul (px); bawaan tengah frame */
  titik?: Titik;
  /** warna ruang kosong */
  warnaRuang?: string;
  /** warna titik dan cincin pendamping */
  warnaTitik?: string;
  /** diameter titik (px) */
  ukuranTitik?: number;
  /** batas fase: [akhir mengecil, akhir diam] dalam progres 0..1 */
  fase?: [number, number];
};

export const RuangNegatif: React.FC<RuangNegatifProps> = ({
  a, b, titik, warnaRuang = "#FFFFFF", warnaTitik = TOKENS.colors.accent, ukuranTitik = 34, fase = [0.42, 0.56], ...w
}) => {
  const { W, H, D, lf, e } = useWaktu(w, 26, "drift");
  const P = titik ?? { x: W / 2, y: H / 2 };
  if (lf <= 0) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;
  const [f1, f2] = fase;
  const ruang: React.CSSProperties = { ...PENUH, overflow: "hidden", background: warnaRuang };

  if (e < f1) {
    const q = CURVE.leave(sub(e, 0, f1));
    // ukuran kotak A di layar menyusut dari frame penuh ke diameter titik (ruang log)
    const sAkhir = ukuranTitik / H;
    const s = Math.exp(Math.log(sAkhir) * q);
    const lebar = W * s, tinggi = H * s;
    if (Math.max(lebar, tinggi) <= ukuranTitik * 2) {
      return <div style={ruang}><TitikMerek P={P} d={ukuranTitik} warna={warnaTitik} /></div>;
    }
    // pusat A bergerak dari tengah frame ke titik
    const cx = W / 2 + (P.x - W / 2) * q, cy = H / 2 + (P.y - H / 2) * q;
    const r = Math.min(tinggi, lebar) / 2 * q; // sudut membulat menuju lingkaran
    return (
      <div style={ruang}>
        <div style={{ position: "absolute", left: cx - lebar / 2, top: cy - tinggi / 2, width: lebar, height: tinggi, overflow: "hidden", borderRadius: r }}>
          <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, transformOrigin: "0 0", transform: `scale(${s})` }}>{a}</div>
        </div>
      </div>
    );
  }
  if (e < f2) {
    // titik diam di ruang kosong; satu denyut kecil (land naik, heavy turun)
    const q = sub(e, f1, f2);
    const denyut = 1 + 0.18 * (CURVE.land(sub(q, 0, 0.4)) - CURVE.heavy(sub(q, 0.4, 1)));
    return <div style={ruang}><TitikMerek P={P} d={ukuranTitik * denyut} warna={warnaTitik} /></div>;
  }
  const q = CURVE.land(sub(e, f2, 1));
  const qp = CURVE.land(sub(e + 0.08, f2, 1));
  const R = radiusPenuh(P, W, H);
  const r = ukuranTitik / 2 + (R - ukuranTitik / 2) * q;
  const rp = ukuranTitik / 2 + (R - ukuranTitik / 2) * qp;
  return (
    <div style={ruang}>
      <div style={{ ...PENUH, background: warnaTitik, clipPath: `circle(${rp.toFixed(1)}px at ${P.x}px ${P.y}px)` }} />
      <div style={{ ...PENUH, clipPath: `circle(${r.toFixed(1)}px at ${P.x}px ${P.y}px)` }}>
        <div style={{ ...PENUH, transformOrigin: `${P.x}px ${P.y}px`, transform: `scale(${1.08 - 0.08 * q})` }}>{b}</div>
      </div>
    </div>
  );
};

const TitikMerek: React.FC<{ P: Titik; d: number; warna: string }> = ({ P, d, warna }) => (
  <div style={{ position: "absolute", left: P.x - d / 2, top: P.y - d / 2, width: d, height: d, borderRadius: d / 2, background: warna }} />
);
