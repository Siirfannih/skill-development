// DorongMasuk · push / zoom-through ke titik atau elemen (C03/C05/X04 + C21 pendaratan).
// A membesar di sekitar titik target sambil titik itu ditarik ke tengah layar (zoom dihitung di ruang log), potong di
// frame tercepat (e = 0,5), lalu B mendarat dari skala besar ke 1. Blur hanya saat cepat, dihitung dari laju zoom
// (bukan blur masuk). Tanpa crossfade.
import React from "react";
import { useVideoConfig } from "remotion";
import { CURVE, PENUH, fr, pusatKotak, sub, vektorArah, useWaktu, type Kotak, type Titik, type TransisiProps } from "./waktu";

export type DorongMasukProps = TransisiProps & {
  /** titik target di layar (px). Diutamakan `target` (kotak elemen) bila ada */
  titik?: Titik;
  target?: Kotak;
  /** zoom A di frame potong (±2–3,5×) */
  skalaA?: number;
  /** skala awal B saat mendarat (1 = tanpa pendaratan zoom) */
  skalaB?: number;
  /** batas blur zoom (px) */
  blurMaks?: number;
  /** warna di bawah lapis (tampak hanya di tepi saat B mengecil); bawaan transparan */
  latar?: string;
  /** warna objek yang dimasuki (C05: latar baru = warna objek); diisi = frame potong dibanjiri warna ini `banjir` f */
  warnaObjek?: string;
  /** frame banjir warna objek tepat sesudah potong (bawaan 2 bila warnaObjek diisi) */
  banjir?: number;
  /** C21: B mendarat dari blur penuh ke tajam selama N frame sesudah potong (0 = blur dari kecepatan saja) */
  mendarat?: number;
};

export const DorongMasuk: React.FC<DorongMasukProps> = ({
  a, b, arah, titik, target, skalaA = 3.2, skalaB = 1.7, blurMaks = 14, latar, warnaObjek, banjir, mendarat = 0, ...w
}) => {
  const { W, H, D, lf, eDi } = useWaktu(w, 16, "whip");
  const c = { x: W / 2, y: H / 2 };
  const v = arah ? vektorArah(arah) : { x: 0, y: 0 };
  const P = target ? pusatKotak(target) : titik ?? { x: c.x + v.x * W * 0.28, y: c.y + v.y * H * 0.28 };

  // keadaan pada frame lokal x: fase A (e < 0,5) log-zoom 1 → skalaA; fase B log-zoom skalaB → 1
  const keadaan = (x: number) => {
    const e = eDi(x);
    if (e < 0.5) {
      const q = sub(e, 0, 0.5);
      return { fase: "a" as const, s: Math.exp(Math.log(skalaA) * q), q };
    }
    const q = sub(e, 0.5, 1);
    return { fase: "b" as const, s: Math.exp(Math.log(skalaB) * (1 - q)), q };
  };
  const k = keadaan(lf);
  const laju = Math.abs(Math.log(keadaan(lf + 0.5).s) - Math.log(keadaan(lf - 0.5).s));
  const bz = Math.min(blurMaks, laju * 60);
  // frame potong (e melewati 0,5), dicari numerik dari kurva
  let potong = 0;
  while (potong < D && eDi(potong) < 0.5) potong += 0.25;
  const sejak = lf - potong;
  const nBanjir = warnaObjek ? banjir ?? 2 : 0;
  // C21: blur pendaratan meluruh dengan CURVE.land selama `mendarat` f; digabung dengan blur kecepatan (ambil terbesar)
  // pendaratan dipotong agar selesai di dalam durasi transisi (rantai berhenti merender transisi di frame D)
  const nLand = Math.min(mendarat, Math.max(1, D - potong));
  const bLand = mendarat > 0 && sejak >= 0 ? blurMaks * (1 - CURVE.land(sub(sejak, 0, nLand))) : 0;
  const bTotal = Math.max(lf > 0 && lf < D ? bz : 0, bLand);
  const filter = bTotal > 0.3 ? `blur(${bTotal.toFixed(2)}px)` : undefined;

  if (k.fase === "a") {
    const dx = (c.x - P.x) * k.q, dy = (c.y - P.y) * k.q;
    return (
      <div style={{ ...PENUH, overflow: "hidden", background: latar }}>
        <div style={{ ...PENUH, transformOrigin: `${P.x}px ${P.y}px`, transform: `translate(${dx}px, ${dy}px) scale(${k.s})`, filter }}>{a}</div>
      </div>
    );
  }
  if (sejak >= 0 && sejak < nBanjir) return <div style={{ ...PENUH, background: warnaObjek }} />;
  return (
    <div style={{ ...PENUH, overflow: "hidden", background: warnaObjek ?? latar }}>
      <div style={{ ...PENUH, transformOrigin: "50% 50%", transform: `scale(${k.s})`, filter }}>{b}</div>
    </div>
  );
};

/** ZoomThrough (OVERHAUL-v2 §6.2): DorongMasuk dengan pendaratan C21 12 f bawaan. Isi `warnaObjek` untuk latar baru =
 *  warna objek; kurva bawaan "whip" = pra-gulung ease-in, potong di puncak kecepatan. */
export const ZoomThrough: React.FC<DorongMasukProps> = (p) => {
  const { fps } = useVideoConfig();
  return <DorongMasuk mendarat={fr(12, fps)} {...p} durasi={p.durasi ?? fr(DURASI_ZOOM, fps)} />;
};
/** durasi bawaan ZoomThrough (@30 fps): ±12 f pra-gulung sampai potong + 12 f pendaratan C21 */
export const DURASI_ZOOM = 24;
