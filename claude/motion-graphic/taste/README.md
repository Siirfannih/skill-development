# taste/: panduan R&D rasa visual (bukan aturan)

> PANDUAN R&D, bukan aturan. Tidak mengikat gerbang atau SKILL.md.

Pembaruan W2a (8 Des 2026): tiga arah `editorial-saas`, `clean-educator`, `tactile-creator` kini juga menjadi **preset opsional** di `pabrik/tema.ts` (`buatTema(brand, { preset })`) dan masing-masing punya `DESIGN.md` (format create-design-md; hanya netral, tanpa aksen). Koreksi terukur dibawa ke preset: italic aksen EDITORIAL_SAAS = 1,03em, bukan 1,14em.

## Memilih preset tanpa referensi baru
1. Mulai dari brief: apakah ada arah yang jelas? Tidak ada = jangan pakai preset; `buatTema(brand)` sudah cukup.
2. Cocokkan satu arah: SaaS/AI tenang dengan serif editorial = `EDITORIAL_SAAS`; pendidik di depan kamera + layar UI = `CLEAN_EDUCATOR` (rel progres `TalkingHeadProgressTrack`); kreator bermain, bingkai benda, kata kunci bertulisan tangan = `TACTILE_CREATOR`. Tidak ada yang cocok = tanpa preset (jangan memaksa).
3. Panggil `buatTema(brand, { preset: "NAMA" })`. Pilih satu; campuran ditolak. Aksen tetap warna BRAND.
4. Baca `taste/<slug>/DESIGN.md` untuk pola, ambil 1-3 saja. Timpa apa pun per proyek (`penimpa`, `netral`, `hurufDariBrand`); preset titik awal, bukan batas.
5. Butir `tema.belumDitentukan` (mis. font tulisan tangan) harus diputuskan atau dipakai fallback-nya secara sadar, bukan diabaikan.

Isi: hasil `extract-taste` (metode video: still ffmpeg + timing dari nomor frame) atas 4 referensi + 1 bedah lama. Setiap folder = satu `PANDUAN.md` + `tokens.css` kecil. Tidak ada frame, logo, nama merek, foto, atau font sumber di sini; frame mentah ada di `/mnt/storage/scratch-20261208/w0c/`.

| Folder | Sumber (R&D) | Cocok untuk | Status |
|---|---|---|---|
| `editorial-saas/` | `madebyveduboi.mp4` | produk SaaS/AI tenang, serif editorial, kolase UI | diukur + mata |
| `clean-educator/` | Zeel (bedah lama + 4 still) | talking-head pendidik + UI putih | diukur (bedah lama) |
| `tactile-creator/` | `editlobby.mp4` | kreator, hangat, benda 3D, tulisan tangan | diukur + mata |
| `earnedits/` | EarnEdits | tipografi kinetik, kursor berlabel | ringkas, 736x414 |
| `relyk/` | Relyk | montase padat, banyak gaya | ringkas |

## Cara memakai saat produksi (tanpa membedah ulang)
1. Pilih satu arah hanya bila brief membutuhkannya (opsional). Tanpa brief yang cocok: abaikan folder ini.
2. Baca `PANDUAN.md` bagian **Rasa**, **Pola yang bisa dipakai**, dan **Momen signature**; ambil 1-3 pola, bukan seluruhnya.
3. Bila ingin palet/huruf awal, salin nilai `tokens.css` ke `tema.ts` proyek sebagai **nilai proyek**, lalu ubah sesuka brief. Jangan menaruhnya di token default library.
4. Padanan font: pakai yang tertulis di `PANDUAN.md` (semua ada di `claude/motion-graphic/fonts/` kecuali tulisan tangan Caveat/Kalam). Jangan menyalin file font sumber.
5. Angka gerak (durasi, stagger, jumlah cut) adalah titik acuan; tentukan sendiri per proyek. Tidak ada batas yang dipaksakan oleh folder ini.
6. Jangan menaruh nama merek, teks, atau foto referensi pada layar video; tulis ulang konten dengan merek proyek.

## Usulan nilai 3 preset OPSIONAL (input W2) dan asal angkanya
Hanya nilai awal untuk `tema.ts` bila pengguna/AI memilih preset; bukan default wajib, bukan gerbang. Versi mesin: `presets.json`. `[U]` = diukur dari piksel/data; `[≈]` = mata.

### `EDITORIAL_SAAS`
| Kunci | Nilai | Asal |
|---|---|---|
| ground | `#f5f0f2` | [U] |
| ground gelap | `#403127` | [U] |
| ink | `#261d1b` | [U] |
| aksen kata (di gelap) | `#f0c9e0` | [≈] (nilai ukur #f9e0f0 ikut anti-alias) |
| aksen coretan | `#cf8fa3` | [≈] |
| panel UI | `#fcf9fd` | [U] |
| display | Instrument Serif; ukuran ≈4,1 % lebar, line-height 1,1 | ukuran [U], nama font [≈] |
| **italic emfasis** | **1,00-1,05em** (bukan 1,14-1,16em) | [U]: tinggi-x italic 24 px vs roman 23 px |
| stagger kata | ≈0,28 dtk per kata; settle ≈0,6 dtk | [U pada 4 fps, ±0,25 dtk] |
| media masuk | blur pastel -> tajam ≈0,75 dtk | [U pada 4 fps] |
| ritme cut | ±12 dari 51,8 dtk (≈14/menit); banyak morf | [U] |

### `CLEAN_EDUCATOR`
| Kunci | Nilai | Asal |
|---|---|---|
| ground UI | `#ffffff` + kisi titik samar | [U bedah] |
| ground hangat | `#faf8f4` (bukan `#FAF9F6`) | [U bedah] |
| aksen | `#d77657` (bukan `#D97757`) | [U bedah] |
| aksen dingin | `#0d83f0` | [U bedah] |
| ink | `#2b2b2b` | [U bedah] |
| rel progres | di bawah talking-head, y≈75 % tinggi, label 2,8 % H | [U bedah] |
| lower-third | 3,4 % H | [U bedah] |
| kartu bab | 3,2 dtk, judul 10,8 % H | [U bedah] |
| punch-in | ≈11 pulsa 0:09-3:24, nol sesudahnya | [U bedah] |
| font | Inter / Source Serif 4 / JetBrains Mono | [≈] |
Angka "nol biru generik" pada brief ditolak oleh data: ref ini memakai biru `#0d83f0` untuk panah dan langkah. Bila preset ingin nol biru, itu pilihan desain, bukan sifat ref.

### `TACTILE_CREATOR`
| Kunci | Nilai | Asal |
|---|---|---|
| ground | `#ebe8f0` | [U] |
| panel | `#8f79d3` | [U] |
| chip | `#9d85f3` | [U] |
| bevel | `#6f58b0` | [≈] |
| sans | Inter bold; tulisan tangan Caveat (belum di `fonts/`) | [≈] |
| ritme cut | 5 cut dalam 38 dtk; sisanya gerak kamera kontinu | [U] |
| bingkai | garis bergelombang; 3D ekstrusi dengan rim putih | [≈] |
Brief menyebut "tekstur kertas grid": terlihat (kotak kertas abu pada 24-26 dtk), tetapi hanya pada satu fase. "3D extruded frames": terlihat jelas pada 10-27 dtk.

## Yang tidak dapat dipastikan
- Kurva easing persis (24/25 fps dan 4 fps hanya memberi urutan frame, bukan kurva).
- Identitas persis font (semua `≈`).
- Audio ref baru (madebyveduboi, editlobby, EarnEdits, Relyk) tidak dianalisis; hanya Zeel (dari bedah lama).
