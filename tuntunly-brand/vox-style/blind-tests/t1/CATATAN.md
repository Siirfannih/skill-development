# Catatan uji buta vox-vector-draw
Durasi: sekitar 1 menit sejak baca SKILL.md sampai kedua PNG jadi (satu putaran revisi per adegan). Hanya membaca SKILL.md, lib/, harness/, examples/ (dan working-with-irfan). rounds/, out/, SURVEI.md, projects/ tidak dibuka.

## Perintah render
`cd claude/vox-vector-draw && node blind-test/render.mjs` (skrip saya, salinan jalur harness/render.mjs: esbuild bundle -> renderToStaticMarkup -> Chrome headless 1080x1920). Perintah resmi `node harness/render.mjs out <sheet>` hanya merender SHEETS di sheets.tsx; menambah adegan berarti mengedit sheets.tsx, yang bukan milik uji ini, jadi saya menyalin skripnya.

## Bagian yang membingungkan / kurang
- Tidak ada cara merender file adegan sendiri tanpa mengedit harness/sheets.tsx atau menyalin render.mjs. Usul: render.mjs menerima `--entry file.tsx` (modul yang mengekspor SHEETS).
- Tidak ada rumus "meja + buku + tangan" untuk orang duduk membaca. DeskScene hanya memberi pola mengetik; pose menunduk saya karang dari POSES.sitType dengan torso/head ditambah (tangan tetap di posisi mengetik, buku diletakkan di bawahnya). Pose `sitRead` ada tapi tangannya melayang di udara untuk meja yang dipasang via handPositions; tidak dijelaskan kapan dipakai.
- Rumus `overhang` hanya ada di sheets.tsx (SeatedAt), bukan di SKILL.md atau DeskScene; saya salin dari sana. DeskScene memakai overhang konstan 180.
- Satuan Book/Coins/Shop: size "satu dimensi" tapi tidak ada tabel ukuran relatif ke orang. Saya menebak: Book open size 230 ternyata terlalu besar (lebih lebar dari badan), 150 pas. Shop 700 px lawan orang 780 px: pintu hampir setinggi orang, cukup tapi tertebak.
- Tidak jelas cara membuat latar malam. Tema hanya punya `paper`; saya memakai `cloth.blue.shade`/`line` dan `dark` sebagai dinding/lantai malam. Bukan aturan "satu hue + netral" yang dicek.
- Pegang koin: `holdR` ada di Character tapi hanya contoh Phone; pose untuk "menghitung koin" harus saya cari lewat reach() dengan tebakan target dan tanda bend (3 percobaan; bend 1 jadi tangan menunjuk ke samping, -1 menyilang dada).
- `Coins` size = diameter koin, jadi di tangan harus sekitar 70, tapi di tangan tetap terbaca kecil.
- Kisi/penempatan: SKILL.md tidak menyebut komposisi vertikal 1080x1920 (kepala di sepertiga bawah, ruang kosong atas), jadi bagian atas frame kosong di kedua adegan.

## Komponen yang tidak ada
Tangan "menghitung" (jari menjepit koin), counter/etalase warung, pose berdiri membungkuk, jam dinding, kaki langit/jendela (jendela dan bulan saya gambar dengan rect/circle biasa), efek cahaya lampu selain kerucut DeskLamp (lingkaran halo saya gambar sendiri).

## Penilaian jujur
Skill cukup jelas untuk menghasilkan orang, meja, kursi, lampu, dan toko yang on-style tanpa konteks lain: dua gambar jadi dengan lebih sedikit dari satu putaran perbaikan besar, dan semua teknik tanpa outline, satu shade, grain, tiga-perempat kepala terbawa dari lib. Hasil saya sendiri: adegan 1 (pelajar malam) paling berhasil, terbaca langsung; kekurangannya buku terasa bersandar di perut, lantai dan dinding hampir satu nilai, bagian atas frame kosong dan jendela mengambang. Adegan 2 lebih lemah: tangan pemilik warung ditekuk menyilang dada dan koin di telapak sangat kecil, jadi "menghitung koin" kurang terbaca; orang menutup separuh etalase, matahari hanya lingkaran kuning polos, dan tumpukan koin di lantai tidak punya alasan cerita. Kualitas belum setara karya terbaik skill; tangan dan gestur adalah titik terlemah.
