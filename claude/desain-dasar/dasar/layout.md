# Layout: dari prioritas ke susunan

Dibuka saat menyusun bagian, kelompok, dan kepadatan sebuah tampilan, atau saat struktur terasa seperti template yang diisi.

## Inti

Layout mengubah prioritas isi menjadi urutan baca, kelompok, ritme, dan ruang. Kerangka bawaan (deretan kartu sama, tiga kolom fitur, hero di tengah) muncul ketika layout dipilih sebelum isinya dipahami. Mulai dari hubungan antar-isi: apa yang dibaca dulu, apa yang berkelompok, apa yang harus terpisah. Bentuknya mengikuti.

## Cara memutuskan

1. **Tulis tesis ruang dalam satu sampai tiga kalimat**: jalur baca utama, apa yang berkelompok dan apa yang terpisah, siapa memimpin, kepadatan yang dituju.
2. **Pilih topologi paling sederhana** yang mengungkapkan hubungan itu: satu kolom, terpusat, terbelah (split), asimetris, modular. Kartu-kartu yang sama bentuk hanya bila isinya memang setara.
3. **Kelompokkan dengan jarak dulu** (`basic-visual.md`, kedekatan), bidang latar kedua, garis pemisah terakhir. Wadah dan garis yang dipakai untuk menutupi jarak yang lemah menambah kebisingan.
4. **Ikuti pola pindai yang cocok** (klasik): teks padat dan daftar dipindai berbentuk F (tepi kiri dan baris awal penting); tampilan dengan sedikit elemen dipindai berbentuk Z (kiri atas → kanan atas → kiri bawah → kanan bawah). Pemimpin dan aksi utama ditaruh di jalur itu.
5. **Atur kepadatan menurut frekuensi dan kerumitan tugas**: layar yang dipakai berjam-jam boleh padat dan stabil; konten yang dilihat sekali harus lega dan fokus.
6. **Bedakan struktur dan kedalaman**: garis atau bidang menunjukkan struktur; bayangan menunjukkan ketinggian (sesuatu melayang di atas yang lain). Bayangan tanpa ketinggian yang berarti dihapus.
7. **Urutan visual sama dengan urutan baca mesin** (urutan dokumen, urutan fokus keyboard, urutan muncul di video). Jangan memutar urutan hanya lewat posisi.
8. **Uji keadaan ekstrem** sebelum menganggap selesai: teks terpanjang, isi kosong, terjemahan yang lebih panjang, zoom, layar tersempit.

## Angka bawaan

Bawaan, bisa diubah per proyek.

- Jarak antar-kelompok ≥ 2x jarak di dalam kelompok (detail di `basic-visual.md`).
- Objek fokus satu tampilan (statis dan video, tanpa referensi lain): sekitar 50 sampai 60 % lebar; UI atau data yang harus terbaca sampai sekitar 75 %.
- Jumlah kelompok utama per tampilan: sebaiknya 3 sampai 5; lebih dari itu, pecah ke halaman atau momen berikutnya.
- Target sentuh UI: `../desain/ui-web.md`.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Halaman produk otomatis: hero, tiga kartu fitur, testimoni, FAQ | Susunan dari isi nyata: satu bukti produk besar, satu alasan, satu aksi | Bagian pengisi template tidak membawa pesan |
| Tiap kelompok dibungkus kotak bergaris | Kelompok dipisah jarak; kotak hanya untuk yang benar-benar beda status | Jarak cukup untuk mengelompokkan |
| Semua kartu memakai bayangan yang sama | Kartu datar di bidang; hanya dialog dan menu melayang yang berbayang | Bayangan berarti ketinggian |
| Urutan di layar A-B-C, urutan fokus keyboard C-A-B | Urutan di layar dan di dokumen sama | Pengguna keyboard dan pembaca layar tersesat |

## Cara mengecek

- **Uji juling** untuk urutan dan kelompok (`hierarki-visual.md`).
- **Ukur jarak dalam dan antar-kelompok** dari render (px); rasio di bawah 2 = kelompok kabur.
- **Uji tukar nama**: ganti nama dan logo produk secara mental; bila susunan masih cocok untuk produk apa pun, layout belum lahir dari isi.
- **Uji ekstrem**: isi teks terpanjang dan terpendek yang realistis, keadaan kosong, layar tersempit.
- **Uji urutan**: tab melalui halaman (UI) atau tonton urutan muncul (video).

## Beda penerapan per lapisan

- **Desain statis:** komposisi dipilih dari urutan baca, bukan dari grid kartu; boleh asimetris; ruang kosong punya tugas (`../desain/konten-statis.md`).
- **UI:** struktur yang dapat diprediksi adalah fitur; komponen yang terlihat sama berperilaku sama dan berada di tempat yang sama.
- **Slide/dokumen:** beberapa tata letak induk (judul, isi + visual, data, kutipan) dipakai berulang; halaman baru memilih salah satunya, bukan menciptakan susunan baru.
- **Video:** layout per momen dibangun dari lapisan frame, bukan satu bidang (`../video/lapisan-kedalaman.md`); orang dan grafis berbagi ruang.

## Kode sumber

L01, L02, L03, L04, L05, D01, D07, R01, R02, K. Arti kode: `../SUMBER.md`.
