# Adapter CapCut (bukti konsep)

Preset subtitle (JSON) + file `.srt` diubah jadi folder draft CapCut desktop dengan elemen teks yang bisa diedit. Skrip Python biasa: tanpa AI, tanpa jaringan, tanpa paket tambahan.

**Status: belum pernah dibuka di CapCut.** Yang sudah dicek otomatis hanya isi JSON-nya. Tidak resmi, tidak berafiliasi dengan CapCut atau ByteDance.

## Cara menjalankan

Butuh Python 3 (diuji dengan 3.12 di Linux). Dari folder ini:

```bash
python3 make_draft.py --preset presets/subtitle-yellow-italic.json --srt samples/sample.srt --out hasil/subtitle-poc
```

`--out` adalah folder draft itu sendiri dan namanya jadi nama proyek. Folder yang sudah ada isinya ditolak.

| Opsi | Guna |
|---|---|
| `--video klip.mp4` | Tambah track video di bawah teks (hanya MP4/MOV). Path absolutnya yang dicatat, jadi jalankan di Mac tempat video itu berada |
| `--font-path /Users/NAMA/Library/Fonts/x.otf` | Pakai file font tertentu |
| `--seed draft_info.json` | Salin penanda versi dari proyek kosong buatan CapCut-mu. Isi timeline-nya tidak ikut |

Tes: `python3 test_make_draft.py`. Contoh hasil ada di `samples/out/subtitle-poc-3-bulan/` (dibuat di PC Linux, jadi tanpa path font).

## Membuka di CapCut Mac

Folder draft: `~/Movies/CapCut/User Data/Projects/com.lveditor.draft/`

**Cara A (salin folder):**
1. Tutup CapCut sepenuhnya (Cmd+Q).
2. Salin folder draft (mis. `subtitle-poc-3-bulan`) ke folder di atas.
3. Buka CapCut lagi, cari proyek dengan nama itu.

**Cara B (kalau proyek tidak muncul atau dibilang rusak):** menumpang proyek asli buatan CapCut-mu.
1. Di CapCut, buat proyek baru, tambahkan satu teks apa saja, tutup proyeknya, lalu Cmd+Q.
2. Cadangkan folder proyek itu (salin ke Desktop).
3. Buat draft dengan `--seed "<folder proyek itu>/draft_info.json"`.
4. Salin `draft_info.json` hasil skrip menimpa `draft_info.json` di folder proyek itu. Kalau ada folder `Timelines/<id>/` berisi `draft_info.json`, timpa juga yang di sana: pada build baru, salinan itulah yang dibaca.
5. Buka CapCut dan buka proyek tersebut.

Cara B hanya menimpa proyek percobaan tadi. Jangan lakukan pada proyek yang penting.

## Yang harus dicek saat membuka

1. Proyek muncul dan terbuka, 7 subtitle di timeline, teks bisa diklik dan diubah.
2. Warna kuning `#E8F420`, huruf kecil, di bawah tengah, bayangan tipis.
3. **Ukuran:** tinggi teks sekitar 4-5% tinggi frame? Kalau tidak, ubah `capcut_font_size` di preset.
4. **Miring:** kalau terlalu miring, penyebabnya mungkin font Bold Italic dimiringkan lagi oleh CapCut. Set `"italic": false` di preset.
5. Font yang dipakai benar.

## Font

Urutan di preset: TeX Gyre Heros Bold Italic, lalu Arimo Bold Italic, lalu Helvetica Bold Italic. Skrip mencari file dua font pertama di `~/Library/Fonts` dan `/Library/Fonts` pada komputer yang menjalankannya. Helvetica bawaan Mac berbentuk koleksi `.ttc`, jadi tidak diisi path-nya.

Kalau tidak ada yang ketemu, draft tetap terbentuk dengan tanda bold dan italic, dan CapCut memakai font bawaannya. Pilih font manual di CapCut: seleksi semua teks di track, lalu ganti font. Kalau memakai contoh hasil dari PC, ini yang terjadi.

## Isi preset

| Kunci | Nilai | Catatan |
|---|---|---|
| `canvas` | 1920x1080, 24 fps | |
| `text.position_y` | -0.8 | Satuan setengah tinggi kanvas, negatif = ke bawah. -0.8 dipakai pyJianYingDraft untuk subtitle impor |
| `text.capcut_font_size` | 5.0 | **Asumsi** setara `text_height_percent` 4.5. Satuan CapCut tidak terdokumentasi; angka 5 diambil dari ukuran subtitle impor di pyJianYingDraft. `text_height_percent` hanya catatan niat, tidak dibaca skrip |
| `text.max_words_per_line` | 7 | Baris lebih panjang dibagi rata; segmen tetap satu per entri `.srt`. `min_words_per_line` hanya catatan: entri yang aslinya di bawah 3 kata tidak digabung |
| `shadow` | alpha 0.5, blur 25, jarak 3, sudut -45 | Tafsiran "tipis dan lembut", silakan disetel |

Pergantian subtitle selalu hard cut (tidak ada animasi yang ditulis).

## Versi CapCut yang dituju

CapCut **International** desktop Mac seri **9.x**. Dasarnya laporan komunitas, bukan tes kami:
- 9.5.0 Mac: proyek berbasis `draft_info.json` bisa dibuka, disimpan, dan dibuka lagi ([capcut-cli, version-support](https://github.com/renezander030/capcut-cli/blob/master/docs/version-support.md)).
- 9.9.0 Mac Intel: menerima draft buatan tool berisi teks ([capcut-cli issue #191](https://github.com/renezander030/capcut-cli/issues/191)).

Draft ditandai `version: 360000`, `new_version: "110.0.0"`, `app_source: "cc"`, tanpa nomor versi aplikasi (kecuali memakai `--seed`). Skema persis untuk build di Mac-mu **belum diketahui**.

## Risiko

- CapCut **10.x** dilaporkan menolak draft buatan tool sebagai "rusak". Cek versimu dulu.
- **JianYing** (versi Cina) 6.0 ke atas mengenkripsi draft. Tidak didukung dan tidak akan dibongkar.
- Skema tidak resmi: update CapCut bisa membuat draft ditolak.
- Draft hasil skrip hanya berisi sebagian field yang ditulis aplikasi asli. CapCut bisa saja mengisinya sendiri, bisa juga menolak.
- Bayangan, miring, ukuran, dan font bisa tampil beda dari preset.
- Syarat layanan CapCut melarang reverse engineering dan skrip otomatis terhadap layanan; menulis file proyek lokal berada di wilayah yang belum jelas. Tidak ada pendapat hukum.

## Kalau gagal dibuka

Catat dan kirim:
1. Versi CapCut (menu CapCut > About), versi macOS, chip Intel atau Apple Silicon.
2. Cara yang dipakai (A atau B) dan gejalanya: tidak muncul, "rusak", terbuka tapi kosong, atau gaya salah. Sertakan screenshot.
3. `draft_info.json` dari proyek kosong buatan CapCut-mu, setelah dibuka teksnya satu kali. Periksa dulu isinya: file itu memuat path folder di Mac-mu.

Jangan mencoba menambal atau membuka enkripsi CapCut.

## Referensi dan lisensi

Dibaca hanya untuk memahami skema (commit per 8 Des 2026). Tidak ada kode yang disalin.

| Proyek | Lisensi | Commit |
|---|---|---|
| [pyJianYingDraft](https://github.com/GuanYixuan/pyJianYingDraft) (GuanYixuan) | Apache-2.0 | 1e22847 |
| [capcut-mate](https://github.com/Hommy-master/capcut-mate) (Hommy-master) | Apache-2.0, memuat turunan pyJianYingDraft | d04306f |
| [capcut-cli](https://github.com/renezander030/capcut-cli) (renezander030) | MIT | 250ebb7 |
