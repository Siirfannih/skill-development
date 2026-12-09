# Peta beat: kapan UI dibuat, bergerak, diam, dan musik naik atau turun

Satu `peta_beat.json` per video (templat `templates/peta_beat.json`) melayani visual dan musik. Ditulis dari transkrip **sebelum** storyboard (langkah 3), disetujui bersama storyboard, dan diperiksa gerbang final (`scripts/lego/gerbang.py`, cek 4a-4d). Halaman ini metode, bukan menu: angka contoh bukan target. Gerbang hanya memeriksa bahwa peta ditepati dalam toleransi yang ditulis.

## 1. Beat dari transkrip
Baca per kalimat. Beat baru saat isi berpindah (topik, aksi, angka/nama, nada). Tiap beat `{t, sebab}`; `sebab` = kata atau aksi persis di VO. Tanpa sebab di VO, bukan beat.

## 2. Bentuk per beat
- **Aksi di produk**: UI asli layar penuh dengan state hidup (kursor, isi nyata).
- **Navigasi atau struktur**: chapter card, progress pill: penunjuk posisi, bukan isi.
- **Opini atau cerita**: talking head bersih; overlay kecil; bila harus menunjuk sesuatu, split-screen.
- Ragu: "kalau visual ini dihapus, penonton kehilangan informasi?" Tidak = biarkan wajah.

## 3. Narasi kurang lengkap, visual melengkapi
Bila VO menyebut tanpa rincian ("jauh lebih cepat"), visual menunjukkan rincian nyata (angka, layar, hasil). Placeholder tidak pernah menggantikan rincian.

## 4. Gerak = perpindahan fokus
Tiap elemen: kapan mata harus pindah ke sini, dan kenapa? Jawabannya baris `visual.fokus`: `masuk`/`bergerak` di beat yang menyebutnya; `diam`/`tahan` selama dibaca; baris tidak aktif diredupkan; `keluar` saat beat selesai. Gerak tanpa baris sebab = slop.

## 5. Transisi dari jenis beat
Variasi dari perpindahan jenis beat (wajah ke UI, UI ke UI, bagian ke bagian), tulis di `beat[].niat`, lalu pilih transisi yang mengatakannya.

## 6. Musik dari peta yang sama
Niat emosi beat menentukan cue musik: naik, turun, tahan, diam. Hit point musik = beat terpenting, bukan semua beat. Metode dan angka: `audio-workflow.md`, `audio-editor.md`.

## 7. Menentukan angka di peta (ditulis sesi, dengan dasar)
- `musik.kejernihan_min_db`: ukur VO proyek (`python3 scripts/lego/peta_beat.py ukur-vo stem_vo.wav`). Selisih p10 terhadap median = seberapa dalam suku kata pelan turun. Titik awal batas = selisih itu; naikkan untuk VO pelan atau tontonan HP; turunkan hanya dengan alasan tertulis. Kiblat boleh diukur sebagai pembanding (`--stem-musik`), tapi stem demucs membawa sisa suara sehingga angkanya lebih rendah dari mix aslinya. Tulis ukurannya di `kejernihan_dasar`.
- `musik.toleransi_dtk` / `toleransi_db`: seberapa dekat peristiwa musik (`scripts/audio/music_map.py`) jatuh dari titik peta dan seberapa besar naik/turun terdengar sebagai niat. Turunkan dari grid tempo (setengah ketukan) dan perubahan level terkecil yang terdengar; tulis dasarnya.
- `visual.toleransi_dtk`: selisih yang masih terasa "di kata itu"; mulai dari durasi satu suku kata VO (`words.json`).
- Batas keras audio tidak dilonggarkan oleh peta; angkanya di `audio-editor.md`.
