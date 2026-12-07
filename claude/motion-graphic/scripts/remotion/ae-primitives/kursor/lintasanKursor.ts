// lintasanKursor.ts — fisika kursor murni (tanpa React/Remotion-render): lintasan Bézier melengkung, overshoot, micro-hesitation,
// click compression. Deterministik per `seed` (tanpa Math.random). Koordinat 0..1 dari lebar/tinggi frame.
//
// Garis waktu satu langkah (frame):
//   mulai ──gerak (Bézier kubik, kurva snappyOut)──▶ tiba ──overshoot (2–3 px, 3 f)──▶ ──ragu 3–5 f──▶ at (tekan)
//   at … at+2: kompresi 1.0→0.88 · at+2 … at+6: lepas 0.88→1.0
// `at` = frame tekan. Respons UI (sorot tombol, panel muncul) sebaiknya dipicu di `at` atau `at+2` (dasar kompresi).
//
// DEFAULT, bukan aturan: angka di KURSOR_BAWAAN dapat diganti per langkah/proyek.
import { acakBerbiji } from "../inti/acak";
import { speedMove, type CurveNameV2 } from "../inti/SpeedGraphEase";

export type Titik = { x: number; y: number };
export type LangkahKursor = {
  /** tujuan, 0..1 dari frame */
  ke: Titik;
  /** frame tekan klik */
  at: number;
  /** frame mulai bergerak; kosong = `jedaSetelahKlik` setelah klik sebelumnya (atau `mulai` untuk langkah pertama) */
  mulai?: number;
  /** panjang ragu (frame); kosong = 3–5 dari seed */
  ragu?: number;
  /** tanpa klik (hanya menunjuk): lewati hesitasi dan kompresi */
  tanpaKlik?: boolean;
};
export type OpsiKursor = {
  seed?: number;
  mulai?: number;
  /** lengkung busur sebagai rasio jarak (0 = lurus) */
  lengkung?: number;
  kurva?: CurveNameV2;
  overshootPx?: number;
  overshootFrames?: number;
  /** skala dasar saat klik */
  tekan?: number;
  tekanFrames?: number;
  lepasFrames?: number;
  jedaSetelahKlik?: number;
  /** durasi gerak minimum (frame) bila `at` terlalu dekat */
  geraKMin?: number;
};

export const KURSOR_BAWAAN = {
  seed: 1, mulai: 0, lengkung: 0.16, kurva: "snappyOut" as CurveNameV2, overshootPx: 2.5, overshootFrames: 3,
  tekan: 0.88, tekanFrames: 2, lepasFrames: 4, jedaSetelahKlik: 8, geraKMin: 4, raguMin: 3, raguMaks: 5,
};

export type FaseKursor = "diam" | "gerak" | "overshoot" | "ragu" | "tekan" | "lepas";
export type PoseKursor = { x: number; y: number; skala: number; fase: FaseKursor; langkah: number; sejakKlik: number | null };

export type JadwalLangkah = {
  indeks: number; dari: Titik; ke: Titik;
  mulai: number; tiba: number; raguMulai: number; at: number; dasar: number; lepasSelesai: number;
  ragu: number; c1: Titik; c2: Titik; arahAkhir: Titik; tanpaKlik: boolean;
  /** true bila gerak dipadatkan karena `at` terlalu dekat */
  terpaksaPendek: boolean;
};

const cfg = (o: OpsiKursor) => ({ ...KURSOR_BAWAAN, ...o });

/** Rencana frame tiap langkah. `dari` = titik awal kursor. W/H dipakai agar lengkung dan overshoot dalam px yang benar. */
export const rencanaKursor = (dari: Titik, langkah: LangkahKursor[], W: number, H: number, o: OpsiKursor = {}): JadwalLangkah[] => {
  const c = cfg(o);
  const rnd = acakBerbiji(c.seed * 40503);
  const hasil: JadwalLangkah[] = [];
  let posisi = dari;
  let bebasSejak = c.mulai;
  langkah.forEach((l, i) => {
    const mulai0 = l.mulai ?? (i === 0 ? c.mulai : bebasSejak);
    const tanpa = !!l.tanpaKlik;
    const ragu = tanpa ? 0 : Math.min(c.raguMaks, Math.max(c.raguMin, Math.round(l.ragu ?? c.raguMin + rnd() * (c.raguMaks - c.raguMin + 0.999))));
    const ovF = tanpa ? 0 : c.overshootFrames;
    let tiba = l.at - ragu - ovF;
    let mulai = mulai0;
    let pendek = false;
    if (tiba - mulai < c.geraKMin) { pendek = true; mulai = tiba - c.geraKMin; }
    // Bézier kubik di ruang px; busur ke sisi acak, tekuk kedua titik kendali searah supaya melengkung (bukan huruf S)
    const p0 = { x: posisi.x * W, y: posisi.y * H }, p3 = { x: l.ke.x * W, y: l.ke.y * H };
    const dx = p3.x - p0.x, dy = p3.y - p0.y, d = Math.hypot(dx, dy) || 1;
    const nx = -dy / d, ny = dx / d;
    const sisi = rnd() < 0.5 ? -1 : 1;
    const mag = d * c.lengkung * (0.8 + 0.4 * rnd()) * sisi;
    const c1 = { x: p0.x + dx / 3 + nx * mag, y: p0.y + dy / 3 + ny * mag };
    const c2 = { x: p0.x + (2 * dx) / 3 + nx * mag * 0.55, y: p0.y + (2 * dy) / 3 + ny * mag * 0.55 };
    const ax = p3.x - c2.x, ay = p3.y - c2.y, al = Math.hypot(ax, ay) || 1;
    const dasar = l.at + c.tekanFrames;
    hasil.push({
      indeks: i, dari: posisi, ke: l.ke, mulai, tiba, raguMulai: tiba + ovF, at: l.at, dasar,
      lepasSelesai: dasar + c.lepasFrames, ragu, c1, c2, arahAkhir: { x: ax / al, y: ay / al }, tanpaKlik: tanpa, terpaksaPendek: pendek,
    });
    // kursor selesai klik 0,5 px di belakang target (rayapan hesitasi); langkah berikutnya mulai dari titik itu: tanpa lompatan
    posisi = tanpa ? l.ke : { x: l.ke.x - (ax / al) * 0.5 / W, y: l.ke.y - (ay / al) * 0.5 / H };
    bebasSejak = l.at + c.jedaSetelahKlik;
  });
  return hasil;
};

const bez3 = (a: number, b: number, c: number, d: number, s: number) => { const u = 1 - s; return u * u * u * a + 3 * u * u * s * b + 3 * u * s * s * c + s * s * s * d; };

/** Amplop overshoot diskret 0..1 (puncak = 1 di salah satu frame bulat). */
const bumpOvershoot = (k: number, n: number) => {
  if (k <= 0 || k >= n) return 0;
  let m = 0; for (let i = 1; i < n; i++) m = Math.max(m, Math.sin((Math.PI * i) / n));
  return Math.sin((Math.PI * k) / n) / m;
};

/** Pose kursor pada `frame` (bisa pecahan). Koordinat 0..1. */
export const poseKursor = (frame: number, dari: Titik, jadwal: JadwalLangkah[], W: number, H: number, o: OpsiKursor = {}): PoseKursor => {
  const c = cfg(o);
  let ps: Titik = dari;
  let sejak: number | null = null;
  if (!jadwal.length || frame < jadwal[0].mulai) return { x: dari.x, y: dari.y, skala: 1, fase: "diam", langkah: -1, sejakKlik: null };
  // langkah aktif = terakhir yang mulainya <= frame
  let j = 0;
  for (let i = 0; i < jadwal.length; i++) if (frame >= jadwal[i].mulai) j = i;
  const s = jadwal[j];
  const p0 = { x: s.dari.x * W, y: s.dari.y * H }, p3 = { x: s.ke.x * W, y: s.ke.y * H };
  let px = p3.x, py = p3.y, skala = 1, fase: FaseKursor = "diam";
  if (frame < s.tiba) {
    const e = speedMove(frame, s.mulai, s.tiba - s.mulai, c.kurva);
    px = bez3(p0.x, s.c1.x, s.c2.x, p3.x, e); py = bez3(p0.y, s.c1.y, s.c2.y, p3.y, e);
    fase = "gerak";
  } else if (!s.tanpaKlik && frame < s.raguMulai) {
    const k = frame - s.tiba, b = bumpOvershoot(k, c.overshootFrames) * c.overshootPx;
    px += s.arahAkhir.x * b; py += s.arahAkhir.y * b; fase = "overshoot";
  } else if (!s.tanpaKlik && frame < s.at) {
    const q = (frame - s.raguMulai) / Math.max(1, s.ragu); // hesitasi: merayap balik 0,5 px, hampir diam
    px -= s.arahAkhir.x * 0.5 * q; py -= s.arahAkhir.y * 0.5 * q; fase = "ragu";
  } else if (!s.tanpaKlik && frame < s.dasar) {
    px -= s.arahAkhir.x * 0.5; py -= s.arahAkhir.y * 0.5;
    skala = 1 - (1 - c.tekan) * speedMove(frame, s.at, c.tekanFrames, "snappyOut"); fase = "tekan"; sejak = frame - s.at;
  } else if (!s.tanpaKlik && frame < s.lepasSelesai) {
    px -= s.arahAkhir.x * 0.5; py -= s.arahAkhir.y * 0.5;
    skala = c.tekan + (1 - c.tekan) * speedMove(frame, s.dasar, c.lepasFrames, "snappyOut"); fase = "lepas"; sejak = frame - s.at;
  } else if (!s.tanpaKlik) {
    px -= s.arahAkhir.x * 0.5; py -= s.arahAkhir.y * 0.5; sejak = frame - s.at;
  }
  ps = { x: px / W, y: py / H };
  return { x: ps.x, y: ps.y, skala, fase, langkah: j, sejakKlik: sejak };
};
