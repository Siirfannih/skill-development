# Pustaka preset

Pustaka ini bekerja seperti preset After Effects. Editor mulai dari preset yang sudah 30-85 % jadi, mengisi parameter, lalu merender. Satu preset adalah satu spec netral di `preset/<id>.json`. Spec itu sumber kebenaran: adaptor HyperFrames dan Remotion hanyalah turunan. `INDEX.json` dibangun dari semua spec, jadi jangan menyuntingnya dengan tangan.

```
pustaka/
  preset/<id>.json          spec: fungsi, kapan/jangan, parameter (tipe, bawaan, rentang, sumber angka), keyframe netral,
                            events + kelas SFX, adaptor, demo, sumber, status, tingkat_jadi, asal, skor diff
  hyperframes/<id>/         adaptor HyperFrames (index.html; parameter = data-composition-variables)
  kandidat/<id>/            adaptor hasil panen (belum diparameterkan)
  demo/<id>.mp4|-strip.jpg|.events.json   bukti render siap (PC, 24 fps, media sintetis)
  schema/preset.schema.json skema spec + INDEX
  indeks.py  panen.py  render_demo.sh
```

Status:
- **siap**: adaptor HF jalan, demo dirender, strip ada, dan events.json valid terhadap kelas event yang dideklarasikan.
- **kandidat**: adaptor ada tetapi belum diuji atau belum diparameterkan.
- **perlu-adaptor**: baru ada versi Remotion atau bahan mentah.

Kolom `asal` mencatat sumber tiap preset: `native` ditulis untuk pustaka, `port-r2h` diterjemahkan dari Remotion dengan skor diff, `pabrik`, `toolkit`, `i2-spec` (gerak kamera paket I2), `panen`, atau `inventaris`.

## 1. Cari menurut kebutuhan beat

Mulai dari kebutuhan beat, bukan dari nama efek. Tanyakan dulu apa yang harus dirasakan penonton di detik itu ([`../references/buku-editor.md`](../references/buku-editor.md), [`../references/peta-beat.md`](../references/peta-beat.md)).

```
python3 pustaka/indeks.py cari <kata ...> [--kategori K] [--kelas KELAS_EVENT] [--status S] [--segmen J] [--semua]
python3 pustaka/indeks.py cari push --segmen talking_head
python3 pustaka/indeks.py cari --kelas transisi.zoom_through --semua
```

Secara bawaan `cari` hanya menampilkan preset siap. Tambahkan `--semua` untuk melihat kandidat dan perlu-adaptor.

| Kebutuhan beat | Preset siap |
|---|---|
| VO harus terbaca sepanjang video | `subtitle-albertusaxel` |
| kalimat emosional dibaca per kata | `teks-kinetik-raksasa` |
| teks hidup di dalam adegan, di belakang subjek | `teks-kinetik-belakang-subjek` (butuh matte subjek) |
| satu kata kunci jadi hook | `teks-scale-ladder` |
| shot TH lebih dari 2 detik harus tetap hidup | `kamera-th-push-halus` |
| sapaan atau vonis singkat | `kamera-th-punch` |
| ganti skala sebagai tanda baca TH | `transisi-cut-in-punch` |
| lompat tempat atau waktu dengan energi naik | `transisi-whip` |
| puncak cerita atau pembalikan | `transisi-flash` (wajib diisi motivasi) |
| masuk ke huruf/ikon/kartu, footage ke MG | `transisi-zoom-through` |
| tunjukkan produk/alur di segmen MG | `ui-kartu-25d` |

Spec setiap preset memuat `kapan` dan `jangan`. Baca keduanya sebelum memakai preset. Perhatikan juga `segmen`: preset yang dibuat untuk motion_graphic tidak dipakai di talking head.

Bila tidak ada preset siap yang cocok, langkah berikutnya:
1. Cari kandidat dengan `cari ... --semua`.
2. Lihat katalog blok HyperFrames: `npx hyperframes@0.10.31 catalog` (jangan memakai `--skill` atau perintah `events`; data keluar butuh izin Irfan).
3. Pilih kartu cookbook yang relevan.

## 2. Sesuaikan, jangan menulis ulang

1. Salin folder adaptor ke proyek, lalu pasang pustaka MG: `bash adaptor/hyperframes/pasang.sh <folder>`. Langkah ini menyalin `lib/mg/` (rig kamera, events_export, bundel spec).
2. Ubah hanya parameter. Cara yang paling bersih adalah berkas variabel JSON: `npx hyperframes@0.10.31 render <folder> --variables-file nilai.json --fps <fps proyek>`. Untuk demo pustaka, `bash pustaka/render_demo.sh <id> [folder] [nilai.json]` menulis nilai itu sebagai bawaan lalu merender MP4, strip, dan events.json (hanya di PC).
3. Patuhi rentang. Angka yang `sumber_angka`-nya mengutip `spec/kamera-preset.json`, D-spek, atau KEPUTUSAN-IRFAN adalah angka referensi. Nilai di luar rentang membuat rig kamera melempar galat, dan itu disengaja.
4. Isi waktu dari whisper, bukan tebakan. Contohnya `kata` [{w,t0,t1}] untuk subtitle dan `kata` [{w,t,aksen}] untuk teks kinetik.
5. Event dan SFX ikut otomatis. Setiap tween berbunyi punya `data-mg-kelas`, dan `lib/mg/events_export.js` menulis events.json. Bunyinya diturunkan oleh `scripts/audio/turunkan_cue.py` (paket I1). Jangan menambah SFX manual pada momen yang tidak mengeluarkan event. Klip MG pra-render (`<video>` yang animasinya ada di dalam MP4) tidak punya tween: tandai `data-mg-klip` (kelas lain lewat `data-mg-klip-kelas`) lalu jalankan `python3 adaptor/hyperframes/events_klip.py index.html --events events.json` sesudah ekspor. Waktunya = data-start + waktu gerak di klip − data-media-start.
6. Waktu komposisi (`data-duration`) tidak bisa diubah lewat variabel. Atur durasi di proyek atau di root komposisi induk.
7. FPS tidak pernah dikunci di preset. Variabel `fps` disamakan dengan `--fps` render.

Sesudah merender, lihat strip-nya, jangan hanya membaca log. Model tidak menonton video. Bukti mekanis yang berlaku adalah strip, events.json, dan gerbang di `scripts/gerbang/`.

## 3. Kapan menulis dari nol

Tulis dari nol hanya bila salah satu kondisi ini terpenuhi:
- Beat butuh mekanik yang tidak ada di pustaka, baik siap maupun kandidat, dan tidak ada di katalog HyperFrames.
- Preset terdekat harus dibongkar strukturnya, bukan sekadar diubah angkanya. Misalnya urutan lapis berbeda, jumlah objek tumbuh, atau tata letak berbasis subjek.
- Adaptor kandidat berstatus `rusak`, atau port-nya gagal diff (SSIM mean di bawah 0,95).

Saat menulis dari nol, tetap pakai rig kamera I2 (`adaptor/hyperframes/kamera.js`), kurva bernama di `spec/kurva.json`, dan kontrak event: satu elemen `data-mg-kelas` sama dengan satu tween berdurasi > 0 sama dengan satu event. `tl.set` / tween durasi 0 pada elemen itu boleh (visibilitas, posisi awal) dan tidak menjadi event; elemen yang hanya punya set butuh `data-start` (lihat `catatan_ekspor`). Bila elemen baru itu berhasil di proyek, panen.

Aset Remotion (`scripts/remotion/ae-primitives/`, `pabrik/kandidat/`, `toolkit/`) tidak ditulis ulang dengan tangan. Terjemahkan dengan skill `remotion-to-hyperframes`: lint, terjemah dengan props sebagai variabel, lalu `npx hyperframes@0.10.31 diff` terhadap render Remotion. Contohnya ada di `hyperframes/transisi-whip/TRANSLATION_NOTES.md`.

## 4. Panen dari proyek

Elemen kustom yang sudah jalan di proyek bisa dinaikkan menjadi kandidat:

```
python3 pustaka/panen.py <proyek|index.html> <id-elemen> --id <preset-id> --kategori <K> [--kelas KELAS ...]
```

Isi yang diambil:
- elemen beserta anak-anaknya;
- aturan CSS yang menyentuh id dan kelasnya;
- pernyataan `tl.*` yang menyasarnya, digeser ke t=0 dengan `shiftChildren`;
- aset yang dirujuk.

Hasilnya ditulis ke `kandidat/<id>/`. Spec kandidat didaftarkan lewat `indeks.py tambah` dengan sumber proyek dan md5 index.html. Contoh hasil panen: `preset/teks-tulisan-tangan-blok.json` dari R7 `#q-tanya`.

Panen tidak menghasilkan preset siap. Sebelum status boleh dinaikkan ke siap:
1. Ganti angka keras di adaptor menjadi `data-composition-variables`.
2. Salin keluaran `python3 pustaka/indeks.py variabel <adaptor>` ke blok `parameter`.
3. Beri `data-mg-kelas` pada tween yang berbunyi.
4. Render demo di PC.
5. Isi blok `demo` dan ubah status ke `siap`.
6. Jalankan `indeks.py cek`.

## 5. Tumbuh dari pabrik

Pabrik ([`../pabrik/README.md`](../pabrik/README.md)) menghasilkan komponen Remotion yang sudah diuji (fase 1-4). Fase 5, `pabrik/ke_pustaka.py`, menurunkannya ke pustaka:
1. `rangka` menjalankan lint r2h, lalu menurunkan variabel dari props zod dan membuat TRANSLATION_NOTES.
2. Terjemahkan mekaniknya dan jalankan diff.
3. `daftar` menulis spec kandidat (asal `pabrik`, skor diff, hasil lint) dan membangun ulang INDEX.

## 6. Menjaga pustaka

```
python3 pustaka/indeks.py bangun      # setelah menyunting preset/*.json
python3 pustaka/indeks.py cek         # skema + cek silang; keluar 1 bila ada pelanggaran, 2 = PASANG DULU jsonschema
~/work/mg-venv/bin/python -m unittest scripts/tests/test_pustaka.py   # di PC
```

`cek` memeriksa hal-hal berikut:
- kelas event dan SFX terhadap `spec/sfx-kelas.json` (I1);
- `rujuk_kamera` dan rentang parameter kamera terhadap `spec/kamera-preset.json` (I2);
- semua path;
- md5 demo;
- events demo terhadap `spec/schema/events.schema.json`;
- kesamaan dua arah antara parameter dan variabel HF;
- sinkron tidaknya INDEX.

Demo memakai media sintetis (`hyperframes/_aset/footage.svg` dan `subjek.svg`). Sebelum preset dipakai di produksi, uji sekali di footage nyata proyek dan lihat strip-nya.

### Versi CLI HyperFrames

Versi CLI dipin di satu tempat: `adaptor/hyperframes/VERSI` (saat ini `0.10.31`). `indeks.py` dan `pabrik/ke_pustaka.py`
membaca berkas itu (`indeks.HF_NPX`); dokumen menulis versi yang sama secara eksplisit (`npx hyperframes@0.10.31 ...`).
`test_pustaka.py` menolak perintah npx untuk hyperframes tanpa versi atau dengan versi selain `VERSI`, kecuali field
`diff.alat` di preset yang mencatat versi CLI saat diff lama dijalankan (0.9.99).

Status uji ulang: diff SSIM adaptor `hyperframes/teks-scale-ladder`, `transisi-flash`, `transisi-whip` dijalankan dengan
CLI 0.9.99 dan **belum diuji ulang di 0.10.31**. Saat menaikkan `VERSI`, jalankan ulang diff tiap adaptor `siap`/`jalan`
lalu perbarui TRANSLATION_NOTES dan `diff` di preset-nya.
