// vox.ts — SATU pintu kit ke pustaka skill vox-vector-draw (skill/vox-vector-draw/lib).
// Episode tidak mengimpor pustaka langsung: lewat file ini (dan Orang.tsx / Benda.tsx), supaya jalur dan tema satu tempat.
// Tema: tema Tuntunly pustaka, dengan hijau penjual = hijau merek penuh (#0CCE4E, sama dengan pita wilayah di diagram).
export * from "../../skill/vox-vector-draw/lib";
import { tuntunly, tone, type Theme } from "../../skill/vox-vector-draw/lib";
import { MEREK } from "./tokens";

/** Tema kit: tuntunly pustaka + `green` = hijau merek penuh (benda penjual B, kanopi, pita wilayah harus satu warna). */
export const TEMA: Theme = {
  ...tuntunly,
  cloth: { ...tuntunly.cloth, green: tone(MEREK.hijau, { shade: 0.08, light: 0.1, line: 0.2 }) },
};
