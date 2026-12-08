// BawaObjek (OVERHAUL-v2 §6.4) · objek dibawa dari satu shot ke shot berikutnya dengan posisi layar kontinu (X01 object
// carry / match cut). Objek terangkat dari kotak `dari` di A (bayangan naik), terbang melengkung (x `land`, y `heavy`,
// sama dengan arc() toolkit) ke kotak `ke` di B sambil berubah ukuran; adegan di bawahnya POTONG keras A → B di
// `potongDi` (bawaan saat objek tercepat), jadi mata mengikuti objek dan pergantian dunia tersembunyi. Blur searah dari
// kecepatan objek (MotionBlurWrapper toolkit). Objek bisa berganti rupa di tengah (`objekKe`: kata → kartu).
// Objek digambar pada ukuran aslinya (`ukuran`) lalu diskalakan ke kotak saat ini, jadi teks tetap tajam.
import React from "react";
import { MotionBlurWrapper } from "../../toolkit/inti/ae-primitives/kamera/MotionBlurWrapper";
import { CURVE, PENUH, lerp, useWaktu, type Kotak, type TransisiProps } from "./waktu";

export type BawaObjekProps = Omit<TransisiProps, "arah"> & {
  /** kotak objek di A (px layar) */
  dari: Kotak;
  /** kotak tujuan di B (px layar) */
  ke: Kotak;
  /** rupa objek (digambar pada `ukuran`, diskalakan ke kotak) */
  objek: React.ReactNode;
  /** rupa sesudah berganti (opsional); berganti di `gantiDi` progres */
  objekKe?: React.ReactNode;
  /** ukuran gambar objek (px); bawaan = ukuran `dari` */
  ukuran?: { w: number; h: number };
  ukuranKe?: { w: number; h: number };
  gantiDi?: number;
  /** progres potong adegan di bawah objek (0..1) */
  potongDi?: number;
  /** tinggi busur (px, negatif = melengkung ke atas) */
  busur?: number;
  /** objek tetap digambar sesudah mendarat (false bila B sudah punya padanannya di `ke`) */
  tetap?: boolean;
  /** warna penambal tempat asal di A setelah objek terangkat */
  tutupDari?: string;
  radius?: number;
  shutter?: number;
};

export const BawaObjek: React.FC<BawaObjekProps> = ({
  a, b, dari, ke, objek, objekKe, ukuran, ukuranKe, gantiDi = 0.5, potongDi = 0.5, busur = -60, tetap = false, tutupDari,
  radius = 0, shutter = 200, ...w
}) => {
  const { cur, D, lf, t, k } = useWaktu(w, 20, "land");
  if (lf <= 0) return <div style={{ ...PENUH, overflow: "hidden" }}>{a}</div>;
  if (lf >= D && !tetap) return <div style={{ ...PENUH, overflow: "hidden" }}>{b}</div>;
  const u0 = ukuran ?? { w: dari.w, h: dari.h };
  const u1 = ukuranKe ?? (objekKe ? { w: ke.w, h: ke.h } : u0);
  // pose objek pada frame lokal x: pusat melengkung, lebar/tinggi kotak berinterpolasi (x land, y heavy = arc toolkit)
  const kotakDi = (x: number) => {
    const tt = Math.min(1, Math.max(0, x / D));
    // posisi x mengikuti kurva transisi; tinggi dan ukuran memakai heavy (in-out) supaya objek tidak langsung mengecil
    const qx = k(tt), qy = CURVE.heavy(tt);
    const cx = lerp(dari.x + dari.w / 2, ke.x + ke.w / 2, qx);
    const cy = lerp(dari.y + dari.h / 2, ke.y + ke.h / 2, qy) + busur * Math.sin(Math.PI * qy);
    const ww = lerp(dari.w, ke.w, qy), hh = lerp(dari.h, ke.h, qy);
    return { cx, cy, ww, hh };
  };
  const K = kotakDi(lf);
  // ganti rupa pada progres linear (sama dengan potongDi), bukan progres berkurva: kurva land sudah > 0,5 di awal
  const berganti = !!objekKe && t >= gantiDi;
  const uk = berganti ? u1 : u0;
  const s = Math.min(K.ww / uk.w, K.hh / uk.h);
  const angkat = Math.sin(Math.PI * Math.min(1, t));
  // pose relatif terhadap posisi saat ini, supaya MotionBlurWrapper menghitung kecepatan dari jalur yang sama
  const pose = (x: number) => {
    const q = kotakDi(lf + (x - cur));
    return { x: q.cx - K.cx, y: q.cy - K.cy };
  };
  const diA = t < potongDi;
  return (
    <div style={{ ...PENUH, overflow: "hidden" }}>
      {diA ? (
        <div style={PENUH}>
          {a}
          {tutupDari ? <div style={{ position: "absolute", left: dari.x, top: dari.y, width: dari.w, height: dari.h, borderRadius: radius, background: tutupDari }} /> : null}
        </div>
      ) : <div style={PENUH}>{b}</div>}
      <div style={{ position: "absolute", left: K.cx - (uk.w * s) / 2, top: K.cy - (uk.h * s) / 2 }}>
        <MotionBlurWrapper pose={pose} shutter={shutter} maxBlur={18}>
          <div style={{
            position: "relative", width: uk.w * s, height: uk.h * s, borderRadius: radius,
            filter: angkat > 0.02 ? `drop-shadow(0 ${(4 + 14 * angkat).toFixed(1)}px ${(8 + 18 * angkat).toFixed(1)}px rgba(20, 20, 20, ${(0.08 + 0.08 * angkat).toFixed(3)}))` : undefined,
          }}>
            <div style={{ width: uk.w, height: uk.h, transformOrigin: "0 0", transform: `scale(${s})` }}>{berganti ? objekKe : objek}</div>
          </div>
        </MotionBlurWrapper>
      </div>
    </div>
  );
};
