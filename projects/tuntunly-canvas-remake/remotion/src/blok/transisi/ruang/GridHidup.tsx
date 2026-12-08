// GridHidup · latar grid kotak tipis yang hidup (REF-SPEC §1: putih + grid #E7E4DE): garis tergambar dari satu titik asal
// (jeda per garis dari stagger toolkit, bukan i × konstanta) dan/atau bergeser pelan searah `arah` (truck dunia 2D).
// Satu <svg>, garis 1 px tajam (dibulatkan ke piksel). Tanpa warna merek bawaan selain token grid hero.
import React from "react";
import { useVideoConfig } from "remotion";
import { CURVE, move, type CurveName } from "../../../toolkit/gerak/curves";
import { stagger } from "../../../toolkit/gerak/timing";
import { HERO } from "../../../style/shared";
import { useF } from "../../dasar";
import { tandaArah, type Arah, type Titik } from "../waktu";

export type GridHidupProps = {
  /** ukuran sel (px) */
  sel?: number;
  warnaGaris?: string;
  latar?: string;
  /** "gambar" = garis tergambar sekali; "geser" = grid bergeser terus; "keduanya" */
  mode?: "gambar" | "geser" | "keduanya";
  /** frame mulai menggambar */
  mulai?: number;
  /** panjang tarikan satu garis (f) */
  durasiGaris?: number;
  /** jeda antargaris terjauh (f) */
  sebar?: number;
  /** titik asal gambar (px layar); bawaan tengah */
  asal?: Titik;
  /** arah geser dunia (konten bergerak ke arah ini) */
  arah?: Arah;
  /** laju geser px/f */
  laju?: number;
  kurva?: CurveName;
  tebal?: number;
  /** frame garis ditarik pulang ke titik asal (A04: grid memudar ke putih polos tanpa hilang tiba-tiba); kosong = tidak */
  tarikDi?: number;
  durasiTarik?: number;
  /** satu baris aktif menebal berwarna aksen (A02): y layar (px), warna, frame mulai */
  sorot?: { y: number; warna: string; di: number; tebal?: number };
  f?: number;
  style?: React.CSSProperties;
};

export const GridHidup: React.FC<GridHidupProps> = ({
  sel = 60, warnaGaris = HERO.grid, latar = HERO.putih, mode = "keduanya", mulai = 0, durasiGaris = 18, sebar = 16,
  asal, arah = "kiri", laju = 0.6, kurva = "reveal", tebal = 1, tarikDi, durasiTarik = 8, sorot, f: fProp, style,
}) => {
  const f = useF(fProp);
  const { width: W, height: H } = useVideoConfig();
  const O = asal ?? { x: W / 2, y: H / 2 };
  const t = tandaArah(arah);
  const geser = mode !== "gambar" ? Math.max(0, f - mulai) * laju : 0;
  // posisi grid: garis melewati titik asal supaya gambar memancar dari persimpangan
  const ox = (((O.x + t.x * geser) % sel) + sel) % sel, oy = (((O.y + t.y * geser) % sel) + sel) % sel;
  const kol = Math.ceil(W / sel) + 1, bar = Math.ceil(H / sel) + 1;
  const gambar = mode !== "geser";
  // tarik pulang: semua garis memendek ke titik asal bersamaan (leave, makin cepat)
  const sisa = tarikDi === undefined ? 1 : 1 - move(f, tarikDi, durasiTarik, "leave");
  const garis: React.ReactNode[] = [];
  for (let i = 0; i < kol; i++) {
    const x = Math.round(ox + (i - 1) * sel) + 0.5;
    const jeda = stagger(i, kol, { from: Math.round((O.x - ox) / sel) + 1, gap: sebar / Math.max(1, kol / 2), ease: CURVE.reveal });
    const q = (gambar ? move(f, mulai + jeda, durasiGaris, kurva) : 1) * sisa;
    if (q <= 0) continue;
    // tumbuh dari baris asal ke atas dan bawah
    garis.push(<line key={`v${i}`} x1={x} x2={x} y1={O.y - O.y * q} y2={O.y + (H - O.y) * q} />);
  }
  for (let j = 0; j < bar; j++) {
    const y = Math.round(oy + (j - 1) * sel) + 0.5;
    const jeda = stagger(j, bar, { from: Math.round((O.y - oy) / sel) + 1, gap: sebar / Math.max(1, bar / 2), ease: CURVE.reveal });
    const q = (gambar ? move(f, mulai + jeda + 2, durasiGaris, kurva) : 1) * sisa;
    if (q <= 0) continue;
    garis.push(<line key={`h${j}`} y1={y} y2={y} x1={O.x - O.x * q} x2={O.x + (W - O.x) * q} />);
  }
  return (
    <div style={{ position: "absolute", inset: 0, background: latar, ...style }} data-lapis="latar">
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }} aria-hidden>
        <g stroke={warnaGaris} strokeWidth={tebal} shapeRendering="crispEdges">{garis}</g>
        {sorot && f >= sorot.di ? (
          <line x1={O.x - O.x * move(f, sorot.di, 10, "reveal") * sisa} x2={O.x + (W - O.x) * move(f, sorot.di, 10, "reveal") * sisa}
            y1={sorot.y} y2={sorot.y} stroke={sorot.warna} strokeWidth={(sorot.tebal ?? 3) * move(f, sorot.di, 6, "land")} />
        ) : null}
      </svg>
    </div>
  );
};

/** GridGaris (OVERHAUL-v2 §6.7): grid latar tergambar dari pusat, bisa ditarik pulang (`tarikDi`). Bawaan: gambar saja. */
export const GridGaris: React.FC<GridHidupProps> = (p) => <GridHidup mode="gambar" {...p} />;
