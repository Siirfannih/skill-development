# DECISIONS — Tuntunly Canvas v16 UI

Catatan keputusan selama desain (7–8 Des 2026). Baca sebelum mengerjakan layar yang disentuh butir di bawah. Pertanyaan yang masih terbuka ditandai **TERBUKA**; kerjakan dengan nilai sementara yang tertulis, jangan menebak nilai lain.

## Keputusan

1. **Frame dan carousel di Canvas (baru).** Canvas punya alat Frame (shortcut F) untuk desain statis: preset Instagram Carousel 4:5 1080×1350, Post 1:1, Story/Reels 9:16, 16:9, dan ukuran bebas 64–4000 px. Ekspor per frame PNG/JPG/PDF 1–3x. Ini mengganti keputusan lama Q5=A (`src/toolbar-model.mjs`: "no Frame tool on Canvas"). Pembagian: Canvas = desain statis (carousel, poster) yang diekspor jadi gambar; Storyboard = scene video. Tombol "Send to Storyboard" tetap jembatannya. Ekspor per frame belum ada di kode v15.8.
2. **Kartu Home "Carousel 4:5"** (sebelumnya "Feed 4:5 · Storyboard") membuka Canvas berisi frame carousel. Reels 9:16 dan Explainer 16:9 tetap membuka Storyboard.
3. **Inspector teks lengkap.** Font family + picker (Geist, Manrope, Georgia, Caveat, Canvas Mono; upload font disabled "Segera hadir"), weight, size, line height, letter spacing, align, B/I/U/S, case. Warna teks punya bagian sendiri, terpisah dari Isi (fill). v15.8 hanya punya Normal/Bold, size 12–48, align; sisanya baru v16.
4. **Unified Top Bar satu komponen** dipakai di Docs, Canvas, Storyboard, Sketch. Tab aktif = pill hitam #141414; item sidebar aktif = accent-soft ungu (K9 sementara).
5. **Top bar mobile 76 px** (permintaan Irfan lewat komentar); desktop tetap 48 px sesuai brief §3.4.
6. **Canvas tanpa titik grid** (K19); rail Canvas: Select, Frame, Note, Text, Section, Image, Link, Connector, Draw, Trash (K8: tanpa To-do; Pen/Eraser lengkap di Sketch).
7. **Jujur soal fitur yang belum ada:** MP4 export, katalog template, Insert to Storyboard (Sketch Reveal), upload font, dark mode tampil disabled dengan alasan. Nama dan durasi template = placeholder `[Nama template]` / `[durasi]`.
8. **Penyimpangan kecil dari brief/kode:** field Nama di Daftar (v15.8 mewajibkannya); "Session history" = padanan Version history di kode; Duplicate & Move to Trash di menu ⋯ berasal dari brief (belum ada di v15.8); ikon halaman Docs v15.8 berupa emoji → diganti ikon garis; dialog Group view 560 px (di atas 520 brief) agar muat 3 kolom; grid Home minmax(200px) agar 5 kolom di 1440 (K11).

## TERBUKA (menunggu Irfan)

- **K1** tagline/hero/copy final positioning.
- **K10** field status proyek di database (Draft / Needs Review / Live). Tanpa izin, pill status tidak boleh tampil kecuali bisa diturunkan dari data nyata.
- **K13** "Arahan untuk AI" dipertahankan sebagai bagian lipat (sementara).
- **K14** pemetaan warna folder → kategori.
- **K15** Halaman Proyek dipakai atau dibuang.
- **K16** Storyboard di mobile: hanya lihat/preview atau edit penuh (belum didesain).
- **K17** comment pin di Canvas.
- **K20** tinggi timeline saat collapsed (usulan 40 px).
- **K22** biaya worker render MP4.
- Sisanya (K2–K7, K12, K18, K21): dipakai nilai sementara di brief §8.
