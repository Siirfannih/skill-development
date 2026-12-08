// KTBaris · KT satu baris kata per kata (REF-SPEC §2, §5; teks.md R1 T19 word-pop + T08 ikon inline) dengan kata aksen
// dan kotak seleksi solid berpegangan sudut (tata bahasa kanvas kiblat; NEGATIF 4: bukan putus-putus).
// Tata letak dihitung dari frasa penuh (semua kata selalu ada di layout, belum muncul = transparan), jadi baris tidak bergeser.
import React from "react";
import { Img, staticFile, useVideoConfig } from "remotion";
import { move, react } from "../toolkit/gerak/curves";
import { TOKENS } from "../ui/tokens";
import { HERO } from "../style/shared";
import { BlokAkar, pop, useF } from "./dasar";

export type IkonAI = "claude" | "chatgpt" | "figma" | "notion" | "capcut";

/** Satu token baris: kata (teks) atau sekelompok ikon. `at` = frame lokal munculnya (onset VO + 1..4 f). */
/** `logo` = empat bar merek inline (T08 versi merek: bar tumbuh dari dasar dengan jeda react). */
export type TokenKT = { teks?: string; ikon?: IkonAI[]; logo?: boolean; at: number; aksen?: boolean };

export type KTBarisProps = {
  token: TokenKT[];
  /** px narasi @1080 (hero c01 = 104; REF-SPEC §2 ≥ 54) */
  ukuran?: number;
  bobot?: number;
  /** bobot kata aksen (bawaan bobot + 100, maks 800) */
  bobotAksen?: number;
  /** kotak seleksi melingkupi token [dari..sampai], tergambar di frame `di` */
  pilih?: { dari: number; sampai: number; di: number };
  /** frame baris keluar (naik + hilang, kurva leave) */
  keluar?: number;
  warnaTinta?: string;
  warnaAksen?: string;
  /** bar keempat logo: tinta gelap (bawaan) atau #FEFCF6 di latar gelap/violet */
  logoGelap?: boolean;
  f?: number;
  akar?: boolean;
};

const BAR_LOGO = ["#7B5CE1", "#7EBB3C", "#E85D2A", "#141414"];

const UBIN: Record<IkonAI, { latar: string; isi: number; rot: number }> = {
  claude: { latar: "#FFFFFF", isi: 0.62, rot: -6 },
  chatgpt: { latar: "#74AA9C", isi: 1, rot: 5 },
  figma: { latar: "#FFFFFF", isi: 0.6, rot: -4 },
  notion: { latar: "#FFFFFF", isi: 0.66, rot: 4 },
  capcut: { latar: "#FFFFFF", isi: 0.6, rot: -3 },
};

/** Ubin ikon aplikasi (aset asli public/ui). Dipakai juga blok lain. */
export const UbinIkon: React.FC<{ ikon: IkonAI; s: number; style?: React.CSSProperties }> = ({ ikon, s, style }) => {
  const u = UBIN[ikon];
  return (
    <span
      style={{
        width: s,
        height: s,
        borderRadius: s * 0.26,
        background: u.latar,
        display: "inline-flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: TOKENS.shadows.s2,
        overflow: "hidden",
        flexShrink: 0,
        ...style,
      }}
    >
      <Img src={staticFile(`ui/${ikon}.svg`)} style={{ width: s * u.isi, height: s * u.isi }} />
    </span>
  );
};

const Pegangan: React.FC<{ pos: React.CSSProperties; s: number; warna: string }> = ({ pos, s, warna }) => (
  <span
    style={{
      position: "absolute",
      width: 16,
      height: 16,
      background: "#FFFFFF",
      border: `3px solid ${warna}`,
      borderRadius: 2,
      transform: `scale(${s})`,
      ...pos,
    }}
  />
);

export const KTBaris: React.FC<KTBarisProps> = ({
  token,
  ukuran = 104,
  bobot = 600,
  bobotAksen,
  pilih,
  keluar,
  warnaTinta = HERO.tinta,
  warnaAksen = HERO.aksen,
  logoGelap = false,
  f: fProp,
  akar = true,
}) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const kel = keluar === undefined ? 0 : move(f, keluar, 6, "leave");

  const gambarToken = (t: TokenKT, i: number) => {
    if (t.logo) {
      // rasio LockupAnim: bar 12×38, jarak 6, untuk wordmark 48 px
      const k = (ukuran * 0.79) / 38;
      return (
        <span key={i} style={{ display: "inline-flex", alignItems: "flex-end", gap: 6 * k, height: 38 * k, transform: `translateY(${ukuran * 0.02}px)` }}>
          {BAR_LOGO.map((c, j) => {
            const tumbuh = move(f, t.at + react(j, fps), 9, "land");
            return (
              <span
                key={j}
                style={{
                  width: 12 * k,
                  height: 38 * k,
                  borderRadius: 6 * k,
                  background: j === 3 && logoGelap ? "#FEFCF6" : c,
                  transformOrigin: "50% 100%",
                  transform: `scaleY(${Math.max(0.0001, tumbuh)})`,
                  opacity: f >= t.at ? 1 : 0,
                }}
              />
            );
          })}
        </span>
      );
    }
    if (t.ikon) {
      const s = Math.round(ukuran * 0.82);
      return (
        <span key={i} style={{ display: "inline-flex", alignItems: "center", transform: `translateY(${ukuran * 0.04}px)` }}>
          {t.ikon.map((ik, j) => {
            const at = t.at + react(j, fps);
            const p = pop(f, at, 10, 1.1);
            const rot = UBIN[ik].rot - 12 * (1 - move(f, at, 10, "land"));
            return (
              <UbinIkon
                key={ik}
                ikon={ik}
                s={s}
                style={{
                  marginLeft: j ? -s * 0.22 : 0,
                  zIndex: t.ikon!.length - j,
                  transform: `scale(${Math.max(0, p)}) rotate(${rot}deg)`,
                  opacity: f >= at ? 1 : 0,
                }}
              />
            );
          })}
        </span>
      );
    }
    // T19: +1..+4 f setelah onset (sudah di `at`), 4 f scale 0,85→1 + naik setengah tinggi kapital
    const p = move(f, t.at, 4, "reveal");
    return (
      <span
        key={i}
        style={{
          display: "inline-block",
          opacity: f >= t.at ? 1 : 0,
          transform: `translateY(${(1 - p) * ukuran * 0.36}px) scale(${0.85 + 0.15 * p})`,
          transformOrigin: "50% 80%",
          color: t.aksen ? warnaAksen : warnaTinta,
          fontWeight: t.aksen ? (bobotAksen ?? Math.min(800, bobot + 100)) : bobot,
        }}
      >
        {t.teks}
      </span>
    );
  };

  const isiBaris: React.ReactNode[] = [];
  for (let i = 0; i < token.length; i++) {
    if (pilih && i === pilih.dari) {
      const grup = token.slice(pilih.dari, pilih.sampai + 1).map((t, j) => gambarToken(t, pilih.dari + j));
      const d = move(f, pilih.di, 6, "reveal"); // kotak tergambar kiri → kanan
      const ada = f >= pilih.di;
      isiBaris.push(
        <span
          key={`pilih-${i}`}
          style={{
            position: "relative",
            display: "inline-flex",
            alignItems: "center",
            gap: ukuran * 0.27,
            padding: `0 ${ukuran * 0.16}px`,
            lineHeight: 1.18,
          }}
        >
          <span
            style={{
              position: "absolute",
              inset: 0,
              border: `3px solid ${warnaAksen}`,
              background: TOKENS.colors.accentTint,
              clipPath: `inset(0 ${(1 - d) * 100}% 0 0)`,
              opacity: ada ? 1 : 0,
              zIndex: -1,
            }}
          />
          {(
            [
              { top: -10, left: -10 },
              { top: -10, right: -10 },
              { bottom: -10, left: -10 },
              { bottom: -10, right: -10 },
            ] as React.CSSProperties[]
          ).map((pos, k) => (
            <Pegangan key={k} pos={pos} warna={warnaAksen} s={ada ? Math.max(0, pop(f, pilih.di + 4 + react(k, fps), 8, 1.15)) : 0} />
          ))}
          {grup}
        </span>,
      );
      i = pilih.sampai;
      continue;
    }
    isiBaris.push(gambarToken(token[i], i));
  }

  const isi = (
    <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: ukuran * 0.27,
          fontFamily: HERO.sans,
          fontSize: ukuran,
          letterSpacing: "-0.035em",
          lineHeight: 1,
          whiteSpace: "nowrap",
          isolation: "isolate",
          transform: `translateY(${-kel * ukuran * 0.6}px)`,
          opacity: 1 - kel,
        }}
      >
        {isiBaris}
      </div>
    </div>
  );
  return akar ? <BlokAkar>{isi}</BlokAkar> : isi;
};
