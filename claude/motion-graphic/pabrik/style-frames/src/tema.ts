// tema.ts · proyek uji style frame (W5). Satu-satunya file berisi hex: nilai brand Tuntunly dari BRAND.md proyek ini.
// Preset opsional dipilih per still (satu preset per komposisi, tidak dicampur). Huruf isi = Geist milik brand.
import { buatTema, PRESETS, type MasukanBrand } from "../../tema";

export const BRAND_TUNTUNLY: MasukanBrand = {
  // dosa-ok: bocor metadata asal tema (Tema.sumber), tidak pernah dirender ke layar
  sumber: "pabrik/style-frames/BRAND.md (UI/tuntunly-canvas-v16/tokens.md)",
  warna: { aksen: "#7B5CE1", latar: "#F9F7F3", teks: "#141414" },
  huruf: { judul: { keluarga: "Geist" }, isi: { keluarga: "Geist" } },
};

/** TYPO_HERO + UI_PROOF: EDITORIAL_SAAS, display + aksen italic dari preset, isi Geist (brand). */
export const TEMA_EDITORIAL = buatTema(BRAND_TUNTUNLY, {
  preset: "EDITORIAL_SAAS",
  penimpa: { tipografi: { ...PRESETS.EDITORIAL_SAAS.tipografi, body: "Geist" } },
});

/** MIXED_MEDIA: CLEAN_EDUCATOR, huruf dari preset kecuali isi Geist (brand). */
export const TEMA_EDUKATOR = buatTema(BRAND_TUNTUNLY, {
  preset: "CLEAN_EDUCATOR",
  penimpa: { tipografi: { ...PRESETS.CLEAN_EDUCATOR.tipografi, body: "Geist" } },
});
