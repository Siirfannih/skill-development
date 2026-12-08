// KolaseKartu.tsx — beberapa kartu bukti (capture asli, foto, panel) ditumpuk dengan kedalaman: posisi, rotasi kecil,
// bayangan dan parallax mengikuti `z`, masuk bertahap. Pengganti satu screenshot datar atau ruang kosong yang diisi
// gumpalan warna. Isi kartu bebas (biasanya <MediaSlot> dengan aset dari manifes); komponen ini tidak membuat aset.
//
// Koordinat 0..1 terhadap wadah (boleh < 0 atau > 1 agar kartu terpotong tepi frame). Warna dan radius dari `tema`.
// Semua angka gerak DEFAULT yang bisa diubah, bukan aturan.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { move } from "../../curves";

export type TokenKolase = {
  surface: string;
  line: string;
  radius: { kartu: number };
  bayangan: { kartu: string };
  gerak?: { masuk30: number; stagger30: number };
};

export type KartuKolase = {
  /** isi kartu; dipotong ke radius kartu */
  isi: React.ReactNode;
  x: number;
  y: number;
  lebar: number;
  /** tinggi; kosong = lebar * rasio wadah / rasioIsi */
  tinggi?: number;
  /** lebar/tinggi isi bila `tinggi` kosong */
  rasioIsi?: number;
  /** derajat */
  rotasi?: number;
  /** 0 = paling belakang, 1 = paling depan: mengatur bayangan, parallax, urutan */
  z?: number;
  /** frame mulai masuk; kosong = berurutan menurut stagger */
  masuk?: number;
};

export type KolaseKartuProps = {
  tema: TokenKolase;
  kartu: KartuKolase[];
  /** jarak naik saat masuk, fraksi tinggi wadah */
  naik?: number;
  /** geser parallax total selama komposisi (fraksi lebar) untuk kartu z=1 */
  parallax?: number;
  /** frame mulai kartu pertama */
  from?: number;
  style?: React.CSSProperties;
};

export const KolaseKartu: React.FC<KolaseKartuProps> = ({ tema, kartu, naik = 0.06, parallax = 0.012, from = 0, style }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H, durationInFrames, fps } = useVideoConfig();
  const skala = fps / 30;
  const durMasuk = Math.max(1, Math.round((tema.gerak?.masuk30 ?? 18) * skala));
  const jeda = Math.round((tema.gerak?.stagger30 ?? 6) * skala * 1.5);
  const urut = kartu.map((k, i) => ({ k, i })).sort((a, b) => (a.k.z ?? 0) - (b.k.z ?? 0));
  const tParallax = durationInFrames > 1 ? frame / (durationInFrames - 1) : 0;
  return (
    <AbsoluteFill style={{ overflow: "visible", ...style }}>
      {urut.map(({ k, i }, n) => {
        const z = k.z ?? n / Math.max(1, kartu.length - 1);
        const mulai = from + (k.masuk ?? i * jeda);
        const p = move(frame, mulai, durMasuk, "reveal");
        const lebarPx = k.lebar * W;
        const tinggiPx = k.tinggi !== undefined ? k.tinggi * H : lebarPx / (k.rasioIsi ?? 16 / 10);
        const dx = -parallax * W * z * tParallax;
        const dy = (1 - p) * naik * H * (0.6 + 0.4 * z);
        const bayangan = z >= 0.5 ? tema.bayangan.kartu : `0 ${Math.round(8 + 14 * z)}px ${Math.round(18 + 30 * z)}px rgba(0, 0, 0, ${0.1 + 0.1 * z})`;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: k.x * W + dx,
              top: k.y * H + dy,
              width: lebarPx,
              height: tinggiPx,
              transform: `rotate(${(k.rotasi ?? 0) * (0.6 + 0.4 * p)}deg) scale(${0.97 + 0.03 * p})`,
              opacity: p,
              borderRadius: tema.radius.kartu,
              overflow: "hidden",
              background: tema.surface,
              boxShadow: bayangan,
              outline: `1px solid ${tema.line}`,
            }}
          >
            {k.isi}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
