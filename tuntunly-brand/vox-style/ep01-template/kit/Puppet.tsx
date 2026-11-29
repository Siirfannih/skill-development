// USANG sejak v2 (28 Nov 2026, D-012): tokoh baru memakai kit/Orang.tsx (Character pustaka vox-vector-draw). Berkas ini disimpan hanya untuk membaca ulang v1; jangan dipakai di episode baru.
// Puppet.tsx — tokoh boneka kertas vektor (gaya explainer Vox): kepala kecil, mata titik, TANPA mulut, tanpa outline.
// Rig: sendi rotasi di bahu, siku, pinggul, lutut, leher; idle sinus (napas); preset pose; siklus jalan.
// Titik asal (0,0) = tengah telapak kaki di tanah, jadi tokoh selalu menapak (ADDENDUM-4). Satuan dalam px pada tinggi 300.
import React from "react";
import { spring } from "remotion";
import { KANVAS, TURUNAN, MEREK } from "./tokens";
import { napas, lerp } from "./gerak";

/** Sudut sendi (derajat). Lengan/kaki 0 = lurus ke bawah; positif = berputar searah jarum jam di layar. */
export type Pose = {
  badan: number; kepala: number;
  bahuKi: number; sikuKi: number; bahuKa: number; sikuKa: number;
  pinggulKi: number; lututKi: number; pinggulKa: number; lututKa: number;
  lirik: number; // -1 kiri .. 1 kanan (posisi mata)
};

export const POSE: Record<string, Pose> = {
  berdiri: { badan: 0, kepala: 0, bahuKi: 8, sikuKi: -4, bahuKa: -8, sikuKa: 4, pinggulKi: 3, lututKi: 0, pinggulKa: -3, lututKa: 0, lirik: 0 },
  tunjukKanan: { badan: -3, kepala: -4, bahuKi: 10, sikuKi: -6, bahuKa: -100, sikuKa: -8, pinggulKi: 3, lututKi: 0, pinggulKa: -4, lututKa: 0, lirik: 1 },
  tunjukKiri: { badan: 3, kepala: 4, bahuKi: 100, sikuKi: 8, bahuKa: -10, sikuKa: 6, pinggulKi: 4, lututKi: 0, pinggulKa: -3, lututKa: 0, lirik: -1 },
  mikir: { badan: 2, kepala: 8, bahuKi: 14, sikuKi: -6, bahuKa: -30, sikuKa: 145, pinggulKi: 3, lututKi: 0, pinggulKa: -3, lututKa: 0, lirik: 0.8 },
  dorong: { badan: -8, kepala: -4, bahuKi: -70, sikuKi: -10, bahuKa: -80, sikuKa: -12, pinggulKi: 14, lututKi: -10, pinggulKa: -18, lututKa: 14, lirik: 1 },
  silang: { badan: 0, kepala: -6, bahuKi: -38, sikuKi: -120, bahuKa: 38, sikuKa: 120, pinggulKi: 5, lututKi: 0, pinggulKa: -5, lututKa: 0, lirik: -0.4 },
  menulis: { badan: -4, kepala: 10, bahuKi: 82, sikuKi: 28, bahuKa: -10, sikuKa: 6, pinggulKi: 3, lututKi: 0, pinggulKa: -3, lututKa: 0, lirik: 0.6 },
  sorak: { badan: 0, kepala: -6, bahuKi: 150, sikuKi: 12, bahuKa: -150, sikuKa: -12, pinggulKi: 6, lututKi: 0, pinggulKa: -6, lututKa: 0, lirik: 0 },
  lesu: { badan: 4, kepala: 16, bahuKi: 4, sikuKi: 0, bahuKa: -4, sikuKa: 0, pinggulKi: 2, lututKi: 0, pinggulKa: -2, lututKa: 0, lirik: -0.3 },
};
export type NamaPose = keyof typeof POSE;

const campur = (a: Pose, b: Pose, p: number): Pose => {
  const o = {} as Pose;
  (Object.keys(a) as (keyof Pose)[]).forEach((k) => (o[k] = lerp(a[k], b[k], p)));
  return o;
};

/** Pose pada frame dari daftar kunci {at, pose}; perpindahan pose memakai pegas (sedikit overshoot, berhenti hidup). */
export const poseDi = (frame: number, kunci: { at: number; pose: NamaPose }[]): Pose => {
  let p = POSE[kunci[0].pose];
  for (let i = 1; i < kunci.length; i++) {
    if (frame < kunci[i].at) break;
    const s = spring({ frame: frame - kunci[i].at, fps: KANVAS.fps, config: { damping: 15, stiffness: 120, mass: 0.9 } });
    p = campur(p, POSE[kunci[i].pose], Math.min(s, 1.08));
  }
  return p;
};

/** Siklus jalan ditumpuk di atas pose dasar. fase dalam putaran (0..1 = satu langkah penuh). */
export const jalan = (dasar: Pose, fase: number, kuat = 1): Pose => {
  const a = Math.sin(fase * Math.PI * 2);
  const b = Math.sin(fase * Math.PI * 2 + Math.PI);
  return {
    ...dasar,
    pinggulKi: dasar.pinggulKi + 24 * a * kuat, lututKi: dasar.lututKi + Math.max(0, -a) * 26 * kuat,
    pinggulKa: dasar.pinggulKa + 24 * b * kuat, lututKa: dasar.lututKa + Math.max(0, -b) * 26 * kuat,
    bahuKi: dasar.bahuKi - 18 * a * kuat, bahuKa: dasar.bahuKa - 18 * b * kuat,
  };
};

export type Warna = { baju: string; celana: string; kulit: string; rambut: string; sepatu: string };
export const WARNA_DEFAULT: Warna = { baju: MEREK.biru, celana: MEREK.tinta, kulit: TURUNAN.kulit, rambut: TURUNAN.rambut, sepatu: MEREK.tinta };

const Segmen: React.FC<{ x: number; y: number; rot: number; pjg: number; tebal: number; warna: string; children?: React.ReactNode }> = ({ x, y, rot, pjg, tebal, warna, children }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <rect x={-tebal / 2} y={-tebal / 2} width={tebal} height={pjg + tebal / 2} rx={tebal / 2} fill={warna} />
    <g transform={`translate(0 ${pjg})`}>{children}</g>
  </g>
);

export const Puppet: React.FC<{
  x: number; y: number; tinggi?: number; pose: Pose; frame: number; seed?: number;
  warna?: Partial<Warna>; idle?: boolean; kacamata?: boolean; balik?: boolean; bayangan?: string; bob?: number;
}> = ({ x, y, tinggi = 300, pose, frame, seed = 0, warna, idle = true, kacamata = false, balik = false, bayangan, bob = 0 }) => {
  const w = { ...WARNA_DEFAULT, ...warna };
  const s = tinggi / 300;
  const n = idle ? napas(frame, seed) : 0;
  const n2 = idle ? napas(frame, seed + 3, 3.4) : 0;
  const P = { ...pose, bahuKi: pose.bahuKi + 2.5 * n2, bahuKa: pose.bahuKa - 2.5 * n2, kepala: pose.kepala + 1.5 * n };
  const pinggulY = -128;
  const tebalKaki = 26, tebalLengan = 20;
  return (
    <g transform={`translate(${x} ${y}) scale(${balik ? -s : s} ${s})`}>
      {bayangan ? <ellipse cx={0} cy={2} rx={52} ry={7} fill={bayangan} /> : null}
      <g transform={`translate(0 ${bob - n * 1.2})`}>
        {/* kaki */}
        <Segmen x={-14} y={pinggulY} rot={P.pinggulKi} pjg={64} tebal={tebalKaki} warna={w.celana}>
          <Segmen x={0} y={0} rot={P.lututKi} pjg={58} tebal={tebalKaki - 2} warna={w.celana}>
            <ellipse cx={-6} cy={4} rx={18} ry={9} fill={w.sepatu} />
          </Segmen>
        </Segmen>
        <Segmen x={14} y={pinggulY} rot={P.pinggulKa} pjg={64} tebal={tebalKaki} warna={w.celana}>
          <Segmen x={0} y={0} rot={P.lututKa} pjg={58} tebal={tebalKaki - 2} warna={w.celana}>
            <ellipse cx={6} cy={4} rx={18} ry={9} fill={w.sepatu} />
          </Segmen>
        </Segmen>
        {/* badan: berputar di pinggul */}
        <g transform={`translate(0 ${pinggulY}) rotate(${P.badan}) scale(1 ${1 + 0.012 * n})`}>
          {/* lengan belakang (kiri layar) */}
          <Segmen x={-36} y={-96} rot={P.bahuKi} pjg={50} tebal={tebalLengan} warna={w.baju}>
            <Segmen x={0} y={0} rot={P.sikuKi} pjg={44} tebal={tebalLengan - 2} warna={w.kulit}>
              <circle cx={0} cy={4} r={10} fill={w.kulit} />
            </Segmen>
          </Segmen>
          <path d="M -40 -104 Q -42 -112 -30 -114 L 30 -114 Q 42 -112 40 -104 L 33 -8 Q 32 6 18 6 L -18 6 Q -32 6 -33 -8 Z" fill={w.baju} />
          {/* leher + kepala */}
          <rect x={-7} y={-126} width={14} height={16} fill={w.kulit} />
          <g transform={`translate(0 -126) rotate(${P.kepala}) translate(0 -24)`}>
            <circle cx={0} cy={0} r={25} fill={w.kulit} />
            <path d="M -26 -2 Q -28 -30 0 -30 Q 27 -30 26 -4 Q 14 -18 -4 -14 Q -18 -12 -26 -2 Z" fill={w.rambut} />
            <circle cx={-8 + 6 * P.lirik} cy={2} r={2.8} fill={MEREK.tinta} />
            <circle cx={8 + 6 * P.lirik} cy={2} r={2.8} fill={MEREK.tinta} />
            {kacamata ? (
              <g fill="none" stroke={MEREK.tinta} strokeWidth={2.2}>
                <circle cx={-8 + 6 * P.lirik} cy={2} r={7} />
                <circle cx={8 + 6 * P.lirik} cy={2} r={7} />
              </g>
            ) : null}
          </g>
          {/* lengan depan (kanan layar) */}
          <Segmen x={36} y={-96} rot={P.bahuKa} pjg={50} tebal={tebalLengan} warna={w.baju}>
            <Segmen x={0} y={0} rot={P.sikuKa} pjg={44} tebal={tebalLengan - 2} warna={w.kulit}>
              <circle cx={0} cy={4} r={10} fill={w.kulit} />
            </Segmen>
          </Segmen>
        </g>
      </g>
    </g>
  );
};
