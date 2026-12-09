# Fase 2 · Beat, Makna B-Roll & Audit Kode Pra-Render

Sebagian besar revisi berulang lahir karena model baru sadar cacat warna, posisi, FPS, atau tumpang-tindih *setelah* render penuh. Fase ini mengunci makna visual per kalimat dan memaksa **audit kode sebelum renderer dijalankan**.

## 1. Tabel Beat Sebelum Kode
Tulis tabel ringkas di `DECISIONS.md` / beat map proyek dengan 3 kolom wajib per adegan:
1. **Kalimat yang diucapkan & rentang waktu** (mengacu pada transkrip VO yang sudah dikunci, bukan draf lama).
2. **Makna visual & B-roll literal (`VIS-02`):** apa yang tampil di layar dan bagaimana ia langsung menjelaskan kalimat tersebut.
3. **Sumber aset & mode tampilan:** apakah full-bleed, split-screen, UI produk asli, atau tipografi di atas wajah.

Aturan keras isi visual:
- **Anti-kloning aset identik:** grid, wall, atau montase wajib memakai variasi isi/judul/klip nyata — dilarang mengulang satu kartu atau wajah pembicara `1→4→16` untuk menggambarkan produksi massal.
- **Anti B-roll tempelan:** hindari kotak B-roll melayang kecil di atas talking head yang terasa seperti stiker tempelan; gunakan penuh layar, layar terbagi yang proporsional, atau menyatu dalam UI editor.
- **UI produk asli:** ambil komponen nyata dari repo (`UI/tuntunly-canvas-v16/`, `projects/tuntunly-canvas-remake/remotion/src/blok/`) dan pastikan isi layar sesuai topik kalimat yang diucapkan.

## 2. Tipografi, Coretan & Kamera
- Gunakan `:root` dan CSS dari `taste/<slug>/index.html`. Satu sistem huruf utama plus maksimal satu huruf aksen ber-peran tetap (misal tulisan tangan).
- **Kontras latar terang vs gelap:** warna tinta teks di dinding terang harus punya kontras tinggi tanpa mengandalkan bayangan gelap raksasa/halo; warna cerah hanya di latar gelap atau di atas video/panel redup.
- **Keseragaman tekstur coretan:** jika teks memakai tulisan tangan, coretan/panah/lingkaran wajib memakai goresan *hand-drawn* bertekstur sepadan — bukan garis vektor lurus tipis mekanis.
- **Teks mengikuti elemen target:** highlight, garis bawah, atau coretan harus berada di dalam wadah elemen teksnya sendiri (CSS/transform relatif), bukan koordinat absolut terpisah.
- **Kamera mengalir & terbaca di HP:** fokus UI/teks harus cukup besar di layar 360 px tanpa menyisakan bidang kosong `> 60%`; teks hero tidak boleh tertutup kepala atau bertabrakan dengan subtitle.

## 3. Audit Kode Pra-Render (Wajib Sebelum Render Penuh)
Periksa langsung dari berkas sumber dan aset sebelum menjalankan render video penuh:
1. **Audit Kontras Warna vs Latar:** cek nilai hex warna teks di kode terhadap warna piksel area latar pada 1 still sumber; tolak kombinasi kontras rendah sebelum render.
2. **Audit Struktur B-Roll & Anchor Aksen:** pastikan nol B-roll kartu melayang tanpa alasan dan semua highlight/coretan menempel pada DOM/grup teks targetnya.
3. **Audit Timeline Tween & Transisi ↔ SFX:** cek tidak ada dua animasi kamera/efek (misal fisheye vs zoom-out) yang durasinya bertabrakan di tengah jalan, serta cocokkan 100% timestamp transisi/flash visual dengan daftar cue di skrip mix audio.
4. **Audit FPS & Kualitas Klip Sumber (`ffprobe`):** pastikan tidak ada klip B-roll ber-FPS ganjil (misal `18 fps` dengan frame ganda tiap 4 frame) yang masuk mentah ke timeline `24/30 fps` tanpa dedup/interpolasi gerak.
5. **Audit Gate Tampilan HTML (`measure.mjs`):** jika memakai komponen berbasis HTML/CSS (`taste/` atau blok UI), jalankan `node tools/taste/measure.mjs` atau snapshot still awal untuk memastikan nol font gagal muat, nol kotak kosong, dan nol *edge clipping* saat kamera bergerak.
