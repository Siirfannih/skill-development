# Detailing ilustrasi: lintasan detail wajib, satu arah cahaya, dan maskot berbagi panggung

**Masalah.** Di carousel Tuntunly "draf pertama", ilustrasi dikirim dengan cacat yang hanya terlihat saat diperbesar: lengan dipisah garis kontur putih, tangan terpotong tepi viewBox, mulut tertutup lengan, lipatan kertas patah, dan bayangan slide 4 tidak mengikuti arah cahaya. Irfan menilai sebabnya bias model menyelesaikan pekerjaan secepat mungkin. Di slide 6, "tiga elemen sama berat" aku perbaiki dengan mengecilkan maskot, padahal masalahnya ruang kosong di tengah. Bukti: `projects/tuntunly-carousel-draf-pertama/DECISIONS.md` D-006.

**Perubahan.**
- `vibedesign/guide/ilustrasi/GUIDE.md` (baru): ILS-01 satu arah cahaya, ILS-02 tumpukan sewarna dipisah bayangan bukan kontur, ILS-03 fitur tidak terpotong tanpa niat, ILS-04 sambungan mulus; bagian "Lintasan detail" yang membalik urutan kerja (render pertama = setengah jalan).
- `vibedesign/engine/core/ilustrasi.js` (baru): prototipe kode untuk semua sesi: `tabung`, `lipatSudut`, `adegan({dari})` → `bayangan`, `oklusi`, `kontak`, `klip`. Dipakai langsung untuk membangun ulang slide 2, 4, 5, 6.
- `vibedesign/juri/detail_zoom.js` (baru): potret 2×, petak 200 % per ilustrasi + strip tepi, kerangka `qc/detail/<slide>.md` berisi lima pertanyaan. Tidak menilai selera; memaksa melihat.
- `vibedesign/DESIGN-CORE.md`: §1.4 pakai `ilustrasi.js`, §1.4b lintasan detail, §2 butir detail + KRK-03/KMP-05, §3 gerbang 0b.
- `vibedesign/guide/karakter/`: cara memadukan karakter dengan teks utama (besar, terpotong tepi, terhubung ke kata kunci, panggung) dan ekspresi dari mata + pose; KRK-03.
- `vibedesign/guide/komposisi/`: KMP-05 ruang mati di tengah ditutup panggung/skala/tumpang, bukan dengan mengecilkan.
- `vibedesign/cookbook/04-karakter-interaksi/07-…` + INDEX: bedah tiga referensi Irfan.
- `vibedesign/guide/README.md`, `juri/README.md`, `engine/README.md`: baris baru.
- Merek: `tuntunly-brand/merek/tuntunly/DESIGN.md` (cahaya default, lipatan krem, garis lipatan) dan `aset/kode/riso.py` (`sheet_body` tanpa celah di lipatan).

**Cek.** `detail_zoom.js` dijalankan pada slide 1, 2, 4, 5, 6 versi baru: 8–9 petak per slide; dua temuan tambahan (ikon diagram bergigi, mouse tertutup tangan) ketemu lewat petak dan diperbaiki. Sebelum vs sesudah dilihat berdampingan; uji juling slide 6 lama vs baru tercatat di D-006. Self-check, belum diuji subagen segar. `vd-012` ditambahkan sebagai kasus uji.

**Dampak.** Setiap slide berilustrasi menambah satu langkah (lintasan detail) dan satu file `qc/detail/`. Disetujui: permintaan langsung Irfan 14 Des ("apakah ini bisa kita fix? termasuk buatkan prototype universal…").

## Tambahan (D-007)
**Masalah.** Di slide 6 versi D-006 aku menambahkan tiga garis kecil di tangan maskot sebagai tanda gembira, dan pose bersorak menatap ke atas. Irfan: garis itu tanda AI slop dan noise; euforia harus dibangun dari kedalaman; pose kurang dekat ke pesan. Kartu 07 dan KRK-03 yang aku tulis sebelumnya bahkan menyarankan "tanda gerak" sebagai penghubung.
**Perubahan.**
- `guide/hindari/`: larangan eksplisit di cek cepat + HND-02 (garis aksi pendek dilarang; emosi dari kedalaman).
- `guide/ilustrasi/`: ILS-05 lima lapis kedalaman (cahaya di dalam adegan, latar berkomitmen bergradasi, volume + rim light, lapisan jarak, crop) dan POV dipilih dulu.
- `guide/karakter/`: pose memilih pesan, bukan template emosi; "tanda gerak" dihapus dari KRK-03.
- `cookbook/07`: saran tanda gerak dihapus, catatan kritik ditambahkan; kartu 08 baru (benda cerita jadi sumber cahaya) dari dua referensi Irfan.
- `guide/pesan/`: bila model tidak boleh memasang foto orang nyata, tetap desain slot seukuran final dan minta pemilik mengisinya di serah terima.
- `DESIGN-CORE.md` §2: butir emosi dari kedalaman + larangan garis aksi.
- `evals/cases/vd-012.json`: satu assertion baru.
**Cek.** Self-check; slide 6 di canvas sudah tanpa garis aksi. Penerapan kartu 08 belum dieksekusi (menunggu jawaban di D-007).

## Tambahan (D-008)
**Masalah.** Saat merencanakan slide 6 aku memperlakukan latar kertas sebagai aturan merek Tuntunly, padahal itu pilihan karya pertama; Irfan membangun keluarga desain.
**Perubahan.** `guide/warna/`: profil merek mengunci DNA, bukan latar/layout per adegan; `engine/core/ilustrasi.js`: `volume` dan `pendar` (dipakai di slide 6 berlatar gelap); `guide/ilustrasi/` dan `engine/README.md` diperbarui; kartu 08 dicatat sudah diterapkan; merek: DESIGN.md keluarga desain + varian latar arang.
**Cek.** Slide 6 dibangun dengan prototipe ini, lewat lintasan detail (dua temuan diperbaiki) dan uji juling.

## Tambahan (D-009)
**Masalah.** Di carousel, slide 4 tidak punya kata sambung pembuka padahal slide 2, 3, 5 punya; Irfan menambahkannya sendiri ("Masalahnya") dan menyebutnya detail penting.
**Perubahan.** `script-workshop/guide/struktur/` §Carousel: tiap slide setelah slide 1 dibuka kata sambung lisan, dengan cara cek (baca semua kata sambung berurutan). `vibedesign/guide/hierarki/`: kata sambung = detail wajib, ukuran seragam, rapat dan sejajar dengan judul.
**Cek.** Self-check pada carousel ini: slide 2–5 kini konsisten; slide 6 dicatat sebagai pertanyaan terbuka.

## Tambahan (D-010)
**Masalah.** Kode final slide tidak ikut di-commit; sesi lain hanya mewarisi aturan, tidak bisa melihat hasil yang disetujui.
**Perubahan.** Proyek: `slides-claude-design/`, `output/`, `src/`, `README.md`. Universal: DESIGN-CORE §1.6, `templates/proyek/README.md`.
**Cek.** Keenam `.dc.html` dirender ulang dari salinan repo dan dibandingkan dengan lembar sanding; resep `src/` memakai path relatif ke `engine/core/ilustrasi.js`.
