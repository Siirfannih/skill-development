// faceAware.ts — hitung lebar panel pembicara dan zoom dari KOTAK WAJAH, bukan dari piksel yang ditulis tangan.
// Fungsi murni (tanpa React). Asal: Kasus B bug 1 (split 0–760 hardcoded + zoom 1,6–1,76 membuat wajah sesak, telinga terpotong).
//
// Model: video dirender "cover" di panel kiri berukuran (lebarPanel x tinggiFrame) dengan skala = cover * zoom.
// Aturan yang dipakai (semua bisa diatur lewat opsi; bawaan = titik awal, bukan hukum):
//  - ruang napas kiri/kanan wajah >= napasSamping * lebarWajah, ruang di atas kepala >= napasAtas * tinggiWajah
//  - zoom dibatasi zoomMaks (bawaan 1,25); zoom di bawah 1 tidak ada (video harus menutup panel)
//  - lebar panel = yang terkecil yang memenuhi napas, tidak kurang dari rasioPanelMin; bila melebihi rasioPanelMaks
//    hasilnya `lolos:false` dengan saran ganti tata letak (FloatingCard / FullStageCutaway), bukan memperbesar zoom.

export type KotakWajah = { x0: number; y0: number; x1: number; y1: number }; // 0..1 terhadap frame sumber (kepala termasuk rambut/telinga)

export type OpsiFaceAware = {
  lebarFrame: number;
  tinggiFrame: number;
  sumberLebar: number;
  sumberTinggi: number;
  wajah: KotakWajah;
  napasSamping?: number;
  napasAtas?: number;
  /** wajah ditargetkan memenuhi fraksi ini dari lebar panel (menentukan zoom di atas 1) */
  rasioWajahTarget?: number;
  zoomMaks?: number;
  rasioPanelMin?: number;
  rasioPanelMaks?: number;
  /** posisi vertikal pusat wajah di panel, 0..1 dari tinggi */
  pusatY?: number;
};

export type HasilFaceAware = {
  lebarPanel: number;
  rasioPanel: number;
  zoom: number;
  /** skala px per px sumber (cover * zoom) */
  skala: number;
  kiri: number;
  atas: number;
  lebarMedia: number;
  tinggiMedia: number;
  wajahDiPanel: { x0: number; y0: number; x1: number; y1: number };
  napas: { kiri: number; kanan: number; atas: number };
  lolos: boolean;
  catatan: string[];
};

const klem = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

export const hitungFaceAware = (o: OpsiFaceAware): HasilFaceAware => {
  const {
    lebarFrame: W, tinggiFrame: H, sumberLebar: sw, sumberTinggi: sh, wajah: f,
    napasSamping = 0.35, napasAtas = 0.2, rasioWajahTarget = 0.58,
    zoomMaks = 1.25, rasioPanelMin = 0.34, rasioPanelMaks = 0.5, pusatY = 0.42,
  } = o;
  const catatan: string[] = [];
  const lebarWajahSumber = (f.x1 - f.x0) * sw;
  const tinggiWajahSumber = (f.y1 - f.y0) * sh;

  // cover pada panel selebar p: skala = max(p/sw, H/sh). Untuk panel lebih sempit dari frame, cover = H/sh.
  const cover = (p: number) => Math.max(p / sw, H / sh);
  // lebar panel terkecil yang memberi napas pada zoom 1
  let p = Math.max(rasioPanelMin * W, lebarWajahSumber * cover(rasioPanelMin * W) * (1 + 2 * napasSamping));
  p = Math.min(p, W);
  const lebarPanel = Math.round(p);

  // zoom agar wajah mengisi rasioWajahTarget lebar panel, dibatasi [1, zoomMaks]
  const c = cover(lebarPanel);
  const zoomIdeal = (rasioWajahTarget * lebarPanel) / (lebarWajahSumber * c);
  let zoom = klem(zoomIdeal, 1, zoomMaks);
  let skala = c * zoom;

  // jaga napas: bila wajah terlalu lebar untuk panel pada zoom ini, turunkan zoom ke 1
  const napasPx = (s: number) => (lebarPanel - lebarWajahSumber * s) / 2;
  if (napasPx(skala) < napasSamping * lebarWajahSumber * skala - 0.5) { zoom = 1; skala = c; }

  const lebarMedia = sw * skala, tinggiMedia = sh * skala;
  const cx = ((f.x0 + f.x1) / 2) * lebarMedia, cy = ((f.y0 + f.y1) / 2) * tinggiMedia;
  const kiri = klem(lebarPanel / 2 - cx, lebarPanel - lebarMedia, 0);
  const atas = klem(H * pusatY - cy, H - tinggiMedia, 0);
  const wajahDiPanel = {
    x0: f.x0 * lebarMedia + kiri, x1: f.x1 * lebarMedia + kiri,
    y0: f.y0 * tinggiMedia + atas, y1: f.y1 * tinggiMedia + atas,
  };
  const lw = wajahDiPanel.x1 - wajahDiPanel.x0, th = wajahDiPanel.y1 - wajahDiPanel.y0;
  const napas = { kiri: wajahDiPanel.x0, kanan: lebarPanel - wajahDiPanel.x1, atas: wajahDiPanel.y0 };

  let lolos = true;
  if (napas.kiri < napasSamping * lw - 0.5 || napas.kanan < napasSamping * lw - 0.5) {
    lolos = false;
    catatan.push(`napas samping kurang (kiri ${Math.round(napas.kiri)} px, kanan ${Math.round(napas.kanan)} px, minimal ${Math.round(napasSamping * lw)} px): lebarkan panel atau pakai FloatingCard/FullStageCutaway`);
  }
  if (napas.atas < napasAtas * th) {
    // ruang di atas kepala terbatas oleh batas media (tidak bisa digeser lebih): laporkan, bukan perbesar zoom
    catatan.push(`ruang atas kepala ${Math.round(napas.atas)} px < ${Math.round(napasAtas * th)} px: geser kotak wajah/pusatY atau pakai sumber lebih longgar`);
  }
  if (lebarPanel > rasioPanelMaks * W + 1) {
    lolos = false;
    catatan.push(`panel ${(lebarPanel / W * 100).toFixed(0)} % melebihi rasioPanelMaks ${(rasioPanelMaks * 100).toFixed(0)} %: split tidak cocok untuk kotak wajah ini; pakai FloatingCard atau FullStageCutaway`);
  }
  if (zoom >= zoomMaks - 1e-6) catatan.push(`zoom menyentuh zoomMaks ${zoomMaks}`);
  return { lebarPanel, rasioPanel: lebarPanel / W, zoom, skala, kiri, atas, lebarMedia, tinggiMedia, wajahDiPanel, napas, lolos, catatan };
};
