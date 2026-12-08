// KartuRataRata · kartu video "rata-rata" yang sama persis di setiap chat (c01e, c02): 16:9 gelap, caption template
// "This changes EVERYTHING", bar putar 34 %, 0:45. Ini isi dunia (hasil AI generik), bukan sistem huruf video.
// Blok KartuRataRataBlok: satu kartu tengah lalu salinan identik meluncur keluar kiri-kanan (react 0/5/8 f).
import React from "react";
import { useVideoConfig } from "remotion";
import { move, react } from "../toolkit/gerak/curves";
import { TOKENS } from "../ui/tokens";
import { BlokAkar, lerp, useF } from "./dasar";

export const KartuRataRata: React.FC<{ w: number; progres?: number; sorot?: number; style?: React.CSSProperties }> = ({
  w,
  progres = 0.34,
  sorot = 0,
  style,
}) => {
  const u = w / 900; // desain pada lebar 900
  return (
    <div
      style={{
        position: "relative",
        width: w,
        height: (w * 9) / 16,
        borderRadius: 22 * u,
        background: "linear-gradient(160deg, #2A2A2F 0%, #1C1C1F 60%, #161618 100%)",
        boxShadow: `0 ${18 * u}px ${40 * u}px rgba(0,0,0,0.35)`,
        overflow: "hidden",
        fontFamily: TOKENS.fonts.sans,
        outline: sorot > 0 ? `${6 * u * sorot}px solid #E85D2A` : undefined,
        outlineOffset: 6 * u,
        flexShrink: 0,
        ...style,
      }}
    >
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", paddingBottom: 40 * u }}>
        <div style={{ color: "#FFFFFF", fontSize: 70 * u, fontWeight: 700, letterSpacing: "-0.03em", lineHeight: 1.05 }}>This changes</div>
        <div style={{ color: "#E85D2A", fontSize: 92 * u, fontWeight: 800, letterSpacing: "-0.03em", lineHeight: 1.05 }}>EVERYTHING</div>
      </div>
      <div style={{ position: "absolute", right: 32 * u, bottom: 56 * u, color: "#E4E4E7", fontFamily: TOKENS.fonts.mono, fontSize: 26 * u }}>0:45</div>
      <div style={{ position: "absolute", left: 32 * u, right: 32 * u, bottom: 30 * u, height: 8 * u, borderRadius: 4 * u, background: "#4A4A50" }}>
        <div style={{ width: `${progres * 100}%`, height: "100%", borderRadius: 4 * u, background: "#FFFFFF" }} />
      </div>
    </div>
  );
};

export type KartuRataRataBlokProps = {
  /** lebar kartu (px) */
  w?: number;
  /** frame kartu tengah muncul (morph dari kata, skala 0,6 → 1) */
  masuk?: number;
  /** frame salinan mulai meluncur keluar; undefined = hanya satu kartu */
  salinan?: number;
  /** jumlah kartu total (1–4) */
  jumlah?: number;
  /** frame garis oranye menyorot semua kartu */
  sorotDi?: number;
  f?: number;
};

export const KartuRataRataBlok: React.FC<KartuRataRataBlokProps> = ({ w = 420, masuk = 0, salinan, jumlah = 4, sorotDi, f: fProp }) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const jarak = w + 36;
  // posisi slot akhir: kartu tengah (indeks 0) di slot paling dekat tengah, salinan ke kiri-kanan bergantian
  const slot = Array.from({ length: jumlah }, (_, i) => i - (jumlah - 1) / 2);
  const urut = slot.map((s, i) => ({ s, i })).sort((a, b) => Math.abs(a.s) - Math.abs(b.s) || a.s - b.s);
  const m = move(f, masuk, 8, "whip");
  return (
    <BlokAkar>
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
        {urut.map(({ s }, k) => {
          const keluar = k === 0 || salinan === undefined ? (k === 0 ? 1 : 0) : move(f, salinan + react([0, 0, 2, 3][k] ?? k, fps), 10, "land");
          const x = lerp(urut[0].s, s, keluar) * jarak;
          const sor = sorotDi === undefined ? 0 : move(f, sorotDi + react(k, fps), 4, "land");
          if (k > 0 && keluar <= 0) return null;
          return (
            <div key={k} style={{ position: "absolute", transform: `translateX(${x}px) scale(${k === 0 ? 0.6 + 0.4 * m : 1})`, opacity: k === 0 ? (f >= masuk ? 1 : 0) : 1, zIndex: 10 - k }}>
              <KartuRataRata w={w} sorot={sor} />
            </div>
          );
        })}
      </div>
    </BlokAkar>
  );
};
