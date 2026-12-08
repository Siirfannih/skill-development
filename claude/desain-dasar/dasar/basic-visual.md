# Dasar visual: keseimbangan, ruang kosong, kontras, perataan, kedekatan, repetisi, ritme

Dibuka saat hasil terasa berat sebelah, sesak, kosong mati, monoton, atau "kurang rapi", dan di langkah juri.

## Inti

Tujuh prinsip ini (klasik, sebagian dari psikologi Gestalt) menjelaskan kenapa mata merasa tenang atau terganggu. Semuanya bermuara pada satu hal: **setiap perbedaan harus berarti, dan setiap kesamaan juga harus berarti**. Dua hal yang tampak sama dibaca sebagai sejenis; dua hal yang berbeda dibaca sebagai berbeda tugas.

- **Keseimbangan.** Setiap elemen punya berat visual: makin besar, gelap, jenuh, rumit, atau terisolasi, makin berat; makin jauh dari pusat, makin besar pengaruhnya (seperti tuas). Simetris terasa formal dan tenang; asimetris terasa hidup, dengan berat besar dekat pusat diimbangi berat kecil jauh dari pusat. Arah pandang dan arah gerak orang atau objek juga menambah berat ke sisi yang dituju.
- **Ruang kosong.** Ruang kosong adalah bahan, bukan sisa. Tugasnya memisah kelompok, mengisolasi pemimpin, atau memberi jeda. Ruang kosong tanpa tugas dibaca sebagai "selesai" atau "terlewat".
- **Kontras.** Perbedaan antar peran harus tegas (ukuran, berat, terang, warna, bentuk, tekstur). Beda yang nanggung dibaca sebagai kekeliruan.
- **Perataan.** Elemen menempel ke sedikit tepi bersama (`grid.md`). Bentuk bulat dan runcing perlu koreksi optik: sedikit melewati garis supaya tampak sejajar.
- **Kedekatan.** Yang dekat dibaca sebagai satu kelompok; ini sinyal pengelompokan paling kuat, lebih kuat dari kotak atau warna.
- **Repetisi.** Peran, bentuk, dan warna yang diulang membuat sistem dikenali. Repetisi dipecah hanya saat isi atau prioritas berubah; satu elemen yang berbeda dari kelompoknya paling mudah diingat, jadi pakai sekali.
- **Ritme.** Pergantian rapat dan lega (jarak, ukuran, kepadatan halaman, ukuran shot) yang disengaja. Satu nilai yang diulang terus membuat semuanya sama berat dan monoton.

"Rapi" di sistem ini berarti keteraturan sistem, bukan simetri atau keseragaman; definisi lengkapnya di `../desain/konten-statis.md` §Arti rapi.

## Cara memutuskan

1. **Mulai lega, lalu kurangi ruang** sampai kelompok terbaca; lebih mudah daripada membuka ruang di layout yang sudah sesak.
2. **Habiskan keberanian di satu tempat**: satu titik diperkuat (ukuran, warna, gerak), sisanya tenang.
3. **Tentukan jenis keseimbangan** dari rasa brief: simetris untuk formal dan resmi, asimetris untuk dinamis, radial untuk satu pusat yang memancar.
4. **Beri setiap ruang kosong besar satu tugas** yang bisa ditulis dalam satu kalimat; ruang tanpa tugas dipersempit.
5. **Uji setiap teknik dengan tiga pertanyaan** sebelum dipakai (gradien, bayangan, kaca, 3D, serif, tekstur, efek gerak):
   - **makna**: membawa apa dari isi atau keadaan cerita?
   - **sistem**: aturan yang sama dipakai di seluruh hasil?
   - **takaran**: bila dikurangi setengah, apakah malah lebih jelas?
6. **Uji hapus**: elemen dihapus dan pesan tidak berkurang → hapus.
7. **Kenali pilihan bawaan** dan pakai hanya bila dipilih dengan alasan: latar krem + serif + aksen terakota; latar gelap + satu hijau menyala; deretan kartu identik dengan radius dan bayangan sama; label kapital kecil di atas setiap judul; gradien biru-ungu dan kaca di semua kartu; panah di setiap tombol; nomor 01/02/03 tanpa urutan nyata. Bila brief atau merek memintanya, ikuti brief.

## Angka bawaan

Bawaan, bisa diubah per proyek.

- Kedekatan: jarak di dalam kelompok ≤ 1x tinggi huruf blok yang lebih kecil (statis) dan seragam (selisih ≤ 25 %); jarak antar-kelompok ≥ 2x jarak di dalam kelompok.
- Ruang kosong tanpa tugas tertulis: ≤ 2x jarak antar-kelompok.
- Elemen pendukung ke teks utama: jarak ≥ 16 px pada kanvas 1080, opasitas atau kontras di bawah teks utama.
- Keseimbangan terukur: pusat berat visual (rata-rata posisi piksel dibobot kegelapan atau kekuatan warna) berada dalam sekitar 10 % lebar dari pusat optik untuk komposisi tenang; asimetri sengaja boleh lebih jauh bila pengimbangnya ditulis.
- Blok teks bertumpuk: baris terpendek ≥ sekitar 85 % baris terpanjang supaya blok terasa seimbang.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Judul besar di kiri atas, semua elemen lain juga di kiri; kanan kosong tanpa tugas | Elemen pendukung kecil di kanan bawah mengimbangi judul | Tanpa pengimbang, komposisi terasa jatuh ke satu sisi |
| Celah lebar antara judul dan subjudul yang dibaca berurutan | Judul dan subjudul rapat; celah lebar dipindah ke batas kelompok berikutnya | Celah dibaca sebagai batas kelompok |
| Semua jarak 24 px | Jarak 8 di dalam kelompok, 32 di antara kelompok | Ritme memperlihatkan struktur |
| Bayangan, gradien, dan kaca dipakai bersama di satu kartu | Satu material untuk benda sejenis, satu arah cahaya | Satu sistem terbaca sebagai disengaja |
| Ikon segitiga diletakkan tepat di tengah lingkaran secara matematis | Digeser sedikit ke arah ujungnya | Tengah optik berbeda dari tengah geometris |

## Cara mengecek

- **Uji juling** untuk keseimbangan dan kelompok: sisi mana terasa berat? kelompok mana menyatu?
- **Uji cermin**: balik render secara horizontal; komposisi yang hanya seimbang karena kebiasaan membaca akan terasa jatuh.
- **Hitung pusat berat** dari render bila perlu angka (skrip kecil atas citra abu-abu), bandingkan dengan pusat kanvas.
- **Ukur jarak** dalam dan antar-kelompok dalam px dari render; hitung rasionya.
- **Daftar ruang kosong besar** beserta tugasnya.
- **Jawab makna/sistem/takaran** untuk setiap teknik yang dipakai; tulis jawabannya di catatan keputusan.
- **Cek makna per elemen**: setiap penunjuk, label, ikon, dan angka menyatakan hal yang benar. Elemen yang rapi tapi menunjuk benda yang salah tetap cacat.

## Beda penerapan per lapisan

- **Desain statis:** keseimbangan dan ruang kosong menentukan kesan rapi; elemen pendukung mengisi tepi tanpa menyaingi pemimpin.
- **UI:** repetisi dan perataan lebih penting dari keseimbangan dramatis; ritme jarak memisahkan bagian.
- **Slide/dokumen:** ritme antar halaman (padat, lega, padat) dan repetisi tata letak induk; satu halaman jeda sebelum bagian penting.
- **Video:** keseimbangan berubah tiap momen dan bisa dipakai untuk arah (orang di sepertiga kiri melihat ke kanan memberi ruang bagi grafis di kanan); ritme datang dari ukuran shot, durasi beat, dan gerak.

## Kode sumber

L01, L02, L03, L04, D01, D03, D06, D07, R01, R02, K. Arti kode: `../SUMBER.md`.
