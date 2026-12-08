# Talking-head: orang bicara ke kamera

Dibuka saat merencanakan rekaman orang bicara, saat mengedit rekaman itu dengan grafis, atau saat hasilnya terasa datar atau seperti tempelan. Model lapisan dan pola susunannya ada di `lapisan-kedalaman.md`; file ini menerapkannya ke rekaman dan edit.

## Inti

Kedalaman talking-head sebagian besar ditentukan **saat rekaman**, bukan saat edit. Set yang hanya punya dua bidang (orang + dinding), dengan baju yang menyatu dengan latar, memberi editor sedikit bahan: grafis apa pun akan tampak menempel. Set yang sudah berlapis (latar berjarak, benda tengah, benda depan, orang terpisah dari latar oleh cahaya atau warna) membuat grafis mudah menumpang di ruangnya.

Saat edit, tugas utamanya **membuat orang dan grafis berbagi satu ruang**: grafis duduk di ruang kosong set, sesekali menutupi benda di set, bergerak dengan kecepatan berbeda dari orang, dan memakai suhu warna yang sama dengan footage.

## Cara memutuskan

### Saat rekaman (bila masih bisa diatur)

1. **Cek benda depan**: adakah sesuatu di antara kamera dan orang (meja, laptop, mikrofon di stand, tanaman di tepi frame)? Satu benda depan yang terpotong tepi sudah menambah satu lapisan.
2. **Cek pemisahan orang dari latar**: baju dan latar berbeda terang atau hue; bila keduanya gelap, beri cahaya tepi (dari belakang-samping) atau terangi latar.
3. **Atur cahaya** (klasik): cahaya utama dari samping-depan, pengisi lembut di sisi lain, cahaya tepi dari belakang untuk siluet. Arah cahaya dicatat supaya grafis memakai arah bayangan yang sama.
4. **Jarakkan orang dari latar** supaya latar sedikit kabur secara alami dan tidak ada bayangan orang di dinding.
5. **Framing yang menyisakan ruang**: mata sekitar sepertiga atas frame; sisakan ruang kosong di sisi tempat grafis akan muncul, dan ruang ke arah pandangan.
6. **Latar dengan ruang kosong yang berguna**: area tenang (dinding polos, rak gelap) tempat kartu atau teks nanti menumpang.
7. **Rekam lebih lebar sedikit** dari bingkai akhir bila memungkinkan, supaya ada ruang untuk punch-in dan geser.

### Saat edit

1. **Grade footage dulu**, sebelum grafis ditempel: eksposur, white balance, kontras, saturasi. Grafis lalu mengambil suhu dari footage, bukan sebaliknya.
2. **Kadrir ulang sebelum menata grafis** (skala dan geser footage, tanpa tepi kosong): buang benda pengganggu di tepi set (pintu, saklar, kabel, barang berserakan), lalu seimbangkan berat. Orang mengisi sisi yang berlawanan dengan grafis; ruang kosong yang tersisa hanya di sisi grafis. Sisi yang kosong tapi tidak boleh diisi apa pun adalah tanda orang perlu digeser ke sana, bukan tanda perlu hiasan baru.
3. **Petakan lapisan per momen** (`lapisan-kedalaman.md`): kapan orang fokus, kapan grafis fokus, kapan orang menjadi elemen kecil.
4. **Grafis menumpang ruang set**: di area kosong di samping kepala atau di atas benda gelap; tidak menutup wajah; sesekali menutupi benda di set supaya terbaca sebagai bagian dunia.
5. **Scrim lembut** di bawah teks bila area itu ramai; scrim mengikuti bentuk area, bukan pita keras sepanjang frame.
6. **Transisi orang ↔ grafis** lewat gerak ruang (orang mengecil jadi kartu, kamera bergeser ke panel, panel masuk dari arah pandangan), bukan hanya potong keras ke panel terpisah.
7. **Gerak berbeda per lapisan**: grafis bergerak pelan saat orang diam, atau kamera drift kecil yang menggerakkan lapisan dengan kecepatan berbeda.
8. **Punch-in untuk penekanan**, jarang dan di jeda makna; bingkai baru tidak memotong dagu atau dahi dengan canggung, dan tidak memperlihatkan tepi kosong saat skala berubah.
9. **Cutout orang** untuk keperluan apa pun (teks di belakang orang, cahaya tepi buatan, latar diganti atau dikaburkan terpisah) hanya bila ada matte bersih dari alat matte di frame itu (rambut, tepi tangan); periksa beberapa frame, bukan satu. Potongan poligon atau mask gambar tangan tidak dipakai untuk orang: tepi rambut akan kasar dan halo terlihat.
10. **Siluet hilang di footage jadi** (baju gelap di latar gelap, cahaya rekaman tidak bisa diulang): tanpa matte, angkat terang latar di sekitar badan lewat grade lembut berwarna footage itu sendiri (bukan aksen merek), atau terima siluet gelap dan taruh grafis terang di ruang latar supaya pemisahnya datang dari grafis. Cahaya tepi buatan hanya dengan matte bersih.
11. **Aksen merek di video hanya milik grafis** (teks, kartu, penanda, satu baris terpilih). Aksen tidak dipakai sebagai cahaya, pendar, wash, atau grade footage: warna kulit dan ruangan tetap dari rekaman.

## Angka bawaan

Panduan, bisa diubah per proyek.

- Area aman teks dan wajah: sekitar 5 % per sisi sebagai awal, lalu uji dengan overlay platform tujuan.
- Teks yang menyertai ucapan: 1 sampai 3 kata per tampil, ≤ 2 baris (`kinetic-typography.md`).
- Jarak teks ke subjek yang dirujuknya: dekat (sekitar ≤ 8 % tinggi frame) dan tidak lebih dekat ke tepi daripada ke subjek.
- Pemisahan siluet: bila terang rata-rata badan dan latar di sekitarnya sama-sama sangat gelap (di bawah sekitar 15 % terang), siluet hilang. Saat rekam: tambah cahaya tepi atau terangi latar. Di footage jadi: langkah edit 10 di atas.
- Aksen merek per still: sekitar ≤ 10 % luas frame, hanya di grafis; nol di footage.
- Lapisan di frame orang + grafis: minimal 3 (latar, orang, grafis atau benda depan).

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Orang berbaju hitam di depan dinding gelap, hanya wajah yang terang | Saat rekam: cahaya tepi di bahu. Footage jadi: latar diangkat sedikit lewat grade, atau grafis terang di ruang latar | Siluet utuh memisahkan orang dari latar |
| Orang dipotong poligon manual lalu diberi pendar warna aksen merek | Tanpa matte bersih, orang tidak dipotong; aksen hanya di kartu dan teks | Tepi kasar dan pendar warna terbaca murahan dan ramai |
| Set kosong: orang + dinding saja | Ada meja atau mikrofon di depan, rak di belakang | Set berlapis memberi kedalaman sebelum grafis apa pun |
| Potong keras bergantian: orang penuh, lalu panel putih penuh | Kartu muncul di ruang kosong set di samping orang | Orang dan grafis tampak berada di satu tempat |
| Grafis putih dingin di atas footage oranye hangat | Footage di-grade, grafis mengambil suhu yang sama | Satu dunia warna |
| Pil teks di atas baju gelap tanpa scrim | Teks di area sepi set atau di atas scrim lembut | Teks terbaca dan terasa menumpang dunia |

## Cara mengecek

- **Still pertama rekaman**: hitung bidang di set (latar, tengah, depan) dan periksa pemisahan siluet dengan mata dan dengan ukuran terang area badan vs latar.
- **Uji stiker** dan **peta lapisan** (`lapisan-kedalaman.md`).
- **Cek wajah**: tidak ada teks atau kartu yang menutup wajah di frame mana pun; pakai titik wajah atau matte bila tersedia (`claude/motion-graphic/references/persepsi.md`); bila tidak ada, tandai kotak wajah manual (koordinat px dari render, ditambah ruang kepala) dan cek tumpang tindihnya dengan setiap kartu dan teks.
- **Cek grade**: footage dan grafis berdampingan dalam satu still; suhu dan kontras cocok. Alat grade repo: `claude/motion-graphic/references/grade.md`.
- **Cek transisi skala** frame demi frame: tidak ada tepi hitam atau frame yang tidak terisi.
- **Cek bingkai**: tepi frame bebas benda pengganggu (pintu, saklar, kabel); uji juling kiri-kanan: sisi tanpa grafis tidak terbaca sebagai ruang kosong mati.
- **Hitung aksen** per still kunci: luas warna aksen merek (px) dan letaknya; aksen di footage (kulit, dinding, pendar) = gagal.
- **Cek tepi orang** bila ada cutout: crop 200 % di rambut, bahu, dan tangan; tepi bergerigi, halo, atau sisa latar = gagal, kembali ke langkah edit 10.

## Kode sumber

L01, D04, D05, D06, D07, D10, R08, K. Arti kode: `../SUMBER.md`.
