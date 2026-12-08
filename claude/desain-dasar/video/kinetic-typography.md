# Kinetic typography: teks yang bergerak

Dibuka saat teks tampil dan bergerak di video, atau saat judul dan teks di layar web dianimasikan. Prinsip gerak umum (easing, durasi, kamera) ada di `gerak-kamera-transisi.md`; file ini khusus teks.

## Inti

Teks bergerak tetap teks: ia harus terbaca, dalam waktu yang tersedia, di layar terkecil tempat ia ditonton. Gerak memperkuat makna dan ritme ucapan; gerak tidak memperbaiki tipografi statis yang salah. Karena itu urutannya selalu: **tipografi statis benar dulu** (`../dasar/font.md`), baru gerak.

Kinetic typography menjawab tiga pertanyaan: **kapan teks tampil** (hanya saat bekerja), **berapa besar pecahannya** (baris, kata, atau huruf), dan **siapa memimpin** (peran tiap bagian teks menentukan seberapa jauh dan seberapa dulu ia bergerak).

## Cara memutuskan

1. **Putuskan apakah teks tampil** di momen ini. Teks bekerja bila ia subjeknya (sedang diketik atau disunting), penanda pembuka atau bab, angka atau kata yang tidak bisa ditunjukkan visual, atau ajakan. Teks yang hanya menyalin ucapan terbaca sebagai subtitle dan berebut mata dengan visual. Tanpa narator, teks adalah naskahnya.
2. **Setel statisnya**: ukuran, berat, jarak baris, jarak huruf, pecah baris di jeda makna, blok seimbang.
3. **Pilih besar pecahan**: per baris (tenang, mewah, untuk kalimat panjang), per kata (energik, untuk slogan dan ucapan), per huruf (permainan, hanya untuk teks sangat pendek).
4. **Beri peran**: pemimpin (kata kunci) masuk dulu, bergerak paling jauh, tampil paling lama; pendukung gerak lebih kecil; tanda baca dan hiasan hanya memudar atau diam.
5. **Pilih cara muncul**: mask (teks naik dari garis dasar tersembunyi; paling bersih), blur ke tajam (lembut), sapuan clip (arah tanpa menggeser huruf), atau ketik (hanya untuk teks yang memang diketik di antarmuka).
6. **Variasikan jeda antar pecahan** menurut kepentingan; jeda yang sama persis untuk semua pecahan terasa seperti metronom.
7. **Sinkron ke ucapan**: kata muncul pada awal bunyi katanya, bertahan sampai frasa selesai, keluar sebelum frasa berikutnya. Kata terpenting masuk terakhir dan berbeda.
8. **Satu peran, satu teknik**: peran teks yang sama memakai teknik gerak yang sama di seluruh video.
9. **Posisi dekat yang dirujuk**, di ruang kosong dunia, tidak menutup wajah (`lapisan-kedalaman.md`).
10. **Di web**: teks yang dipecah per huruf tetap terbaca pembaca layar (label penuh di wadah, pecahan disembunyikan dari pembaca layar) dan tetap bisa disalin.

## Angka bawaan

Panduan, bisa diubah per proyek dan per referensi user.

- Jeda antar pecahan: baris 60 sampai 100 ms, kata 40 sampai 70 ms, huruf 20 sampai 40 ms; untuk antarmuka total muncul sekitar ≤ 800 ms. Momen pembuka atau promosi yang dilihat sekali boleh lebih lebar (sekitar 100 sampai 150 ms per langkah).
- Durasi muncul per pecahan: sekitar 400 sampai 600 ms dengan ease-out.
- Teks yang menyertai ucapan: 1 sampai 3 kata per tampil, ≤ 2 baris; teks utama tanpa ucapan ≤ sekitar 6 kata.
- Waktu baca: teks tampil cukup lama untuk dibaca dua kali dengan tenang; sebagai awal sekitar 0,3 detik per kata ditambah sekitar 0,5 detik, lalu uji dengan membaca keras.
- Ukuran pada sisi pendek kanvas 1080 (berlaku untuk 1080 x 1920 dan 1920 x 1080): teks yang harus dibaca tidak di bawah sekitar 24 px saat tampil; ukuran antar teks dalam satu adegan seragam atau melompat jelas (`../dasar/hierarki-visual.md`).
- Blok bertumpuk: baris terpendek ≥ sekitar 85 % baris terpanjang.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Setiap kalimat ucapan muncul utuh di layar | Hanya kata kunci dan angka yang tampil | Teks salinan ucapan berebut dengan visual |
| Paragraf panjang dipecah per huruf | Dipecah per baris | Pecahan huruf pada teks panjang terasa sibuk dan lambat |
| Semua kata masuk dengan jeda 100 ms yang sama | Kata kunci masuk paling jauh; kata sambung menyusul cepat | Variasi menurut kepentingan terasa alami |
| Narasi diketik huruf demi huruf | Ketik hanya untuk prompt atau input di antarmuka | Efek ketik berarti "sedang diketik" |
| Kata keluar sebelum selesai diucapkan | Kata bertahan sampai frasa selesai | Mata dan telinga harus selesai bersamaan |

## Cara mengecek

- **Still di titik paling terbaca** tiap teks, dilihat di lebar HP (sekitar 360 px): terbaca tanpa zoom.
- **Baca keras sambil menonton**: semua teks selesai dibaca sebelum hilang.
- **Daftar teks per momen** dengan alasannya (subjek, penanda, angka, ajakan); teks tanpa alasan dihapus.
- **Kontras** di frame terburuk (`../dasar/warna.md`).
- **Tonton lambat** (setengah kecepatan atau frame demi frame) untuk jeda, tabrakan, dan kata yang menggantung.
- Pemeriksa teks otomatis repo (bila bekerja di motion-graphic): `claude/motion-graphic/references/teks.md`.

## Kode sumber

L01, L04, L07, D03, D06, D07, R07, K. Arti kode: `../SUMBER.md`.
