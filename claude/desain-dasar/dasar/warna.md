# Warna: peran, relasi, dan kontras

Dibuka saat memilih atau menilai palet, aksen, warna teks, warna di atas foto, atau mode gelap.

## Inti

Warna bekerja sebagai **peran**, bukan kumpulan contoh warna. Setiap warna di hasil akhir punya tugas: kanvas, tinta, aksen, status, data, atau suasana dunia. Warna tanpa tugas adalah hiasan dan biasanya membuat hasil terlihat seperti template.

Tiga sifat warna (klasik): **hue** (merah, biru, dst.), **terang** (value/lightness), dan **kekuatan** (chroma/saturasi). Terang melakukan sebagian besar kerja hierarki dan keterbacaan; karena itu desain yang baik masih terbaca saat diubah ke abu-abu. Hue dan kekuatan membawa makna dan rasa.

Relasi hue (klasik) adalah cara memilih pasangan, bukan rumus kecantikan:
- **monokromatik**: satu hue, beberapa terang; tenang, mudah konsisten;
- **analog**: hue bertetangga; hangat dan menyatu;
- **komplementer**: hue berseberangan; aksen paling kuat, mudah berlebihan bila luasnya sama;
- **split-komplementer dan triad**: lebih ramai; butuh satu hue yang jelas dominan.

Dua gejala persepsi yang sering menipu: **kontras simultan** (warna yang sama tampak beda di latar berbeda, jadi nilai dicek di tempatnya) dan **suhu** (hangat terasa maju, dingin dan pucat terasa mundur; dipakai untuk kedalaman, lihat `../video/lapisan-kedalaman.md`).

## Cara memutuskan

1. **Cek merek workspace dulu.** Ada palet merek: pakai perannya, jangan menambah hue baru tanpa alasan. Tidak ada: tanyakan rasa yang diinginkan (`../bertanya.md`) atau ajukan dua sampai tiga arah dengan alasan.
2. **Susun dalam abu-abu dulu.** Hierarki harus sudah terbaca dari terang-gelap; warna ditambahkan terakhir.
3. **Isi peran**: kanvas dan permukaan; tinta utama dan tinta kedua; aksen (aksi, fokus, seleksi); garis dan pemisah; status (sukses, peringatan, galat, info) bila ada keadaan nyata; kategori data bila ada grafik.
4. **Pilih relasi hue** dari rasa brief: satu hue dominan, sisanya netral atau pendukung, aksen langka.
5. **Atur terang dengan ruang warna persepsi** (OKLCH atau sejenis): naik-turun terang lewat L, kurangi kekuatan di dekat putih dan hitam supaya tidak menyala kotor.
6. **Satu warna satu makna** di seluruh hasil. Makna tidak hanya dibawa warna; tambahkan label, ikon, bentuk, atau posisi.
7. **Ukur kontras** setiap pasangan teks-latar yang nyata, termasuk teks di atas foto dan gradien (ukur di bagian terburuk).
8. **Mode gelap didesain sendiri**: urutan permukaan dari gelap ke lebih terang, bukan membalik tema terang. Teks terang di latar gelap butuh sedikit lebih banyak jarak baris dan berat.
9. **Nama token**: nilai mentah dinamai menurut nilainya (`biru-600`), peran dinamai menurut tugasnya (`tinta-kedua`); elemen hanya memakai nama peran, supaya tema bisa diganti tanpa menyentuh elemen.

## Angka bawaan

Bawaan, bisa diubah per proyek, kecuali ambang kontras yang merupakan batas keterbacaan.

- Kontras teks isi ≥ 4,5:1; teks besar (≥ 24 px reguler atau ≥ 18,7 px tebal) ≥ 3:1; ikon bermakna, batas kontrol, dan indikator fokus ≥ 3:1 (WCAG 2.x AA).
- Palet kerja: 4 sampai 6 nilai bernama peran, ditambah warna status bila perlu.
- Proporsi kasar dominan / pendukung / aksen sekitar 60 / 30 / 10 luas. Aksen paling banyak sekitar seperempat luas; makin langka makin kuat.
- Hue bermakna per tampilan: sering cukup 1 sampai 2 plus netral.
- Gradien: dua hue yang jelas berbeda hue atau terang, interpolasi di ruang persepsi; bukan satu nada ragu-ragu yang terbaca kusam.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Tiap kartu diberi warna berbeda "biar meriah" | Kartu netral; satu warna aksen untuk yang aktif | Aksen kuat karena langka |
| Status galat hanya ditandai merah | Merah + ikon + teks "gagal disimpan" | Sekitar 1 dari 12 pria sulit membedakan merah-hijau |
| Teks abu muda di atas foto langit | Teks di bidang solid atau scrim; kontras diukur di area paling terang foto | Foto berubah terang di tiap titik |
| Mode gelap = warna terang dibalik | Permukaan gelap bertingkat, aksen diturunkan kekuatannya | Warna kuat di latar gelap menyilaukan |
| Palet referensi dipakai apa adanya | Relasi dan proporsinya dipelajari, hue diambil dari merek user | Warna referensi adalah identitas orang lain |

## Cara mengecek

- **Rasio kontras dihitung**, tidak ditaksir: alat juri kontras repo (`claude/vibedesign/juri/README.md`) atau penghitung WCAG apa pun. Bila keduanya tidak ada, hitung sendiri dari warna piksel render dengan rumus luminans relatif WCAG (skrip kecil). Angka yang tidak diukur tidak dilaporkan.
- **Uji abu-abu**: desaturasi render; urutan baca harus tetap sama.
- **Simulasi buta warna** (protan, deutan): makna tetap terbaca.
- **Hitung aksen**: berapa tempat memakai warna aksen per tampilan; lebih dari satu tugas = periksa ulang.
- **Uji tukar merek**: ganti palet ke merek lain secara mental; bila hasil masih "jadi", warnanya belum membawa identitas atau makna.

## Beda penerapan per lapisan

- **Desain statis:** warna boleh menguasai wilayah besar dan membawa suasana; aksen tetap satu tugas.
- **UI:** netral dominan; warna mengode aksi, seleksi, status, dan arah. Dua tema (terang dan gelap) masing-masing diperiksa.
- **Slide/dokumen:** palet sama di semua halaman; warna menandai bab atau seri data yang sama di setiap grafik.
- **Video:** warna mengikuti babak cerita (perubahan warna menandai perubahan keadaan); satu dunia warna dan cahaya per babak. Footage di-grade supaya suhu dan terangnya cocok dengan grafis (`../video/talking-head.md`). Kontras teks diukur di frame terburuk, bukan frame rata-rata. Aksen merek hanya di grafis; footage tidak diwarnai aksen.

## Kode sumber

L01, L02, L03, L04, L05, D01, D02, D04, D07, R02, R05, R12, K. Arti kode: `../SUMBER.md`.
