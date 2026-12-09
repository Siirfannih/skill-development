# Serah: laporan yang dikirim bersama video

Langkah 6. Laporan dikirim **bersama** video, tiap baris dengan bukti (angka meteran, timestamp, nama still). Keluaran meteran adalah informasi untuk editor: lihat sendiri, perbaiki yang memang masalah, tulis alasan untuk sisanya. Yang memblokir serah hanya `scripts/gerbang/serah_gate.py <render.mp4>`: "SERAH: DITOLAK" + alasan (exit 1) bila bukti kurang, "SERAH: DITERIMA" (exit 0) bila lengkap, exit 2 bila render tidak ada atau manifest rusak (manifest belum dibuat = DITOLAK). "PASANG DULU: <perintah>" (exit 2) datang dari alat indera dan meteran yang menghasilkan bukti itu. Keputusan terima ada di pemilik. Alat yang tidak bisa dijalankan dilaporkan **NOT RUN** dengan alasan dan perintah pasangnya; ia tidak pernah jadi alasan melewati langkah.

## 0. Preview dulu, render penuh terakhir
1. **Still per beat**: satu still di frame terpenting tiap beat (Remotion `npx remotion still`; HyperFrames snapshot). Visual dinilai dari sini, juga di skala layar HP.
2. **Audio saja**: render mix WAV; dengarkan.
3. **Rentang bermasalah saja** (`--frames=120-240`) untuk gerak yang diragukan.
4. **Render penuh** hanya setelah 1-3 beres (`scripts/juri/render.sh <proyek> draft|final`). Ukur ulang MP4 final sekali.
QC berurutan, lapis berikut hanya bila lapis sebelumnya beres: (1) visual tanpa audio; (2) visual + SFX tanpa musik (tiap SFX punya event visual, tiap event wajib berbunyi); (3) visual + SFX + musik.

## 1. Bukti yang diminta serah_gate (satu-satunya pemblokir)
- Contact sheet dan strip 24 fps dibuat dari **md5 render yang diserahkan** (manifest memuat md5).
- Laporan dengar dari md5 yang sama.
- Catatan tonton terisi (bukan "belum diperiksa") per timestamp.
- Tiap keluhan lama di `keluhan.json` sudah diuji ulang (`scripts/gerbang/g12_regresi_keluhan.py`): strip.jpg + strip.json render ini (md5) + VERDICT bercatatan. Keluhan di luar durasi render tidak terukur: petakan ulang timestamp-nya.
"SERAH: DITERIMA" hanya dicetak bila semua lengkap; selain itu "SERAH: DITOLAK" dengan daftar alasan. Angka meteran terlampir selalu dicetak, juga yang di luar target.

## 2. Pemeriksaan keras yang dibaca editor (semua harus "tidak ada")
| Cek | Bukti |
|---|---|
| Cue SFX tanpa event visual, event wajib tanpa SFX, spam (aturan: `audio-editor.md`) | meteran SFX pada MP4 + events |
| Suara asli dipercepat, diiris, atau diturunkan | `scripts/gate/cut_check.py`, `scripts/gate/voice_level.py` |
| Referensi atau SFX belum didengar | log dengar di folder proyek |
| Teks lebih dari 2 baris, kata yatim, terpotong tepi, subtitle di luar aturan (`teks.md`) | `scripts/juri/teks_cek.py` + meteran keterbacaan HP + keputusan per still |
| Teks atau angka layar yang tidak diucapkan dan bukan isi UI | transkrip vs daftar teks |
| UI karangan atau placeholder | still |
| Adegan terkunci berubah | `scripts/baseline_lock.py check` |
| Generate berbayar tanpa persetujuan | log sesi |

## 3. Teknik beralasan (boleh, alasan wajib satu baris di tabel beat)
Kotak atau scrim di belakang teks (alasan: kontras terukur di bawah 4,5 : 1), glow, gradien, negative, RGB split, flash, musik dengan build atau drop (alasan dari nada babak), grafik di atas footage (menyatu atau dunia sendiri).

## 4. Konsistensi (semua "ya")
Satu fokus per momen (squint test); palet lulus `scripts/palette_check.py`; transisi tanpa crossfade; satu baris satu ukuran; tiap tanda slop yang muncul punya alasan tertulis atau sudah dibuang.

## 5. Devil's advocate (ditulis di laporan sebelum render penuh)
1. Apakah referensi **didengar**? Berapa event/dtk dan kosakata bunyinya, dan berapa milik kita?
2. Apakah tiap SFX menandai gerak yang terlihat dan sudah didengar?
3. Kenapa track musik ini? Dipakai di klip lain?
4. Bila reviewer menulis "sepi" atau "datar": yang diperbaiki penyebabnya (jumlah dan kelas cue, track), bukan hanya level.

## Format laporan
```
SERAH · <proyek> v<N> · md5 <md5 render>
Tonton: sheet+strip dari md5 ini; catatan per timestamp: <n>; keluhan lama diuji ulang: <n>/<n>
Dengar: laporan dari md5 ini; catatan: ...
Meteran: sfx cakupan <n>% · offset median <ms> · keterbacaan HP <ringkas> ...
Penyimpangan dari rencana: <daftar + alasan>
```
