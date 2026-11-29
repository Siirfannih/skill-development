# Uji buta 7: catatan

Waktu: ±25 menit total (±8 menit membaca EASY.md + katalog + API, ±15 menit merakit dan 3 ronde per adegan). Bukan 1 ronde perbaikan seperti EASY.md langkah 8; tiap adegan 2–4 render.

## Bagian EASY.md yang membingungkan
1. Contoh EASY.md memakai `fill: true` untuk dua orang di Exchange. Dengan `fill` kasir terpotong tepi kiri (EDGE); tanpa itu aman. Tidak jelas kapan `fill` dipakai selain "anak sendirian".
2. Tidak ada jalur untuk **duduk di meja dengan laptop**. Katalog hanya menulis "seatedSide() (SKILL §3.5)", jadi saya terpaksa membuka SKILL.md §3.5 dan `harness/sheets.tsx` `SeatedAt` (di luar daftar "baca hanya"). Hasil: perakitan `seatedSide` + `typeOn` + `holdIt` manual, bukan `act()`. Perlu `act(p, "type", { prop: Laptop })` atau templat "HeroSeated".
3. Template `HeroAtWork` meminta FILL ≥55 % padahal untuk orang duduk tinggi tampak hanya ±46 % pada H=1100. Harus menaikkan tinggi ke 1360 (meja terpotong tepi kanan). EASY.md melarang memindah slot >5 %, tapi tidak menyebut tinggi di luar slot boleh atau tidak. Saya mengambilnya boleh (slot `hero` tidak diubah, hanya `person()` diberi tinggi lain).
4. `exchange` tidak menjelaskan pilihan anchor untuk benda kecil: `from:"pinch", to:"center"` membuat dua tangan bertumpuk (TOUCH 400 px² dan HERO 50 %). Saya pindah ke `to:"base"`.
5. `Cast` punya dua bentuk (grup lapisan vs `<Cast.Rina/>`), dan prop `back` hanya muncul di komentar `lib/shots.tsx`, bukan di EASY.md. Saya memakainya (meja di belakang tubuh).
6. Caption panjang terpotong (lebar kotak teks tidak dicek `--check`). Tiga kali caption saya terlalu panjang; harness tidak memberi peringatan.
7. `HeroAtWork` tidak mencantumkan bahwa `surface` tidak ada kalau `crouch`; dan `L.surface` tidak dipakai untuk adegan duduk.

## Aset yang tidak ada
- **Kakek**: tidak ada anggota cast lansia laki-laki (`wati` nenek). Saya pakai `joko` + `hair: "grey"` + `glasses` (override prop Character, bukan menggambar). Tidak menulis REQUEST.md karena nenek bukan pengganti; ini kompromi. Layak jadi REQUEST: `kakek` (elder pria).
- **Kafe**: tidak ada set kafe (meja kafe, rak kopi, counter bar). Saya pakai `Window`, `WallClock`, papan "KOPI" (persegi + teks, bentuk sederhana), tapi hasilnya masih terbaca "kamar kerja malam", bukan kafe.
- **Meja kecil/stool** untuk celengan: dibuat dari dua persegi (bentuk latar sederhana, diizinkan).
- **Laptop depan/serong**: hanya `LaptopSide`.
- REQUEST.md: tidak dibuat (semua kebutuhan punya pengganti terdekat); kakek dan set kafe dicatat di sini.

## Penilaian jujur (hasil render sendiri dilihat di 100 %)
- **Adegan 1 kakek: 7.5/10.** `--check` LULUS. Tangan anak menjatuhkan koin tepat di slot, kakek menyodorkan koin berikutnya, komposisi bersih. Kekurangan: koin kakek tidak bersentuhan dengan anak (hanya "menawarkan", bukan "menyerahkan"); kakek bergaya joko (kulit gelap, kaos hijau) dengan rambut abu-abu saja; jendela di tengah bersaing dengan tangan; ekor celengan tersembunyi.
- **Adegan 2 kasir: 6.5/10.** `--check` GAGAL satu: HERO Receipt 31 % tertutup tangan (batas 15 %). Penyebab: struk kecil (≤0.14 H) dan dua tangan memegang kedua ujung; saya coba 6 kombinasi bentuk tangan, ukuran, tinggi: pinch/pinch terbaik. Tidak saya akali dengan menghapus `hero`. Kekurangan lain: lengan dekat kasir tampak besar dan pucat, tas belanja menumpuk badan pembeli di tepi kanan dan lebih menarik mata daripada struk.
- **Adegan 3 mahasiswa kafe: 6.5/10.** `--check` LULUS (FREE: tangan kiri mengetik, memang tanpa kontak terukur). Orang, laptop, mug terbaca, malam jelas. Tapi: bukan kafe (ruang kosong, kursi kantor), lengan terlalu lurus/panjang, mug melayang tanpa permukaan, bawah frame kosong.
- Rata-rata ≈ 6.8/10, di bawah target 8.
