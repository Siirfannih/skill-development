// KameraFokus · kamera sebagai alat mengatur fokus (D17): arahkan kamera ke kotak elemen (rect dunia) dengan gaya per
// target: "potong" (cut zoom C20, 0 f), "masuk" (ease-in, CURVE.leave: makin cepat, untuk masuk ke potong berikutnya),
// "keluar" (ease-out, CURVE.land: datang cepat, mendarat panjang), "halus" (heavy, in-out), "sentak" (whip).
// Dibangun di atas kamera toolkit Camera25D (cameraAt: kunci + kurva bernama, drift berbiji); file ini hanya menerjemahkan
// rect → kunci kamera dan menambah blur searah dari kecepatan kamera (DirectionalBlur toolkit). `bergantian` memberi
// kemiringan bergantian ±putar° per target supaya arah gerak kamera tidak monoton.
// Untuk gaya pegas di atas satu aset besar, `fokusJangkar()` memetakan rect yang sama ke FocalKey SpatialAnchorCamera.
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { Camera25D, Layer25D, cameraAt, type Camera25DProps } from "../../toolkit/kamera/Camera25D";
import { KEDALAMAN } from "../../toolkit/inti/ae-primitives/presets";
import { DirectionalBlur } from "../../toolkit/inti/ae-primitives/inti/DirectionalBlur";
import { blurDariKecepatan } from "../../toolkit/inti/ae-primitives/inti/gerak";
import type { FocalKey } from "../../toolkit/inti/ae-primitives/kamera/SpatialAnchorCamera";
import type { CurveName } from "../../toolkit/gerak/curves";
import type { Kotak } from "./waktu";

type CamKey = Camera25DProps["keys"][number];
/** jarak kamera ke bidang z = 0; sama dengan KAMERA.jarak camera25d.js dan KEDALAMAN.jarak SpatialDepthStage (1000 px) */
const JARAK = KEDALAMAN.jarak;

export type GayaFokus = "potong" | "masuk" | "keluar" | "halus" | "sentak";
export const KURVA_GAYA: Record<Exclude<GayaFokus, "potong">, CurveName> = { masuk: "leave", keluar: "land", halus: "heavy", sentak: "whip" };

export type TargetFokus = {
  /** frame mulai pindah ke target ini */
  at: number;
  /** kotak elemen di koordinat dunia */
  rect: Kotak;
  gaya?: GayaFokus;
  /** frame perpindahan (diabaikan untuk "potong") */
  durasi?: number;
  /** porsi frame yang diisi rect (0,4–0,9); UI_PROOF ≥ 0,6 tinggi */
  isi?: number;
  /** letak rect di layar (pecahan 0..1, bawaan tengah) */
  jangkar?: { x: number; y: number };
};

export type OpsiFokus = {
  layar: { w: number; h: number };
  bergantian?: boolean;
  /** kemiringan bergantian (°) */
  putar?: number;
  jarak?: number;
};

/** Terjemahkan target rect → kunci Camera25D (x, y = geser dunia; push = zoom lubang-jarum; rotate). Fungsi murni. */
export const kunciFokus = (target: TargetFokus[], o: OpsiFokus): CamKey[] => {
  const D = o.jarak ?? JARAK;
  const { w: W, h: H } = o.layar;
  const keys: CamKey[] = [];
  [...target].sort((a, b) => a.at - b.at).forEach((t, i) => {
    const isi = t.isi ?? 0.7;
    const k = Math.min((W * isi) / t.rect.w, (H * isi) / t.rect.h);
    const j = t.jangkar ?? { x: 0.5, y: 0.5 };
    // titik layar (j) harus menampilkan pusat rect: C + k(P − C − cam) = J → cam = P − C − (J − C)/k
    const P = { x: t.rect.x + t.rect.w / 2, y: t.rect.y + t.rect.h / 2 };
    const nilai = {
      x: P.x - W / 2 - (j.x * W - W / 2) / k,
      y: P.y - H / 2 - (j.y * H - H / 2) / k,
      push: D * (1 - 1 / k),
      rotate: o.bergantian ? (i % 2 === 0 ? 1 : -1) * (o.putar ?? 1.5) : 0,
    };
    if (i === 0) { keys.push({ at: t.at, ...nilai }); return; }
    const gaya = t.gaya ?? "halus";
    if (gaya === "potong") {
      keys.push({ at: t.at - 0.01 });
      keys.push({ at: t.at, ...nilai, curve: "whip" });
    } else {
      keys.push({ at: t.at });
      keys.push({ at: t.at + Math.max(1, t.durasi ?? 18), ...nilai, curve: KURVA_GAYA[gaya] });
    }
  });
  return keys;
};

export type KameraFokusProps = {
  target: TargetFokus[];
  /** ukuran dunia (px); isi diletakkan di koordinat dunia */
  dunia?: { w: number; h: number };
  bergantian?: boolean;
  putar?: number;
  /** napas kamera saat tahan (px) */
  napas?: number;
  /** blur searah dari kecepatan (shutter °, 0 = mati) */
  shutter?: number;
  maxBlur?: number;
  background?: string;
  children: React.ReactNode;
};

export const KameraFokus: React.FC<KameraFokusProps> = ({
  target, dunia, bergantian = true, putar = 1.5, napas = 0, shutter = 200, maxBlur = 22, background, children,
}) => {
  const frame = useCurrentFrame();
  const { width: W, height: H, fps } = useVideoConfig();
  const keys = kunciFokus(target, { layar: { w: W, h: H }, bergantian, putar });
  const drift = napas ? { amp: napas, seed: 5 } : undefined;
  // kecepatan layar kamera (bidang z = 0): Δ(cam · k)
  const layar = (x: number) => {
    const c = cameraAt(keys, x, { fps, drift });
    const k = JARAK / Math.max(1, JARAK - c.push);
    return { x: c.x * k, y: c.y * k };
  };
  const a = layar(frame - 0.5), b = layar(frame + 0.5);
  const vx = b.x - a.x, vy = b.y - a.y;
  const amount = shutter > 0 ? blurDariKecepatan(Math.hypot(vx, vy), shutter, maxBlur) : 0;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background }}>
      <DirectionalBlur angle={(Math.atan2(-vy, -vx) * 180) / Math.PI} amount={amount} opaque={!!background}>
        <Camera25D keys={keys} drift={drift} background={background}>
          <Layer25D z={0}>
            <div style={{ position: "absolute", left: 0, top: 0, width: dunia?.w ?? W, height: dunia?.h ?? H }}>{children}</div>
          </Layer25D>
        </Camera25D>
      </DirectionalBlur>
    </div>
  );
};

/** Rect dunia → FocalKey SpatialAnchorCamera (gaya pegas di atas satu aset besar). */
export const fokusJangkar = (target: TargetFokus[], aset: { w: number; h: number }, layar: { w: number; h: number }): FocalKey[] => {
  const cover = Math.max(layar.w / aset.w, layar.h / aset.h);
  return target.map((t) => {
    const isi = t.isi ?? 0.7;
    const k = Math.min((layar.w * isi) / t.rect.w, (layar.h * isi) / t.rect.h);
    return {
      at: t.at, fx: (t.rect.x + t.rect.w / 2) / aset.w, fy: (t.rect.y + t.rect.h / 2) / aset.h, s: Math.max(1, k / cover),
      ax: t.jangkar?.x, ay: t.jangkar?.y,
    };
  });
};
