# Catatan uji buta 2 (vox-vector-draw)

Waktu: sekitar 25 menit dari baca sampai tiga PNG final (3 putaran render). Hanya SKILL.md, lib/, harness/, examples/ yang dibaca.

Perintah: `node harness/render.mjs blind-test-2 --entry blind-test-2/scenes.tsx` (dari claude/vox-vector-draw), lalu `python3 harness/kosong.py <png>` (3x LULUS) dan `npx tsc -p .` (bersih). Sumber: `scenes.tsx` (SHEETS 3 adegan).

## Yang membingungkan / kurang di SKILL.md
- Tabel §3.6 tidak punya baris "memasukkan ke wadah"; `countCoins` menaruh koin 100 px di atas meja, jadi koin tidak bisa jatuh ke celengan. Saya harus menulis pose sendiri lewat `reach()` dan mencoba tiga target (-168, -119) sampai pas. Perlu preset atau resep "tangan di atas objek setinggi X".
- `Fitted` diekspor tetapi tidak bisa meneruskan `holdR`/`layer` dengan jelas; saya membuat pembungkus sendiri.
- §10 menyebut `Counter` untuk "warung" dan `DeskFront` untuk meja duduk; meja dapur untuk orang BERDIRI tidak ada. Saya memakai `DeskFront` dengan `standingBehind` (jalan, tetapi laci/handle berbentuk meja kerja, bukan meja dapur).
- §10 bilang tinggi sosok duduk ≈ 1300; dengan sisi layar 1080 meja terpotong dan lampu hampir keluar frame. Saya turunkan ke 1120.
- Tidak ada panduan dua orang berdampingan dengan prop di tengah (lebar tubuh ±330 px pada tinggi 1180 -> dua figure + papan tidak muat 1080 tanpa saling tindih/terpotong).
- `Coins` ada di index tetapi tidak disebut di SKILL.md; `size` Coins vs jumlah tumpukan tidak jelas.

## Yang saya tebak
- Arah `facing` DeskLamp, ukuran lampu terhadap buku, waktu jam (jam desimal: 11.75 = 23:45).
- Sudut `shoulderR` untuk menunjuk papan (80/90/99 dicoba; jari menabrak teman di 80-99).
- Warna Window: mode "day" memberi langit ungu-pucat, terasa janggal untuk "pagi"; saya pakai apa adanya.

## Komponen yang tidak ada (digambar sendiri di scenes.tsx)
Celengan (babi), Whiteboard (papan tulis), meja dapur. LightPool dicoba lalu dibuang (bulatan besar di dinding tampak aneh bersama kerucut lampu).

## Penilaian jujur
Adegan 1 dan 2 on-style dan terbaca (jam 23:45, bulan, lampu; hijab + celengan + koin menyentuh slot), datar, tanpa kontur, grain ada. Kelemahan: kerucut lampu kuning menutupi sebagian buku; tangan ibu memegang koin tampak kaku dan lengan baju "bantalan bahu" menggembung (limit yang diakui skill); celengan agak kecil dibanding kepala. Adegan 3 paling lemah: dua tokoh terlalu lebar untuk papan di frame 9:16, jari penunjuk mengenai bahu teman, bukan garis grafik; pose `think` untuk teman memberi tangan menyilang yang aneh, dan kedua tokoh terpotong tepi. Saya menilai 1 ≈ 7/10, 2 ≈ 7/10, 3 ≈ 4/10; tanpa pemeriksaan visual gambar 3 akan lolos kosong.py padahal komposisinya cacat, jadi skrip tidak menangkap tabrakan.
