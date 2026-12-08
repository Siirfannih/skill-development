// KursorKolab · kursor kolaborasi You / Claude (dari ui/MultiCursor): masuk, berpindah melengkung, klik, tekan-seret, pill nama.
// Koordinat dalam ruang blok (layar 1920×1080 atau dunia blok induk). Gerak: arc() toolkit (x land, y heavy) = lintasan melengkung T06.
import React from "react";
import { useVideoConfig } from "remotion";
import { CollabCursor } from "../ui/MultiCursor";
import { TOKENS } from "../ui/tokens";
import { arc, dur, move } from "../toolkit/gerak/curves";
import { BlokAkar, tekan, useF } from "./dasar";

/** Titik jalur: kursor mulai berangkat ke (x, y) di frame `at`, tiba setelah `dur` f (default dari jarak). */
export type TitikKursor = { x: number; y: number; at: number; dur?: number };

/** Posisi kursor di frame f (fungsi murni; dipakai blok lain untuk menyeret benda bersama kursor). */
export const posKursor = (jalur: TitikKursor[], f: number, fps = 30) => {
  if (!jalur.length) return { x: 0, y: 0 };
  let p = { x: jalur[0].x, y: jalur[0].y };
  for (let i = 1; i < jalur.length; i++) {
    const k = jalur[i];
    if (f < k.at) break;
    const d = k.dur ?? dur(Math.hypot(k.x - p.x, k.y - p.y), fps, 0.9);
    p = arc(f, k.at, d, p, { x: k.x, y: k.y });
  }
  return p;
};

export type KursorKolabProps = {
  nama?: "You" | "Claude" | string;
  warna?: string;
  jalur: TitikKursor[];
  /** frame klik (tekan 4 f + riak 10 f) */
  klik?: number[];
  /** rentang tombol ditahan (seret): skala 0,92 */
  tahan?: { dari: number; sampai: number }[];
  /** skala kursor (komponen 22 px; 2,2 ≈ pill 26 px @1080) */
  skala?: number;
  /** frame kursor muncul; sebelum itu tidak digambar */
  muncul?: number;
  /** opsional (OVERHAUL-v2 A02/A08/B05/B10): panjang jejak gerak dalam frame; 0 (bawaan) = tanpa jejak, perilaku lama */
  jejak?: number;
  /** tebal jejak di kepala (px) */
  tebalJejak?: number;
  f?: number;
  /** false = tanpa BlokAkar (dipasang di dalam dunia blok lain) */
  akar?: boolean;
};

export const KursorKolab: React.FC<KursorKolabProps> = ({
  nama = "You",
  warna,
  jalur,
  klik = [],
  tahan = [],
  skala = 2.2,
  muncul = -Infinity,
  jejak = 0,
  tebalJejak = 6,
  f: fProp,
  akar = true,
}) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  if (f < muncul) return akar ? <BlokAkar>{null}</BlokAkar> : null;
  const p = posKursor(jalur, f, fps);
  const c = warna ?? (nama === "Claude" ? TOKENS.colors.cursors.claude : TOKENS.colors.cursors.you);
  let s = 1;
  for (const k of klik) s *= tekan(f, k);
  for (const t of tahan) if (f >= t.dari - 2 && f <= t.sampai + 2) s *= 1 - 0.08 * move(f, t.dari - 2, 2, "whip") * (1 - move(f, t.sampai, 2, "land"));
  const riak = klik.map((k) => (f >= k && f < k + 10 ? (f - k) / 10 : 0)).find((r) => r > 0) ?? 0;
  const kursor = (
    <div style={{ position: "absolute", left: 0, top: 0, transform: `scale(${skala})`, transformOrigin: "0 0" }}>
      <CollabCursor label={nama} color={c} x={p.x / skala} y={p.y / skala} scale={s} clickRing={riak} />
    </div>
  );
  const isi = jejak > 0 ? (
    <>
      <JejakGaris jalur={jalur} f={f} fps={fps} panjang={jejak} tebal={tebalJejak} warna={c} muncul={muncul} />
      {kursor}
    </>
  ) : kursor;
  return akar ? <BlokAkar>{isi}</BlokAkar> : isi;
};

/** Jejak gerak kursor: polyline posisi `panjang` frame terakhir (sampel ½ f), menipis ke ekor. Hanya terlihat saat
 *  kursor bergerak, jadi berfungsi sebagai motion trail. */
const JejakGaris: React.FC<{ jalur: TitikKursor[]; f: number; fps: number; panjang: number; tebal: number; warna: string; muncul: number }> = ({
  jalur, f, fps, panjang, tebal, warna, muncul,
}) => {
  const titik = Array.from({ length: Math.round(panjang * 2) + 1 }, (_, k) => posKursor(jalur, Math.max(muncul, f - k / 2), fps));
  return (
    <svg width={1} height={1} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }} aria-hidden>
      {titik.slice(1).map((p, k) => {
        const q = titik[k];
        const ekor = 1 - k / (titik.length - 1);
        return Math.hypot(p.x - q.x, p.y - q.y) < 0.3 ? null : (
          <line key={k} x1={q.x} y1={q.y} x2={p.x} y2={p.y} stroke={warna} strokeOpacity={0.35 * ekor} strokeWidth={tebal * ekor} strokeLinecap="round" />
        );
      })}
    </svg>
  );
};
