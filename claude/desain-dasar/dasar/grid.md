# Grid: sedikit garis bersama tempat semuanya menempel

Dibuka saat menyiapkan format, margin, area aman, kolom, atau skala jarak, dan saat tepi atau jarak terasa acak.

## Inti

Grid adalah kerangka tak terlihat: margin, kolom, jarak antar-kolom (gutter), baris, dan garis dasar teks (baseline). Gunanya bukan membuat semuanya seragam, melainkan membuat **keteraturan** sehingga mata percaya pada susunan, dan sehingga satu pelanggaran yang disengaja (gambar memotong tepi, judul melintasi kolom) terbaca sebagai pilihan, bukan kecelakaan.

Yang paling menentukan bukan jumlah kolom, tetapi **sedikitnya tepi perataan** yang dipakai bersama. Tujuh elemen dengan tujuh tepi kiri berbeda terasa berantakan walau grid-nya ada.

Jenis grid (klasik):
- **manuskrip**: satu blok utama; untuk satu pesan besar atau teks panjang;
- **kolom**: beberapa kolom sama lebar; untuk isi campuran dan layar responsif;
- **modular**: kolom dan baris membentuk modul; untuk banyak item setara (galeri, kartu, data);
- **hierarkis**: bidang ditentukan isi, bukan pembagian rata; untuk poster dan frame dengan satu pemimpin kuat;
- **baseline**: semua baris teks duduk pada kelipatan yang sama; untuk dokumen panjang dan kolom berdampingan.

## Cara memutuskan

1. **Mulai dari format dan area aman.** Ukuran kanvas, rasio, dan bagian yang tertutup antarmuka platform (tombol, keterangan, takik layar). Ukur overlay platform tujuan; jangan menebak.
2. **Tentukan margin** sebelum kolom. Margin yang lega memberi kesan sengaja; margin sempit terasa sesak.
3. **Pilih jenis grid dari isi**: satu pesan besar → manuskrip atau hierarkis; banyak item setara → kolom atau modular; teks panjang → kolom + baseline.
4. **Pilih skala jarak** dan pakai hanya nilainya. Skala berbasis 4 memberi langkah tengah yang hilang di skala berbasis 8 saja.
5. **Tetapkan dua sampai empat tepi perataan** (mis. tepi kiri isi, garis tengah, tepi kanan) dan pakai ulang di seluruh hasil.
6. **Isi lebar penuh, teks di dalam margin.** Gambar dan bidang boleh keluar tepi (bleed); teks dan kontrol tetap di area aman.
7. **Pecah grid satu kali per tampilan, dengan alasan** (pemimpin dibuat melintas atau terpotong tepi). Pelanggaran yang tersebar di mana-mana adalah ketiadaan grid.
8. **Untuk layar yang berubah lebar**, titik ubah (breakpoint) ditentukan saat isi mulai rusak, bukan oleh daftar ukuran perangkat.

## Angka bawaan

Bawaan, bisa diubah per proyek.

- Skala jarak: 4, 8, 12, 16, 24, 32, 48, 64 (px atau satuan relatif).
- Margin konten statis dan video: ≥ 5 % sisi pendek per sisi sebagai awal; lalu periksa terhadap overlay platform dan rasio ekspor sebenarnya.
- Web lebar: 12 kolom (habis dibagi 2, 3, 4, 6), gutter 16 sampai 24 px. Tablet: 8 kolom. HP: 4 kolom, margin 16 px.
- Kanvas feed 4:5 atau 1:1: 4 sampai 6 kolom atau grid hierarkis dengan 2 sampai 3 tepi bersama.
- Baseline dokumen: kelipatan 4 atau 8 px, atau sama dengan jarak baris isi.
- Slide 16:9: 12 kolom atau 6 kolom; judul selalu di posisi yang sama.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Judul, foto, dan keterangan masing-masing ditaruh "kira-kira pas" | Ketiganya menempel ke dua tepi bersama | Tepi bersama terbaca sebagai sengaja |
| Jarak 13, 17, 22, 30 px di satu halaman | Jarak 12, 16, 24, 32 dari skala | Jarak acak membuat kelompok tidak jelas |
| Teks penting di bawah tombol platform | Teks di area aman; hanya latar yang bleed | Teks yang tertutup tidak dibaca |
| Setiap elemen memecah grid "biar dinamis" | Satu elemen memecah grid, sisanya patuh | Variasi butuh latar yang teratur |

## Cara mengecek

- **Hamparkan garis grid** di atas render; catat elemen yang tidak menempel ke garis mana pun.
- **Hitung tepi kiri unik** (nilai x awal blok teks dan gambar). Makin sedikit makin teratur; lebih dari empat di satu tampilan perlu alasan.
- **Cek semua jarak** ada di skala (ukur dari render atau dari token).
- **Uji area aman**: tumpangkan overlay platform tujuan; tidak ada teks atau wajah tertutup.
- **Uji tiga lebar** untuk layar responsif: sempit, tengah, lebar.

## Beda penerapan per lapisan

- **Desain statis:** grid longgar dan hierarkis; satu elemen boleh memecahnya. Margin seragam di semua slide carousel yang sejenis.
- **UI:** grid kolom, kepadatan stabil, komponen menyesuaikan wadahnya; urutan visual tetap sama dengan urutan fokus keyboard.
- **Slide/dokumen:** satu grid induk untuk semua halaman; posisi judul, nomor halaman, dan sumber tetap. Kolom berdampingan memakai baseline yang sama.
- **Video:** area aman per sisi; teks yang muncul di beat berurutan memakai poros atau tepi yang sama supaya mata tidak mencari ulang. Kamera boleh bergerak; susunan di dalam dunia tetap.

## Kode sumber

L02, L04, D01, D07, R10, K. Arti kode: `../SUMBER.md`.
