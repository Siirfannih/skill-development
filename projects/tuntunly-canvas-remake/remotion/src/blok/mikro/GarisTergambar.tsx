// GarisTergambar · stroke draw: garis/ikon SVG tergambar dari ujung ke ujung (pathLength 1 + strokeDashoffset), kurva
// bernama; opsional terhapus kembali di `hapusDi` (leave). Untuk konektor, garis bawah, centang, panah, lingkar sorot.
import React from "react";
import { exitDur, move, type CurveName } from "../../toolkit/gerak/curves";
import { TOKENS } from "../../ui/tokens";
import { useF } from "../dasar";

export type GarisTergambarProps = {
  /** path SVG (koordinat viewBox) — atau `titik` untuk polyline */
  d?: string;
  titik?: { x: number; y: number }[];
  w: number;
  h: number;
  mulai?: number;
  durasi?: number;
  kurva?: CurveName;
  hapusDi?: number;
  warna?: string;
  tebal?: number;
  /** isi bentuk setelah tergambar (mis. centang dalam lingkaran); kosong = tanpa isi */
  isiWarna?: string;
  f?: number;
  style?: React.CSSProperties;
};

export const GarisTergambar: React.FC<GarisTergambarProps> = ({
  d, titik, w, h, mulai = 0, durasi = 16, kurva = "reveal", hapusDi, warna = TOKENS.colors.accent, tebal = 4, isiWarna, f: fProp, style,
}) => {
  const f = useF(fProp);
  const q = move(f, mulai, durasi, kurva) - (hapusDi !== undefined ? move(f, hapusDi, exitDur(durasi), "leave") : 0);
  const jalur = d ?? (titik && titik.length ? `M${titik.map((p) => `${p.x} ${p.y}`).join(" L")}` : "");
  if (!jalur) return null;
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ overflow: "visible", ...style }} aria-hidden>
      {isiWarna ? <path d={jalur} fill={isiWarna} fillOpacity={move(f, mulai + durasi - 2, 6, "land")} stroke="none" /> : null}
      <path d={jalur} pathLength={1} fill="none" stroke={warna} strokeWidth={tebal} strokeLinecap="round" strokeLinejoin="round"
        strokeDasharray="1 1" strokeDashoffset={1 - Math.max(0, Math.min(1, q))} />
    </svg>
  );
};

// ---------- jalur siap pakai (OVERHAUL-v2 §6.5: garis bawah, elips/lingkaran tangan, konektor, centang) ----------

/** Lingkaran tangan: elips yang sedikit melewati titik awal (putaran > 1) dan sedikit miring, jadi terbaca digambar. */
export const jalurElips = (cx: number, cy: number, rx: number, ry: number, putaran = 1.12, miring = -6, n = 48) => {
  const m = (miring * Math.PI) / 180;
  const pts = Array.from({ length: n + 1 }, (_, i) => {
    const a = -Math.PI * 0.6 + (2 * Math.PI * putaran * i) / n;
    // jari-jari mengecil 4 % di ujung supaya lintasan kedua tidak menimpa pertama
    const r = 1 - 0.04 * (i / n);
    const x = rx * r * Math.cos(a), y = ry * r * Math.sin(a);
    return `${(cx + x * Math.cos(m) - y * Math.sin(m)).toFixed(1)} ${(cy + x * Math.sin(m) + y * Math.cos(m)).toFixed(1)}`;
  });
  return `M${pts.join(" L")}`;
};

/** Garis bawah sedikit melengkung (spidol), dari x0 ke x1 pada baseline y. */
export const jalurGarisBawah = (x0: number, x1: number, y: number, lengkung = 6) =>
  `M${x0} ${y} Q ${((x0 + x1) / 2).toFixed(1)} ${y + lengkung} ${x1} ${y - lengkung * 0.4}`;

/** Centang di kotak (x, y, ukuran). */
export const jalurCentang = (x: number, y: number, u: number) =>
  `M${x + u * 0.18} ${y + u * 0.52} L${x + u * 0.42} ${y + u * 0.76} L${x + u * 0.84} ${y + u * 0.26}`;

/** Konektor kurva-S dari titik a ke b (keluar horizontal). */
export const jalurKonektor = (a: { x: number; y: number }, b: { x: number; y: number }, tarik = 0.45) => {
  const dx = (b.x - a.x) * tarik;
  return `M${a.x} ${a.y} C ${a.x + dx} ${a.y}, ${b.x - dx} ${b.y}, ${b.x} ${b.y}`;
};
