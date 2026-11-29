// KineticText.tsx — teks kinetik formula Soalnya Gini dalam gaya Vox:
//  - tanpa pelat; kata muncul satu per satu tepat di onset VO, naik dari mask (T01);
//  - kata yang sedang diucapkan berwarna `aktif` medan, lalu kembali ke tinta;
//  - kata kunci frasa = Geist 300 italic (kontras bobot, pengganti serif referensi);
//  - tanda baca naskah ikut tampil (termasuk "?");
//  - frasa keluar naik melewati mask (leave), ±0,65x durasi masuk.
//  - v4 (D-031): kata kunci = serif italic (HURUF.aksen) 1,16x, masuk dari mask SAMBIL scale-pop 1,28 -> 1 (kurva land, tanpa overshoot),
//    sehingga kata kunci terasa "dipukul" tanpa memantul; kata biasa tetap naik dari mask.
import React from "react";
import { CURVE, move } from "./curves";
import { HURUF, MEDAN, WAKTU, KANVAS, type NamaMedan } from "./tokens";

export type Kata = { t: string; s: number; e: number };
export type Frasa = { kata: Kata[]; kunci?: number[]; mulai: number; selesai: number };
export type PeranTeks = "kalimat" | "hero" | "raksasa";

/** Pecah naskah ber-timing jadi frasa: putus di . ? ! , atau bila > maksKata. `tahan` = detik tambahan setelah kata terakhir. */
export const potongFrasa = (kata: Kata[], maksKata = 4, tahan = 0.9): Frasa[] => {
  const out: Frasa[] = [];
  let cur: Kata[] = [];
  const tutup = () => { if (cur.length) out.push({ kata: cur, mulai: cur[0].s, selesai: cur[cur.length - 1].e + tahan }); cur = []; };
  kata.forEach((k, i) => {
    cur.push(k);
    const berikut = kata[i + 1];
    // jangan sisakan satu kata penutup kalimat sendirian: frasa penuh boleh +1 kata bila kata berikut mengakhiri kalimat/klausa
    const sisaSatu = berikut && /[.?!,]$/.test(berikut.t) && cur.length === maksKata;
    if (/[.?!]$/.test(k.t) || (/,$/.test(k.t) && cur.length >= 2) || (cur.length >= maksKata && !sisaSatu) || cur.length > maksKata) tutup();
  });
  tutup();
  // frasa tidak boleh menumpuk: selesai paling lambat 2 f sebelum frasa berikut mulai
  for (let i = 0; i < out.length - 1; i++) out[i].selesai = Math.min(out[i].selesai, out[i + 1].mulai - 2 / KANVAS.fps);
  return out;
};

export const KineticText: React.FC<{
  frasa: Frasa;
  frame: number; // frame global (detik = frame / fps)
  medan: NamaMedan;
  y: number; // garis tengah blok teks (px dari atas)
  peran?: PeranTeks;
  rata?: "center" | "left";
  x?: number; // hanya untuk rata kiri
}> = ({ frasa, frame, medan, y, peran = "kalimat", rata = "center", x }) => {
  const fps = KANVAS.fps;
  const m = MEDAN[medan];
  const ukuran = HURUF.ukuran[peran];
  const t = frame / fps;
  if (t < frasa.mulai - 0.2 || t > frasa.selesai + 0.3) return null;
  const fKeluar = Math.round(frasa.selesai * fps);
  const durKeluar = Math.max(2, Math.round(WAKTU.kataMasuk * 0.65));
  const out = move(frame, fKeluar - durKeluar, durKeluar, "leave");
  const jarakHuruf = peran === "kalimat" ? HURUF.jarakHuruf.kalimat : HURUF.jarakHuruf.hero;
  return (
    <div
      style={{
        position: "absolute",
        left: rata === "center" ? (KANVAS.w - HURUF.lebarMaks) / 2 : x,
        width: HURUF.lebarMaks,
        top: y,
        transform: "translateY(-50%)",
        display: "flex",
        flexWrap: "wrap",
        justifyContent: rata === "center" ? "center" : "flex-start",
        columnGap: ukuran * 0.26,
        rowGap: ukuran * 0.02,
        fontFamily: HURUF.keluarga.utama,
        fontSize: ukuran,
        lineHeight: HURUF.tinggiBaris,
        letterSpacing: jarakHuruf,
      }}
    >
      {frasa.kata.map((k, i) => {
        const fOn = Math.round(k.s * fps) - 2; // apex masuk sedikit sebelum suku kata (teks tidak telat dari suara)
        const p = move(frame, fOn, WAKTU.kataMasuk, "reveal");
        // aktif = kata terakhir yang sudah mulai diucapkan (satu kata aktif per saat), padam 0,25 dtk setelah kata terakhir frasa
        const berikut = frasa.kata[i + 1];
        const aktif = t >= k.s - 0.05 && (berikut ? t < berikut.s - 0.05 : t < k.e + 0.25);
        const kunci = frasa.kunci?.includes(i);
        const naik = (1 - p) * 105 - out * 110; // % tinggi kotak: dari bawah mask, keluar ke atas
        const serif = kunci && HURUF.aksen.serif;
        const pop = kunci ? 1 + (HURUF.aksen.popDari - 1) * (1 - move(frame, fOn, WAKTU.kataMasuk + 4, "land")) : 1;
        return (
          <span key={i} style={{ display: "inline-block", clipPath: "inset(0 -40% 0 -40%)" /* mask hanya vertikal: pop tidak terpotong samping */, padding: serif ? "0.1em 0.1em 0.18em" : "0.06em 0.04em 0.14em", margin: serif ? "-0.1em -0.1em -0.18em" : "-0.06em -0.04em -0.14em" }}>
            <span
              style={{
                display: "inline-block",
                transform: `translateY(${naik}%) scale(${pop})`,
                transformOrigin: "50% 80%",
                fontFamily: serif ? HURUF.keluarga.serif : undefined,
                fontSize: serif ? `${HURUF.aksen.skala}em` : undefined,
                lineHeight: serif ? 1 : undefined,
                letterSpacing: serif ? "0em" : undefined,
                fontWeight: serif ? 400 : kunci ? HURUF.bobot.aksen : peran === "kalimat" ? HURUF.bobot.isi : HURUF.bobot.hero,
                fontStyle: kunci ? "italic" : "normal",
                color: aktif ? m.aktif : m.tinta,
                visibility: frame < fOn ? "hidden" : "visible",
              }}
            >
              {k.t}
            </span>
          </span>
        );
      })}
    </div>
  );
};

/** Label sistem (JetBrains Mono): angka/ukuran di diagram ("0", "1 km", "1/4", "1929"). Diketik per huruf. */
export const Label: React.FC<{ teks: string; x: number; y: number; frame: number; at: number; medan: NamaMedan; ukuran?: number; anchor?: "middle" | "start" | "end"; warna?: string }> = ({
  teks, x, y, frame, at, medan, ukuran = HURUF.ukuran.label, anchor = "middle", warna,
}) => {
  if (frame < at) return null;
  const n = Math.min(teks.length, Math.floor((frame - at) / 2) + 1); // 2 f per huruf
  return (
    <text x={x} y={y} textAnchor={anchor} fontFamily={HURUF.keluarga.mono} fontWeight={HURUF.bobot.label} fontSize={ukuran} letterSpacing={HURUF.jarakHuruf.label} fill={warna ?? MEDAN[medan].tinta}>
      {teks.slice(0, n)}
    </text>
  );
};

export { CURVE };
