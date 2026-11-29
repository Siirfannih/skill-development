# Uji buta 3 — catatan

Perintah render (dari `claude/vox-vector-draw/`):
`node harness/render.mjs blind-test-3 --entry blind-test-3/scenes.tsx --check`, lalu `python3 harness/kosong.py <png>`, `npx tsc -p .`.
Semua adegan di `blind-test-3/scenes.tsx` (hanya mengimpor `../lib`). Dibaca: SKILL.md, lib/, harness/render.mjs, examples/DeskScene.tsx, references/multi-figure.md, themes/tuntunly.ts.

## Yang membingungkan / kurang di SKILL.md
- Tidak ada resep "orang berdiri memegang ponsel": `holdR` + `handAt` bisa, tapi telapak `hold` digambar DI DEPAN ponsel, jadi jari menutupi layar. Tidak dijelaskan bahwa ponsel harus digeser ke sisi atau bahwa `hold` bukan genggaman dari belakang.
- `Phone` selalu membawa layar dashboard bawaan dan tidak punya prop `screen` (hanya `Laptop`), padahal §4 menyuruh layar asli. Saya menggambar `RoutePhone` sendiri.
- `pointAt` pada target yang dekat bahu menghasilkan siku terlipat (sayap ayam, percobaan pertama). §10.1 hanya menyebut "tunjuk titik dekat aktor", tidak menyebut jarak minimum ≈ panjang lengan; saya memindah target ke pai kedua yang jauh.
- `layer="body"/"hands"`: `--check` menganggap dua layer sebagai dua tokoh dan melapor TOUCH palsu sampai kedua layer diberi `name` yang sama. Tidak tertulis.
- Gaya "bungkuk memanen": `POSES.bow` hanya untuk membungkuk di atas konter; tidak ada petunjuk memakai `handAt` untuk tangan ke tanah di tubuh yang `torso` diubah manual (saya set `torso: 36` lalu `handAt`). Berhasil, tapi tebakan.
- Tidak jelas apakah `FIG_9x16.standObject` (1150) cocok jika ada kendaraan; motor + orang menyempit di lebar 1080.
- Dua murid duduk berdampingan: tidak ada angka lebar `DeskFront`/`seatedFront` per figur; lebar dua meja saya cari dengan coba-coba (tinggi 600, meja 270).

## Yang saya tebak
Ukuran motor (roda r130, wheelbase 700 vs tokoh 1150), ukuran topi caping (0.27 H) dan posisinya lewat `torsoFrame().toScene(30,-450)`, helm (juga ditaruh lewat `toScene`), tinggi murid 600, posisi sawah (garis horizon 940, baris berperspektif `u^1.5`).

## Komponen yang tidak ada
Sepeda motor/skuter, helm, caping (topi), sabit, gunung/pegunungan, padi/rumpun tanaman, ladang, bundel jerami, pai pecahan, teks papan tulis (Whiteboard hanya punya grafik garis), bangunan latar kota generik (hanya `Shop`). Semua saya gambar inline dengan `rrect/roundPoly/capsule` + peran tema. Tidak ada props kepala (topi/helm) di `Character` sehingga posisinya harus dihitung manual.

## Waktu
Sekitar 3 menit 14 detik menurut `date` dari file awal sampai render akhir (angka jam dinding; tidak termasuk membaca dokumen sebelum penanda dibuat, dan penanda dibuat setelah membaca TASK/WORKER_RULES/SKILL). Tiga putaran render (satu per adegan 1–2, dua untuk adegan 3).

## Penilaian jujur
Adegan 2 paling berhasil: komposisi dari resep (papan, guru menunjuk, murid dengan layer body/hands) terbaca, lulus `--check` dan `kosong.py`, tapi dua murid agak kecil dan guru terlalu dominan, wajah murid nyaris tanpa ekspresi. Adegan 1 terbaca (kurir, helm, peta di ponsel, skuter), tapi tangan menutupi layar, helm tampak "mengambang" karena rambut/kepala tidak menyatu, skuter besar dan bagian badannya gumpalan oranye tanpa detail, dan komposisi didominasi blok bangunan latar pink/ungu yang bersaing dengan hero (ponsel). Adegan 3 terbaca sebagai petani panen di sawah dengan gunung, tapi paling jauh dari gaya Vox: sawah terlalu padat dan ramai (rumpun berulang jadi tekstur yang bersaing dengan figur), tangan/sabit kecil, bundel padi di tangan kiri tidak terlihat, dan gunung berbentuk kerucut halus yang agak generik. Semua `--check` lulus, tapi itu tidak menilai selera; saya menilai adegan 3 sebagai paling lemah dan adegan 2 sebagai on-style.
