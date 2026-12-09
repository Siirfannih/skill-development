# alat/ekspor: dari spec netral ke proyek yang bisa diedit manusia

Keputusan Irfan #15: skill ini juga menghasilkan proyek yang bisa dibuka editor di CapCut, Premiere, Resolve, atau After Effects. Bukan plugin resmi: isinya berkas yang diimpor biasa. Tiap alat membaca ulang hasilnya (toleransi 1 frame); gagal berarti kode keluar ≠ 0 dan tanpa `LULUS`.

Python: venv apa pun yang punya paketnya, disebut `$MG_EKSPOR_PY` di bawah. Pasang sekali: `python3 -m venv <venv> && <venv>/bin/pip install opentimelineio otio-fcp-adapter otio-cmx3600-adapter numpy soundfile jsonschema pytest` (teruji: OpenTimelineIO 0.18.1, adapter 1.0.0). Dibutuhkan juga ffmpeg/ffprobe dan node ≥ 18. `tools/doctor.sh --pc` memeriksa semuanya (`PC_EKSPOR_PY`, `PC_CAPCUT`). Paket atau alat yang tidak ada membuat alat keluar 2 dengan `PASANG DULU: …`; validasi skema tidak pernah dilewati.

## Masukan

| Berkas | Isi |
|---|---|
| `edl.json` | Rough cut, waktu dalam **detik**. Diterima: `spec/schema/edl.schema.json` (I6, divalidasi), antarmuka minimal I7 `{fps?, sumber?, klip: [{id, sumber?, in, out, t?}], vo?: {berkas, t, in?, gain_db?}}` (`t` kosong = rapat; fps kosong dibaca dari video), atau `segments` gaya r7. |
| `cues.json` | `spec/schema/cues.schema.json` (keluaran `scripts/audio/turunkan_cue.py`). Opsional `gain_db` per cue sebagai fader timeline. |
| `.srt` | Subtitle. |
| `events.json` | Opsional, `spec/schema/events.schema.json`, dipakai untuk marker. Bila tidak ada, marker diambil satu per event dari cues. |
| `adegan.json` | Khusus AE: lapis (z) + gerak kamera dari `spec/kamera-preset.json`. Contoh: `contoh/adegan_demo.json`. |

Data proyek lama (Tuntunly r7) diubah ke bentuk ini dengan `adaptor_r7.py --out DIR`.

## Premiere Pro / DaVinci Resolve: `ke_otio.py`

```
$MG_EKSPOR_PY alat/ekspor/ke_otio.py --edl edl.json --cues cues.json --srt sub.srt --out DIR [--events events.json] [--pratinjau DIR/p.mp4]
```
Keluaran: `<nama>.xml` (FCP7 XML), `<nama>.otio`, `<nama>.edl` (CMX3600), `<nama>.srt`, `manifest.json`.

- **Premiere:** File > Import > `<nama>.xml` akan membuat sequence: V1 rough cut, A1 VO, A2 dan seterusnya SFX. Lalu File > Import > `<nama>.srt` dan tarik ke sequence untuk trek caption.
- **Resolve:** File > Import > Timeline > `<nama>.xml`.
- **Terbawa:** potongan (in/out per frame), posisi VO dan setiap SFX (cue yang tumpang tindih dibagi ke beberapa trek), level audio per klip, marker per event (warna: transisi merah, kamera biru, teks hijau, objek kuning).
- **Tidak terbawa:** gaya subtitle (SRT polos), pitch/varispeed SFX (hanya ada di .otio), grade warna, kamera, dan animasi. EDL hanya memuat trek video.
- Media dirujuk dengan path absolut PC. Di Mac: Link Media lalu arahkan ke folder yang berisi berkasnya.
- Cek baca ulang (.otio, .xml, .edl) membandingkan posisi timeline, in-point sumber, dan panjang setiap klip video, klip VO, dan cue SFX. ID klip/cue kembar ditolak. Sample rate XML dibaca dari VO (atau cue pertama), kecuali diberi `--sample-rate`.
- `--pratinjau` merender MP4 kecil **dari XML yang dibaca ulang** sebagai bukti posisi. `cek_pratinjau.py` membandingkannya dengan render acuan (lag frame per potongan, lag SFX per cue). Video terpotong atau 0 frame, SFX sunyi, lag > 1 frame, dan cue yang tidak terukur = GAGAL. Bawaan `--min-kuat 1.0`: setiap cue harus berkorelasi kuat dengan stem acuan. Bila stem acuan diberi filter/carve sehingga sebagian cue tidak terukur, turunkan dengan `--min-kuat X --alasan "…"`; alasan tercetak di samping LULUS.

## CapCut desktop: `ke_capcut.py`

```
$MG_EKSPOR_PY alat/ekspor/ke_capcut.py --edl edl.json --cues cues.json --srt sub.srt --out DIR [--gaya gaya.json] [--pratinjau]
```
Memakai capcut-cli (tidak resmi): env `CAPCUT_CLI`, atau bawaan `~/.local/share/capcut-cli/dist/index.js`. Pasang: `git clone https://github.com/renezander030/capcut-cli ~/.local/share/capcut-cli && cd ~/.local/share/capcut-cli && git checkout 250ebb7 && npm install --ignore-scripts && npm run build` (v0.39.1 teruji). Draft ditulis di `DIR/<nama>/`, tidak pernah ke draft store CapCut. Semua media **disalin** ke `DIR/<nama>/assets/`.

- **LULUS** hanya bila: cek baca ulang draft bersih (posisi timeline, panjang, dan in-point sumber `source_timerange` setiap klip video, VO, dan SFX), `capcut lint` terbaca sebagai JSON dengan kode keluar 0 atau 1 (1 = hanya peringatan, mis. `caption-too-fast`) tanpa satu pun `error:`, dan pratinjau (bila diminta `--pratinjau`) benar-benar terbuat.

- **Trek:** Video (audio bawaan dimatikan bila ada VO), VO, SFX 1..n, Subtitle.
- **Gaya subtitle** bawaan `gaya_subtitle_albertusaxel.json` (keputusan #4, angka dari `spec/ref-spec/tuntunly.json` grup S): kuning #E7F331, bold italic, huruf kecil tanpa tanda baca, pusat y 86 %, bayangan hitam 60 %.
- **Ukuran font:** CapCut 21,3 adalah perkiraan dari rumus proxy capcut-cli (px = tinggi/640 × ukuran). Kalibrasi sekali di app.
- **Tidak terbawa:** marker, pitch SFX, filter/carve mixer, font (pilih grotesk bold italic sendiri di CapCut), kamera 3D.

**Cara membuka di CapCut Mac (untuk Irfan):**
1. Tutup CapCut.
2. Salin folder draft `DIR/<nama>/` dari PC ke Mac: `scp -r pc-server:<DIR>/<nama> ~/Movies/CapCut/User\ Data/Projects/com.lveditor.draft/`.
3. Buka CapCut; proyek `tuntunly_r7` muncul di daftar draft. Bila tidak muncul, jalankan capcut-cli di Mac: `capcut register <folder-draft> --apply`.
4. Media masih menunjuk path PC, jadi CapCut akan meminta relink. Arahkan ke folder `assets/` di dalam draft. Alternatif: `capcut relink <folder-draft> --dir <folder-draft>/assets --recursive`.
5. Cek gaya subtitle (bold italic, bayangan) dan ukuran font di app. Proxy capcut-cli tidak menampilkan bold/italic/bayangan, jadi hanya app yang membuktikannya.

Bila CapCut menolak draft ("unusual path"/rusak, sering di 8.7+ Windows dan 10.x): buat proyek kosong di app, tutup app, lalu `capcut compile DIR/capcut_spec.json --into <proyek kosong>` (lihat `docs/version-support.md` capcut-cli).

## After Effects: `ke_ae_jsx.py`

```
$MG_EKSPOR_PY alat/ekspor/ke_ae_jsx.py adegan.json --out adegan.jsx --cek
```
Di AE: File > Scripts > Run Script File > `adegan.jsx`. Skrip membuat:
- comp;
- lapis 3D (solid/teks/berkas) pada posisi z-nya;
- kamera **dua simpul** (auto-orient ke Point of Interest) dengan Zoom dari lensa mm (AoV = 2·atan(film/2/lensa); 50 mm/36 mm = 39,60°);
- Depth of Field (fokus, aperture, blur) bila `bukaan` > 0;
- keyframe kamera dan marker per gerak (C02, L01, ...).

Matematika kamera diambil dari `adaptor/inti/kamera_inti.js` lewat `_sampel_kamera.js`. Hasilnya disampel per frame lalu dirampingkan menjadi kunci LINEAR (toleransi `--toleransi` px). `--cek` menjalankan `node --check` dan menjalankan skrip di tiruan objek AE (`_tiruan_ae.js`), lalu membandingkan setiap kanal kamera yang ditulis (posisi, POI, zoom, Z rotation, dan bila DOF aktif fokus, aperture, blur) dengan sampel per frame, serta posisi/rotasi/skala/in-out setiap lapis 3D dengan adegan.
- **Belum terbukti di AE asli:** arah tanda Z Rotation (roll) dan rotasi lapis (arah CSS dianggap sama dengan AE).
- **Kunci kamera disampel per frame**, bukan kurva bezier asli, jadi mengedit timing berarti mengedit banyak kunci. Untuk mengubah gerak, ubah adegan.json lalu ekspor ulang.

## Tes
`CAPCUT_CLI=<capcut-cli>/dist/index.js MG_UJI_R7=~/work/tuntunly-3-bulan-hf/r7 $MG_EKSPOR_PY -m pytest -q -rs claude/motion-graphic/scripts/tests/test_ekspor.py` (`-rs` mencetak alasan tes yang dilewati, mis. capcut-cli tidak ada). Isinya: proyek sintetis yang menyandikan nomor frame di gambar dan klik SFX (posisi dibaca dari pratinjau), tes negatif input rusak, dan tes ekspor yang sengaja digeser harus ditolak.
