// Montase · dua blok kecil c01/c03.
// MontaseKilasan (c01c): kilasan render nyata bergantian per 3 f (potong keras), satu grade untuk semua frame, opsional
//   bingkai violet berpegangan sudut (jendela dari kotak seleksi). Input = daftar frame; K7: hanya frame tanpa teks
//   berbahasa Indonesia dan tanpa wajah/footage pihak ketiga (bila stok kurang, frame blok-blok proyek ini sendiri).
// UbinMakro (c03b): ubin app 800 px yang pop lalu menjadi titik dive (C05 ±2×, whip) ke panel Claude; latar berganti
//   ke warna ubin di puncak dive (kamera-gerak C05: warna latar baru = warna objek).
import React from "react";
import { Img, staticFile } from "remotion";
import { move } from "../toolkit/gerak/curves";
import { TOKENS } from "../ui/tokens";
import { BlokAkar, lerp, pop, useF } from "./dasar";
import { type IkonAI, UbinIkon } from "./KTBaris";

export type MontaseKilasanProps = {
  gambar: string[];
  /** frame per gambar (3 f, REF-SPEC flash montage 2–3 f) */
  perGambar?: number;
  mulai?: number;
  /** bingkai violet + pegangan sudut di tepi (jendela kotak seleksi) */
  bingkai?: boolean;
  /** satu grade untuk semua frame */
  grade?: string;
  /** opsional: ganti gambar tepat di frame-frame ini (ketukan musik) alih-alih tiap `perGambar` f; tiap ganti diberi
   *  kilat putih 3 f + punch skala 1,07 → 1,02 (6 f land), lalu drift pelan sampai ketukan berikut */
  ketukan?: number[];
  /** opsional (OVERHAUL-v2 A03/K4): potongan makro per gambar, kotak pecahan 0..1 dari frame gambar {x, y, w, h};
   *  gambar ke-i memakai potong[i % panjang]. Kosong (bawaan) = frame penuh seperti sebelumnya */
  potong?: { x: number; y: number; w: number; h: number }[];
  /** opsional: tiap ganti gambar masuk dengan sentakan kecil dari arah ini ("bergantian" = kiri/kanan berselang);
   *  kosong (bawaan) = potong keras tanpa sentakan */
  arahPotong?: "kiri" | "kanan" | "atas" | "bawah" | "bergantian";
  /** jarak sentakan (px) dan lamanya (f) */
  sentak?: number;
  durasiSentak?: number;
  f?: number;
};

export const MontaseKilasan: React.FC<MontaseKilasanProps> = ({
  gambar,
  perGambar = 3,
  mulai = 0,
  bingkai = true,
  grade = "contrast(1.06) saturate(1.08) brightness(1.02)",
  ketukan,
  potong,
  arahPotong,
  sentak = 36,
  durasiSentak = 5,
  f: fProp,
}) => {
  const f = useF(fProp);
  let k = Math.max(0, Math.floor((f - mulai) / perGambar)) % Math.max(1, gambar.length);
  // indeks ganti (bukan modulo) dan frame ganti terakhir, untuk arah bergantian dan sentakan
  let nGanti = Math.max(0, Math.floor((f - mulai) / perGambar));
  let tGanti = mulai + nGanti * perGambar;
  let skala = 1;
  let kilat = 0;
  if (ketukan && ketukan.length) {
    const lewat = ketukan.filter((t) => f >= t);
    k = lewat.length % Math.max(1, gambar.length);
    const t0 = lewat.length ? lewat[lewat.length - 1] : mulai;
    nGanti = lewat.length;
    tGanti = t0;
    skala = 1.02 + 0.05 * (1 - move(f, t0, 6, "land")) + 0.0012 * Math.max(0, f - t0);
    kilat = lewat.length ? Math.max(0, 1 - (f - t0) / 3) : 0;
  }
  // sentakan arah per ganti: konten datang dari sisi berlawanan arah dan mendarat (land)
  let geser = "";
  if (arahPotong) {
    const a = arahPotong === "bergantian" ? (nGanti % 2 === 0 ? "kiri" : "kanan") : arahPotong;
    const d = (1 - move(f, tGanti, durasiSentak, "land")) * sentak;
    const sx = a === "kiri" ? d : a === "kanan" ? -d : 0, sy = a === "atas" ? d : a === "bawah" ? -d : 0;
    geser = `translate(${sx.toFixed(2)}px, ${sy.toFixed(2)}px) `;
  }
  // potongan makro: kotak pecahan diperbesar menutup frame, dipusatkan pada pusat kotak
  const kp = potong && potong.length ? potong[k % potong.length] : null;
  const sp = kp ? 1 / Math.max(0.02, Math.min(kp.w, kp.h)) : 1;
  const kotakImg: React.CSSProperties = kp
    ? { position: "absolute", left: `${(0.5 - (kp.x + kp.w / 2) * sp) * 100}%`, top: `${(0.5 - (kp.y + kp.h / 2) * sp) * 100}%`, width: `${sp * 100}%`, height: `${sp * 100}%` }
    : { position: "absolute", inset: 0 };
  const h: React.CSSProperties = { position: "absolute", width: 26, height: 26, background: "#FFFFFF", border: `5px solid ${TOKENS.colors.accent}`, borderRadius: 3 };
  return (
    <BlokAkar latar="#FFFFFF">
      {f >= mulai && (kp || arahPotong ? (
        <div style={{ position: "absolute", inset: 0, transform: `${geser}${skala !== 1 ? `scale(${skala})` : ""}` || undefined }}>
          <Img src={staticFile(gambar[k])} style={{ ...kotakImg, objectFit: "cover", filter: grade }} />
        </div>
      ) : (
        <Img src={staticFile(gambar[k])} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: grade, transform: skala !== 1 ? `scale(${skala})` : undefined }} />
      ))}
      {kilat > 0 && <div style={{ position: "absolute", inset: 0, background: `rgba(255,255,255,${0.35 * kilat})` }} />}
      {bingkai && (
        <>
          <div style={{ position: "absolute", inset: 0, border: `6px solid ${TOKENS.colors.accent}` }} />
          <div style={{ ...h, top: -10, left: -10 }} />
          <div style={{ ...h, top: -10, right: -10 }} />
          <div style={{ ...h, bottom: -10, left: -10 }} />
          <div style={{ ...h, bottom: -10, right: -10 }} />
        </>
      )}
    </BlokAkar>
  );
};

export type UbinMakroProps = {
  ikon?: IkonAI;
  /** ubin pendamping kecil di sebelah kanan (mis. chatgpt), ikut pop react */
  pendamping?: IkonAI;
  ukuran?: number;
  masuk?: number;
  /** frame dive ke ubin (14 f, whip): skala 1 → 2,4, latar menjadi warna ubin */
  diveDi?: number;
  latar?: string;
  f?: number;
};

export const UbinMakro: React.FC<UbinMakroProps> = ({ ikon = "claude", pendamping, ukuran = 800, masuk = 0, diveDi, latar = TOKENS.colors.canvasBg, f: fProp }) => {
  const f = useF(fProp);
  const p = f >= masuk ? Math.max(0, pop(f, masuk, 12, 1.08)) : 0;
  const rot = -6 + 6 * move(f, masuk, 12, "land");
  const dive = diveDi === undefined ? 0 : move(f, diveDi, 14, "whip");
  const s = lerp(1, 2.4, dive);
  return (
    <BlokAkar latar={dive > 0.85 ? "#FFFFFF" : latar}>
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${s})` }}>
        <UbinIkon ikon={ikon} s={ukuran} style={{ transform: `scale(${p}) rotate(${rot}deg)`, zIndex: 2 }} />
        {pendamping && (
          <UbinIkon
            ikon={pendamping}
            s={ukuran * 0.62}
            style={{ marginLeft: -ukuran * 0.12, transform: `scale(${f >= masuk + 2 ? Math.max(0, pop(f, masuk + 2, 12, 1.08)) : 0}) rotate(7deg)`, zIndex: 1 }}
          />
        )}
      </div>
    </BlokAkar>
  );
};
