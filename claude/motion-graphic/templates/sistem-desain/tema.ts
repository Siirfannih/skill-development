// tema.ts · sistem desain video proyek ini. Ditulis Sutradara; pekerja adegan hanya memakai nama di bawah.
// Dicek: python3 claude/motion-graphic/scripts/juri/tema_cek.py <folder src remotion>

// Warna yang dikontrol: dari BRAND.md merek. TIDAK ADA nilai bawaan: "?" = belum diketahui, isi dari BRAND.md atau minta ke user.
// (Template lama berisi biru #2E5BFF dan koral #F97066 yang bocor jadi biru generik di video Kasus B; dihapus 8 Des 2026.)
// Untuk komponen library tata-letak: `buatTema()` di pabrik/tema.ts menolak "?" dan mengubah isi ini jadi token semantik.
export const MEREK = {
  merek: '?',    // warna merek / logo
  primer: '?',   // aksen utama video (satu keluarga dominan)
  sekunder: '?', // aksen kedua (opsional: tulis sama dengan primer bila merek hanya punya satu)
  latar: '?',    // latar utama
};

// Netral pembawa frame: teks, garis, latar redup.
export const NETRAL = {
  tinta: '#0A0A0A',
  redup: '#59636E',
  garis: '#D0D7DE',
  kertas: '#F6F5F0',
};

// Turunan dikelompokkan per induknya (kunci = nama warna di MEREK); hue harus dekat induknya.
// Isi setelah MEREK terisi: tint/shade dari induknya sendiri, jangan menyalin dari proyek lain.
export const TURUNAN = {
  // primer: {terang: '#......', glow: '#......'},
  // sekunder: {lembut: '#......'},
};

// Warna yang sengaja keluar dari keluarga untuk satu adegan: wajib adegan + alasan.
export const PENGECUALIAN = {
  // neonParodi: {warna: '#35F2FF', adegan: 'b2', alasan: 'parodi AI slop'},
};

export const HURUF = {
  keluarga: {judul: 'Outfit', isi: 'Inter'},
  ukuran: {hero: 160, judul: 96, narasi: 64, label: 32},   // px pada 1080p, satu peran = satu ukuran
};

export const JARAK = {s: 16, m: 32, l: 64};
export const RADIUS = {kartu: 24, tombol: 12};
export const BAYANGAN = {kartu: '0 30px 60px rgba(15,25,65,.24)'};

// Gerak dari REF-SPEC: peran → kurva toolkit/gerak/curves.ts + bobot dur(); pekerja tidak menulis easing sendiri.
export const GERAK = {masuk: {kurva: 'land', bobot: 1}, keluar: {kurva: 'leave', bobot: 1}, ganti: {kurva: 'whip', bobot: 1}};
// PiP talking-head dari REF-SPEC; null bila video tanpa PiP (tema_cek menuntut isinya bila ada komponen PiP).
export const AVATAR: {posisi: string; lebar: number; radius: number} | null = null;

// Warna UI asli aplikasi (ChatGPT, Claude, GitHub, Instagram) tidak dicatat di sini: ia mengikuti UI aslinya
// dan hanya boleh ditulis di dalam komponen bersama/ui-asli/<aplikasi>/.
