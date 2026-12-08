// PantulMasuk · masuk dengan overshoot (icon/pill pop): datang searah `arah` dari jarak `jarak`, skala dari `skalaDari`,
// lewat sedikit lalu mengendap (overshootKeys toolkit; UI ≤ 1,05). Tidak memudar: sebelum `mulai` tidak digambar.
// MeluncurBertingkat · deret pill/kartu yang masuk bertingkat dengan jeda TIDAK rata (react() toolkit), urut dari awal,
// akhir, atau tengah.
import React from "react";
import { useVideoConfig } from "remotion";
import { dur, react } from "../../toolkit/gerak/curves";
import { useF } from "../dasar";
import { pantul, tanda, type Arah } from "./dasar";

export type PantulMasukProps = {
  mulai?: number;
  /** arah gerak masuk (konten bergerak ke arah ini; "atas" = naik dari bawah) */
  arah?: Arah;
  jarak?: number;
  skalaDari?: number;
  /** porsi overshoot (0,04–0,08) */
  lewat?: number;
  /** frame sampai puncak; bawaan dari jarak (dur() toolkit) */
  durasi?: number;
  asal?: string;
  f?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
};

export const PantulMasuk: React.FC<PantulMasukProps> = ({
  mulai = 0, arah = "atas", jarak = 48, skalaDari = 0.7, lewat = 0.06, durasi, asal = "50% 50%", f: fProp, style, children,
}) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  if (f < mulai) return <div style={{ display: "inline-block", visibility: "hidden", ...style }}>{children}</div>;
  const v = pantul(f, mulai, durasi ?? dur(jarak, fps, 0.8), lewat);
  const t = tanda(arah);
  const off = (1 - v) * jarak;
  const s = skalaDari + (1 - skalaDari) * v;
  return (
    <div style={{ display: "inline-block", transformOrigin: asal, transform: `translate(${(-t.x * off).toFixed(2)}px, ${(-t.y * off).toFixed(2)}px) scale(${s.toFixed(4)})`, ...style }}>
      {children}
    </div>
  );
};

export type MeluncurBertingkatProps = Omit<PantulMasukProps, "children"> & {
  items: React.ReactNode[];
  susunan?: "baris" | "kolom";
  /** jarak antaritem (px) */
  celah?: number;
  /** urutan masuk */
  dari?: "awal" | "akhir" | "tengah";
  /** skala jeda react (1 = 0, 67, 150, 250, 367, 500 ms) */
  skalaJeda?: number;
  rata?: React.CSSProperties["alignItems"];
};

export const MeluncurBertingkat: React.FC<MeluncurBertingkatProps> = ({
  items, susunan = "baris", celah = 16, dari = "awal", skalaJeda = 1, rata = "center", mulai = 0, style, ...p
}) => {
  const { fps } = useVideoConfig();
  const n = items.length;
  const urut = (i: number) => (dari === "awal" ? i : dari === "akhir" ? n - 1 - i : Math.round(Math.abs(i - (n - 1) / 2) * 2));
  return (
    <div style={{ display: "flex", flexDirection: susunan === "baris" ? "row" : "column", gap: celah, alignItems: rata, ...style }}>
      {items.map((it, i) => (
        <PantulMasuk key={i} {...p} mulai={mulai + react(urut(i), fps, skalaJeda)}>{it}</PantulMasuk>
      ))}
    </div>
  );
};
