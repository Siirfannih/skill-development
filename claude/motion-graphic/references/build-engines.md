# Fase 3 · Engine Build (Bebas Engine · Satu Sumber Aset)

`skill-development` mengendalikan **Otak** (taste, alur, pagar kualitas) dan **Satpam** (gerbang keluaran universal), sedangkan engine hanyalah **Tangan** yang menggambar video sesuai kebutuhan proyek.

## 1. Memilih Jalur Engine
- **HyperFrames (HTML/CSS/GSAP):** cocok untuk talking head editorial, kinetic typography tulisan tangan/boil 12 fps, dan komposit cepat di atas matte. Template siap pakai tersedia di `claude/motion-graphic/pabrik/hyperframes/` (`cta`, `hook`, `motion-camera-drift`, `motion-punch-in`, `split-panel`, `text-anchored-words`, `text-highlighter`, `text-word-pop`, `text-word-rise`, `transition-mosaic`, `transition-whip`, `ui-showcase`).
- **Remotion (`remotion/` + `lego`):** cocok untuk UI produk kompleks, motion graphic multi-lapis berbasis komponen React/SVG, dan video panjang yang butuh render selektif per babak. Manfaatkan `claude/motion-graphic/toolkit/` (`curves.ts`, `Camera25D.tsx`, `LightWaveBg.tsx`, `Grain.tsx`), komponen terdaftar di `claude/motion-graphic/pabrik/registry.json`, dan blok UI Canvas di `projects/tuntunly-canvas-remake/remotion/src/blok/`.
- **FFmpeg / Rakit Lapisan:** dipakai untuk pre-grading footage, penyatuan matte/cutout, pembersihan FPS sumber, serta perakitan akhir V+A tanpa merender ulang seluruh scene statis.

Aturan lintas engine: **melanjutkan proyek yang sudah ada wajib mengedit berkas/engine yang sedang dipakai proyek itu** (kecuali pemilik eksplisit meminta migrasi), dan seluruh gerbang keluaran universal tetap wajib lulus.

## 2. Disiplin Dependensi & Storage Sebelum Render
- **Dilarang membuat symlink berantai `node_modules` antar-folder proyek** (rentan putus ketika folder proyek lama dipindah atau menyebabkan bentrok versi Remotion saat build paralel). Gunakan instalasi lokal bersih atau tautan langsung ke runtime terpadu yang sudah terverifikasi.
- **Pre-flight ruang disk (`df -h`):** pastikan partisi kerja punya ruang bebas memadai sebelum render berat; simpan cache ekstraksi sementara dan render berat di volume penyimpanan berkapasitas besar bila partisi sistem sempit, lalu bersihkan artefak gagal setelah verifikasi.
- **Platform macOS:** gunakan `tools/mac-guard/mac_guard.py` untuk mengunci konkurensi aman dan toolchain GNU saat menjalankan pipeline render berat di Mac.

## 3. Paket Kerja Worker (~15–20k Token)
Agar kecerdasan model tidak turun akibat pembengkakan konteks, setiap subagen pembangun cukup menerima **3 berkas + brief tugas beat-nya**:
1. `taste/<slug>/index.html` (sumber `:root`, aturan rasa, dan CSS komponen hidup).
2. `claude/motion-graphic/references/kontrak-wajib.md` (aturan keras yang tidak boleh ditawar).
3. Kutipan `DECISIONS.md` proyek + daftar beat/file tugasnya saja (beserta aset/frame acuan untuk beat tersebut).
