# Konten statis: carousel, poster, cover, post feed

Dibuka saat merancang atau menilai hasil diam yang dilihat sekali lirik di feed atau di dinding. Alur produksi dan alatnya ada di `claude/vibedesign/DESIGN-CORE.md`; file ini memberi prinsipnya.

## Inti

Konten statis bersaing dengan jempol yang terus menggeser. Ia menang bila dalam satu lirikan mata jatuh di tempat yang ditentukan, lalu bergerak berurutan sampai pesan habis. Fokusnya tiga: **hierarki visual** (satu pemimpin), **keseimbangan** (tidak ada sisi yang jatuh), dan **ruang kosong** (setiap ruang punya tugas). Hasil yang memenuhi ketiganya terasa rapi, seimbang, dan tersusun, tanpa harus seragam.

Prinsip UI tidak dipindah mentah ke sini. UI butuh keseragaman supaya orang bisa bernavigasi berulang kali; konten statis butuh kontras dan satu titik masuk supaya berhenti digeser.

## Arti rapi

Dua bunyi lama tampak bertentangan: "rapi bukan tujuan; jelas yang tujuan" dan "visual harus rapi, tersusun". Keduanya benar bila "rapi" didefinisikan begini:

- **Rapi = keteraturan sistem.** Elemen menempel ke sedikit tepi bersama, jarak diambil dari satu skala, peran huruf dan warna tetap, satu material dan satu arah cahaya, satu pemimpin. Keteraturan ini membuat pilihan berani terbaca sebagai sengaja.
- **Rapi bukan simetri dan bukan keseragaman.** Semua elemen sama besar, rata kiri semua, kartu identik berjajar: itu seragam, dan di konten statis justru menenggelamkan pesan. Inilah yang dimaksud "rapi bukan tujuan".
- **Seimbang = berat visual terbagi** sehingga tidak ada sisi yang terasa jatuh, simetris atau asimetris (`../dasar/basic-visual.md`).
- **Jelas tetap tujuannya**; rapi dan seimbang adalah alat untuk sampai ke sana. Bila keteraturan membuat pesan lemah (semua elemen setara), langgar keteraturan di satu tempat untuk pemimpin.

## Cara memutuskan

1. **Pesan diperas sampai akarnya**, satu kalimat per slide atau poster; visual membuktikan akar itu, bukan menghias.
2. **Urutan baca 1 sampai n per slide** ditulis sebelum menggambar; elemen 1 paling kuat (`../dasar/hierarki-visual.md`).
3. **Pilih komposisi dari urutan baca**: pemimpin di pusat optik atau di jalur Z; pendukung mengikuti arah baca.
4. **Seimbangkan**: tentukan simetris atau asimetris; bila asimetris, tulis pengimbangnya.
5. **Isi tepi, bukan tengah**: elemen pendukung (thumbnail, chip, stiker, label) di tepi, di dua sisi atau lebih, lebih redup dari teks utama, tidak menyentuh teks utama.
6. **Beri tugas pada ruang kosong**; pita kosong tanpa tugas dipersempit.
7. **Objek besar berpijak**: kata raksasa atau benda duduk di bidang, garis horizon, atau bayangan kontak; yang melayang diberi bayangan jatuh terpisah.
8. **Carousel = satu sistem**: kepala (nama, penanda halaman), margin tepi, peran huruf, dan palet sama di semua slide; ritme antar slide (padat, lega, puncak) direncanakan; slide terakhir menutup pesan. Tulis **jenis tiap slide** di rencana (sampul, isi, jeda, puncak, penutup): posisi judul dikunci di antara slide sejenis, sedangkan slide dengan jenis berbeda boleh memindah pemimpinnya sesuai urutan baca.
9. **Kedalaman sederhana** bila perlu: latar bertekstur → isi → pendukung depan yang kabur; prinsip lapisannya sama dengan `../video/lapisan-kedalaman.md`.

## Angka bawaan

Bawaan, bisa diubah per proyek.

- Rasio tinggi huruf tingkat 1 : 2 : 3 sekitar 1 : 0,42 : 0,2; paling banyak 3 tingkat.
- Teks yang harus dibaca: ≥ 22 px pada kanvas lebar 1080 (diuji di layar HP).
- Elemen besar per slide: paling banyak 2.
- Jarak pendukung ke teks utama ≥ 16 px; opasitas pendukung ≤ 0,85 atau blur ≥ 2 px bila di belakang.
- Margin atas konten: sama di slide sejenis (selisih ≤ 1 % tinggi kanvas). Kepala dan margin tepi sama di semua slide; posisi judul hanya dikunci di antara slide sejenis.
- Ekspor 2x ukuran kanvas (mis. 2160 x 2700 untuk 4:5).

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Grid empat kartu sama besar, judul sebesar isi kartu | Satu kata kunci raksasa, empat butir kecil di bawahnya | Konten feed butuh satu titik masuk |
| Strip thumbnail rapi di dasar slide menyaingi judul | Thumbnail tersebar di tepi, lebih redup | Tepi terisi, mata tetap ke judul |
| Teks di tengah, ruang kosong lebar di bawahnya tanpa alasan | Teks naik ke pusat optik; ruang bawah dipakai untuk bukti visual | Ruang mati dibaca sebagai akhir |
| Tiap slide isi carousel punya posisi judul berbeda | Posisi judul dan margin sama di slide sejenis; isi yang berganti | Pembaca tidak mencari ulang |
| Poster disusun simetris kaku untuk acara yang energik | Asimetris dengan satu pemimpin besar dan pengimbang kecil | Keseimbangan mengikuti rasa brief |

## Cara mengecek

- **Uji juling** tiap slide di lebar sekitar 300 px; tulis urutan yang terbaca.
- **Lembar sanding**: semua slide berdampingan pada lebar ≤ 960 px; cek margin, posisi judul, palet, dan ritme.
- **Ukur** jarak kelompok, pita kosong terlebar beserta tugasnya, rasio ukuran tingkat (px dari render).
- **Uji cermin** dan, bila perlu, pusat berat (`../dasar/basic-visual.md`).
- **Kontras** semua teks (`../dasar/warna.md`), termasuk di atas foto.
- **Cek makna per elemen** pada render ukuran asli: setiap garis label atau panah berakhir di bagian yang benar (mis. label "gula aren" di lapisan gula aren, bukan di lapisan sebelahnya), angka dan fakta sama dengan jawaban user (termasuk yang dinyatakan ikon atau ilustrasi: jam, tanggal, peta; bila bentuknya tidak bisa menyatakan fakta, mis. jam analog untuk 22.00, pakai bentuk lain), tanda baca menempel pada katanya di ukuran display (jarak huruf negatif bisa membuat titik terlihat lepas).
- Juri otomatis dan gerbangnya: `claude/vibedesign/juri/README.md` (bila bekerja di vibedesign).

## Kode sumber

L02, L03, D01, D02, D03, D06, D07, R02, K. Arti kode: `../SUMBER.md`.
