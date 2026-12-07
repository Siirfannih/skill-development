// FloatingCard.tsx — kartu mengambang di atas talking-head PENUH: wajah tidak pernah dipotong atau dipersempit.
// Alternatif split (Kasus B bug 1). Bila `wajah` diberikan, kartu ditaruh di sisi yang lebih lapang dan lebarnya dibatasi
// ruang bebas di samping kotak wajah (kartu tidak pernah menutup wajah); ruang < `lebarMin` -> onPeringatan.
// Tanpa clip-wipe: kartu masuk dengan geser + fade + skala kecil, isi ikut kartu (tidak ada huruf terpotong).
// Gerak halus berkelanjutan (`melayang`) mencegah kartu terasa beku. Warna/huruf hanya dari `tema`.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { move } from "../../curves";
import type { KotakWajah } from "./faceAware";
import { rapatkanKeluar } from "./rentangFrame";
import type { TokenTata } from "./token";

export type FloatingCardProps = {
  tema: TokenTata;
  /** talking-head / footage penuh di belakang kartu */
  latar: React.ReactNode;
  children: React.ReactNode;
  sisi?: "auto" | "kiri" | "kanan";
  /** untuk sisi "auto": kartu menjauhi pusat wajah */
  wajah?: KotakWajah;
  /** lebar kartu sebagai rasio lebar frame */
  lebar?: number;
  /** lebar kartu minimal yang masih layak (rasio lebar frame); di bawahnya `onPeringatan` dipanggil */
  lebarMin?: number;
  /** jarak kartu ke wajah (rasio lebar frame) */
  jarakWajah?: number;
  onPeringatan?: (pesan: string) => void;
  /** tinggi kartu sebagai rasio tinggi frame; kosong = menyesuaikan isi (maks area aman) */
  tinggi?: number;
  durasi?: number;
  masuk?: number;
  keluar?: number;
  batasKlipDasar?: number;
  /** amplitudo melayang (px); 0 = diam */
  melayang?: number;
};

export const FloatingCard: React.FC<FloatingCardProps> = ({
  tema, latar, children, sisi = "auto", wajah, lebar = 0.4, lebarMin = 0.22, jarakWajah = 0.03, onPeringatan, tinggi, durasi, masuk = 12, keluar = 8, batasKlipDasar, melayang = 5,
}) => {
  const frame = useCurrentFrame();
  const cfg = useVideoConfig();
  const total = durasi ?? cfg.durationInFrames;
  const W = cfg.width, H = cfg.height;
  const mx = Math.round(tema.ruangAman.x * W), my = Math.round(tema.ruangAman.y * H);
  // ruang bebas di kiri/kanan wajah (px) setelah margin aman dan jarak ke wajah
  const bebasKiri = wajah ? wajah.x0 * W - mx - jarakWajah * W : Infinity;
  const bebasKanan = wajah ? (1 - wajah.x1) * W - mx - jarakWajah * W : Infinity;
  const kanan = sisi === "kanan" || (sisi === "auto" && (wajah ? bebasKanan >= bebasKiri : true));
  const bebas = kanan ? bebasKanan : bebasKiri;
  const lebarPx = Math.round(Math.max(0, Math.min(lebar * W, bebas)));
  React.useEffect(() => {
    if (lebarPx < lebarMin * W) onPeringatan?.(`ruang di samping wajah ${lebarPx}px < lebarMin ${Math.round(lebarMin * W)}px: pakai FullStageCutaway`);
  }, [lebarPx, lebarMin, W, onPeringatan]);
  const k = rapatkanKeluar(total, keluar, batasKlipDasar);
  const pm = move(frame, 0, masuk, "land");
  const pk = move(frame, k.mulai, Math.max(1, k.selesai - k.mulai), "leave");
  const hadir = pm * (1 - pk);
  const arahGeser = kanan ? 1 : -1;
  const goyang = melayang * Math.sin((frame / cfg.fps) * 1.3);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ zIndex: 0 }}>{latar}</AbsoluteFill>
      <div
        style={{
          position: "absolute", zIndex: 2, boxSizing: "border-box", overflow: "hidden",
          [kanan ? "right" : "left"]: mx, top: my, ...(tinggi ? { height: Math.round(tinggi * H) } : { maxHeight: H - 2 * my }),
          width: lebarPx, padding: Math.round(tema.ruangAman.x * W * 0.6),
          background: tema.surface, color: tema.ink, fontFamily: tema.tipografi.body,
          border: `1px solid ${tema.line}`, borderRadius: tema.radius.kartu, boxShadow: tema.bayangan.kartu,
          opacity: hadir, transform: `translate(${(1 - hadir) * 40 * arahGeser}px, ${goyang}px) scale(${0.97 + 0.03 * hadir})`,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
