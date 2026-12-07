// SequenceSwap.tsx — ganti satu blok dengan blok lain di AREA YANG SAMA tanpa tabrakan: A keluar penuh (opacity 0, lalu
// UNMOUNT) baru B masuk. Memperbaiki Kasus B bug 2 (badge "Benar" muncul di atas blok "salah" yang masih keluar).
//
// `tahap[i].dari` = frame saat tahap i mulai menggantikan tahap sebelumnya (tahap pertama: frame mulai tampil). Untuk tahap i>0:
//   keluar A (tahap i-1) : [dari_i, dari_i + keluar]
//   jeda                 : `jeda` frame (bawaan 0)
//   masuk B (tahap i)    : [dari_i + keluar + jeda, + masuk]
// `tumpang` > 0 hanya diizinkan bila `areaTerpisah` true (A dan B menempati area layar berbeda); selain itu dipaksa 0.
// Tiap tahap dibungkus Sequence sehingga useCurrentFrame() di dalamnya mulai dari 0 saat tahap masuk.
import React from "react";
import { AbsoluteFill, Sequence, useCurrentFrame } from "remotion";
import { move } from "../../curves";
import type { JadwalLapisan, Rentang } from "./rentangFrame";

export type TahapSwap = {
  kunci: string;
  /** frame (lokal) ketika tahap ini mulai menggantikan tahap sebelumnya; tahap pertama = frame mulai tampil */
  dari: number;
  node: React.ReactNode;
};

export type SequenceSwapProps = {
  tahap: TahapSwap[];
  keluar?: number;
  masuk?: number;
  jeda?: number;
  /** izinkan tumpang tindih (hanya masuk akal bila A dan B beda area layar) */
  areaTerpisah?: boolean;
  tumpang?: number;
  /** tahap pertama ikut animasi masuk */
  masukPertama?: boolean;
  style?: React.CSSProperties;
};

/** Hitung jendela tampil tiap tahap (frame lokal). Dipakai komponen dan validasi. */
export const hitungJadwalSwap = (p: Pick<SequenceSwapProps, "tahap" | "keluar" | "masuk" | "jeda" | "areaTerpisah" | "tumpang" | "masukPertama">) => {
  const keluar = p.keluar ?? 8, masuk = p.masuk ?? 10, jeda = p.jeda ?? 0;
  const tumpang = p.areaTerpisah ? Math.max(0, p.tumpang ?? 0) : 0;
  const n = p.tahap.length;
  return p.tahap.map((t, i) => {
    const mulaiMasuk = i === 0 ? t.dari : t.dari + keluar + jeda - tumpang;
    const masukR: Rentang = { mulai: mulaiMasuk, selesai: mulaiMasuk + (i === 0 && !p.masukPertama ? 0 : masuk) };
    const keluarR: Rentang | null = i < n - 1 ? { mulai: p.tahap[i + 1].dari, selesai: p.tahap[i + 1].dari + keluar } : null;
    return { kunci: t.kunci, masuk: masukR, keluar: keluarR, tampil: { mulai: masukR.mulai, selesai: keluarR ? keluarR.selesai : Infinity } as Rentang };
  });
};

/** Jadwal dalam bentuk validasiJadwal (satu area). */
export const jadwalUntukValidasi = (p: SequenceSwapProps, area = "swap"): JadwalLapisan[] =>
  hitungJadwalSwap(p).map((j) => ({ id: j.kunci, area, tampil: j.tampil }));

export const SequenceSwap: React.FC<SequenceSwapProps> = (props) => {
  const frame = useCurrentFrame();
  const jadwal = hitungJadwalSwap(props);
  return (
    <AbsoluteFill style={props.style}>
      {props.tahap.map((t, i) => {
        const j = jadwal[i];
        if (frame < j.masuk.mulai) return null;
        if (j.keluar && frame >= j.keluar.selesai) return null; // unmount penuh setelah keluar selesai
        const lebarMasuk = Math.max(0, j.masuk.selesai - j.masuk.mulai);
        const pm = lebarMasuk === 0 ? 1 : move(frame, j.masuk.mulai, lebarMasuk, "land");
        const pk = j.keluar ? move(frame, j.keluar.mulai, Math.max(1, j.keluar.selesai - j.keluar.mulai), "leave") : 0;
        const dari = j.masuk.mulai;
        const sampai = j.keluar ? j.keluar.selesai : Infinity;
        return (
          <Sequence key={t.kunci} from={dari} durationInFrames={Number.isFinite(sampai) ? sampai - dari : undefined} layout="none">
            <AbsoluteFill style={{ opacity: pm * (1 - pk), transform: `translateY(${(1 - pm) * 14 - pk * 10}px)` }}>{t.node}</AbsoluteFill>
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

/** Dua tahap: A lalu B pada frame `at`. */
export const Swap: React.FC<Omit<SequenceSwapProps, "tahap"> & { a: React.ReactNode; b: React.ReactNode; at: number }> = ({ a, b, at, ...r }) => (
  <SequenceSwap {...r} tahap={[{ kunci: "a", dari: 0, node: a }, { kunci: "b", dari: at, node: b }]} />
);
