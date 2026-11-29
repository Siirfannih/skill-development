# r8: tutup celah uji buta 2

Bahan: `blind-test-2/{scene1-student-night,scene2-saving,scene3-whiteboard}.png`, `CATATAN.md`, kritik koordinator butir 1-7.
Banding: `sebelum-sesudah.png` (pasangan uji buta 2 → r8 per adegan). Sheet komponen: `new-parts.png` (salinan diperkecil dari `out/new-parts-r8.png`).
Render + cek: `node harness/render.mjs rounds/r8 --entry rounds/r8/scenes.tsx --check`; log lengkap di `cek.txt`.

## Butir kritik → penanganan
| # | Celah | Penanganan | Bukti |
|---|---|---|---|
| 1 | Dua tokoh + papan: jari menabrak bahu teman, tokoh terpotong tepi, papan tertutup | `pairAtBoard` (resep: penunjuk di depan satu sisi, teman 0,9 × dan 60 px lebih tinggi di sisi lain, area tulis papan DI ATAS bahu), `pointAt(c, X, Y)` (sudut lengan dari titik sasaran, kepala ikut menoleh), `whiteboardSlot().point()`; cek baru `render.mjs --check` (sampel geometri asli per bagian tubuh: EDGE, TOUCH, HEAD, FOCUS). SKILL §10.1, `references/multi-figure.md`, VX20 | `cek.txt`: adegan 3 uji buta 2 GAGAL (torso/lengan teman terpotong tepi, `handR` penunjuk menyentuh torso teman 912 px²); r8 LULUS (papan 15 % tertutup = peringatan saja) |
| 2 | Aksi "memasukkan ke wadah" tidak ada | `handAt(c, which, X, Y, {hand, angle, fore})` (koordinat layar → pose, galat 0 px di sheet), `placeInto(c, slot)`, `piggySlot`; baris tabel aksi §3.6; IK default siku ke bawah | `new-parts.png` baris 1 (tiga target, "err 0 px") dan baris 2; adegan 2 koin di atas celah |
| 3 | Komponen hilang | `Whiteboard` (+ grafik `points`, `hero`), `PiggyBank`, `KitchenCounter` (rak terbuka berisi toples + panci), `Coins loose` + dok size/count, `Fitted` didokumentasikan meneruskan semua prop | `new-parts.png` baris 1-3 |
| 4 | Tabel ukuran: 1300 untuk duduk terlalu besar | `FIG_9x16` + tabel per jenis adegan di §10 (duduk depan 1280, duduk samping 1100, berdiri di meja 1220, + objek 1150, dua + papan 1000/900, kerumunan 720) | adegan 1 (1100), 2 (1220), 3 (1000/900) muat tanpa terpotong |
| 5 | Langit pagi ungu pucat | `day.sky` tema = biru merek + ⅓ hijau merek, saturasi dinaikkan; peran opsional `horizon` + `Window dawn` | `new-parts.png` baris 4 (r7 lilac / r8 siang / r8 pagi); adegan 2 |
| 6 | Kerucut lampu menutupi buku; LightPool janggal | `DeskLamp part="light" / "lamp"` (cahaya di belakang prop), aturan satu bentuk cahaya per lampu, VX22 | `new-parts.png` baris 3 kanan; adegan 1 |
| 7 | Bantalan bahu | Tutup lengan (cap) pada lengan berwarna bayangan dipotong di sisi dalam bila > 20° (clipPath: sisi luar pivot + di luar radius cap), menyatu dengan panel bayangan torso di semua rotasi | `new-parts.png` baris 4 kanan (0-150°); adegan 2 lengan kanan |

## Sub-putaran
- **r8-1** (render pertama): adegan 3 GAGAL cek sendiri: teman terpotong tepi kanan, papan 41 % tertutup (papan terlalu rendah); adegan 2 lengan terlipat "sayap ayam" (siku setinggi bahu, slot terlalu dekat bahu) dan meja dapur = blok hijau besar (`kosong.py` GAGAL 1224-1920). → papan dinaikkan ke garis bahu teman, margin tepi 0,22-0,25 × tinggi, rak terbuka di meja dapur, warna meja diredam (sky) supaya celengan jadi fokus.
- **r8-2**: adegan 3 LULUS; adegan 2 siku masih naik. → `handAt` memilih siku di sisi bawah garis bahu→tangan secara bawaan (VX21); celengan digeser ≥ 0,2 H dari bahu.
- **r8-3**: lengan bawah ke atas lalu tangan menggantung terbalik (pergelangan patah). → sudut tangan 40° (jari serong ke bawah). Di sheet: titik tengah `handAt` galat 87 px → iterasi sudut tangan tidak konvergen dan pose akhir dihitung dari sudut lama; diganti iterasi teredam + solusi akhir dari sudut final (galat 0 px). Sheet sendiri juga GAGAL `--check` (tokoh baris 4 saling sentuh) → dijarakkan: cek bekerja untuk sheet juga.

## Penilaian jujur (r8)
- Adegan 1 ≈ 8/10: cahaya kini di belakang buku, jam 23.45 + bulan. Sisa: tangan baru menyentuh kertas, bukan buku; dinding atas cukup kosong (zona caption).
- Adegan 2 ≈ 8/10: koin tepat di atas celah, siku turun, meja dapur terbaca dapur. Sisa: tokoh lebih kecil dari uji buta (meja dapur memakan bawah frame); bahu kanan masih ada takik kecil pada crop 100 %.
- Adegan 3 ≈ 7,5/10: jari tepat di titik lonjakan, tak ada tabrakan/terpotong, papan terbaca. Sisa: tokoh lebih kecil (1000/900) dan lantai bawah 25 % agak sepi; teman membaca catatan, bukan menatap papan.
- Cek tidak menilai selera (urutan pandang, ekspresi); bukti sebenarnya tetap uji buta 3 oleh model baru.
