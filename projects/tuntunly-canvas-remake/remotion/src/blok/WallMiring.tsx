// WallMiring · tilted 3D wall (mekanik faisalintech, REF-SPEC §0; STORYBOARD c06): kartu frame video ini sendiri (K5) di
// bidang miring rotX 28°, rotZ −12°, reveal-out masuk (C06, heavy 18 f) lalu truck diagonal konstan (C08, linear sah untuk truck).
// Satu kartu bisa maju (C17 rack focus 1,0 → 1,25×) sementara wall di belakang blur 10–12 px dan dicuci putih 35 %.
import React from "react";
import { Img, staticFile } from "remotion";
import { move } from "../toolkit/gerak/curves";
import { TOKENS } from "../ui/tokens";
import { BlokAkar, lerp, useF } from "./dasar";

export type WallMiringProps = {
  /** daftar gambar (path public/, mis. "uji/c01.png"); diulang bila sel lebih banyak */
  gambar: string[];
  kolom?: number;
  baris?: number;
  /** lebar kartu (px dunia) */
  w?: number;
  /** frame reveal-out masuk (skala 2,2 → 1) */
  masuk?: number;
  /** kecepatan truck diagonal (px/f) */
  laju?: number;
  /** kartu maju: indeks gambar + frame */
  maju?: { i: number; di: number; /** false = kartu maju disembunyikan (diambil alih lapisan lain), blur/cuci tetap */ tampil?: boolean };
  rotX?: number;
  rotZ?: number;
  /** skala awal reveal-out (bawaan 2,2); kartu tengah memenuhi frame bila = 1920 / w */
  skalaAwal?: number;
  /** durasi reveal-out (f, heavy), bawaan 18 */
  durReveal?: number;
  /** opsional: kurva fokus 0..1 dari luar (blur + cuci wall), menggantikan kurva maju.di; untuk maju → kembali → maju */
  fokus?: number;
  /** opsional (OVERHAUL-v2 D02): isi kartu ke-k (mis. ubin yang memutar videonya); bawaan = gambar diam `gambar[k]` */
  isiKartu?: (src: string, k: number) => React.ReactNode;
  f?: number;
};

const Kartu: React.FC<{ src: string; w: number; isi?: React.ReactNode }> = ({ src, w, isi }) => (
  <div style={{ position: "relative", width: w, height: (w * 9) / 16, borderRadius: 16, overflow: "hidden", background: "#FFFFFF", boxShadow: "0 1px 2px rgba(20,20,20,0.08), 0 22px 44px -12px rgba(20,20,20,0.28)", flexShrink: 0 }}>
    {isi ?? <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", display: "block" }} />}
  </div>
);

export const WallMiring: React.FC<WallMiringProps> = ({
  gambar,
  kolom = 6,
  baris = 5,
  w = 560,
  masuk = 0,
  laju = 2.2,
  maju,
  rotX = 28,
  rotZ = -12,
  skalaAwal = 2.2,
  durReveal = 18,
  fokus: fokusLuar,
  isiKartu,
  f: fProp,
}) => {
  const f = useF(fProp);
  const gap = 40;
  const h = (w * 9) / 16;
  const reveal = move(f, masuk, durReveal, "heavy");
  const truck = Math.max(0, f - masuk) * laju;
  const fokus = fokusLuar ?? (maju ? move(f, maju.di, 9, "heavy") : 0);
  const lebar = kolom * w + (kolom - 1) * gap;
  const tinggi = baris * h + (baris - 1) * gap;
  const sel = Array.from({ length: kolom * baris }, (_, k) => gambar[k % gambar.length]);
  return (
    <BlokAkar latar={TOKENS.colors.canvasBg}>
      <div style={{ position: "absolute", inset: 0, perspective: 2200, perspectiveOrigin: "50% 40%" }}>
        <div
          style={{
            position: "absolute",
            left: 960 - lebar / 2,
            top: 540 - tinggi / 2,
            width: lebar,
            height: tinggi,
            display: "grid",
            gridTemplateColumns: `repeat(${kolom}, ${w}px)`,
            gap,
            transformStyle: "preserve-3d",
            transform: `scale(${Math.exp(lerp(Math.log(skalaAwal), 0, reveal))}) rotateX(${rotX * reveal}deg) rotateZ(${rotZ * reveal}deg) translate(${-truck}px, ${-truck * 0.55}px)`,
            filter: fokus > 0 ? `blur(${11 * fokus}px)` : undefined,
          }}
        >
          {sel.map((s, k) => (
            <Kartu key={k} src={s} w={w} isi={isiKartu?.(s, k)} />
          ))}
        </div>
      </div>
      {(maju || fokusLuar !== undefined) && fokus > 0 && (
        <>
          <div style={{ position: "absolute", inset: 0, background: `rgba(255,255,255,${0.35 * fokus})` }} />
          {maju && maju.tampil !== false && <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <div style={{ transform: `scale(${lerp(1, 1.25, fokus)})`, opacity: Math.min(1, fokus * 3) }}>
              <Kartu src={gambar[maju.i % gambar.length]} w={w * 1.6} />
            </div>
          </div>}
        </>
      )}
    </BlokAkar>
  );
};
