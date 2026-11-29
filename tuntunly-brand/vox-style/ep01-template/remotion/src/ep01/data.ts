// data.ts — ep01: kata VO (naskah + timing), frasa teks kinetik, adegan, dan geometri diagram pantai.
import KATA from "./kata.json";
import W from "./waktu.json";
import { potongFrasa, type Frasa, type PeranTeks } from "../../../kit/KineticText";
import type { NamaMedan } from "../../../kit/tokens";
import { KANVAS } from "../../../kit/tokens";
import { langkah, f } from "../../../kit/gerak";
import { keLayar } from "../../../kit/Kamera";
import { kamera } from "./kamera";

export const T = W.t as Record<string, number>;
export const DURASI_DTK = W.durasi;
export const DURASI_F = Math.round(W.durasi * KANVAS.fps);
export const tf = (k: string) => {
  if (!(k in T)) throw new Error(`waktu.json: kunci ${k} tidak ada`);
  return f(T[k]);
};

/* ---------- diagram pantai (dipakai pantai1/2/3 dan rugi; fungsi murni dari frame = dunia kontinu) ---------- */
// v3: aturan luar ruangan skill r9 (references/outdoor.md): horizon 900 (0,47 H), laut = bidang jauh diredam ke medan,
// dua baris kedalaman (pembeli belakang 380 px (kaki 130 px lebih tinggi supaya kepala tidak tertutup penjual), penjual + gerobak depan 420 px; penggaris 740 px supaya penjual di sisi luar gerobak tetap di dalam frame, kaki 100 px lebih rendah), pembeli 7 -> 5.
export const DG = {
  x0: 170, x1: 910, lautY0: 900, pasirY0: 1010, pasirY1: 1920,
  kakiPembeli: 1250, kakiGerobak: 1400, penggarisY: 1500, penggarisH: 20, labelY: 1574,
  lebarGerobak: 210, nPembeli: 3, tinggiPembeli: 380, tinggiPenjual: 420,
};
export const xDari = (fr: number) => DG.x0 + (DG.x1 - DG.x0) * fr;
const SG = DG.lebarGerobak / 300; // skala Gerobak kit di diagram
const SENTUH = 0.5 - DG.lebarGerobak / 2 / (DG.x1 - DG.x0); // posisi A saat menempel di tengah

/** Gerobak didorong masuk dari tepi frame, tiba tepat di kata "seperempat"/"tiga perempat". */
export const MASUK_F = 28;
export const posA = (fr: number) =>
  langkah(fr, -0.14, [
    { at: tf("gerobakA_d_mendarat") - MASUK_F, v: 0.25, dur: MASUK_F, kurva: "land" },
    { at: tf("A_geser1"), v: 0.36, dur: 22 },
    { at: tf("terus1"), v: 0.4, dur: 13 },
    { at: f(26.65), v: 0.415, dur: 12 },
    { at: tf("ketemu"), v: SENTUH - 0.008, dur: 14 },
    { at: tf("nempel"), v: SENTUH, dur: 4, kurva: "whip" },
  ]);
export const posB = (fr: number) =>
  langkah(fr, 1.14, [
    { at: tf("gerobakB_d_mendarat") - MASUK_F, v: 0.75, dur: MASUK_F, kurva: "land" },
    { at: tf("B_geser1"), v: 0.64, dur: 21 },
    { at: tf("terus2"), v: 0.6, dur: 13 },
    { at: f(27.22), v: 0.585, dur: 12 },
    { at: tf("ketemu"), v: 1 - SENTUH + 0.008, dur: 14 },
    { at: tf("nempel"), v: 1 - SENTUH, dur: 4, kurva: "whip" },
    { at: tf("B_mundur"), v: 0.86, dur: 23 },
    { at: tf("B_kembali"), v: 1 - SENTUH, dur: 22 },
  ]);
/** v4 (D-030): potong-zoom v3 (BINGKAI) diganti kamera PCHIP per adegan di kamera.ts; titik layar transisi dihitung lewat kamera. */
const layarPada = (id: string, dtk: number, x: number, y: number) => keLayar(kamera(id, dtk), 1, x, y);
export const batas = (fr: number) => (posA(fr) + posB(fr)) / 2;
export const fraksiPembeli = (i: number) => (i + 0.5) / DG.nPembeli;

/* ---------- adegan ---------- */
export type AdeganData = {
  id: string; mulaiF: number; medan: NamaMedan;
  masuk: { jenis: "potong" } | { jenis: "wipe"; dari: "bawah" | "atas" | "kiri" | "kanan" } | { jenis: "iris"; x: number; y: number; r0?: number } | { jenis: "whip"; arah: 1 | -1 };
  keluar?: { jenis: "kolaps"; atF: number; ke: { x: number; y: number; w: number; h: number; r?: number } };
  bawah?: boolean; // adegan ini dibuka oleh kolaps adegan sebelumnya (dirender di bawahnya)
};

const KANOPI = (frac: number, id: string, dtk: number) => {
  const c = kamera(id, dtk), a = keLayar(c, 1, xDari(frac) - 210 * SG, DG.kakiGerobak - 812 * SG);
  return { x: a.x, y: a.y, w: 420 * SG * c.s, h: 112 * SG * c.s, r: 56 * SG * c.s };
};
const RECT = (id: string, dtk: number, x: number, y: number, w: number, h: number, r: number) => {
  const c = kamera(id, dtk), a = keLayar(c, 1, x, y);
  return { x: a.x, y: a.y, w: w * c.s, h: h * c.s, r: r * c.s };
};
/** Adegan rugi: pembeli ujung berjalan di baris DEPAN (lebih dekat kamera, digambar di atas gerobak) dari ujung kiri pantai
 *  sampai depan gerobak A di tengah; v2 menyembunyikannya di belakang penjual. */
export const PEJALAN = { y: DG.kakiGerobak + 62, x0: 110, x1: DG.x0 + (DG.x1 - DG.x0) * SENTUH - 20 }; // berhenti DI DEPAN gerobak (membeli), di kanan tangan penjual
const IRIS: Record<string, { x: number; y: number; r0?: number }> = {
  mikir: { ...layarPada("pantai1", 15.72, xDari(0.25), DG.kakiGerobak - 754 * SG), r0: 40 },
  hotelling: { ...layarPada("pantai3", 35.72, 540, DG.penggarisY + DG.penggarisH / 2), r0: 40 },
  rumahmu: { ...layarPada("rugi", 52.92, PEJALAN.x1, PEJALAN.y - DG.tinggiPembeli * 0.95), r0: 44 },
};
const KOLAPS: Record<string, AdeganData["keluar"] extends infer K ? (K extends { ke: infer R } ? R : never) : never> = {
  kokbisa: RECT("pantai1", 6.18, DG.x0, DG.penggarisY, DG.x1 - DG.x0, DG.penggarisH, 8),
  mikir: KANOPI(0.25, "pantai2", 19.28),
};

export const ADEGAN: AdeganData[] = W.adegan.map((a) => {
  const m = a.masuk as { jenis: string; dari?: string };
  const masuk =
    m.jenis === "wipe" ? { jenis: "wipe" as const, dari: m.dari as "bawah" } : m.jenis === "whip" ? { jenis: "whip" as const, arah: ((m as { arah?: number }).arah === -1 ? -1 : 1) as 1 | -1 } : m.jenis === "iris" ? { jenis: "iris" as const, ...IRIS[a.id] } : { jenis: "potong" as const };
  const k = (a as { keluar?: { jenis: string; at: number } }).keluar;
  return {
    id: a.id, mulaiF: f(a.mulai), medan: a.medan as NamaMedan, masuk,
    keluar: k ? { jenis: "kolaps" as const, atF: f(k.at), ke: KOLAPS[a.id] } : undefined,
    bawah: (a as { bawah?: boolean }).bawah,
  };
});

/* ---------- teks kinetik ---------- */
const KUNCI = new Set(
  ["pantai", "sebelahmu.", "gini,", "kilometer,", "rata.", "adil", "seperempat,", "perempat.", "dekat.", "mikir,", "tengah,", "kiri,", "tengah.", "kalah,", "geser.",
    "ujung,", "kehilangan", "mundur.", "Hotelling,", "1929.", "Minimarket", "ramai,", "terbatas.", "sama.", "penjelasannya.", "rugi?", "jauh.", "sebelahan", "Nempel."],
);
const KATA_ALL = (KATA as { kata: { t: string; s: number; e: number }[] }).kata;

export type FrasaPos = Frasa & { peran: PeranTeks; y: number; medan: NamaMedan; idx: number; adegan: string; jangkar?: { x: number; y: number } };
const adeganPada = (dtk: number) => {
  let a = ADEGAN[0];
  for (const x of ADEGAN) if (f(dtk) >= x.mulaiF) a = x;
  return a;
};
// v2: satu posisi untuk semua kalimat (sepertiga atas, di atas benda), hero di tengah (koordinator v1 butir 3)
export const Y_TEKS = 430;
const TEKS_Y: Record<string, number> = { pembuka: Y_TEKS, kokbisa: 900, pantai1: Y_TEKS, mikir: Y_TEKS, pantai2: Y_TEKS, pantai3: Y_TEKS, hotelling: Y_TEKS, peta: Y_TEKS, rugi: Y_TEKS, rumahmu: Y_TEKS };

// v4: frasa yang adegannya keluar dengan whip harus selesai sebelum pita whip mulai bergerak (teks tidak tertinggal di adegan baru)
const WHIP_MULAI = ADEGAN.filter((a) => a.masuk.jenis === "whip").map((a) => (a.mulaiF - 8) / KANVAS.fps);
export const FRASA: FrasaPos[] = potongFrasa(KATA_ALL, 4, 0.9).map((fr0, idx) => {
  const w = WHIP_MULAI.find((t) => fr0.mulai < t && fr0.selesai > t);
  const fr = w !== undefined ? { ...fr0, selesai: w } : fr0;
  const a = adeganPada(fr.mulai + 0.05);
  const teks = fr.kata.map((k) => k.t).join(" ");
  let peran: PeranTeks = "kalimat";
  let y = TEKS_Y[a.id];
  if (a.id === "kokbisa") peran = "hero";
  let jangkar: FrasaPos["jangkar"];
  // v4: "Nempel." terjangkar ke dunia (di atas dua payung, ikut kamera); "Yang rugi?" = beat tipografi layar penuh
  if (teks === "Nempel.") { peran = "raksasa"; jangkar = { x: 540, y: 655 }; }
  if (teks === "Yang rugi?") { peran = "raksasa"; y = 900; }
  return { ...fr, kunci: fr.kata.map((k, i) => (KUNCI.has(k.t) ? i : -1)).filter((i) => i >= 0), peran, y, medan: a.medan, idx, adegan: a.id, jangkar };
});
