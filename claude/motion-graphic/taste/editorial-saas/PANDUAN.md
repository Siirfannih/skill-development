# Taste: editorial SaaS (calon arah `EDITORIAL_SAAS`)

> PANDUAN R&D, bukan aturan. Tidak mengikat gerbang atau SKILL.md.

Sumber: `madebyveduboi.mp4` (51,8 dtk, 1276x718, 24 fps). Metode: `extract-taste` untuk video (still ffmpeg 4 fps seluruh video, lembar kontak tiap 2 dtk, 8 still penuh, deteksi cut `scene>0.25`, ukur piksel PIL). `measure.mjs` tidak dijalankan (cukup PIL); tanda `[ukur]` = dari piksel, `[≈]` = dari mata. Nilai di `tokens.css`.

**Rasa:** tenang, hangat, "majalah"; serif besar yang dirakit kata demi kata di atas krem pastel; UI produk nyata sebagai bukti; selang-seling krem terang dan espresso gelap.

## Palet per peran (lihat tokens.css)
| Peran | Nilai | Catatan |
|---|---|---|
| ground terang | `#f5f0f2` [ukur] | 86-100% piksel di adegan teks |
| ground gelap | `#403127` [ukur] | adegan kolase kartu, kutipan foto |
| ink | `#261d1b` [ukur] | bukan hitam murni |
| aksen kata | pink `#f0c9e0` [≈] di gelap; rose `#cf8fa3` [≈] untuk coretan | satu aksen, dipakai 1 kata per headline |
| masuk | periwinkle `#6f7bab` [≈] | warna kata saat baru muncul, lalu jadi tinta |
| noda gradien | lime-krem ke pink-lilac, `#f3e6e5` [ukur] | blur besar di belakang teks, intensitas rendah |

## Huruf
- Display: serif transisional, berat reguler, bukan bold. Nama ≈ (Instrument Serif / Newsreader / Tiempos; tidak dapat dipastikan). **Padanan: Instrument Serif (ADA di `fonts/instrument-serif`) atau Source Serif 4.**
- Ukuran headline [ukur]: tinggi-x 23 px, ascender-ke-baseline 34 px pada 1276 px lebar ≈ **font ≈50-54 px (±4,0-4,2 % lebar; ±78 px pada 1920)**, jarak baseline 57-58 px ≈ **line-height 1,1**. Tracking rapat ≈ -0,01em [≈].
- **Italic emfasis:** kata `calendar`, `spreadsheet` diitalic. Tinggi-x italic 24 px vs roman 23 px [ukur] = **1,00-1,05x, BUKAN 1,14-1,16em** seperti di brief. Rasa "lebih besar" datang dari bentuk italic, bukan ukuran. Bila preset memakai 1,14em, itu pilihan sendiri, bukan hasil ukur dari ref ini.
- UI mini: sans netral (Inter-like), semibold 600 untuk judul kartu, ±32 px untuk judul daftar pada 1276 [≈ dari tinggi kapital 23 px]; baris data ±21 px, angka tebal 600-700.

## Skala tipe (1276 px lebar)
| Peran | Ukuran | Berat |
|---|---|---|
| headline serif | ≈50-54 px (4,1 % W), lh 1,1 | 400, roman + italic pada 1-2 kata |
| judul kartu UI | ≈32 px | 600-700 |
| baris UI | ≈21 px | 400, angka 700 |
| label mikro di kartu foto | ≈9-11 px | 400 |

## Momen signature (timestamp; ±0,25 dtk kecuali dicatat)
| t (dtk) | Momen | Bukti |
|---|---|---|
| 0,25-3,3 | Headline dirakit **kata demi kata** (±1 kata per 0,25-0,3 dtk, ikut ucapan): kata baru bergeser ±10-20 px dari atas/bawah, berwarna periwinkle, menjadi tinta dalam 2-3 frame 4 fps (≈0,5-0,75 dtk). Coretan tangan merah muda tergambar 2,0-3,0 dtk. Keluar: kata berserakan keluar + blur ±3,25 dtk | still 4 fps n=1..13 |
| 3,44 (cut) | Ke espresso: kolase 4 kartu (email, strip koleksi, post sosial, halaman web) muncul bergantian 3,5-4,5 dtk. Foto **memuat dari blur pastel iridescent (lilac/biru) ke tajam ≈0,75 dtk** | still n=14..21 |
| 5,36 (cut) | Teks `across` + deretan ikon bulat yang menambah satu per satu ("or a ton of other apps") | lembar kontak 6-8 dtk |
| 10-12 | Foto penuh dengan teks di atasnya; 12,0 (cut) foto di dalam bingkai espresso dengan garis konstruksi, teks serif putih + kata aksen pink (`place?`) | still 12,5 |
| 22,5-24 | UI melayang di atas foto yang dikaburkan dan ditint lilac (kaca), kursor tangan kartun | still 20,5 |
| 24-28,4 | Judul pink di antara 4 titik sudut (kotak seleksi), lalu daftar produk UI penuh dan **klik tombol dengan kursor tangan** (28 dtk) | still 26,5 |
| 30,7-39 | Kolase kartu miring di espresso; kartu UI putih di atas foto penuh dengan foto polaroid berserakan miring; 36,5 `Execute like [chip kaca gradien] bigger` | still 33,0 / 36,5 |
| 40-48 | Kata memudar kiri ke kanan dari abu ke tinta; daftar integrasi blur-in di sisi kanan, ikon pusat dengan cincin konsentris | lembar kontak |

**Cut keras (scene>0.25):** 3,44; 5,36; 11,96; 12,0; 22,52; 23,92; 28,44; 30,72; 32,88; 39,32; 49,52 (≈12 dalam 51,8 dtk, ±14/menit). Banyak peralihan lain adalah morf/masking, bukan cut.

## Kamera / gerak
- Hampir seluruhnya 2D datar (tanpa kedalaman). Adegan UI melakukan geser pelan dan zoom-out ringan (18-21 dtk papan Kanban digeser) [≈].
- Entri 0,5-0,75 dtk (12-18 frame @24) kurva ease-out panjang [≈, tidak dapat dipastikan]. Stagger kata 0,25-0,3 dtk.
- Hold: adegan teks 2-3,5 dtk; adegan UI 5-10 dtk; tidak ada frame beku total (selalu ada gradien melayang, titik berkedip, kotak krem berkelip).

## Lapisan permukaan (tekstur) yang terlihat
- Garis konstruksi 1px sepanjang tepi, inset ≈2,8 % dari tepi (≈35 px kiri, ≈36 px atas pada 1276x718) [≈]: putih ±25 % di espresso, abu di krem.
- Gugus titik "dither" ±60x60 px di pojok kiri-bawah; blok garis diagonal ±150x200 px di pojok kanan-bawah [≈].
- Kotak kecil krem/pink/gradien (±30-50 px) yang berkedip sebagai "konfeti" di pinggir.
- Kartu UI di krem: putih dingin, garis tepi 1px, radius ≈12-16 [≈]; di espresso: tepi tegas tanpa bayangan.

## Pola yang bisa dipakai
1. **Headline rakit kata:** satu kata per ±0,28 dtk, masuk dari offset ±12 px berwarna sekunder lalu menyatu ke tinta; 1-2 kata emfasis italic + satu kata aksen berwarna.
2. **Coretan tangan sebagai penutup:** setelah kalimat selesai, 1 garis bergelombang tergambar ±0,75 dtk lalu tertahan.
3. **Ganti ground sebagai ritme:** krem terang untuk pernyataan, espresso gelap untuk bukti kolase; cut tegas di antaranya.
4. **Media memuat dari blur:** kartu foto/UI mulai sebagai noda gradien pastel dan mengeras ≈0,75 dtk.
5. **Kursor tangan + klik** pada UI nyata (bukan hanya panah).
6. **Chip kaca gradien** sebagai pengganti kata/logo di tengah kalimat ("Execute like [chip] bigger").

Catatan: ini bukan aturan. Logo, nama produk, foto, dan teks sumber tidak disalin. Tidak ada aset sumber di worktree.
