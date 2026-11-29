// kamera.ts — ep01 v4 (D-030; putaran 1: dorong pantai1 1,3->1,16 dan pantai2 1,5->1,35 supaya penjual tidak tinggal tangan di tepi, papan Hotelling tidak terpotong): satu jalur kamera PCHIP per adegan (detik). Gerak per beat satu arah; balik arah hanya setelah
// tahan (dua waypoint bernilai sama) dan bermotif cerita. Tabel beat -> gerak: STORYBOARD.md §Kamera v4.
// Pantai/pembuka: jangkar layar (540, 600) = tepat di bawah pita teks; pada s = 1, x = 540, y = 600 => bingkai lebar v3.
import { jalur, KAM_DIAM, type Kam, type Titik } from "../../../kit/Kamera";
import { whiteboardSlot } from "../../../kit/vox";

export const BOARD = { x: 450, y: 1120, size: 800, tall: 440 };
const sl = whiteboardSlot(BOARD);
const TEMU = { x: sl.at(0.5, 0).x, y: sl.at(0, 0.3).y };

const P = (t: number, s: number, x = 540, y = 600): Titik => ({ t, s, x, y });

export const TITIK: Record<string, { titik: Titik[]; ax: number; ay: number; kTeks?: number }> = {
  // 0-4,5: dorong pelan ke gerobak A yang merakit diri -> tahan -> tarik mundur (reveal) saat B didorong masuk -> drift
  pembuka: { ax: 540, ay: 600, titik: [P(0, 1.2, 330), P(2.35, 1.25, 330), P(2.75, 1.25, 330), P(3.6, 1, 540), P(3.9, 1, 540), P(4.6, 1.025, 540)] },
  // tipografi hero: kamera = teks (kTeks 1), dorong mikro
  kokbisa: { ax: 540, ay: 900, kTeks: 1, titik: [{ t: 4.5, s: 1, x: 540, y: 900 }, { t: 6.2, s: 1.07, x: 540, y: 900 }] },
  // kolaps ke penggaris (tahan selama kolaps) -> tarik mundur saat pembeli merenggang -> tahan -> drift -> dorong ke dua gerobak
  pantai1: { ax: 540, ay: 600, titik: [P(6.18, 1.12), P(6.75, 1.12), P(8.9, 1), P(9.6, 1), P(13.45, 1.03), P(14.6, 1.16), P(15.75, 1.19)] },
  // close-up: tahan selama iris -> dorong ke kepala (mikir, loh, tunjuk) -> tahan -> ikut gerobak yang digeser
  mikir: { ax: 540, ay: 960, titik: [{ t: 15.72, s: 1, x: 540, y: 960 }, { t: 16.25, s: 1, x: 540, y: 960 }, { t: 17.9, s: 1.1, x: 480, y: 900 }, { t: 18.3, s: 1.1, x: 480, y: 900 }, { t: 19.3, s: 1.12, x: 540, y: 900 }] },
  // lebar (tahan selama kolaps) -> drift -> dorong ke tengah "plus sebagian orang" -> pan ke B "ikut geser" -> tahan ->
  // tarik mundur "Terus, terus" -> drift -> dorong ke dua gerobak "ketemu di tengah. Nempel."
  pantai2: { ax: 540, ay: 600, titik: [P(19.28, 1), P(19.85, 1), P(21.25, 1.03), P(22.2, 1.35, 540, 680), P(22.8, 1.35, 540, 680), P(23.8, 1.4, 650, 680),
    P(24.8, 1.42, 655, 680), P(25.25, 1.42, 655, 680), P(26.1, 1, 540, 600), P(26.5, 1, 540, 600), P(28.0, 1.03, 540, 610), P(29.6, 1.6, 540, 720), P(30.4, 1.64, 540, 720)] },
  // lebar (B mundur ke ujung butuh pantai penuh) -> drift -> dorong ke titik tengah saat B kembali menempel
  pantai3: { ax: 540, ay: 600, titik: [P(30.28, 1), P(30.8, 1), P(33.85, 1.03), P(34.95, 1.6, 540, 720), P(35.75, 1.64, 540, 720)] },
  // tahan selama iris -> drift -> dorong ke titik temu di papan saat garis digambar
  hotelling: { ax: 540, ay: 960, titik: [{ t: 35.72, s: 1, x: 540, y: 960 }, { t: 36.3, s: 1, x: 540, y: 960 }, { t: 37.7, s: 1.03, x: 538, y: 960 }, { t: 38.9, s: 1.1, x: 522, y: TEMU.y }, { t: 40.1, s: 1.12, x: 520, y: TEMU.y }] },
  // mendarat dari whip; peta dinaikkan 100 px (y 1450) supaya sepertiga atas tidak kosong; drift -> dorong ke titik ramai
  peta: { ax: 540, ay: 1350, titik: [{ t: 40.05, s: 1, x: 540, y: 1450 }, { t: 47.1, s: 1.04, x: 540, y: 1448 }, { t: 48.1, s: 1.3, x: 540, y: 1430 }, { t: 49.7, s: 1.33, x: 540, y: 1430 }] },
  // 49,6-50,55 tipografi layar penuh "Yang rugi?" (tanpa pantai); pantai muncul 50,55 lebar -> dorong ke pembeli ujung -> tahan -> ikut berjalan
  rugi: { ax: 540, ay: 600, titik: [P(49.6, 1), P(50.9, 1), P(51.8, 1.4, 320, 760), P(52.1, 1.4, 320, 760), P(52.95, 1.45, 345, 760)] },
  // tahan selama iris -> dorong pelan ke dua toko "mereka sebelahan juga?"
  rumahmu: { ax: 540, ay: 1100, titik: [{ t: 52.92, s: 1, x: 540, y: 1100 }, { t: 53.5, s: 1, x: 540, y: 1100 }, { t: 55.2, s: 1.12, x: 540, y: 1060 }, { t: 56.4, s: 1.14, x: 540, y: 1056 }] },
};

const JALUR: Record<string, (dtk: number) => Kam> = Object.fromEntries(
  Object.entries(TITIK).map(([id, v]) => [id, jalur(v.titik, v.ax, v.ay)]),
);
export const kamera = (id: string, dtk: number): Kam => (JALUR[id] ? JALUR[id](dtk) : KAM_DIAM);
export const kTeks = (id: string) => TITIK[id]?.kTeks ?? 0.15;
export const RUGI_PANTAI = 50.55; // detik pantai muncul di adegan rugi (setelah tipografi "Yang rugi?")
