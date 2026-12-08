# UI, web, dan aplikasi

Dibuka saat merancang atau menilai layar yang dipakai orang untuk mengerjakan sesuatu: aplikasi, website, dashboard, komponen, formulir.

## Inti

Layar UI dipakai berulang kali, sering di bawah tekanan waktu. Yang dihargai adalah **dapat diprediksi**: hal yang tampak sama berperilaku sama dan berada di tempat yang sama, aksi utama mudah ditemukan, dan setiap tindakan mendapat umpan balik. Keberanian visual ditentukan oleh **mode kunjungan**:

- **membujuk** (landing page, halaman promosi): boleh berani, asimetris, warna menguasai wilayah, mirip konten statis;
- **mengerjakan** (aplikasi, dashboard, alat kerja): struktur tenang, satu keluarga huruf, skala tetap, warna untuk aksi dan status;
- **membaca** (artikel, dokumentasi): panjang baris, ritme paragraf, dan navigasi bab;
- **mengalami** (karya interaktif, peluncuran): gerak dan suasana boleh menjadi isi.

Tentukan mode dulu; banyak kesalahan UI berasal dari memakai keberanian mode membujuk di layar mengerjakan, atau sebaliknya.

## Cara memutuskan

1. **Mode kunjungan dan tugas utama**: siapa datang, dalam keadaan apa, harus menyelesaikan apa.
2. **Satu aksi utama per panel**, diberi warna aksen; aksi lain netral. Label aksi berupa kata kerja + objek ("Simpan perubahan"), bukan kata umum.
3. **Kontrol tampak seperti kontrol**: punya latar, garis, atau garis bawah yang konsisten; teks biasa tidak bisa diklik.
4. **Rancang semua keadaan**, bukan hanya keadaan ideal: memuat, kosong, galat, berhasil, nonaktif, data sangat panjang. Keadaan kosong menjelaskan sebab dan satu aksi; galat menyebut cara memulihkan.
5. **Arah jalan (wayfinding)**: setiap layar menjawab "aku di mana, bisa ke mana, ada apa di sini, bagaimana keluar".
6. **Kelompokkan dan petakan**: kontrol diletakkan dekat yang diubahnya; susunan kontrol mencerminkan susunan hasil.
7. **Responsif secara struktur**: saat lebar berubah, isi ditumpuk, diurutkan ulang, atau dilipat menurut kepentingan; titik ubah ditentukan saat isi mulai rusak.
8. **Aksesibilitas sejak awal**: fokus keyboard terlihat, urutan fokus = urutan visual, nama untuk kontrol ikon, kontras terukur, versi gerak berkurang (`../video/gerak-kamera-transisi.md`).
9. **Data jujur**: angka, nama, dan aktivitas berasal dari data nyata; bila tidak ada, tampilkan keadaan kosong, bukan isian karangan.
10. **Token peran** untuk warna, jarak, radius, huruf; komponen memakai nama peran, sehingga merek workspace bisa diganti tanpa membongkar komponen.

## Angka bawaan

Bawaan, bisa diubah per proyek atau mengikuti pedoman platform.

- Lebar uji: 390 px (HP) dan 1440 px (desktop), plus satu lebar tengah.
- Target sentuh ≥ 44 x 44 px walau ikon terlihat lebih kecil; ada celah antar-target.
- Isi web 16 px; skala huruf 1,125 sampai 1,333; satu keluarga huruf untuk layar kerja.
- Skala jarak berbasis 4 (`../dasar/grid.md`); satu radius per jenis komponen.
- Durasi gerak UI umumnya di bawah 300 ms (`../video/gerak-kamera-transisi.md`).
- Kontras: `../dasar/warna.md`.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Tiga tombol berwarna aksen di satu panel | Satu tombol aksen, dua tombol netral | Aksi utama harus langsung ditemukan |
| Dashboard kosong diisi angka contoh supaya "tampak hidup" | Keadaan kosong jujur dengan satu aksi untuk mulai | Data karangan merusak kepercayaan |
| Kartu dashboard memakai bayangan, rotasi, dan gradien gaya promosi | Bidang datar, tabel rata kanan, garis pemisah tipis | Mode mengerjakan butuh ketenangan |
| Tautan hanya dibedakan dengan warna yang mirip teks | Warna + garis bawah atau ikon | Warna saja tidak cukup |
| Breakpoint di 768 dan 1024 karena "ukuran tablet" | Breakpoint saat kolom mulai terlalu sempit untuk isinya | Isi yang menentukan |

## Cara mengecek

- **Render di tiga lebar** dan dalam keadaan ekstrem (teks panjang, kosong, galat, zoom 200 %).
- **Tab melalui halaman**: fokus terlihat, urutan masuk akal, Escape menutup dialog, fokus kembali ke pemicu.
- **Ukur kontras** semua keadaan (normal, hover, nonaktif, galat) dan kedua tema.
- **Hitung aksi aksen** per panel.
- **Uji tukar nama**: ganti nama produk; bila layar tetap terasa sama untuk produk apa pun, urutan dan bukti produk belum kuat.
- Daftar periksa aksesibilitas dan interaksi yang lebih panjang tersedia di skill `web-design-guidelines` bila terpasang.

## Kode sumber

L01, L02, L03, L04, L05, D07, R01, R04, R05, R12, K. Arti kode: `../SUMBER.md`.
