# Teknik untuk proyek desain berseri

Pilih contoh yang sesuai skala pekerjaan. Jumlah kartu dan dokumen contoh dapat disesuaikan. Naskah terkunci tetap utuh.

## 1. Alur: tiga gerbang, lalu bangun
1. **Pesan.** Isi `BRIEF.md` (dari `templates/BRIEF.md`): akar pesan carousel (satu kalimat), akar pesan per slide, copy persis, urutan baca 1→n, bukti visual (kenapa visual ini membuktikan pesan), aksi tiap karakter (kata kerja). Belum ada kode. Rujukan: `guide/pesan/GUIDE.md`. Copy tidak ditulis di langkah desain: tulis lewat `../script-workshop/SKILL.md` (langkah 3–5, §4, `guide/hindari/`), lalu tulis di BRIEF baris `cek script-workshop:` berisi butir E yang sudah dicek; lewati untuk naskah terkunci.
2. **Racik.** Untuk membuat kartu baru, lihat `cookbook/BEDAH.md`. Lalu per slide, bila berguna, cari kartu lewat `cookbook/INDEX.md`; tulis tabel di `RESEP.md`:
   | Slide | Akar pesan | Fokus (urutan baca 1→n) | Kartu (ID.Tn) | Remix: dipertahankan → diganti | Peran huruf |
3. **Sketsa.** Preview kasar tiap slide (`engine/` → `preview_slide`), lalu uji juling: perkecil ke lebar ±300 px atau blur; mata harus jatuh ke elemen urutan 1, lalu 2, lalu 3. Tulis di `TAHAP.md` urutan yang benar-benar terbaca dan pita kosong terlebar (px) beserta tugasnya (KMP-04).
4. **Bangun.** Satu file per slide di `projects/<proyek>/slides/` (kontrak di `templates/proyek/README.md`). Subagen boleh paralel, satu slide per subagen, dengan brief yang menyebut rute ini. Figur dan adegan digambar dengan `engine/core/ilustrasi.js` (tabung, lipatan, bayangan dari satu arah cahaya yang ditulis di RESEP).
4b. **Lintasan detail.** Render pertama baru setengah jalan: model cenderung berhenti begitu gambar "sudah kebaca". Untuk setiap slide berilustrasi, jalankan `juri/detail_zoom.js`, periksa setiap petak 200 % dengan lima pertanyaan di `guide/ilustrasi/GUIDE.md`, perbaiki, ulangi sampai `qc/detail/<slide>.md` bersih.
5. **Juri, lalu export.** Setelah memeriksa ekspor sesuai `DESIGN-CORE.md` §3, lalu export 2× (2160 × 2700 untuk 4:5).
6. **Simpan hasilnya ke repo.** Serah terima belum selesai sebelum kode final tiap slide, render PNG-nya, dan resep/skrip yang membangunnya di-commit ke `projects/<proyek>/` bersama DECISIONS. Bila desain dikerjakan atau diedit pemilik di canvas lain (Claude Design, Figma), baca versi terakhir dari sana dulu, lalu simpan apa adanya di `slides-<alat>/` dengan nomor versinya. Sesi lain belajar dari kode final, bukan hanya dari aturan.

## 3. Contoh pemeriksaan proyek lengkap
| Urut | Gerbang | Lulus bila |
|---|---|---|
| 0 | Uji juling per slide (perkecil ke lebar ±300 px + blur): titik masuk, jalur, dan titik akhir yang terbaca = urutan BRIEF | still juling tiap slide + urutan yang terbaca ditulis di `TAHAP.md`; catat bila membantu revisi |
| 0b | Lintasan detail per slide berilustrasi (`juri/detail_zoom.js`, petak 200 % + strip tepi) | `qc/detail/<slide>.md` terisi, semua jawaban "tidak ada" atau berisi alasan; catat bila membantu revisi |
| 1 | `juri/` teks (tabrakan, terpotong, ukuran minimum) | keluar 0 |
| 2 | `juri/` kontras (TKS-01) | keluar 0 |
| 3 | `juri/` hierarki (urutan baca vs BRIEF) | informasi: temuan dibaca lalu dinilai dengan mata (rumusnya hanya menghitung teks); tidak memblokir |
| 4 | `juri/` aset (manifest, KRK-02) | keluar 0 |
| 5 | Lembar sanding semua slide berdampingan (≤ 960 px) | dilihat; temuan ditulis di `TAHAP.md` |

Perintah persisnya ada di `juri/README.md`. Gerbang yang gagal diperbaiki di penyebabnya; jangan mengedit `juri/` di sesi produksi. Selama juri untuk satu gerbang belum ada, gerbang itu dicek dengan still + alasan di `TAHAP.md`, dan statusnya ditulis jujur sebagai "dicek mata", bukan "lulus juri".
