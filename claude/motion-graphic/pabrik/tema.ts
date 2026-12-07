// tema.ts · tema library dengan TOKEN SEMANTIK. Satu pintu untuk komponen pabrik / ae-primitives (tata-letak).
//
// Aturan:
//  - Warna merek TIDAK punya nilai bawaan. `buatTema(brand)` menolak (melempar `TEMA_TANPA_BRAND`) bila aksen/latar/teks
//    tidak ada atau masih "?", jadi tidak ada biru diam-diam (kegagalan terbukti Kasus B, bug 4: `#2E5BFF`/`#0D83F0`).
//  - Warna lain (surface, surfaceAlt, inkMuted, line, bayangan) DITURUNKAN dari warna brand yang sama, bukan warna baru.
//  - Komponen membaca token ini (`tema.accentPrimary`, `tema.surface`, `tema.ink`), tidak menulis hex sendiri.
//  - Preset (EDITORIAL_SAAS, CLEAN_EDUCATOR, TACTILE_CREATOR) = OPSIONAL, di `PRESETS`; dipilih user/AI, bukan wajib.
//    PANDUAN, bukan aturan: nilai diukur dari referensi R&D (taste/) tetapi tidak mengikat gerbang apa pun.
//    Preset mengatur permukaan taktil, tipografi, gerak default, saran tata letak talking-head. Warna AKSEN selalu
//    dari brand (preset tidak membawa aksen referensi). Satu proyek = satu preset (Primary Spine); campuran ditolak.
//
// Sumber nilai brand: templates/merek/BRAND.md (YAML). Adaptor dari tema.ts proyek: `temaDariProyek`.

export type PeranTipografi = {
  /** keluarga huruf judul / hero */
  display: string;
  /** keluarga huruf isi / UI */
  body: string;
  /** huruf kedua opsional dengan peran tetap (mis. kata penutup); kosong = tidak dipakai */
  accentFont?: string;
  /** huruf mono opsional (kode, timestamp) */
  mono?: string;
};

export type NamaPreset = "EDITORIAL_SAAS" | "CLEAN_EDUCATOR" | "TACTILE_CREATOR";
/** Nama kurva = kunci `CURVE` di toolkit/gerak/curves.ts (diuji sinkron di uji-tema.ts). */
export type NamaKurva = "land" | "heavy" | "whip" | "reveal" | "leave" | "wind" | "drift";
export type NamaTataLetak = "FloatingCard" | "FaceAwareSplit" | "FullStageCutaway";

/** Peran huruf aksen (kata emosional). `rasioEm` = ukuran terhadap teks sekitarnya (1 = sama). */
export type AksenTipe = {
  peran: "italic" | "tulisan-tangan" | "bobot";
  rasioEm: number;
  /** true bila fontnya belum ada di fonts/ (jangan diunduh): fallback dipakai */
  belumDitentukan?: boolean;
  fallback?: { font: string; gaya: "italic" | "normal" };
};

export type PermukaanTaktil = {
  /** ground terang / gelap (netral dari brand, atau dari preset bila opsi.netral = "preset") */
  ground: string;
  groundGelap: string;
  /** film grain, fraksi 0..1 (0,03 = 3 %) */
  grain: number;
  halftoneOpacity: number;
  gridOpacity: number;
  gridJenis: "titik" | "kotak" | "tidak";
  /** ambient wash: rgba diturunkan dari accentPrimary brand */
  wash: { warna: string; opacity: number; luasPct: number };
  /** garis konstruksi tipis di tepi (fraksi inset dari tepi), opsional */
  garisKonstruksi?: { inset: number; opacity: number };
};

export type GerakDefault = {
  kurvaMasuk: NamaKurva;
  kurvaKeluar: NamaKurva;
  kurvaKamera: NamaKurva;
  /** durasi dalam frame @30 fps (pakai `fr()` untuk fps lain) */
  masuk30: number;
  keluar30: number;
  /** jeda antar kata/baris pada rakitan bertahap; 0 = tanpa stagger */
  stagger30: number;
  /** drift kamera saat hold (rujuk komponen ContinuousCameraDrift) */
  drift: { aktif: boolean; skalaAkhir: number; cakupan: "semua" | "hanya-ui" };
  /** acuan ritme potong per menit, bukan batas */
  ritmeCutPerMenit: number;
  /** komponen v2 yang cocok, hanya NAMA */
  rujukKomponen: string[];
};

export type TataLetakTH = {
  utama: NamaTataLetak;
  cadangan: NamaTataLetak[];
  progressTrack?: { komponen: "TalkingHeadProgressTrack"; yPctTinggi: number; labelPctTinggi: number };
};

export type UkuranTipe = {
  /** ukuran display sebagai fraksi lebar frame (EDITORIAL: 0,041) */
  displayPctLebar?: number;
  lineHeight?: number;
  judulBabPctTinggi?: number;
  lowerThirdPctTinggi?: number;
  relLabelPctTinggi?: number;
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
  // --- hanya terisi bila `buatTema(brand, { preset })` dipakai; tanpa preset semua undefined (perilaku W1) ---
  preset?: NamaPreset;
  permukaan?: PermukaanTaktil;
  aksenTipe?: AksenTipe;
  ukuranTipe?: UkuranTipe;
  gerak?: GerakDefault;
  tataLetakTH?: TataLetakTH;
  /** butir preset yang belum ditentukan (mis. font tulisan tangan); jujur, bukan diam-diam diganti */
  belumDitentukan?: string[];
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

/** Netral milik preset (BUKAN aksen). Dipakai hanya bila `opsi.netral === "preset"`. */
export type NetralPreset = { terang: string; gelap: string; ink: string; panel: string };

export type DefinisiPreset = PresetTema & {
  tipografi: PeranTipografi;
  radius: { kartu: number; tombol: number };
  catatan: string;
  netral: NetralPreset;
  permukaan: Omit<PermukaanTaktil, "ground" | "groundGelap" | "wash"> & { wash: { opacity: number; luasPct: number } };
  aksenTipe: AksenTipe;
  ukuranTipe: UkuranTipe;
  gerak: GerakDefault;
  tataLetakTH: TataLetakTH;
  belumDitentukan?: string[];
  /** asal tiap kelompok nilai: U = diukur dari piksel/data, ≈ = mata, B = dari brief (bukan referensi), T = tebakan awal, sanding per proyek */
  asal: Record<string, "U" | "≈" | "B" | "T">;
};

/**
 * PRESET OPSIONAL. PANDUAN, bukan aturan. Satu proyek memilih paling banyak satu (Primary Spine).
 * Nilai diukur dari taste/presets.json + taste/<slug>/ (W0c). TIDAK ada warna aksen di sini: aksen = brand proyek.
 * Netral (`netral`) hanya dipakai bila diminta (`opsi.netral: "preset"`); bawaan: netral diturunkan dari brand.
 * Font hanya yang ada di `fonts/`; yang belum ada ditandai `belumDitentukan` dengan fallback.
 */
export const PRESETS: Record<NamaPreset, DefinisiPreset> = {
  EDITORIAL_SAAS: {
    catatan: "Produk SaaS/AI yang tenang: serif editorial, kolase UI sebagai bukti, selang-seling ground terang dan gelap. Panduan, bukan aturan.",
    tipografi: { display: "Instrument Serif", body: "Inter", accentFont: "Instrument Serif" },
    // KOREKSI W0c: tinggi-x italic 24 px vs roman 23 px = 1,00-1,05x, BUKAN 1,14-1,16em seperti di brief.
    aksenTipe: { peran: "italic", rasioEm: 1.03 },
    ukuranTipe: { displayPctLebar: 0.041, lineHeight: 1.1 },
    radius: { kartu: 14, tombol: 8 },
    netral: { terang: "#f5f0f2", gelap: "#403127", ink: "#261d1b", panel: "#fcf9fd" },
    permukaan: {
      grain: 0.03, halftoneOpacity: 0.05, gridOpacity: 0, gridJenis: "tidak",
      wash: { opacity: 0.35, luasPct: 0.16 },
      garisKonstruksi: { inset: 0.028, opacity: 0.25 },
    },
    gerak: {
      kurvaMasuk: "reveal", kurvaKeluar: "leave", kurvaKamera: "drift",
      masuk30: 18, keluar30: 12, stagger30: 8,
      drift: { aktif: true, skalaAkhir: 1.025, cakupan: "semua" },
      ritmeCutPerMenit: 14,
      rujukKomponen: ["ContinuousCameraDrift", "SpeedGraphEase", "MosaicBlockReveal", "ArcCursor"],
    },
    tataLetakTH: { utama: "FullStageCutaway", cadangan: ["FloatingCard"] },
    asal: { netral: "U", ukuranTipe: "U", aksenTipe: "U", radius: "≈", stagger: "U", masuk: "U", keluar: "T", grain: "B", halftone: "B", wash: "≈", garisKonstruksi: "≈", drift: "B", ritme: "U", tipografi: "≈" },
  },
  CLEAN_EDUCATOR: {
    catatan: "Pendidik di depan kamera + UI putih sebagai bukti; kartu mini bukan kotak teks; rel progres di bawah talking-head. Panduan, bukan aturan.",
    tipografi: { display: "Inter", body: "Inter", accentFont: "Source Serif 4", mono: "JetBrains Mono" },
    // Tanpa huruf italic: penekanan lewat bobot/warna aksen brand (rasio 1).
    aksenTipe: { peran: "bobot", rasioEm: 1 },
    ukuranTipe: { judulBabPctTinggi: 0.108, lowerThirdPctTinggi: 0.034, relLabelPctTinggi: 0.028 },
    radius: { kartu: 16, tombol: 10 },
    netral: { terang: "#ffffff", gelap: "#0d0d0e", ink: "#2b2b2b", panel: "#faf8f4" },
    permukaan: {
      grain: 0.02, halftoneOpacity: 0, gridOpacity: 0.06, gridJenis: "titik",
      wash: { opacity: 0, luasPct: 0 },
    },
    gerak: {
      kurvaMasuk: "land", kurvaKeluar: "leave", kurvaKamera: "heavy",
      masuk30: 15, keluar30: 10, stagger30: 6,
      // talking-head tidak di-drift (punch-in terjadwal); hold UI hidup lewat kursor/sorot baris, drift halus opsional
      drift: { aktif: true, skalaAkhir: 1.015, cakupan: "hanya-ui" },
      ritmeCutPerMenit: 5,
      rujukKomponen: ["ContinuousCameraDrift", "SpeedGraphEase", "ArcCursor", "TalkingHeadProgressTrack"],
    },
    tataLetakTH: {
      utama: "FullStageCutaway", cadangan: ["FloatingCard", "FaceAwareSplit"],
      progressTrack: { komponen: "TalkingHeadProgressTrack", yPctTinggi: 0.75, labelPctTinggi: 0.028 },
    },
    asal: { netral: "U", ukuranTipe: "U", aksenTipe: "B", radius: "≈", stagger: "U", masuk: "U", keluar: "T", grain: "B", gridOpacity: "≈", drift: "T", ritme: "U", tipografi: "≈", progressTrack: "U" },
  },
  TACTILE_CREATOR: {
    catatan: "Kreator: permukaan kertas/lilin, benda 3D berbingkai, kamera yang terus bergerak, kata kunci bertulisan tangan. Panduan, bukan aturan.",
    // accentFont tulisan tangan BELUM ADA di fonts/ (Caveat/Kalam keluarga Google Fonts, jangan diunduh): tidak diisi.
    tipografi: { display: "Inter", body: "Inter" },
    aksenTipe: { peran: "tulisan-tangan", rasioEm: 1, belumDitentukan: true, fallback: { font: "Instrument Serif", gaya: "italic" } },
    ukuranTipe: {},
    radius: { kartu: 6, tombol: 6 },
    netral: { terang: "#ebe8f0", gelap: "#cfccd4", ink: "#4b3d63", panel: "#ebe8f0" },
    permukaan: {
      grain: 0.04, halftoneOpacity: 0.04, gridOpacity: 0.08, gridJenis: "kotak",
      wash: { opacity: 0.25, luasPct: 0.2 },
    },
    gerak: {
      kurvaMasuk: "land", kurvaKeluar: "leave", kurvaKamera: "heavy",
      masuk30: 18, keluar30: 12, stagger30: 0,
      drift: { aktif: true, skalaAkhir: 1.025, cakupan: "semua" },
      ritmeCutPerMenit: 8,
      rujukKomponen: ["ContinuousCameraDrift", "SpeedGraphEase", "MosaicBlockReveal"],
    },
    tataLetakTH: { utama: "FloatingCard", cadangan: ["FaceAwareSplit", "FullStageCutaway"] },
    belumDitentukan: ["huruf tulisan tangan untuk kata aksen (Caveat/Kalam belum ada di fonts/; fallback Instrument Serif italic atau coretan SVG HandDrawnAccent)"],
    asal: { netral: "U", radius: "≈", masuk: "T", keluar: "T", stagger: "T", grain: "B", halftone: "B", gridOpacity: "≈", wash: "T", drift: "B", ritme: "U", tipografi: "≈" },
  },
};

export const NAMA_PRESET = Object.keys(PRESETS) as NamaPreset[];

/** Keluarga huruf yang ada di `fonts/` (nama tampil). Diuji sinkron dengan folder asli di uji-tema.ts. */
export const FONT_DI_REPO: readonly string[] = [
  "Anton", "Archivo", "Archivo Black", "Bebas Neue", "Bricolage Grotesque", "DM Sans", "Fraunces", "Geist",
  "IBM Plex Mono", "Instrument Serif", "Inter", "JetBrains Mono", "Manrope", "Montserrat", "Oswald",
  "Playfair Display", "Poppins", "Roboto", "Source Serif 4", "Space Grotesk",
];

/** frame @30 fps -> frame di fps komposisi (sama dengan `fr` di ae-primitives/presets.ts; salinan agar tema.ts mandiri). */
export const frame30 = (n30: number, fps: number): number => Math.max(n30 === 0 ? 0 : 1, Math.round((n30 * fps) / 30));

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
  /**
   * Nama preset (satu saja) atau objek penimpa parsial (tipografi/ruangAman/radius, gaya W1).
   * Array / nama gabungan ("A+B") -> TEMA_PRESET_CAMPUR. Nama tak dikenal -> TEMA_PRESET_TIDAK_DIKENAL.
   * Tanpa preset: tema netral dari brand, sama dengan W1.
   */
  preset?: NamaPreset | PresetTema;
  /** penimpa parsial di atas preset bernama (mis. radius proyek) */
  penimpa?: PresetTema;
  /** "brand" (bawaan): ground/ink diturunkan dari brand. "preset": pakai netral milik preset (bukan aksen). */
  netral?: "brand" | "preset";
  /** true: pertahankan huruf dari BRAND.md meski preset bernama dipilih */
  hurufDariBrand?: boolean;
  /** hex bawaan-lama yang sengaja diizinkan (brand memang memakai warna itu) */
  izinkan?: string[];
};

const PEMISAH_CAMPUR = /[\s,+|/&;]/;

const urai = (preset: OpsiBuatTema["preset"]): { nama?: NamaPreset; penimpa: PresetTema } => {
  if (preset === undefined || preset === null) return { penimpa: {} };
  if (Array.isArray(preset)) {
    throw new Error(`TEMA_PRESET_CAMPUR: satu proyek = satu preset (Primary Spine), diterima daftar [${preset.join(", ")}].`);
  }
  if (typeof preset === "string") {
    if (PEMISAH_CAMPUR.test(preset.trim())) {
      throw new Error(`TEMA_PRESET_CAMPUR: "${preset}" tampak menggabungkan beberapa preset. Pilih satu dari ${NAMA_PRESET.join(" | ")}.`);
    }
    if (!Object.prototype.hasOwnProperty.call(PRESETS, preset)) {
      throw new Error(`TEMA_PRESET_TIDAK_DIKENAL: "${preset}". Pilihan: ${NAMA_PRESET.join(" | ")} (atau tanpa preset).`);
    }
    return { nama: preset as NamaPreset, penimpa: {} };
  }
  return { penimpa: preset };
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
  const { nama, penimpa: dariObjek } = urai(opsi.preset);
  const def = nama ? PRESETS[nama] : undefined;
  const p: PresetTema = { ...dariObjek, ...(opsi.penimpa ?? {}) };
  if (opsi.netral !== undefined && opsi.netral !== "brand" && opsi.netral !== "preset") {
    throw new Error(`TEMA_OPSI_TIDAK_VALID: netral="${String(opsi.netral)}" (pilih "brand" atau "preset").`);
  }
  const pakaiNetralPreset = def !== undefined && opsi.netral === "preset";
  const ground = pakaiNetralPreset ? def!.netral.terang.toUpperCase() : latar;
  const inkEfektif = pakaiNetralPreset ? def!.netral.ink.toUpperCase() : teks;
  const hurufBrand: PeranTipografi = { display, body, accentFont: kosong(kedua) ? undefined : kedua };
  const tema: Tema = {
    accentPrimary: aksen,
    accentSecondary: aksen2,
    surface: ground,
    surfaceAlt: campur(ground, inkEfektif, 0.06),
    ink: inkEfektif,
    inkMuted: campur(inkEfektif, ground, 0.42),
    line: campur(ground, inkEfektif, 0.16),
    tipografi: p.tipografi ?? (def && !opsi.hurufDariBrand ? { ...def.tipografi } : hurufBrand),
    ruangAman: p.ruangAman ?? { ...RUANG_AMAN_BAWAAN },
    radius: p.radius ?? (def ? { ...def.radius } : { ...RADIUS_BAWAAN }),
    bayangan: { kartu: `0 30px 60px ${rgba(inkEfektif, 0.22)}` },
    sumber,
  };
  if (def && nama) {
    tema.preset = nama;
    tema.permukaan = {
      ...def.permukaan,
      ground,
      // gelap: netral preset bila diminta; selain itu diturunkan dari brand (mendekati tinta), bukan warna baru
      groundGelap: pakaiNetralPreset ? def.netral.gelap.toUpperCase() : campur(teks, latar, 0.06),
      // wash selalu dari AKSEN brand, tidak pernah dari warna referensi
      wash: { warna: rgba(aksen, def.permukaan.wash.opacity), opacity: def.permukaan.wash.opacity, luasPct: def.permukaan.wash.luasPct },
    };
    tema.aksenTipe = { ...def.aksenTipe };
    tema.ukuranTipe = { ...def.ukuranTipe };
    tema.gerak = { ...def.gerak, drift: { ...def.gerak.drift }, rujukKomponen: [...def.gerak.rujukKomponen] };
    tema.tataLetakTH = { ...def.tataLetakTH, cadangan: [...def.tataLetakTH.cadangan] };
    if (def.belumDitentukan) tema.belumDitentukan = [...def.belumDitentukan];
  }
  return tema;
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
    { ...opsi, penimpa: opsi.penimpa ?? (t.RADIUS ? { radius: t.RADIUS } : undefined) },
  );
