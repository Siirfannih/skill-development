# Lapisan dan kedalaman di video

Dibuka sebelum storyboard atau build video apa pun, dan saat frame terasa datar atau grafis tampak seperti stiker yang ditempel.

Semua angka dan pola di file ini adalah **panduan, bukan aturan**: titik awal untuk menyusun adegan dan pertanyaan saat menilai, bukan gerbang lulus/gagal. Pola lahir dari membedah frame banyak video; yang diambil adalah susunannya, bukan warna, huruf, atau logo video mana pun.

## Inti

Frame video adalah **tumpukan lapisan**, bukan satu bidang. Kedalaman terbaca ketika lapisan-lapisan itu punya peran berbeda dan saling berhubungan: yang satu menutupi yang lain, bergerak dengan kecepatan berbeda, atau berbeda ketajaman. Grafis tampak seperti stiker ketika ia hidup di bidang sendiri tanpa menyentuh dunia di belakangnya.

**Model dasar talking-head: tiga lapisan.**

| Lapisan frame | Isi | Tugas |
|---|---|---|
| Belakang (L0) | latar: ruangan, dinding, kanvas, gradien, ruang 3D | memberi tempat dan suasana; paling tenang |
| Tengah (L1) | orang yang bicara (atau objek utama bila tanpa orang) | sumber suara dan perhatian |
| Atas (L2) | objek, visual, kartu, tipografi | menjelaskan, membuktikan, menekankan |

Sering ada **lapisan depan (L3)**: benda yang menutupi orang atau grafis (meja, laptop, mikrofon, tangan, objek yang lewat dekat kamera). Lapisan ini paling kuat memberi kesan dalam, dan bisa datang dari set rekaman, bukan grafis.

**Urutan bisa dibalik** menurut konteks; tiap frame boleh punya susunan berbeda:
- teks di belakang orang (orang dipotong dari latar lalu diletakkan di atas teks): kata menjadi bagian dari dunia;
- orang mengecil menjadi kartu di atas kanvas grafis: orang naik ke lapisan atas sebagai satu elemen di antara elemen lain;
- antarmuka menimpa rekaman: data "terjadi di atas" pekerjaan nyata;
- objek menutupi huruf besar: tipografi menjadi set panggung;
- latar dikaburkan penuh, teks tajam di atasnya: dua lapisan, untuk jeda.

**Isyarat kedalaman** yang bisa dipakai: oklusi (tumpang tindih), skala (dekat besar), blur dan fokus, bayangan (kontak dan jatuh), perspektif atmosferik (jauh lebih pucat, kontras rendah, sedikit dingin), perspektif garis (kemiringan, titik hilang), parallax (lapisan bergerak dengan kecepatan berbeda), cutout dan mask, cahaya tepi pada subjek (cutout orang dan cahaya tepi buatan di footage jadi butuh matte bersih: `talking-head.md`).

## Cara memutuskan

1. **Tulis peta lapisan per momen** di storyboard, sebelum build:

   | Momen | Belakang | Tengah | Atas | Depan | Lapisan fokus | Isyarat kedalaman | Apa yang bergerak | Fungsi cerita |
   |---|---|---|---|---|---|---|---|---|

2. **Satu lapisan fokus per momen.** Saat kartu berbicara, orang boleh mundur (lebih kecil, lebih gelap, di samping); saat orang bicara personal, grafis tinggal sebagai bingkai atau hilang.
3. **Gabungkan minimal dua isyarat kedalaman** (oklusi + skala, blur + kontras, perspektif + parallax). Bayangan saja jarang cukup.
4. **Biarkan lapisan saling menyentuh**: kartu sedikit menutupi benda di set, tangan menutupi bingkai, objek menutupi huruf. Garis lurus yang memisahkan dua dunia tanpa tumpang tindih membuat dua tempelan.
5. **Beri kecepatan berbeda per lapisan**: depan paling cepat, belakang paling lambat. Gerak kecil cukup; yang terbaca adalah selisihnya.
6. **Taruh grafis di ruang kosong dunia** (area gelap atau sepi di set: rak, dinding, meja), tidak di atas wajah dan tidak di panel kosong terpisah. Bila area itu ramai, beri scrim lembut.
7. **Datar itu pilihan**: grafis layar penuh yang datar cocok untuk isi yang harus dibaca teliti (kode, tabel, langkah). Untuk momen yang menggabungkan orang dan grafis, datar cenderung jadi stiker.
8. **Kedalaman mengikuti cerita**: dunia berlapis padat di pembuka dan bagian penjelasan; kembali ke orang yang dekat dan polos untuk ajakan personal.
9. **Satu sistem material**: satu arah cahaya dan satu jenis bayangan untuk benda sejenis di seluruh babak (`../dasar/basic-visual.md`, makna/sistem/takaran).

### Pola susunan lapisan

| Pola | Susunan (belakang → depan) | Cocok saat |
|---|---|---|
| Set berlapis + teks di ruang kosong | ruangan → orang → benda depan → kata di samping kepala | bicara personal, pembuka, ajakan |
| Kartu melayang di samping orang | set → orang → kartu di ruang kosong, tidak menutup wajah | bukti atau contoh tanpa memutus kontak mata |
| Orang dikemas dalam benda grafis | dunia 2,5D → bingkai/papan berisi video → label atau tangan di depan | pembuka, judul bab, perbandingan |
| Orang mengecil jadi kartu | kanvas → orang sebagai kartu kecil → elemen lain | menghubungkan orang ke proses atau sistem |
| Antarmuka menimpa dunia nyata | rekaman/set → kartu UI → kursor | data atau aksi yang terjadi di atas pekerjaan nyata |
| Ruang 3D dengan fokus | latar → objek tajam → benda depan kabur | membangun dunia sebelum demo |
| Tumpukan kartu berperspektif | bidang gelap → kartu miring bertumpuk → satu kartu datar tajam di depan | rekap, "banyak hal", angka hasil |
| Objek di depan tipografi | latar → huruf besar → objek menutupi sebagian huruf | slogan, penutup merek |
| Latar kabur + teks tajam | latar dikaburkan → teks | jeda, pergantian bab |
| Grafis layar penuh datar | satu bidang | isi yang harus dibaca teliti |
| Orang sebagai reaksi kecil | latar → objek grafis besar → potongan orang kecil di sudut | grafis yang menjadi bintang |

Pola-pola ini contoh, bukan menu wajib. Susunan baru sah bila lolos pertanyaan makna, sistem, takaran.

## Angka bawaan

Panduan, bisa diubah per proyek dan per referensi user.

- Lapisan per frame: minimal 3 dengan peran jelas; lapisan ketiga boleh datang dari set fisik.
- Isyarat kedalaman per momen gabungan orang + grafis: minimal 2.
- Parallax: lapisan dekat bergerak sekitar 2 sampai 3x lapisan jauh.
- Blur pada kanvas 1080: bidang jauh sekitar 18 sampai 30 px, benda depan yang terpotong tepi sekitar 28 sampai 40 px; hanya satu objek tajam di bidang fokus.
- Oklusi pada teks: objek atau orang menutup sebagian kecil huruf (sekitar ≤ 10 sampai 20 %), bukan huruf pertama, dan tidak saat teks sedang perlu dibaca; kata tetap terbaca.
- Bila latar berganti cepat (< 1,5 detik per shot), teks dikunci di satu poros di lapisan sendiri.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Layar dibelah garis lurus: orang di kiri, panel putih datar di kanan, tidak ada yang bersentuhan | Orang di sepertiga kiri; kartu melayang di ruang kosong set di kanan, sedikit menutupi rak | Lapisan yang bersentuhan terbaca sebagai satu ruang |
| Kartu putih di atas latar putih, bayangan tipis, semua sama besar dan tajam | Kartu fokus tajam dan berbayang kontak; kartu lain lebih kecil dan kabur di belakang | Dua isyarat (skala + blur) lebih kuat dari bayangan saja |
| Saat orang bicara, panel diam total; saat panel bergerak, orang diam total | Panel bergerak pelan saat orang bicara, atau kamera drift kecil dengan kecepatan beda per lapisan | Selisih gerak membuat kedalaman |
| Teks putih melayang di atas baju gelap tanpa hubungan dengan set | Teks di area gelap set yang sepi, atau di atas scrim lembut | Grafis menumpang ruang dunia |
| Objek dekorasi blur di semua frame karena "biar dalam" | Benda depan hanya di momen yang membangun dunia | Kedalaman mengikuti cerita |

## Cara mengecek

- **Peta lapisan terisi** untuk setiap momen di storyboard, termasuk lapisan fokus dan isyarat kedalamannya.
- **Hitung per still kunci**: jumlah lapisan dan isyarat kedalaman; momen gabungan dengan satu bidang saja ditandai.
- **Uji thumbnail**: pada ukuran kecil masih bisa ditunjuk satu objek tajam yang jadi fokus.
- **Uji stiker**: tunjuk minimal satu titik di mana lapisan atas menyentuh atau menutupi dunia di bawahnya.
- **Empat frame berurutan** (jarak sekitar 0,5 detik) di momen bergerak: apakah lapisan bergerak dengan kecepatan berbeda?
- **Wajah dan teks**: teks tidak menutup wajah; cek dengan titik wajah atau matte bila alatnya tersedia (`claude/motion-graphic/references/persepsi.md`); bila tidak ada, pakai kotak wajah manual dalam px dari render.

## Kode sumber

L01, L02, D04, D05, D06, D07, D10, R08, R09, K. Arti kode: `../SUMBER.md`.
