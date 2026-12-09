# Langkah 2 · Pilih gaya dan kunci keputusan (`taste/<slug>/index.html`)

Prinsip: **contoh kode hidup yang terukur, bukan esai aturan panjang.** Cukup satu sesi di awal yang membedah referensi lalu menguncinya menjadi satu berkas `taste/<slug>/index.html` + `canvas.js` (salin dari `tools/taste/canvas/canvas.js`). Semua pekerja berikutnya tinggal membaca berkas ini.

## 1. Kapan Membangun vs Memakai Ulang
- Gaya diputuskan dari `spec/ref-spec/<proyek>.json` (angka, toleransi, cara cek) dan keputusan pemilik di `DECISIONS.md`. Bila keduanya bentrok, keputusan pemilik menang. Warna: ikut referensi disesuaikan dengan kontras footage asli; bila tidak cocok, jangan dipaksakan. Palet yang sudah final di proyek berjalan (mis. R13 Tuntunly) dipertahankan; yang diperbaiki komposisinya.
- Cek folder `taste/` di akar repo. Jika `taste/<slug>/index.html` untuk gaya atau merek yang diminta sudah ada, langsung pakai `:root`, header aturan, dan CSS `<template>`-nya.
- Jika gaya baru atau ada referensi video/gambar baru dari user, ekstrak ukurannya lalu bangun `taste/<slug>/index.html` sekali saja.

## 2. Mengukur Sumber
- **Video:** ekstrak still di perubahan adegan (`ffmpeg -i <video> -vf fps=10 /tmp/taste-frames/f-%03d.png`); ukur durasi efek/cut dari selisih nomor frame (`6` frame @10 fps = `600 ms`). Ukur juga palet per area menggunakan `node tools/taste/measure.mjs pick <file.png> x,y ...`.
- **Gambar / UI / App:** jalankan `node tools/taste/measure.mjs image <file> /tmp/taste-img` untuk memperoleh palet + `grid.png`.
- **Kode UI yang sudah ada:** nilai CSS/token langsung di kode selalu menang atas pengukuran piksel.

## 3. Anatomi `taste/<slug>/index.html`
1. **Token `:root` berdasar peran (4–12 variabel):** misal `--taste-ground`, `--taste-ink`, `--taste-ink-on-dark`, `--taste-accent`, `--taste-ease`, dan satu token per peran huruf (`--taste-display`, `--taste-accent-font`, `--taste-subtitle`, `--taste-micro`; matriks peran di `teks.md`, bukan satu font untuk semuanya dan bukan empat font tanpa peran). Wajib memuat skema latar terang sekaligus latar gelap jika video memakai keduanya.
2. **Blok komentar header di `<head>`/`<body>`:**
   - `Feels:` 1 kalimat pendek karakter rasa.
   - `Subtitle:` y 86 %, bayangan lembut, satu baris (KEPUTUSAN #4; `teks.md`).
   - `Rules:` 3–6 baris (masing-masing `≤ 130` karakter), **wajib memuat angka terukur** (ukuran font, bobot, warna di atas dinding terang vs gelap, rasio pembagian layar, ritme frame/ms) dalam hubungan relatif (bukan koordinat kaku).
   - `Swaps:` substitusi font bila font sumber berbayar.
   - `Avoid:` hal yang mematahkan gaya itu.
3. **Potongan `<template>` hidup (6–14 elemen):**
   - Tiga wajib pertama: `Palette` (pita proporsi warna + hex), `Fonts` (specimen huruf asli + bobot), `Type scale` (setiap gaya dari display ke subtitle/caption).
   - `Signature`: momen paling khas referensi direkonstruksi penuh dalam HTML/CSS/SVG/GSAP.
   - Elemen video spesifik: pola B-roll (layar penuh / split-screen, bukan kartu melayang), loop `Motion` (write-on/boil 12 fps, whip, zoom kamera) dengan `@media (prefers-reduced-motion: reduce)` dan fokus `:focus-visible`.
   - `Application`: penerapan taste ke satu komponen baru yang tidak ada di sumber.
4. **Kontrak bersih:** konten baru/original (jika menyertakan `source.<ext>`, taruh di satu elemen `Source` dan beri `.gitignore`, tidak dipakai ulang di elemen lain).

## 4. Meteran sebelum dipakai produksi
Jalankan selalu, lalu lihat hasilnya sendiri (skala layar HP juga):
```bash
node tools/taste/measure.mjs check taste/<slug>/index.html /tmp/taste-check-<slug>
```
Perbaiki seluruh error/warning (font gagal muat, elemen terpotong, teks mepet tepi, warna liar, error konsol) sampai keluar kode `0`.
