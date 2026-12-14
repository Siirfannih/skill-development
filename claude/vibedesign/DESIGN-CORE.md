# DESIGN-CORE: pintu sesi produksi desain statis

Urutan menang: instruksiku di sesi → `projects/<proyek>/` (BRIEF, RESEP, DECISIONS) → profil merek (folder data `merek/<slug>/BRAND.md` + `DESIGN.md` bila ada; `projects/<proyek>/DESIGN.md` menimpa) → kartu cookbook yang dipilih → `guide/` → file ini. `LANTAI.md` tidak dikalahkan kartu atau gaya.

## 1. Alur: tiga gerbang, lalu bangun
1. **Pesan.** Isi `BRIEF.md` (dari `templates/BRIEF.md`): akar pesan carousel (satu kalimat), akar pesan per slide, copy persis, urutan baca 1→n, bukti visual (kenapa visual ini membuktikan pesan), aksi tiap karakter (kata kerja). Belum ada kode. Rujukan: `guide/pesan/GUIDE.md`. Copy tidak ditulis di langkah desain: tulis lewat `../script-workshop/SKILL.md` (langkah 3–5, §4, `guide/hindari/`), lalu tulis di BRIEF baris `cek script-workshop:` berisi butir E yang sudah dicek; tanpa baris itu BRIEF belum terisi.
2. **Racik.** Referensi baru dari aku dibedah dulu lewat `cookbook/BEDAH.md` sampai jadi kartu. Lalu per slide, cari 2–4 kartu lewat `cookbook/INDEX.md`; tulis tabel di `RESEP.md`:
   | Slide | Akar pesan | Fokus (urutan baca 1→n) | Kartu (ID.Tn) | Remix: dipertahankan → diganti | Peran huruf |
3. **Sketsa.** Preview kasar tiap slide (`engine/` → `preview_slide`), lalu uji juling: perkecil ke lebar ±300 px atau blur; mata harus jatuh ke elemen urutan 1, lalu 2, lalu 3. Tulis di `TAHAP.md` urutan yang benar-benar terbaca dan pita kosong terlebar (px) beserta tugasnya (KMP-04).
4. **Bangun.** Satu file per slide di `projects/<proyek>/slides/` (kontrak di `templates/proyek/README.md`). Subagen boleh paralel, satu slide per subagen, dengan brief yang menyebut rute ini. Figur dan adegan digambar dengan `engine/core/ilustrasi.js` (tabung, lipatan, bayangan dari satu arah cahaya yang ditulis di RESEP).
4b. **Lintasan detail.** Render pertama baru setengah jalan: model cenderung berhenti begitu gambar "sudah kebaca". Untuk setiap slide berilustrasi, jalankan `juri/detail_zoom.js`, periksa setiap petak 200 % dengan lima pertanyaan di `guide/ilustrasi/GUIDE.md`, perbaiki, ulangi sampai `qc/detail/<slide>.md` bersih.
5. **Juri, lalu export.** Semua gerbang §3 lulus, lalu export 2× (2160 × 2700 untuk 4:5).
6. **Simpan hasilnya ke repo.** Serah terima belum selesai sebelum kode final tiap slide, render PNG-nya, dan resep/skrip yang membangunnya di-commit ke `projects/<proyek>/` bersama DECISIONS. Bila desain dikerjakan atau diedit pemilik di canvas lain (Claude Design, Figma), baca versi terakhir dari sana dulu, lalu simpan apa adanya di `slides-<alat>/` dengan nomor versinya. Sesi lain belajar dari kode final, bukan hanya dari aturan.

## 2. Pertimbangan yang paling sering menentukan (P; isi lengkap di `guide/`)
- **Satu fokus per slide**, urutan baca render = urutan BRIEF (HRK-01, HRK-02).
- **Maksimal 2 keluarga huruf**, masing-masing punya peran tertulis di RESEP; serif tidak diselipkan di antara sans tebal tanpa peran (TIP-01).
- **Elemen sekunder** (thumbnail, chip, teks blur, stiker) mengisi ruang kosong di tepi dan tidak bersaing dengan teks utama (KMP-01). Blok yang dibaca berurutan berjarak rapat dan seragam (KMP-02).
- **Ruang kosong punya tugas**: pita kosong tanpa tugas tertulis tidak lebih lebar dari 2× jarak antar-kelompok; margin atas konten seragam (KMP-04).
- **Teks lurus** kecuali lengkungnya mengikuti objek yang memberi alasan (TIP-03).
- **Pesan diperas sampai akar**; visual membuktikan akar itu (PSN-01). Tidak menambah copy di luar BRIEF, apalagi yang membocorkan punchline (PSN-02).
- **Karakter hanya bila berfungsi**: muncul di slide yang butuh, dengan kata kerja yang terbaca; pose yang terbaca aneh diganti (KRK-01). Bila ada, ia berbagi panggung dengan teks utama (besar, terpotong tepi, terhubung ke kata kunci), tidak dikecilkan ke pojok (KRK-03, KMP-05).
- **Emosi dari kedalaman, bukan tanda**: puncak/penutup dibangun dari pose yang membawa pesan, cahaya di dalam adegan, gradasi bentuk, lapisan jarak, dan crop (ILS-05). Garis aksi pendek (pop, kilatan, sparkle di sekitar tangan/kepala/kata) dilarang (HND-02).
- **Detail selesai sebelum kirim**: satu arah cahaya per adegan, bayangan dari bentuk bendanya, tumpukan sewarna dipisah bayangan bukan kontur warna latar, wajah dan tangan utuh, sambungan tanpa patahan (ILS-01…04).

## 3. Gerbang sebelum kirim
| Urut | Gerbang | Lulus bila |
|---|---|---|
| 0 | Uji juling per slide (perkecil ke lebar ±300 px + blur): titik masuk, jalur, dan titik akhir yang terbaca = urutan BRIEF | still juling tiap slide + urutan yang terbaca ditulis di `TAHAP.md`; slide tanpa catatan ini belum boleh dikirim |
| 0b | Lintasan detail per slide berilustrasi (`juri/detail_zoom.js`, petak 200 % + strip tepi) | `qc/detail/<slide>.md` terisi, semua jawaban "tidak ada" atau berisi alasan; slide tanpa file ini belum boleh dikirim |
| 1 | `juri/` teks (tabrakan, terpotong, ukuran minimum) | keluar 0 |
| 2 | `juri/` kontras (TKS-01) | keluar 0 |
| 3 | `juri/` hierarki (urutan baca vs BRIEF) | informasi: temuan dibaca lalu dinilai dengan mata (rumusnya hanya menghitung teks); tidak memblokir |
| 4 | `juri/` aset (manifest, KRK-02) | keluar 0 |
| 5 | Lembar sanding semua slide berdampingan (≤ 960 px) | dilihat; temuan ditulis di `TAHAP.md` |

Perintah persisnya ada di `juri/README.md`. Gerbang yang gagal diperbaiki di penyebabnya; jangan mengedit `juri/` di sesi produksi. Selama juri untuk satu gerbang belum ada, gerbang itu dicek dengan still + alasan di `TAHAP.md`, dan statusnya ditulis jujur sebagai "dicek mata", bukan "lulus juri".

## 4. Batas mutlak
- Membangun tanpa BRIEF, atau mengirim slide yang belum kamu lihat hasil render-nya.
- Memakai maskot, logo, atau karakter milik pihak lain, termasuk "versi mirip" (KRK-02).
- Font emoji berwarna di render headless (tidak ter-render); ikon emoji digambar sebagai SVG.
- Menulis ulang slide dari nol saat aku hanya merevisi sebagian.
