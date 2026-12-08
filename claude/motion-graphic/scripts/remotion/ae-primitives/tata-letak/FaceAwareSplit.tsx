// FaceAwareSplit.tsx — split pembicara | panel konten dengan lebar panel dari KOTAK WAJAH (faceAware.ts), bukan piksel tetap.
// Memperbaiki Kasus B bug 1: (a) split 0–760 hardcoded, (b) wajah sesak karena zoom 1,6–1,76, (c) huruf pertama judul
// terpotong karena judul masuk di dalam wipe 11 frame.
//
// - Lebar panel + zoom: `hitungFaceAware`; zoom dibatasi `zoomMaks` (bawaan 1,25). Hasil `lolos:false` -> `onPeringatan`
//   dan catatan di layar-dev TIDAK ditampilkan ke penonton; pilih FloatingCard / FullStageCutaway.
// - Panel kanan: overflow hidden, padding aman dari `tema.ruangAman`, z-index jelas (latar 0, pembicara 1, panel 2).
// - Wipe hanya di dalam panel kanan (tidak pernah melewati wajah). Isi panel baru dipasang setelah wipe masuk selesai
//   (`<Sequence from={wipeMasuk}>`) lalu fade pendek, sehingga tidak ada huruf yang terpotong oleh clip.
// - `batasKlipDasar` (frame lokal): wipe keluar selesai paling lambat di batas itu (rapatkanKeluar).
// Warna dan huruf hanya dari `tema`.
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, useCurrentFrame, useVideoConfig } from "remotion";
import { move } from "../../curves";
import { hitungFaceAware, type HasilFaceAware, type KotakWajah, type OpsiFaceAware } from "./faceAware";
import { rapatkanKeluar } from "./rentangFrame";
import type { TokenTata } from "./token";

export type FaceAwareSplitProps = {
  tema: TokenTata;
  /** sumber pembicara: video (mp4/webm/mov) atau gambar */
  src: string;
  sumberLebar: number;
  sumberTinggi: number;
  /** kotak wajah 0..1 terhadap frame sumber (kepala termasuk telinga) */
  wajah: KotakWajah;
  /** detik awal video sumber (hanya video) */
  mulaiDetik?: number;
  /** isi panel kanan */
  children: React.ReactNode;
  /** latar penuh di bawah panel (mis. talking-head penuh); kosong = tema.surfaceAlt */
  latar?: React.ReactNode;
  /** panjang lapisan (frame); bawaan durationInFrames komposisi */
  durasi?: number;
  /** wipe masuk / keluar (frame) */
  wipeMasuk?: number;
  wipeKeluar?: number;
  /** frame lokal batas klip dasar: wipe keluar selesai paling lambat di sini */
  batasKlipDasar?: number;
  /** fade isi setelah wipe masuk selesai (frame) */
  fadeIsi?: number;
  /** arah wipe panel */
  arah?: "dari-kanan" | "dari-kiri";
  /** opsi hitung (rasio/zoom/napas); lebar/tinggi frame diisi otomatis */
  opsi?: Partial<Omit<OpsiFaceAware, "lebarFrame" | "tinggiFrame" | "sumberLebar" | "sumberTinggi" | "wajah">>;
  onPeringatan?: (hasil: HasilFaceAware) => void;
  /** bungkus media pembicara, mis. <GradeFootage> untuk koreksi footage gelap */
  bungkusPembicara?: (media: React.ReactNode) => React.ReactNode;
  /** pemisah di batas pembicara | panel: "bayangan" = panel terangkat di atas pembicara; bawaan tanpa pemisah */
  tepi?: "bayangan" | "tidak";
};

const LAYAR_VIDEO = /\.(mp4|webm|mov|m4v)(\?|$)/i;

export const FaceAwareSplit: React.FC<FaceAwareSplitProps> = ({
  tema, src, sumberLebar, sumberTinggi, wajah, mulaiDetik = 0, children, latar, durasi,
  wipeMasuk = 11, wipeKeluar = 11, batasKlipDasar, fadeIsi = 8, arah = "dari-kanan", opsi, onPeringatan, bungkusPembicara, tepi = "tidak",
}) => {
  const frame = useCurrentFrame();
  const cfg = useVideoConfig();
  const total = durasi ?? cfg.durationInFrames;
  const W = cfg.width, H = cfg.height;
  const hasil = React.useMemo(
    () => hitungFaceAware({ lebarFrame: W, tinggiFrame: H, sumberLebar, sumberTinggi, wajah, ...opsi }),
    [W, H, sumberLebar, sumberTinggi, wajah, opsi],
  );
  React.useEffect(() => { if (!hasil.lolos) onPeringatan?.(hasil); }, [hasil, onPeringatan]);

  const keluar = rapatkanKeluar(total, wipeKeluar, batasKlipDasar);
  const pMasuk = move(frame, 0, wipeMasuk, "reveal");
  const pKeluar = move(frame, keluar.mulai, Math.max(1, keluar.selesai - keluar.mulai), "leave");
  const tampil = pMasuk * (1 - pKeluar); // 0..1 lebar terbuka panel
  const sisa = (1 - tampil) * 100;
  const clip = arah === "dari-kanan" ? `inset(0 0 0 ${sisa}%)` : `inset(0 ${sisa}% 0 0)`;

  const lebarKanan = W - hasil.lebarPanel;
  const padX = Math.round(tema.ruangAman.x * W), padY = Math.round(tema.ruangAman.y * H);
  const isiMulai = wipeMasuk;
  const fadeMasuk = move(frame, isiMulai, fadeIsi, "land");
  const fadeKeluar = 1 - move(frame, keluar.mulai, Math.max(1, Math.round((keluar.selesai - keluar.mulai) * 0.4)), "leave");
  const media = LAYAR_VIDEO.test(src)
    ? <OffthreadVideo src={src} startFrom={Math.round(mulaiDetik * cfg.fps)} muted style={{ width: hasil.lebarMedia, height: hasil.tinggiMedia, position: "absolute", left: hasil.kiri, top: hasil.atas }} />
    : <Img src={src} style={{ width: hasil.lebarMedia, height: hasil.tinggiMedia, position: "absolute", left: hasil.kiri, top: hasil.atas }} />;

  return (
    <AbsoluteFill style={{ background: tema.surfaceAlt, fontFamily: tema.tipografi.body }}>
      <AbsoluteFill style={{ zIndex: 0 }}>{latar}</AbsoluteFill>
      <div style={{ position: "absolute", left: 0, top: 0, width: hasil.lebarPanel, height: H, overflow: "hidden", zIndex: 1 }}>
        {bungkusPembicara ? bungkusPembicara(media) : media}
        {tepi === "bayangan" ? (
          <div style={{ position: "absolute", top: 0, right: 0, width: Math.round(W * 0.03), height: H, opacity: tampil, background: "linear-gradient(to left, rgba(0, 0, 0, 0.28), rgba(0, 0, 0, 0))" }} />
        ) : null}
      </div>
      <div style={{ position: "absolute", left: hasil.lebarPanel, top: 0, width: lebarKanan, height: H, overflow: "hidden", zIndex: 2, clipPath: clip, background: tema.surface }}>
        <div style={{ position: "absolute", inset: 0, boxSizing: "border-box", padding: `${padY}px ${padX}px`, overflow: "hidden", opacity: fadeMasuk * fadeKeluar, color: tema.ink }}>
          <Sequence from={isiMulai} layout="none">{children}</Sequence>
        </div>
      </div>
    </AbsoluteFill>
  );
};
