// WipeViolet · wipe gradien satu arah (REF-SPEC §1 "wipe energi", §5 masuk dari kanan ±10 f; kamera-gerak X09 layered wipe:
// lapisan pendamping #B9A6F2 memimpin 3 f, lapisan utama menyusul). Gradien berkomitmen: zona violet pekat kiri-atas ±45 %,
// pudar ke lavender hanya di sudut kanan-bawah, sehingga baris KT putih di tengah tetap kontras.
import React from "react";
import { move } from "../toolkit/gerak/curves";
import { BlokAkar, useF } from "./dasar";

// K9: digelapkan (#5E40C8 → #B9A6F2) supaya KT putih ≥ 5,1:1 di seluruh baris tengah. Pada 150° baris selebar ±800 px
// jatuh di posisi gradien 29–71 %, jadi stop terang ditaruh setelah 72 % (sudut kanan-bawah saja).
export const GRADIEN_VIOLET = "linear-gradient(150deg, #5E40C8 0%, #6A4BD0 72%, #8C70E6 86%, #B9A6F2 100%)";

export type WipeVioletProps = {
  /** frame mulai (lokal) */
  mulai?: number;
  /** durasi lapisan utama (f) */
  durasi?: number;
  /** arah masuk: dari kanan (bawaan kiblat) atau dari kiri */
  dari?: "kanan" | "kiri";
  /** isi di atas latar (mis. KTBaris putih); waktunya diatur pemanggil */
  children?: React.ReactNode;
  f?: number;
  akar?: boolean;
};

export const WipeViolet: React.FC<WipeVioletProps> = ({ mulai = 0, durasi = 10, dari = "kanan", children, f: fProp, akar = true }) => {
  const f = useF(fProp);
  const arah = dari === "kanan" ? 1 : -1;
  const pendamping = move(f, mulai, durasi, "whip");
  const utama = move(f, mulai + 3, durasi, "whip");
  const isi = (
    <>
      <div style={{ position: "absolute", inset: 0, background: "#B9A6F2", transform: `translateX(${arah * (1 - pendamping) * 101}%)` }} />
      <div style={{ position: "absolute", inset: 0, background: GRADIEN_VIOLET, transform: `translateX(${arah * (1 - utama) * 101}%)` }} />
      {children}
    </>
  );
  return akar ? <BlokAkar>{isi}</BlokAkar> : isi;
};
