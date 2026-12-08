// AngkaJalan (OVERHAUL-v2 §6.6) · digit berputar (odometer): nilai berjalan dari `dari` ke `ke` (naik atau turun) dengan
// kurva, dan setiap karakter yang berubah antara langkah n dan n±1 menggulung vertikal. Format bebas lewat `format`
// (angka berpemisah, timecode "+00:00:02:00", "12 messages"), jadi kolom yang tidak berubah diam. `tik` = gulungan
// tiap langkah memakai CURVE.whip (tahan, sentak, tahan) supaya hitung pelan terasa mekanis; "halus" = linear di langkah.
import React from "react";
import { CURVE, move, type CurveName } from "../../toolkit/gerak/curves";
import { useF } from "../dasar";
import { formatAngka } from "./AngkaBerjalan";

export type AngkaJalanProps = {
  dari?: number;
  ke: number;
  mulai?: number;
  durasi?: number;
  kurva?: CurveName;
  /** n (bulat) → teks; bawaan angka berpemisah koma */
  format?: (n: number) => string;
  gulir?: "tik" | "halus";
  /** tinggi baris (em) */
  baris?: number;
  f?: number;
  style?: React.CSSProperties;
};

/** Timecode HH:MM:SS:FF dari jumlah frame (untuk `format`), dengan awalan opsional (mis. "+"). */
export const timecode = (fps = 30, awalan = "") => (n: number) => {
  const a = Math.abs(Math.round(n));
  const ff = a % fps, s = Math.floor(a / fps) % 60, m = Math.floor(a / fps / 60) % 60, h = Math.floor(a / fps / 3600);
  const d2 = (x: number) => String(x).padStart(2, "0");
  return `${awalan}${d2(h)}:${d2(m)}:${d2(s)}:${d2(ff)}`;
};

export const AngkaJalan: React.FC<AngkaJalanProps> = ({
  dari = 0, ke, mulai = 0, durasi = 24, kurva = "land", format = (n) => formatAngka(n), gulir = "tik", baris = 1.15, f: fProp, style,
}) => {
  const f = useF(fProp);
  const v = dari + (ke - dari) * move(f, mulai, durasi, kurva);
  const naik = ke >= dari;
  const n0 = naik ? Math.floor(v) : Math.ceil(v);
  const n1 = naik ? n0 + 1 : n0 - 1;
  const fr = Math.abs(v - n0);
  const q = n0 === ke ? 0 : gulir === "tik" ? CURVE.whip(fr) : fr;
  const s0 = format(n0), s1 = format(n1);
  const L = Math.max(s0.length, s1.length);
  const a0 = s0.padStart(L, " "), a1 = s1.padStart(L, " ");
  return (
    <span style={{ display: "inline-flex", fontVariantNumeric: "tabular-nums", lineHeight: baris, whiteSpace: "pre", ...style }}>
      {Array.from(a0).map((c0, i) => {
        const c1 = a1[i];
        if (c0 === c1 || q === 0) return <span key={i}>{c0}</span>;
        // naik: karakter lama keluar ke atas, baru datang dari bawah; turun: sebaliknya
        const arah = naik ? -1 : 1;
        return (
          <span
            key={i}
            style={{
              position: "relative",
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              overflow: "hidden",
              clipPath: "inset(0)",
              height: `${baris}em`,
              lineHeight: `${baris}em`,
              verticalAlign: "bottom",
            }}
          >
            <span style={{ visibility: "hidden" }}>{c1 === " " ? "0" : c0.length > c1.length ? c0 : c1}</span>
            <span style={{ position: "absolute", left: 0, right: 0, top: 0, height: "100%", display: "flex", alignItems: "center", justifyContent: "center", transform: `translateY(${arah * q * 115}%)` }}>{c0}</span>
            <span style={{ position: "absolute", left: 0, right: 0, top: 0, height: "100%", display: "flex", alignItems: "center", justifyContent: "center", transform: `translateY(${-arah * (1 - q) * 115}%)` }}>{c1}</span>
          </span>
        );
      })}
    </span>
  );
};
