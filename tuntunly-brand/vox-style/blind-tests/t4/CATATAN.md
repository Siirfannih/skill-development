# Uji buta 4: catatan

Perintah (dari folder vox-vector-draw):
`node harness/render.mjs blind-test-4 --entry blind-test-4/scenes.tsx --check`
`python3 harness/kosong.py blind-test-4/<adegan>.png`   `npx tsc -p .` (tanpa keluaran)
Hasil akhir: --check LULUS untuk 3 adegan; kosong.py LULUS untuk 3; ukuran 1080x1920. 3 putaran render (draf, perbaikan, perbaikan kecil).
Waktu: sekitar 20-25 menit kerja (estimasi; pewaktu otomatis saya tidak andal). Sebagian besar untuk membaca lib (~2.300 baris) karena SKILL.md tidak memuat API scene/room/outdoor.

## Membingungkan / kurang di SKILL.md
- SKILL.md §1 menyebut `themes/` seolah folder di akar; sebenarnya `lib/themes/`. Satu kali ls sia-sia.
- Tidak ada tanda tangan (signature) komponen scene: `Window` (origin = bawah-tengah, `y` = dasar ambang, anak `Sun` memakai koordinat relatif dari ambang), `KitchenCounter`, `Sun`, `Mountains` hanya terbaca dari kode. Sun di dalam Window: y relatif aneh (negatif ke atas), saya tebak -230.
- `holdR/holdL`: rotasi prop ikut sudut tangan (`k.ha`) dan pivot di grip. Cara menetralkan (keranjang tegak) tidak dijelaskan; saya mencoba dua tanda rotate, hasil keranjang tetap miring ~10 deg dan gagang tidak di atas tangan. Perlu satu kalimat: "prop menggantung = rotate(-sudutTangan)" atau helper `hang`.
- Tidak ada resep "dua tokoh di sisi berlawanan counter" (barista di belakang, pelanggan di depan, urutan gambar, tangan pelanggan ke counter). §10.1 hanya papan tulis. Saya tebak: pelanggan view side + flip, feet 92 px lebih rendah, digambar setelah counter.
- Pose `bow` side-view hanya berlengan tergantung; tangan pelanggan harus saya atur dengan `handAt`, hasil tangan tampak terkulai (bukan menyodorkan). Tidak ada pose "menerima/menyerahkan".
- `data-vox-hero` hanya dijelaskan lewat Phone; saya memakainya pada elemen sendiri (tag harga, ikan) dari membaca check.js/Phone. Sebaiknya disebut: "atribut ini bisa dipasang di grup apa pun".
- `Sun` tanpa `halo={false}` terlalu besar di jendela kecil; ukuran relatif ke Window tidak tertulis.
- Teks (`<text>`): tidak ada panduan font/ukuran/stroke untuk tulisan di adegan (tag harga, papan lorong). Saya pakai Helvetica 800; tampak tegas tapi "LORONG 4" terpotong di kiri kotak (lebar teks tebakan).

## Komponen yang tidak ada (digambar inline)
Cangkir+tatakan, pitcher/ketel tuang, mesin espresso (adegan 1); perahu (resep jukung di new-object.md hanya teks, tanpa kode), jaring+ikan, tali (adegan 2); rak supermarket, toples/kemasan, tag harga, keranjang belanja (adegan 3). Tidak ada kuah/aliran cairan: saya pakai satu stroke.
Tokoh: tidak ada apron/celemek; topi caping dan helm ada (headgear) dan bekerja baik.

## Penilaian jujur
Adegan 1 paling berhasil: komposisi dua tokoh, tuangan kopi terbaca, palet on-style; kelemahan: pitcher terlalu besar/mirip teko, tangan pelanggan lemas, counter oranye mendominasi bawah (shelf menolong). Adegan 2: topi dan nelayan bagus, tapi nelayan "berdiri" dengan tangan di depan paha; tarikan jaring kurang meyakinkan (tali tipis ke jaring yang seperti bola), perahu hanya satu bidang miring tanpa cadik/mata, laut jadi lilac (terbaca senja, cocok, tapi peringatan jenuh dari ramai.py muncul). Adegan 3: tag harga 12.900 vs 9.800 terbaca, hero lulus; kelemahan: keranjang miring dan gagangnya tidak menempel pada tangan, perbandingan kurang dramatis (tokoh tidak menatap rak jelas, mata dot). Secara keseluruhan ini lebih dari "model baru bisa on-style" (tidak ada gradien/outline, grain ada), tapi bukan tingkat produksi: saya akan beri 6/10; kegagalan terbesar ada pada prop buatan sendiri dan aksi tangan, bukan gaya.
