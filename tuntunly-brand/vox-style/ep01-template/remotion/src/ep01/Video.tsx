// Video.tsx — ep01: adegan berurutan dengan transisi kit, lapis teks kinetik global, grain, satu audio-bus di root.
// v4 (D-030): tiap adegan punya kamera PCHIP (kamera.ts) yang menggerakkan lapis-lapisnya; lapis teks ikut kamera adegan aktif
// dengan k kecil (0,15; tipografi hero k 1); teks terjangkar (mis. "Nempel.") memakai titik dunia; Grain tetap terkunci ke layar.
import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { Adegan, type Masuk, type Keluar } from "../../../kit/Transisi";
import { KineticText } from "../../../kit/KineticText";
import { Grain } from "../../../kit/Grain";
import { MuatHuruf } from "../../../kit/Huruf";
import { WAKTU } from "../../../kit/tokens";
import { cssLapis, keLayar, whipPan, WHIP } from "../../../kit/Kamera";
import { ADEGAN, FRASA, type AdeganData } from "./data";
import { kamera, kTeks } from "./kamera";
import { Pantai } from "./Pantai";
import { Pembuka, KokBisa, Mikir, Hotelling, Peta, Rumahmu } from "./adegan";

const isi = (id: string, fr: number, medan: AdeganData["medan"]) => {
  switch (id) {
    case "pembuka": return <Pembuka fr={fr} />;
    case "kokbisa": return <KokBisa />;
    case "pantai1": case "pantai2": case "pantai3": return <Pantai fr={fr} id={id} medan={medan} />;
    case "mikir": return <Mikir fr={fr} />;
    case "hotelling": return <Hotelling fr={fr} />;
    case "peta": return <Peta fr={fr} />;
    case "rugi": return <Pantai fr={fr} id={id} medan={medan} pejalan />;
    case "rumahmu": return <Rumahmu fr={fr} />;
    default: return null;
  }
};

const durMasuk = (m: AdeganData["masuk"]) =>
  m.jenis === "wipe" ? WAKTU.transisi.wipe : m.jenis === "iris" ? WAKTU.transisi.iris : m.jenis === "whip" ? WHIP.sesudah : 0;
const awalTampil = (a: AdeganData) => a.mulaiF - (a.masuk.jenis === "whip" ? WHIP.sebelum : 0);

/** Semua adegan yang terlihat pada frame `fr`, dalam urutan gambar (bawah -> atas). */
const lapisan = (fr: number) => {
  const out: { a: AdeganData; atas: boolean }[] = [];
  ADEGAN.forEach((a, i) => {
    const next = ADEGAN[i + 1];
    const akhir = next ? next.mulaiF + (next.bawah ? 0 : durMasuk(next.masuk)) + (a.keluar ? WAKTU.transisi.kolaps + 2 : 0) : Infinity;
    if (fr >= awalTampil(a) && fr < akhir) out.push({ a, atas: !!(a.keluar && fr >= a.keluar.atF) });
  });
  // adegan yang sedang kolaps digambar di atas adegan yang membukanya
  return [...out.filter((x) => !x.atas), ...out.filter((x) => x.atas)];
};

/** Adegan "aktif" untuk kamera teks = adegan terakhir yang sudah mulai. */
const adeganAktif = (fr: number) => {
  let a = ADEGAN[0];
  for (const x of ADEGAN) if (fr >= x.mulaiF) a = x;
  return a;
};

/** Geser whip untuk adegan a pada frame fr (adegan lama: whip berikutnya; adegan baru: whip masuknya). */
const geserWhip = (a: AdeganData, fr: number) => {
  const i = ADEGAN.indexOf(a), next = ADEGAN[i + 1];
  if (a.masuk.jenis === "whip") {
    const w = whipPan(fr - a.mulaiF, a.masuk.arah);
    if (fr - a.mulaiF < WHIP.sesudah) return { dx: w.baru, blur: w.blur, id: a.id };
  }
  if (next && next.masuk.jenis === "whip" && fr >= next.mulaiF - WHIP.sebelum) {
    const w = whipPan(fr - next.mulaiF, next.masuk.arah);
    return { dx: w.lama, blur: w.blur, id: a.id };
  }
  return undefined;
};

export const Video: React.FC<{ mulaiF?: number; tanpaTeks?: boolean }> = ({ mulaiF = 0, tanpaTeks = false }) => {
  const fr = useCurrentFrame() + mulaiF;
  const L = lapisan(fr);
  const akt = adeganAktif(fr);
  const kamTeks = kamera(akt.id, fr / 30);
  const gTeks = geserWhip(akt, fr);
  return (
    <MuatHuruf>
      <AbsoluteFill style={{ backgroundColor: "#000" }}>
        {L.map(({ a }) => {
          const idx = ADEGAN.indexOf(a);
          const next = ADEGAN[idx + 1];
          const masuk = a.masuk as Masuk;
          const keluar: Keluar | undefined = a.keluar ? { jenis: "kolaps", ke: a.keluar.ke } : undefined;
          const dorong = next && next.masuk.jenis === "iris" ? { m: next.masuk as Masuk, lf: fr - next.mulaiF } : undefined;
          return (
            <Adegan key={a.id} lf={fr - a.mulaiF} masuk={masuk} keluar={keluar} lfKeluar={a.keluar ? fr - a.keluar.atF : -1} dorong={dorong} geser={geserWhip(a, fr)}>
              {isi(a.id, fr, a.medan)}
            </Adegan>
          );
        })}
        {tanpaTeks ? null : (
          <AbsoluteFill style={{ transform: `${gTeks ? `translateX(${gTeks.dx}px) ` : ""}${cssLapis(kamTeks, kTeks(akt.id))}` }}>
            {FRASA.filter((p) => !p.jangkar).map((p) => <KineticText key={p.idx} frasa={p} frame={fr} medan={p.medan} y={p.y} peran={p.peran} />)}
          </AbsoluteFill>
        )}
        {tanpaTeks ? null : FRASA.filter((p) => p.jangkar).map((p) => {
          // teks terjangkar ke dunia (lapis tokoh k 1): posisi = titik dunia lewat kamera adegannya; ukuran tetap
          const q = keLayar(kamera(p.adegan, fr / 30), 1, p.jangkar!.x, p.jangkar!.y);
          return (
            <AbsoluteFill key={p.idx} style={{ transform: `translateX(${(q.x - 540).toFixed(2)}px)` }}>
              <KineticText frasa={p} frame={fr} medan={p.medan} y={q.y} peran={p.peran} />
            </AbsoluteFill>
          );
        })}
        <Grain />
      </AbsoluteFill>
      {/* audio-bus: satu mix utuh di root (bukan per adegan) */}
      {mulaiF === 0 ? <Audio src={staticFile("audio/mix.wav")} /> : null}
    </MuatHuruf>
  );
};
