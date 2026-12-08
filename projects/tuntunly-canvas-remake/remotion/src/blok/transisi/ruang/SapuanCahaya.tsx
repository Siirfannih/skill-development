// SapuanCahaya · kilau sapuan halus yang melintas SATU kali di permukaan isinya (kartu, logo, tombol), bukan glow di
// belakang teks: pita gradien tipis di atas isi, dipotong bentuk isi (overflow + radius), blend "soft-light"/"screen".
// Satu arah cahaya per video (REF-SPEC §4): pilih `arah` sekali dan pakai sama di semua sapuan.
import React from "react";
import { useVideoConfig } from "remotion";
import { move, type CurveName } from "../../../toolkit/gerak/curves";
import { useF } from "../../dasar";
import { vektorArah, type Arah } from "../waktu";

export type SapuanCahayaProps = {
  /** frame sapuan mulai (bisa array untuk beberapa ketukan) */
  di: number | number[];
  durasi?: number;
  /** arah cahaya bergerak */
  arah?: Arah;
  /** lebar pita sebagai pecahan diagonal isi */
  lebar?: number;
  /** kekuatan puncak 0..1 */
  kuat?: number;
  warna?: string;
  blend?: React.CSSProperties["mixBlendMode"];
  kurva?: CurveName;
  radius?: number;
  /** ukuran isi; bawaan frame komposisi */
  w?: number;
  h?: number;
  f?: number;
  children: React.ReactNode;
};

export const SapuanCahaya: React.FC<SapuanCahayaProps> = ({
  di, durasi = 18, arah = "kanan-bawah", lebar = 0.22, kuat = 0.55, warna = "#FFFFFF", blend = "soft-light", kurva = "drift",
  radius = 0, w, h, f: fProp, children,
}) => {
  const f = useF(fProp);
  const { width, height } = useVideoConfig();
  const Wd = w ?? width, Hd = h ?? height;
  const v = vektorArah(arah);
  const sudut = (Math.atan2(v.y, v.x) * 180) / Math.PI + 90; // gradien CSS: 0deg = ke atas
  const daftar = Array.isArray(di) ? di : [di];
  // pita aktif: sapuan terakhir yang sudah mulai
  const aktif = daftar.filter((x) => f >= x).pop();
  const q = aktif === undefined ? 0 : move(f, aktif, durasi, kurva);
  const tampil = aktif !== undefined && q > 0 && q < 1;
  // posisi tengah pita bergerak dari −lebar ke 1 + lebar sepanjang sumbu gradien
  const pos = (-lebar + (1 + 2 * lebar) * q) * 100;
  const L = lebar * 100;
  const pita = `linear-gradient(${sudut}deg, transparent ${(pos - L).toFixed(2)}%, ${warna} ${pos.toFixed(2)}%, transparent ${(pos + L).toFixed(2)}%)`;
  return (
    <div style={{ position: "relative", width: Wd, height: Hd, borderRadius: radius, overflow: "hidden", isolation: "isolate" }}>
      {children}
      {tampil ? <div style={{ position: "absolute", inset: 0, backgroundImage: pita, mixBlendMode: blend, opacity: kuat, pointerEvents: "none" }} /> : null}
    </div>
  );
};
