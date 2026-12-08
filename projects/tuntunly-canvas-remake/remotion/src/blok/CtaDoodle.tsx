// CtaDoodle · teks CTA di kertas hangat (D15, qc/ref/cta/ref-cta-teks-doodle.png): baris pendek bertangga zig-zag kiri-kanan,
// sans tebal gelap, doodle garis tangan tipis yang tergambar (lingkaran mengelilingi satu kata, coretan zig-zag, panah tipis),
// dan bentuk kecil berwarna (bunga / bintang) yang menyela kata dengan pop. Waktu tiap kata dan doodle dari pemanggil (jangkar VO).
import React from "react";
import { useVideoConfig } from "remotion";
import { move, react } from "../toolkit/gerak/curves";
import { pop, useF } from "./dasar";

export const WARNA_CTA = { kertas: "#F9F7F3", tinta: "#141414", violet: "#7B5CE1", hijau: "#7EBB3C", oranye: "#E85D2A" } as const;

export type ItemCta =
  /** kata; `lingkar` = frame mulai lingkaran doodle tergambar; `panah` = frame mulai panah tipis ke bawah dari kata ini */
  /** `huruf` (opsional) = mode per huruf: tiap huruf masuk sendiri (jeda react) dan memantul satu per satu di tiap frame
   *  daftar ini; tanpa `huruf` = perilaku lama (satu kata) */
  | { k: "kata"; teks: string; at: number; lingkar?: number; panah?: number; huruf?: number[] }
  /** bentuk kecil berwarna yang menyela kata (pop + putar kecil) */
  /** `ulang` = frame pop ulang mengikuti beat (membesar 1,3× + putar 90°) */
  /** `putar` (opsional) = rotasi kontinu (derajat per detik, mis. 90 = 360°/4 dtk) di atas putar ulang; bawaan 0 */
  | { k: "bunga" | "bintang"; warna: string; at: number; ulang?: number[]; putar?: number }
  /** coretan zig-zag garis tangan yang tergambar dari kiri */
  | { k: "zigzag"; at: number };

/** `garis` = frame mulai garis bawah tangan tergambar di bawah seluruh baris */
export type BarisCta = { geser: number; isi: ItemCta[]; garis?: number };

export type CtaDoodleProps = {
  baris: BarisCta[];
  /** px @1080 */
  ukuran?: number;
  /** frame blok keluar (naik + hilang 6 f, kurva leave) */
  keluar?: number;
  /** geser vertikal blok (px; negatif = naik, memberi ruang panah di bawah) */
  naikBlok?: number;
  /** frame dorongan kecil panah (stab final) */
  sentak?: number;
  /** 0..1: baris merenggang (parallax antar baris saat kamera push), dihitung pemanggil */
  sebar?: number;
  f?: number;
};

const GARIS = 3.2; // tebal doodle (px, tidak ikut skala)

type Titik = [number, number];

/** lingkaran tangan: sedikit lebih dari satu putaran, miring, radius bertambah pelan (tidak tertutup rapi) */
const LINGKAR: Titik[] = Array.from({ length: 97 }, (_, i) => {
  const u = i / 96;
  const t = u * Math.PI * 2 * 1.12 + Math.PI * 0.92;
  const r = 1 + 0.06 * u;
  return [50 + 49 * r * Math.cos(t), 50 + 44 * r * Math.sin(t) - 3 * Math.cos(t)];
});
/** coretan zig-zag lalu ekor panjang (seperti referensi) */
const ZIGZAG: Titik[] = [[0, 34], [16, 10], [19, 34], [36, 10], [39, 34], [56, 10], [59, 34], [76, 10], [79, 30], [300, 6]];
/** batang panah sedikit bergelombang (kurva tangan) + kepala */
const BATANG: Titik[] = Array.from({ length: 25 }, (_, i) => {
  const u = i / 24;
  return [3 * Math.sin(u * Math.PI * 1.6), u * 120];
});
/** garis bawah tangan: sedikit naik ke kanan, ujung melengkung balik */
const GARIS_BAWAH: Titik[] = [[0, 14], [80, 11], [160, 9], [240, 7], [292, 5], [270, 12], [230, 16]];
const KEPALA: Titik[] = [[-16, 98], [1, 121], [17, 97]];

/** potong polyline pada proporsi panjang p (0..1): goresan tergambar tanpa dash (aman untuk non-scaling-stroke) */
const potong = (pts: Titik[], p: number) => {
  if (p <= 0) return "";
  const seg = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]));
  let sisa = Math.min(1, p) * seg.reduce((a, b) => a + b, 0);
  const out: Titik[] = [pts[0]];
  for (let i = 0; i < seg.length && sisa > 0; i++) {
    const k = Math.min(1, sisa / seg[i]);
    out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k]);
    sisa -= seg[i];
  }
  return out.map((q, i) => `${i ? "L" : "M"}${q[0].toFixed(2)},${q[1].toFixed(2)}`).join(" ");
};

/** goresan garis tangan tergambar sampai proporsi p */
const Gores: React.FC<{ pts: Titik[]; p: number; viewBox: string; style: React.CSSProperties }> = ({ pts, p, viewBox, style }) => (
  <svg viewBox={viewBox} preserveAspectRatio="none" style={{ position: "absolute", overflow: "visible", pointerEvents: "none", ...style }}>
    <path d={potong(pts, p)} fill="none" stroke={WARNA_CTA.tinta} strokeWidth={GARIS} strokeLinecap="round" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
  </svg>
);

const Bentuk: React.FC<{ jenis: "bunga" | "bintang"; warna: string; s: number }> = ({ jenis, warna, s }) => {
  if (jenis === "bunga") {
    return (
      <svg viewBox="-50 -50 100 100" width={s} height={s} style={{ display: "block" }}>
        {Array.from({ length: 8 }, (_, i) => {
          const a = (i / 8) * Math.PI * 2;
          return <circle key={i} cx={30 * Math.cos(a)} cy={30 * Math.sin(a)} r={17} fill={warna} />;
        })}
        <circle r={26} fill={warna} />
      </svg>
    );
  }
  const pts = Array.from({ length: 16 }, (_, i) => {
    const a = (i / 16) * Math.PI * 2 - Math.PI / 2;
    const r = i % 2 ? 26 : 48;
    return `${(r * Math.cos(a)).toFixed(1)},${(r * Math.sin(a)).toFixed(1)}`;
  }).join(" ");
  return (
    <svg viewBox="-50 -50 100 100" width={s} height={s} style={{ display: "block" }}>
      <polygon points={pts} fill={warna} strokeLinejoin="round" />
    </svg>
  );
};

export const CtaDoodle: React.FC<CtaDoodleProps> = ({ baris, ukuran = 112, keluar, naikBlok = 0, sentak, sebar = 0, f: fProp }) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const kel = keluar === undefined ? 0 : move(f, keluar, 6, "leave");
  // stab final: panah menyentak turun sekali lalu kembali (10 f)
  const dorong = sentak === undefined || f < sentak ? 0 : Math.sin(Math.min(1, (f - sentak) / 10) * Math.PI);

  const item = (it: ItemCta, i: number) => {
    if (it.k === "kata") {
      // T19: 4 f, skala 0,85 → 1 + naik dari bawah garis dasar
      const p = move(f, it.at, 4, "reveal");
      const lp = it.lingkar === undefined ? 0 : move(f, it.lingkar, 14, "land");
      const pp = it.panah === undefined ? 0 : move(f, it.panah, 12, "land");
      const kepala = it.panah === undefined ? 0 : move(f, it.panah + 9, 5, "land");
      return (
        <span
          key={i}
          style={{
            position: "relative",
            display: "inline-block",
            opacity: f >= it.at ? 1 : 0,
            transform: `translateY(${(1 - p) * ukuran * 0.36}px) scale(${0.85 + 0.15 * p})`,
            transformOrigin: "50% 80%",
          }}
        >
          {it.huruf === undefined
            ? it.teks
            : Array.from(it.teks).map((h, j) => {
                // per huruf: masuk T19 sendiri (jeda react), lalu memantul berurutan di tiap ketukan `huruf`
                const a0 = it.at + react(j, fps, 0.7);
                const ph = move(f, a0, 5, "land");
                let lompat = 0;
                for (const u of it.huruf ?? []) {
                  const a = u + react(j, fps, 0.7);
                  if (f >= a && f < a + 12) lompat = Math.max(lompat, move(f, a, 3, "land") - move(f, a + 3, 8, "heavy"));
                }
                return (
                  <span key={j} style={{ display: "inline-block", opacity: f >= a0 ? 1 : 0, transform: `translateY(${((1 - ph) * 0.5 - 0.22 * lompat) * ukuran}px) scale(${(0.7 + 0.3 * ph) * (1 + 0.08 * lompat)}) rotate(${(j % 2 ? 1 : -1) * 6 * lompat}deg)`, transformOrigin: "50% 90%" }}>
                    {h}
                  </span>
                );
              })}
          {it.lingkar !== undefined && f >= it.lingkar && (
            <Gores pts={LINGKAR} p={lp} viewBox="0 0 100 100" style={{ left: "-13%", top: "-14%", width: "126%", height: "128%" }} />
          )}
          {it.panah !== undefined && f >= it.panah && (
            <span style={{ position: "absolute", left: "50%", top: "100%", width: 0, height: 0, transform: `translateY(${dorong * ukuran * 0.16}px)` }}>
              <Gores pts={BATANG} p={pp} viewBox="-20 0 40 130" style={{ left: -0.18 * ukuran, top: 0.08 * ukuran, width: 0.36 * ukuran, height: 1.2 * ukuran }} />
              <Gores pts={KEPALA} p={kepala} viewBox="-20 0 40 130" style={{ left: -0.18 * ukuran, top: 0.08 * ukuran, width: 0.36 * ukuran, height: 1.2 * ukuran }} />
            </span>
          )}
        </span>
      );
    }
    if (it.k === "zigzag") {
      const p = move(f, it.at, 14, "land");
      const w = 2.6 * ukuran;
      return (
        <span key={i} style={{ position: "relative", display: "inline-block", width: w, height: 0.5 * ukuran, verticalAlign: "middle" }}>
          {f >= it.at && (
            <Gores
              pts={ZIGZAG}
              p={p}
              viewBox="0 0 300 40"
              style={{ left: 0, top: 0, width: "100%", height: "100%" }}
            />
          )}
        </span>
      );
    }
    const ulang = (it.ulang ?? []).filter((u) => f >= u);
    const u = ulang.length ? ulang[ulang.length - 1] : undefined;
    // pop ulang: 1 → 1,3 → 1 (naik land, turun heavy) di atas pop masuk
    const s = Math.max(0, pop(f, it.at, 10, 1.18)) * (u === undefined ? 1 : 1 + 0.3 * (move(f, u, 4, "land") - move(f, u + 4, 8, "heavy")));
    const rot = -40 * (1 - move(f, it.at, 12, "land")) + 90 * ulang.length - 90 * (u === undefined ? 0 : 1 - move(f, u, 12, "land")) + ((it.putar ?? 0) * Math.max(0, f - it.at)) / fps;
    return (
      <span
        key={i}
        style={{ display: "inline-block", verticalAlign: "middle", transform: `scale(${s}) rotate(${rot}deg)`, opacity: f >= it.at ? 1 : 0 }}
      >
        <Bentuk jenis={it.k} warna={it.warna} s={0.52 * ukuran} />
      </span>
    );
  };

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        transform: `translateY(${naikBlok - kel * ukuran * 0.5}px)`,
        opacity: 1 - kel,
      }}
    >
      {baris.map((b, i) => {
        const m = (baris.length - 1) / 2;
        const gp = b.garis === undefined ? 0 : move(f, b.garis, 12, "land");
        return (
        <div
          key={i}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 0.26 * ukuran,
            position: "relative",
            transform: `translateX(${b.geser + (i % 2 ? 1 : -1) * 34 * sebar}px) translateY(${(i - m) * 10 * sebar}px)`,
            fontFamily: "'Geist', 'Inter', sans-serif",
            fontWeight: 700,
            fontSize: ukuran,
            lineHeight: 1.08,
            letterSpacing: "-0.02em",
            color: WARNA_CTA.tinta,
            whiteSpace: "nowrap",
          }}
        >
          {b.isi.map(item)}
          {b.garis !== undefined && f >= b.garis && (
            <Gores pts={GARIS_BAWAH} p={gp} viewBox="0 0 300 20" style={{ left: "-2%", bottom: -0.06 * ukuran, width: "104%", height: 0.2 * ukuran }} />
          )}
        </div>
        );
      })}
    </div>
  );
};
