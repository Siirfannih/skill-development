// kata.ts · ubah kata VO (audio/vo_anchors.json, hanya dibaca) menjadi token KTBaris dengan frame LOKAL frasa.
// Frame 0 frasa = onset kata pertama; lego/storyboard yang menaruh frasa di waktu video.
import type { IkonAI, TokenKT } from "./KTBaris";

export type KataVO = { w: string; beat: string; s: number; e: number };

export type OpsiFrasa = {
  fps?: number;
  /** jeda kata muncul setelah onset (T19: +1..+4 f) */
  lead?: number;
  /** indeks kata (relatif frasa) yang beraksen */
  aksen?: number[];
  /** sisipkan ikon SEBELUM kata relatif ke-i; ikon muncul `majuF` f sebelum onset kata itu */
  ikonSebelum?: { i: number; ikon: IkonAI[]; majuF?: number }[];
};

const bersih = (w: string) => w.replace(/[.,]+$/u, "");

/** Token dari kata ke-`dari` sebanyak `n` (indeks global di daftar kata). */
export const frasaVO = (kata: KataVO[], dari: number, n: number, o: OpsiFrasa = {}): TokenKT[] => {
  const fps = o.fps ?? 30, lead = o.lead ?? 2;
  const sub = kata.slice(dari, dari + n);
  const t0 = sub[0].s;
  const at = (s: number) => Math.round((s - t0) * fps) + lead;
  const out: TokenKT[] = [];
  sub.forEach((k, i) => {
    const ik = o.ikonSebelum?.find((x) => x.i === i);
    if (ik) out.push({ ikon: ik.ikon, at: Math.max(0, at(k.s) - (ik.majuF ?? 2)) });
    out.push({ teks: bersih(k.w), at: at(k.s), aksen: o.aksen?.includes(i) });
  });
  return out;
};

/** Indeks global kata pertama yang cocok (beat + teks bersih, peka huruf besar), untuk menulis frasa tanpa angka ajaib. */
export const cariKata = (kata: KataVO[], beat: string, w: string, ke = 0) => {
  let n = 0;
  for (let i = 0; i < kata.length; i++) {
    if (kata[i].beat === beat && bersih(kata[i].w) === w) {
      if (n === ke) return i;
      n++;
    }
  }
  throw new Error(`kata tidak ada di VO: ${beat} "${w}"`);
};
