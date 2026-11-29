// tokens.ts — satu-satunya tempat angka gaya Tuntunly Vox. Komponen kit dan adegan TIDAK menulis hex/ukuran sendiri.
// Sumber: ~/work/tuntunly-launch/referensi/brand/BRAND.md (merek) + REF-SPEC.md proyek (medan warna, grain, tipe).
// Nilai bertanda "turunan" = usulan, menunggu Irfan (DECISIONS.md D-003).

export const KANVAS = { w: 1080, h: 1920, fps: 30 } as const;

/** Safe area 9:16 (Reels/Shorts/TikTok): atas 11 %, bawah 21 % (UI caption/tombol), sisi 6,7 %. Teks wajib di dalamnya. */
export const AMAN = { atas: 210, bawah: 400, sisi: 72 } as const;
export const AREA_TEKS = { x0: AMAN.sisi, x1: KANVAS.w - AMAN.sisi, y0: AMAN.atas, y1: KANVAS.h - AMAN.bawah } as const;

/** Palet merek (BRAND.md) */
export const MEREK = {
  krem: "#EAE6E0",      // latar_terang — medan dominan
  tinta: "#282427",     // teks_terang — tinta di medan terang
  teksTerang: "#FBF8E0",// teks — tinta di medan gelap/jenuh
  gelap: "#0F1110",
  kuning: "#FBE246",
  oranye: "#F1A748",
  pink: "#DE7DBA",
  hijau: "#0CCE4E",
  biru: "#2536A3",      // zona merek
} as const;

/** Turunan dari hue merek supaya bisa jadi medan warna penuh (usulan, D-003). */
export const TURUNAN = {
  bakar: "#B9471C",     // oranye bakar: hue 16° (oranye merek 34°, selisih 17°); teksTerang di atasnya 4,9 : 1
  hijauTua: "#0F4A2E",  // hijau tua: hue 152° (hijau merek 140°); teksTerang 9,6 : 1, kuning 7,9 : 1
  pasir: "#E9C48F",     // pasir = oranye merek dicampur krem 45 %
  pinkTua: "#B8528F",   // bayangan/sisi gelap benda pink (hue sama)
  hijauGelap: "#08A33C",// sisi gelap benda hijau (hue sama)
  kremGelap: "#D6D0C7", // bayangan kontak di medan krem
  kulit: "#C98E66",     // kulit tokoh (benda, bukan aksen)
  kulit2: "#8F5B3C",
  rambut: "#282427",
} as const;

/** Medan = latar penuh satu warna + tinta + warna kata aktif yang lolos kontras di atasnya. */
export type NamaMedan = "krem" | "bakar" | "hijauTua" | "pink" | "kuning";
export const MEDAN: Record<NamaMedan, { latar: string; tinta: string; aktif: string; redup: string; kontak: string }> = {
  krem:     { latar: MEREK.krem,      tinta: MEREK.tinta,      aktif: TURUNAN.bakar, redup: "#9C958D", kontak: TURUNAN.kremGelap },
  bakar:    { latar: TURUNAN.bakar,   tinta: MEREK.teksTerang, aktif: MEREK.kuning,  redup: "#E39A78", kontak: "#9E3B16" },
  hijauTua: { latar: TURUNAN.hijauTua,tinta: MEREK.teksTerang, aktif: MEREK.kuning,  redup: "#6E9A83", kontak: "#0A3A23" },
  pink:     { latar: MEREK.pink,      tinta: MEREK.tinta,      aktif: MEREK.teksTerang, redup: "#9E5A85", kontak: TURUNAN.pinkTua },
  kuning:   { latar: MEREK.kuning,    tinta: MEREK.tinta,      aktif: TURUNAN.bakar, redup: "#A89A3A", kontak: "#D9C23A" },
};

/** Huruf: Geist (merek) + JetBrains Mono untuk label angka. v4 (D-031, usul untuk Irfan): kata aksen = Instrument Serif italic (OFL)
 *  1,16x ukuran isi; kembali ke Geist 300 italic cukup dengan `aksen.serif = false`. */
export const HURUF = {
  keluarga: { utama: "Geist", mono: "JetBrains Mono", serif: "Instrument Serif" },
  aksen: { serif: true, skala: 1.16, popDari: 1.28 },
  bobot: { isi: 700, aksen: 300, hero: 800, label: 700 },
  ukuran: { kalimat: 96, hero: 168, raksasa: 260, label: 48, angka: 150 },
  tinggiBaris: 1.08,
  jarakHuruf: { kalimat: "-0.02em", hero: "-0.035em", label: "0.04em" },
  lebarMaks: 936, // = AREA_TEKS lebar
} as const;

/** Tekstur kertas: satu tile nyata (dibuat sekali oleh alat/buat_grain.py), multiply, diam (tidak berkedip per frame). */
export const GRAIN = { file: "kit/kertas.png", tile: 768, opasitas: 0.15, blend: "multiply" as const };

/** Ukuran benda (px @1080) supaya skala antar adegan konsisten (ADDENDUM-4: skala wajar). */
export const SKALA = {
  orangTinggi: 300,     // tokoh penuh (close/medium)
  orangKecil: 160,      // pembeli di diagram
  gerobakLebar: 150,    // gerobak di diagram
  tanahTebal: 22,
} as const;

/** Waktu (frame @30). */
export const WAKTU = {
  kataMasuk: 7,        // kata naik dari mask
  kataJarak: 3,        // minimal antar kata (mengikuti VO; ini batas bawah)
  transisi: { wipe: 12, iris: 16, kolaps: 14 },
  tahanBaca: 18,
} as const;
