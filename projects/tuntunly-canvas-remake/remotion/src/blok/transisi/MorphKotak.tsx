// MorphKotak · match cut / morph kotak UI ke kotak UI (X01 object carry + X02 mask dari bentuk).
// Kotak pembawa mulai TEPAT di kotak elemen A (`dari`), terangkat (bayangan s2), lalu berpindah dan berubah ukuran/radius ke
// kotak elemen B (`ke`) dengan `kurva`; A tergeser berlawanan arah perpindahan (parallax kecil). Setelah mendarat, B dibuka
// dari kotak `ke` keluar ke frame penuh (inset membulat, CURVE.land); elemen B di `ke` menutup pembawa, jadi sambungan
// terbaca sebagai satu benda yang berpindah.
import React from "react";
import { TOKENS } from "../../ui/tokens";
import { CURVE, PENUH, insetCss, lerp, lerpKotak, sub, useWaktu, type Kotak, type TransisiProps } from "./waktu";

export type MorphKotakProps = Omit<TransisiProps, "arah"> & {
  /** kotak elemen di A (px layar) */
  dari: Kotak;
  /** kotak elemen padanannya di B (px layar) */
  ke: Kotak;
  radiusDari?: number;
  radiusKe?: number;
  /** isi kotak pembawa (warna permukaan + garis tepi UI) */
  warnaKotak?: string;
  warnaGaris?: string;
  /** isi pembawa; kosong = potongan A di `dari` (paruh pertama) lalu potongan B di `ke` (paruh kedua), skala seragam */
  isi?: React.ReactNode;
  /** porsi progres untuk morph; sisanya untuk membuka B */
  porsiMorph?: number;
  /** parallax A berlawanan perpindahan (0..0,2) */
  parallax?: number;
  /** warna penambal tempat asal di A (elemen asli "terangkat"); kosong = elemen asli tetap terlihat */
  tutupDari?: string;
};

export const MorphKotak: React.FC<MorphKotakProps> = ({
  a, b, dari, ke, radiusDari = TOKENS.radii.card, radiusKe = TOKENS.radii.card, warnaKotak = TOKENS.colors.surface,
  warnaGaris = TOKENS.colors.border, isi, porsiMorph = 0.68, parallax = 0.08, tutupDari, ...w
}) => {
  const { W, H, D, lf, t, k: kurva } = useWaktu(w, 22, "heavy");
  if (lf <= 0) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;
  const qm = kurva(sub(t, 0, porsiMorph));
  const qb = CURVE.land(sub(t, porsiMorph, 1));
  const k = lerpKotak(dari, ke, qm);
  const r = lerp(radiusDari, radiusKe, qm);
  const angkat = Math.sin(Math.PI * qm); // bayangan paling tinggi di tengah perjalanan
  const dx = (ke.x + ke.w / 2 - (dari.x + dari.w / 2)) * qm, dy = (ke.y + ke.h / 2 - (dari.y + dari.h / 2)) * qm;
  const penuh: Kotak = { x: 0, y: 0, w: W, h: H };
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: TOKENS.colors.surface }}>
      <div style={{ ...PENUH, transform: `translate(${-dx * parallax}px, ${-dy * parallax}px)` }}>
        {a}
        {tutupDari ? <div style={{ position: "absolute", left: dari.x, top: dari.y, width: dari.w, height: dari.h, borderRadius: radiusDari, background: tutupDari }} /> : null}
      </div>
      <div
        style={{
          position: "absolute", left: k.x, top: k.y, width: k.w, height: k.h, borderRadius: r, background: warnaKotak,
          boxShadow: angkat > 0.02 ? `0 ${(4 + 14 * angkat).toFixed(1)}px ${(10 + 26 * angkat).toFixed(1)}px -8px rgba(20, 20, 20, ${(0.06 + 0.1 * angkat).toFixed(3)}), 0 0 0 1px ${warnaGaris}` : `0 0 0 1px ${warnaGaris}`,
          overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center",
        }}
      >
        {isi ?? (qm < 0.5 ? <Potongan adegan={a} sumber={dari} kotak={k} W={W} H={H} /> : <Potongan adegan={b} sumber={ke} kotak={k} W={W} H={H} />)}
      </div>
      {qb > 0 ? <div style={{ ...PENUH, clipPath: insetCss(lerpKotak(ke, penuh, qb), W, H, lerp(radiusKe, 0, qb)) }}>{b}</div> : null}
    </div>
  );
};

/** Potongan adegan pada kotak `sumber`, diskalakan seragam menutup `kotak` pembawa dan dipusatkan. */
const Potongan: React.FC<{ adegan: React.ReactNode; sumber: Kotak; kotak: Kotak; W: number; H: number }> = ({ adegan, sumber, kotak, W, H }) => {
  const s = Math.max(kotak.w / sumber.w, kotak.h / sumber.h);
  const left = kotak.w / 2 - (sumber.x + sumber.w / 2) * s, top = kotak.h / 2 - (sumber.y + sumber.h / 2) * s;
  return (
    <div style={{ position: "absolute", left, top, width: W, height: H, transformOrigin: "0 0", transform: `scale(${s})` }}>{adegan}</div>
  );
};
