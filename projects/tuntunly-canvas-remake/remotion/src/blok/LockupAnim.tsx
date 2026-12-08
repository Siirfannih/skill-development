// LockupAnim · lockup Tuntunly beranimasi: empat bar masuk satu per satu (tumbuh dari dasar, jeda react tidak rata),
// lalu wordmark keluar dari mask di belakang bar keempat (T01 reveal). Rupa = style/shared.tsx TuntunlyLockup (BRAND.md §Logo).
import React from "react";
import { useVideoConfig } from "remotion";
import { move, react } from "../toolkit/gerak/curves";
import { HERO } from "../style/shared";
import { BlokAkar, useF } from "./dasar";

const BAR = ["#7B5CE1", "#7EBB3C", "#E85D2A", "#141414"];

export type LockupAnimProps = {
  /** skala terhadap lockup dasar (bar 38 px, wordmark 48 px) */
  skala?: number;
  /** frame mulai (lokal) */
  mulai?: number;
  /** frame keluar (bar turun, wordmark masuk mask); undefined = tetap */
  keluar?: number;
  /** varian gelap: bar keempat dan teks #FEFCF6 */
  gelap?: boolean;
  /** opsional (OVERHAUL-v2 B02/C04/C05): frame ketukan; tiap bar memantul seperti equalizer dengan tinggi berbeda.
   *  Kosong (bawaan) = perilaku lama. */
  ketukan?: number[];
  /** puncak pantul bar (porsi tinggi bar) */
  ampKetukan?: number;
  f?: number;
  akar?: boolean;
};

// pola tinggi pantul per bar (equalizer tetap, bukan acak): bar 2 dan 4 lebih tinggi
const POLA_PANTUL = [0.7, 1, 0.55, 0.85];

/** Isi lockup tanpa akar (dipakai blok lain, mis. EndCard). */
export const Lockup: React.FC<Omit<LockupAnimProps, "akar">> = ({ skala = 1, mulai = 0, keluar, gelap = false, ketukan = [], ampKetukan = 0.3, f: fProp }) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const tinta = gelap ? "#FEFCF6" : HERO.tinta;
  const bars = gelap ? [...BAR.slice(0, 3), "#FEFCF6"] : BAR;
  const kel = keluar === undefined ? 0 : move(f, keluar, 8, "leave");
  const kata = move(f, mulai + react(4, fps), 14, "reveal") * (1 - kel);
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: 18 * skala }}>
      <div style={{ display: "flex", alignItems: "flex-end", gap: 6 * skala, height: 38 * skala }}>
        {bars.map((c, i) => {
          // bar tumbuh dari bawah, mendarat yakin; keluar dengan urutan terbalik
          const t = move(f, mulai + react(i, fps), 9, "land");
          const k = keluar === undefined ? 0 : move(f, keluar + react(3 - i, fps, 0.5), 6, "leave");
          // pantul ketukan: naik land 3 f lalu turun heavy 8 f, bar berikutnya menyusul react (0, 2, 5, 8 f)
          let pantul = 0;
          for (const at of ketukan) {
            const a0 = at + react(i, fps, 0.6);
            if (f >= a0 && f < a0 + 12) pantul += POLA_PANTUL[i] * (move(f, a0, 3, "land") - move(f, a0 + 3, 8, "heavy"));
          }
          const h = t * (1 - k) * (1 + ampKetukan * pantul);
          return (
            <div
              key={i}
              style={{
                width: 12 * skala,
                height: 38 * skala,
                borderRadius: 6 * skala,
                background: c,
                transformOrigin: "50% 100%",
                transform: `scaleY(${Math.max(0.0001, h)})`,
              }}
            />
          );
        })}
      </div>
      {/* wordmark keluar dari mask kiri (di belakang bar), bukan fade */}
      <div style={{ overflow: "hidden", paddingBottom: 12 * skala, marginBottom: -12 * skala }}>
        <span
          style={{
            display: "inline-block",
            fontFamily: HERO.sans,
            fontSize: 48 * skala,
            fontWeight: 700,
            letterSpacing: "-0.035em",
            color: tinta,
            lineHeight: 1,
            transform: `translateX(${-(1 - kata) * 105}%)`,
          }}
        >
          Tuntunly
        </span>
      </div>
    </div>
  );
};

export const LockupAnim: React.FC<LockupAnimProps> = ({ akar = true, ...p }) => {
  const isi = (
    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <Lockup {...p} />
    </div>
  );
  return akar ? <BlokAkar>{isi}</BlokAkar> : isi;
};
