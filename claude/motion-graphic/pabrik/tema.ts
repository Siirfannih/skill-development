// tema.ts · tema library dengan TOKEN SEMANTIK. Satu pintu untuk komponen pabrik / ae-primitives (tata-letak).
//
// Aturan:
//  - Warna merek TIDAK punya nilai bawaan. `buatTema(brand)` menolak (melempar `TEMA_TANPA_BRAND`) bila aksen/latar/teks
//    tidak ada atau masih "?", jadi tidak ada biru diam-diam (kegagalan terbukti Kasus B, bug 4: `#2E5BFF`/`#0D83F0`).
//  - Warna lain (surface, surfaceAlt, inkMuted, line, bayangan) DITURUNKAN dari warna brand yang sama, bukan warna baru.
//  - Komponen membaca token ini (`tema.accentPrimary`, `tema.surface`, `tema.ink`), tidak menulis hex sendiri.
//  - Preset (EDITORIAL_SAAS dst.) = slot opsional di `PRESETS`; dipilih user/AI, bukan wajib. Preset hanya mengisi
//    tipografi / ruang aman / radius; warna tetap dari brand.
//
// Sumber nilai brand: templates/merek/BRAND.md (YAML). Adaptor dari tema.ts proyek: `temaDariProyek`.

export type PeranTipografi = {
  /** keluarga huruf judul / hero */
  display: string;
  /** keluarga huruf isi / UI */
  body: string;
  /** huruf kedua opsional dengan peran tetap (mis. kata penutup); kosong = tidak dipakai */
  accentFont?: string;
};

export type Tema = {
  accentPrimary: string;
  accentSecondary?: string;
  /** permukaan kartu / panel (biasanya = latar brand) */
  surface: string;
  /** permukaan kedua: panel di balik kartu, baris selang-seling */
  surfaceAlt: string;
  ink: string;
  inkMuted: string;
  line: string;
  tipografi: PeranTipografi;
  /** ruang aman sebagai rasio terhadap lebar (x) dan tinggi (y) frame */
  ruangAman: { x: number; y: number };
  /** radius dalam px @1080p */
  radius: { kartu: number; tombol: number };
  /** string CSS box-shadow, diturunkan dari `ink` */
  bayangan: { kartu: string };
  /** asal nilai, mis. "projects/x/BRAND.md"; wajib supaya tema tidak anonim */
  sumber: string;
};

/** Bentuk minimal brand (cermin YAML `templates/merek/BRAND.md`). Nilai "?" dianggap belum diketahui. */
export type MasukanBrand = {
  sumber: string;
  warna: {
    aksen: string;
    aksen_2?: string;
    latar: string;
    teks: string;
    negatif?: string;
  };
  huruf: {
    judul: { keluarga: string };
    isi: { keluarga: string };
    huruf_kedua?: { keluarga: string };
  };
};

export type PresetTema = Partial<Pick<Tema, "tipografi" | "ruangAman" | "radius">> & {
  /** deskripsi singkat: kapan dipakai */
  catatan?: string;
};

/**
 * SLOT PRESET (kosong sampai W2). Panduan, bukan aturan: preset opsional yang dipilih user/AI per proyek.
 * Jangan menyalin warna/font referensi ke sini; preset tidak boleh mengisi warna (warna selalu dari brand).
 * Contoh bentuk:
 *   PRESETS.CLEAN_EDUCATOR = { tipografi: {display: "...", body: "..."}, radius: {kartu: 20, tombol: 10}, catatan: "..." };
 */
export const PRESETS: Record<string, PresetTema> = {};

/** Nilai bawaan lama template library yang terbukti bocor jadi biru generik; ditolak kecuali diizinkan eksplisit. */
export const WARNA_BAWAAN_TERLARANG: readonly string[] = ["#2E5BFF", "#F97066"];

export const RUANG_AMAN_BAWAAN = { x: 0.05, y: 0.06 } as const;
export const RADIUS_BAWAAN = { kartu: 24, tombol: 12 } as const;

const HEX6 = /^#[0-9a-fA-F]{6}$/;
const kosong = (v: string | undefined) => v === undefined || v === null || v.trim() === "" || v.trim() === "?";

const rgb = (hex: string): [number, number, number] => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)) as [number, number, number];
const hex2 = (n: number) => Math.round(Math.min(255, Math.max(0, n))).toString(16).padStart(2, "0");

/** Campur dua hex: a*(1-t) + b*t. Dipakai hanya untuk menurunkan netral dari warna brand sendiri. */
export const campur = (a: string, b: string, t: number): string => {
  const [ar, ag, ab] = rgb(a);
  const [br, bg, bb] = rgb(b);
  return `#${hex2(ar + (br - ar) * t)}${hex2(ag + (bg - ag) * t)}${hex2(ab + (bb - ab) * t)}`.toUpperCase();
};

export const rgba = (hex: string, alpha: number): string => {
  const [r, g, b] = rgb(hex);
  return `rgba(${r},${g},${b},${alpha})`;
};

const wajib = (nama: string, v: string | undefined): string => {
  if (kosong(v)) {
    throw new Error(
      `TEMA_TANPA_BRAND: ${nama} kosong atau "?". Isi dari BRAND.md proyek atau minta ke user (MISSING_BRAND_VALUE); library tidak punya warna bawaan.`,
    );
  }
  return v as string;
};

const hexWajib = (nama: string, v: string | undefined): string => {
  const s = wajib(nama, v);
  if (!HEX6.test(s)) throw new Error(`TEMA_HEX_TIDAK_VALID: ${nama}="${s}" bukan hex 6 digit (#RRGGBB).`);
  return s.toUpperCase();
};

export type OpsiBuatTema = {
  preset?: PresetTema;
  /** hex bawaan-lama yang sengaja diizinkan (brand memang memakai warna itu) */
  izinkan?: string[];
};

/** Bangun Tema dari brand proyek. Melempar bila warna wajib hilang; tanpa warna bawaan. */
export const buatTema = (brand: MasukanBrand, opsi: OpsiBuatTema = {}): Tema => {
  const sumber = wajib("brand.sumber", brand?.sumber);
  const w = brand?.warna ?? ({} as MasukanBrand["warna"]);
  const aksen = hexWajib("brand.warna.aksen", w.aksen);
  const latar = hexWajib("brand.warna.latar", w.latar);
  const teks = hexWajib("brand.warna.teks", w.teks);
  const izin = (opsi.izinkan ?? []).map((x) => x.toUpperCase());
  for (const [nama, v] of [["aksen", aksen], ["aksen_2", w.aksen_2 && !kosong(w.aksen_2) ? w.aksen_2.toUpperCase() : undefined]] as const) {
    if (v && WARNA_BAWAAN_TERLARANG.includes(v) && !izin.includes(v)) {
      throw new Error(`TEMA_WARNA_BAWAAN_LAMA: brand.warna.${nama}=${v} adalah nilai contoh template lama. Isi warna merek sebenarnya, atau izinkan eksplisit lewat opsi.izinkan.`);
    }
  }
  const aksen2 = w.aksen_2 && !kosong(w.aksen_2) ? hexWajib("brand.warna.aksen_2", w.aksen_2) : undefined;
  const display = wajib("brand.huruf.judul.keluarga", brand.huruf?.judul?.keluarga);
  const body = wajib("brand.huruf.isi.keluarga", brand.huruf?.isi?.keluarga);
  const kedua = brand.huruf?.huruf_kedua?.keluarga;
  const p = opsi.preset ?? {};
  return {
    accentPrimary: aksen,
    accentSecondary: aksen2,
    surface: latar,
    surfaceAlt: campur(latar, teks, 0.06),
    ink: teks,
    inkMuted: campur(teks, latar, 0.42),
    line: campur(latar, teks, 0.16),
    tipografi: p.tipografi ?? { display, body, accentFont: kosong(kedua) ? undefined : kedua },
    ruangAman: p.ruangAman ?? { ...RUANG_AMAN_BAWAAN },
    radius: p.radius ?? { ...RADIUS_BAWAAN },
    bayangan: { kartu: `0 30px 60px ${rgba(teks, 0.22)}` },
    sumber,
  };
};

/**
 * Adaptor dari `tema.ts` proyek (format templates/sistem-desain/tema.ts) ke Tema. MEREK proyek harus sudah berisi
 * hex asli; nilai "?" melempar galat yang sama dengan `buatTema`.
 */
export const temaDariProyek = (
  t: {
    MEREK: { primer: string; sekunder?: string; latar: string };
    NETRAL: { tinta: string };
    HURUF: { keluarga: { judul: string; isi: string } };
    RADIUS?: { kartu: number; tombol: number };
  },
  sumber: string,
  opsi: OpsiBuatTema = {},
): Tema =>
  buatTema(
    {
      sumber,
      warna: { aksen: t.MEREK.primer, aksen_2: t.MEREK.sekunder, latar: t.MEREK.latar, teks: t.NETRAL.tinta },
      huruf: { judul: { keluarga: t.HURUF.keluarga.judul }, isi: { keluarga: t.HURUF.keluarga.isi } },
    },
    { ...opsi, preset: opsi.preset ?? (t.RADIUS ? { radius: t.RADIUS } : undefined) },
  );
