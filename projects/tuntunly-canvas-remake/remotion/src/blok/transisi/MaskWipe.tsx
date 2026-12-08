// MaskWipe · B dibuka lewat bentuk (X02/X08/X09): lurus (tepi tegak lurus arah, termasuk diagonal), iris (lingkaran dari
// titik), pill (pil tumbuh lalu melebar ke frame), kartu (kartu meluncur dari arah lalu melebar). Lapisan pendamping opsional
// berwarna merek memimpin `memimpin` frame (layered wipe X09). A terdorong sedikit searah gerak (parallax), bukan memudar.
import React from "react";
import { TOKENS } from "../../ui/tokens";
import {
  PENUH, geserPenuh, insetCss, lerp, lerpKotak, poligonCss, potongSetengahBidang, radiusPenuh, sub, tandaArah, vektorArah,
  useWaktu, type Kotak, type Titik, type TransisiProps,
} from "./waktu";

export type BentukMask = "lurus" | "iris" | "pill" | "kartu";

export type MaskWipeProps = TransisiProps & {
  bentuk?: BentukMask;
  /** pusat iris/pill (px); bawaan tengah frame */
  titik?: Titik;
  /** warna lapisan pendamping yang memimpin; kosong = tanpa pendamping */
  pendamping?: string;
  /** frame pendamping memimpin (X09: 3 f) */
  memimpin?: number;
  /** radius sudut kartu/pill awal (px) */
  radius?: number;
  /** geser parallax A (px) searah gerak */
  dorongA?: number;
  /** iris saja: menutup (A mengecil ke titik di atas B) alih-alih membuka */
  tutup?: boolean;
};

const BAWAAN_KURVA = { lurus: "whip", iris: "land", pill: "heavy", kartu: "land" } as const;

export const MaskWipe: React.FC<MaskWipeProps> = ({
  a, b, bentuk = "lurus", arah = "kiri", titik, pendamping, memimpin = 3, radius = 28, dorongA = 60, tutup = false, ...w
}) => {
  const { W, H, D, lf, t, k } = useWaktu(w, 12, BAWAAN_KURVA[bentuk]);
  if (lf <= 0 && !pendamping) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;
  const tP = Math.min(1, Math.max(0, (lf + memimpin) / D));
  const tA = tandaArah(arah);
  const P = titik ?? { x: W / 2, y: H / 2 };

  // bentuk klip pada waktu linear x (0..1) → string clip-path; kurva diterapkan per fase
  const klip = (x: number): string => {
    const q = k(x);
    if (bentuk === "lurus") {
      const v = vektorArah(arah);
      const ss = [0, W].flatMap((x) => [0, H].map((y) => x * v.x + y * v.y));
      const smin = Math.min(...ss), smax = Math.max(...ss);
      return poligonCss(potongSetengahBidang(W, H, v, smin + (smax - smin) * q));
    }
    if (bentuk === "iris") {
      const r = radiusPenuh(P, W, H) * q;
      return `circle(${r.toFixed(1)}px at ${P.x.toFixed(1)}px ${P.y.toFixed(1)}px)`;
    }
    const penuh: Kotak = { x: 0, y: 0, w: W, h: H };
    if (bentuk === "pill") {
      const ph = H * 0.12, pw = W * 0.34;
      const q1 = k(sub(x, 0, 0.4)), q2 = k(sub(x, 0.4, 1));
      const pil: Kotak = { x: P.x - (pw * q1) / 2, y: P.y - ph / 2, w: pw * q1, h: ph };
      return insetCss(lerpKotak(pil, penuh, q2), W, H, lerp(ph / 2, 0, q2));
    }
    // kartu: meluncur dari sisi berlawanan arah, lalu melebar
    const kw = W * 0.46, kh = H * 0.46;
    const g = geserPenuh(arah, W, H);
    const q1 = k(sub(x, 0, 0.55)), q2 = k(sub(x, 0.55, 1));
    const kartu: Kotak = { x: (W - kw) / 2 - g.x * (1 - q1), y: (H - kh) / 2 - g.y * (1 - q1), w: kw, h: kh };
    return insetCss(lerpKotak(kartu, penuh, q2), W, H, lerp(radius, 0, q2));
  };

  if (bentuk === "iris" && tutup) {
    const r = radiusPenuh(P, W, H) * (1 - k(t));
    return (
      <div style={{ ...PENUH, overflow: "hidden" }}>
        <div style={PENUH}>{b}</div>
        <div style={{ ...PENUH, clipPath: `circle(${r.toFixed(1)}px at ${P.x.toFixed(1)}px ${P.y.toFixed(1)}px)` }}>{a}</div>
      </div>
    );
  }
  const kartuBayang = bentuk === "kartu" && t < 1;
  const e = k(t);
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: TOKENS.colors.surface }}>
      <div style={{ ...PENUH, transform: `translate(${tA.x * dorongA * e}px, ${tA.y * dorongA * e}px)` }}>{a}</div>
      {pendamping ? <div style={{ ...PENUH, background: pendamping, clipPath: klip(tP) }} /> : null}
      {/* bayangan kartu: drop-shadow di pembungkus (box-shadow ikut terpotong clip-path); satu sistem bayangan REF-SPEC §4 */}
      <div style={{ ...PENUH, filter: kartuBayang ? "drop-shadow(0 10px 26px rgba(20, 20, 20, 0.14))" : undefined }}>
        <div style={{ ...PENUH, clipPath: klip(t) }}>{b}</div>
      </div>
    </div>
  );
};

/** Iris (OVERHAUL-v2 §6.3): mask lingkaran dari satu titik; `tutup` = menutup ke titik. */
export const Iris: React.FC<Omit<MaskWipeProps, "bentuk">> = (p) => <MaskWipe bentuk="iris" {...p} />;
