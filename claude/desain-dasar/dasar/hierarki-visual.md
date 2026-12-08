# Hierarki visual: mata jatuh di mana, lalu ke mana

Dibuka saat menyusun urutan baca, atau saat hasil terasa ramai tapi tidak jelas mulai dari mana.

## Inti

Hierarki adalah urutan yang dilalui mata. Penonton memberi sekitar satu lirikan sebelum memutuskan lanjut atau pergi; dalam lirikan itu mereka harus menangkap satu hal dulu (pemimpin), lalu yang kedua, lalu sisanya. Bila dua elemen sama kuat, mata ragu dan pesan hilang. Masalah ini tidak bisa diselesaikan dengan gerak, hiasan, atau warna tambahan; yang memperbaikinya adalah memilih satu pemimpin.

Hierarki tidak dibuat oleh ukuran saja. Mata membaca gabungan beberapa sinyal: ukuran, berat huruf, kontras terang-gelap, warna, posisi, ruang kosong di sekeliling (isolasi), dan, di video, urutan muncul.

## Cara memutuskan

1. **Tulis urutan baca 1 sampai n dari pesan**, bukan dari urutan file atau kerangka. Elemen 1 biasanya kata kunci atau visual bukti, jarang kalimat pengantar.
2. **Beri peran pada tiap elemen**: pemimpin, pendukung, keterangan, hiasan. Hiasan harus lolos uji hapus (`basic-visual.md`); yang tidak lolos dibuang.
3. **Bedakan tiap tingkat dengan minimal dua sinyal** sekaligus (ukuran + berat, ukuran + terang, posisi + isolasi). Satu sinyal saja mudah kalah oleh sinyal lain di dekatnya.
4. **Batasi jumlah tingkat.** Tingkat yang bertetangga harus terlihat jelas berbeda; dua tingkat yang nyaris sama dibaca sebagai salah ketik.
5. **Satu aksen untuk satu hal.** Warna paling kuat dipakai untuk pemimpin atau satu aksi utama, bukan disebar (`warna.md`).
6. **Taruh pemimpin di titik masuk mata.** Untuk bahasa kiri-ke-kanan: atas atau kiri pada halaman dan layar; pusat optik (sedikit di atas tengah) pada poster dan frame video.
7. **Bila isi memang setara** (perbandingan dua pilihan), jadikan pasangan itu satu kelompok pemimpin, lalu bedakan isinya di dalam kelompok.
8. **Bila dua elemen tetap berebut**, turunkan salah satunya (lebih kecil, lebih redup, pindah ke tepi, atau ke halaman/momen lain). Jangan menaikkan keduanya.

## Angka bawaan

Bawaan, bisa diubah per proyek.

- Tingkat ukuran teks per tampilan: paling banyak 3.
- Konten statis dan video: tinggi huruf tingkat 2 sekitar 0,4 sampai 0,5 kali tingkat 1 (rasio 2:1 atau lebih); tingkat 3 sekitar 0,2 kali.
- Video: dalam satu adegan, ukuran teks seragam (selisih ≤ 1,3x) atau melompat jelas (≥ 1,8x); lompatan ≥ 4x disimpan untuk titik balik.
- UI dan dokumen: skala lebih rapat, rasio antar langkah 1,125 sampai 1,333 (`font.md`), karena pembaca bekerja lama dan butuh stabilitas.
- Elemen besar atau berwarna kuat per tampilan: paling banyak 2, satu di antaranya pemimpin.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Judul, foto, dan tombol sama besar dan sama terang | Foto besar sebagai pemimpin, judul tingkat 2, tombol kecil tapi satu-satunya berwarna aksen | Mata butuh satu titik masuk; aksen langka tetap terlihat walau kecil |
| Kalimat pengantar "Tahukah kamu bahwa..." paling besar | Kata kunci paling besar, pengantar kecil di atasnya | Elemen 1 membawa isi, bukan basa-basi |
| Hierarki hanya dari ukuran; semua hitam tebal | Ukuran + berat + terang dikombinasikan | Satu sinyal mudah tertutup sinyal lain |
| Empat kartu berwarna berbeda berebut perhatian | Tiga kartu netral, satu kartu disorot sebagai pilihan aktif | Satu yang berbeda paling mudah diingat |

## Cara mengecek

- **Uji juling.** Perkecil render ke lebar sekitar 300 px atau blur 8 sampai 10 px. Sebut urutan yang masih terbaca; bandingkan dengan urutan rencana. Beda = gagal.
- **Uji satu lirikan** (statis dan video): lihat render sekejap, tutup, tulis apa yang tertangkap pertama. Harus elemen 1.
- **Hitung tingkat ukuran** teks dan jumlah elemen kuat per tampilan.
- **Ukur rasio** tinggi huruf tingkat 1 dan 2 dari render, bukan dari kode.
- Video: periksa urutan muncul di timeline; yang masuk lebih dulu dibaca sebagai lebih penting.

## Beda penerapan per lapisan

- **Desain statis:** kontras skala tajam; pemimpin sering satu kata atau satu visual bukti. Urutan baca bisa dibalik dengan sengaja (jawaban dulu) bila ditulis di rencana.
- **UI:** hierarki mengikuti prioritas tugas, bukan bawaan kerangka kerja. Satu aksi utama per panel; tingkat lebih rapat dan stabil antar layar.
- **Slide/dokumen:** satu gagasan per halaman; judul menyatakan kesimpulan. Peran tingkat (judul, isi, catatan) sama di semua halaman supaya pembaca tidak belajar ulang.
- **Video:** hierarki berlaku per momen dan juga dalam waktu. Satu lapisan frame fokus per momen (`../video/lapisan-kedalaman.md`); pemimpin masuk dulu dan bergerak paling jauh (`../video/gerak-kamera-transisi.md`).

## Kode sumber

L01, L02, L03, L04, D01, D06, D07, R01, R02, K. Arti kode: `../SUMBER.md`.
