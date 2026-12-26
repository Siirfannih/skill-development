# Serah: laporan yang dikirim bersama video

> Revisi atas versi yang sudah diterima: `scripts/gerbang/cek_revisi.py <proyek>/gerbang.json` membandingkan render baru dengan versi itu (perubahan tak terdaftar, kamera maju-mundur, kursor tersendat, SFX kosong atau terputus). Pelengkap, bukan pengganti `serah_gate.py`.

Langkah 6. Laporan dikirim **bersama** video, tiap baris dengan bukti (angka meteran, timestamp, nama still). Keluaran meteran adalah informasi untuk editor: lihat sendiri, perbaiki yang memang masalah, tulis alasan untuk sisanya. Yang memblokir serah hanya `scripts/gerbang/serah_gate.py <render.mp4>`: "SERAH: DITOLAK" + alasan (exit 1) bila bukti kurang, "SERAH: DITERIMA" (exit 0) bila lengkap, exit 2 bila render tidak ada atau manifest rusak (manifest belum dibuat = DITOLAK). "PASANG DULU: <perintah>" (exit 2) datang dari alat indera dan meteran yang menghasilkan bukti itu. Keputusan terima ada di pemilik. Alat yang tidak bisa dijalankan dilaporkan **NOT RUN** dengan alasan dan perintah pasangnya; ia tidak pernah jadi alasan melewati langkah.

**Batas pemeriksaan.** Status DITERIMA hanya menyatakan bukti teknis memenuhi pemeriksaan. Sebutkan terpisah apa yang benar-benar ditinjau, oleh siapa, dan apakah pemilik sudah menyetujui. Nama sesi berbeda tidak membuktikan independensi. Gate mendekode gambar, mencocokkan sampel awal lembar dengan render dan memeriksa dua waktu berbeda dalam durasi. Nilai isi catatan lewat adegan yang dirujuk, tanpa kuota kata.

Saat ada penolakan, periksa tindakan dan lokasi arsip yang dicetak. Lihat `../../../tools/QC-RECOVERY.md`. Lembar yang dibuat ulang perlu ditinjau. Klaim tertahan tidak otomatis berarti karya harus diubah.

## 0. Preview dulu, render penuh terakhir
1. **Still per beat**: satu still di frame terpenting tiap beat (Remotion `npx remotion still`; HyperFrames snapshot). Visual dinilai dari sini, juga di skala layar HP.
2. **Audio saja**: render mix WAV; dengarkan.
3. **Rentang bermasalah saja** (`--frames=120-240`) untuk gerak yang diragukan.
4. **Render penuh** hanya setelah 1-3 beres (`scripts/juri/render.sh <proyek> draft|final`). Ukur ulang MP4 final sekali.
QC berurutan, lapis berikut hanya bila lapis sebelumnya beres: (1) visual tanpa audio; (2) visual + SFX tanpa musik (tiap SFX punya event visual, tiap event wajib berbunyi); (3) visual + SFX + musik.

## 1. Bukti yang diminta serah_gate (satu-satunya pemblokir)
- Contact sheet dan strip 24 fps dibuat dari **md5 render yang diserahkan** (manifest memuat md5).
- Bila ada trek audio, sertakan hasil ukur JSON g01_g10_audio atau catatan dengar .md yang menyebut md5 dan isi yang terdengar. Gate mencoba mendekode sampel audio. Bila brief meminta video tanpa trek, isi `"dengar": {"laporan_audio": [], "tanpa_trek": "acuan brief" }` dengan kutipan sebenarnya.
- Catatan tonton terisi (bukan "belum diperiksa") per timestamp, ditulis penonton steril: baris `PENULIS: <penonton.sesi>`.
- Tonton penuh: manifest `lembar_tonton.py` untuk md5 ini, fps >= 4, sel >= 960 px, cakupan seluruh durasi, lembar utuh (md5).
- Skill dimuat: blok `skill` dari brief `scripts/ops/brief_pekerja.py` (gunakan blok aktual dan konfirmasi bacaan yang benar-benar dibuka. Mode focused-v2 mencatat hash SKILL.md dan worker.md. Mode focused-v1 mencatat hash SKILL.md, worker.md dan NEGATIF.md. Contoh berikut memakai format lama).
- Penonton != pembangun: `pembangun.sesi` dan `penonton.sesi` terisi dan berbeda.
- Dengan `--proyek DIR`: `DECISIONS.md` dan kunci taste ada (proyek warisan diisi fase 1-2 dulu). Rantai tambalan > 1 lapis dicetak PERINGATAN, tidak menolak.
- Tiap keluhan lama di `keluhan.json` sudah diuji ulang (`scripts/gerbang/g12_regresi_keluhan.py`): strip.jpg + strip.json render ini (md5) + VERDICT bercatatan. Keluhan di luar durasi render tidak terukur: petakan ulang timestamp-nya.
Manifest (`qc/bukti-indera.json`, skema `spec/schema/bukti-indera.schema.json`, kerangka `serah_gate.py <mp4> --buat`):
```json
{"versi": 1, "render": {"path": "../akhir.mp4", "md5": "<md5>"},
 "skill": {"commit": "<sha git>", "dimuat": ["claude/motion-graphic/SKILL.md", "claude/motion-graphic/references/buku-editor.md", "claude/_bersama/NEGATIF.md", "..."]},
 "pembangun": {"sesi": "<id sesi pembangun>"}, "penonton": {"sesi": "<id sesi penonton>"},
 "tonton": {"lembar_tonton": {"path": "lembar_tonton/lembar_tonton.json"}, "lembar_kontak": [{"path": "SELURUH.jpg", "md5_render": "<md5>"}],
            "lembar_hp": {"path": "akhir.hp.jpg", "md5_render": "<md5>"}, "catatan_editor": {"path": "catatan_tonton.md"}},
 "dengar": {"laporan_audio": [{"path": "laporan_audio.json", "md5_render": "<md5>"}]},
 "keluhan": {"path": "../../keluhan.json"}, "ukur": [{"alat": "halo_teks", "json": "ukur_halo_teks.json"}]}
```
Id sesi: Claude Code = session id (`/status`, atau nama transkrip `<id>.jsonl`); headless `claude -p --output-format stream-json` = `session_id` di pesan system/init; agen lain = id run-nya.
"SERAH: DITERIMA" hanya dicetak bila semua lengkap; selain itu "SERAH: DITOLAK" dengan daftar alasan. Angka meteran terlampir selalu dicetak, juga yang di luar target.

## 2. Pemeriksaan keras yang dibaca editor (semua harus "tidak ada")
| Cek | Bukti |
|---|---|
| Cue SFX tanpa event visual, event wajib tanpa SFX, spam (aturan: `audio-editor.md`) | meteran SFX pada MP4 + events |
| Suara asli dipercepat, diiris, atau diturunkan | `scripts/gate/cut_check.py`, `scripts/gate/voice_level.py` |
| Referensi atau SFX belum didengar | log dengar di folder proyek |
| Plat atau halo di belakang teks; sorot UI yang memotong elemen (bukan menempel) | `scripts/gerbang/halo_teks.py`, `scripts/gerbang/sorot_tambat.py` (crop 100 %) + lint sumber `adaptor/hyperframes/lint/sorot_koordinat.py` |
| Teks lebih dari 2 baris, kata yatim, terpotong tepi, subtitle di luar aturan (`teks.md`) | `scripts/juri/teks_cek.py` + meteran keterbacaan HP + keputusan per still |
| Teks atau angka layar yang tidak diucapkan dan bukan isi UI | transkrip vs daftar teks |
| UI karangan atau placeholder | still |
| Adegan terkunci berubah | `scripts/baseline_lock.py check` |
| Generate berbayar tanpa persetujuan | log sesi |

## 3. Teknik beralasan (boleh, alasan wajib satu baris di tabel beat)
Kotak atau scrim di belakang teks sebagai SISTEM (satu gaya untuk semua cue sejenis, dikunci di taste dan disetujui pemilik; bukan plat lokal per cue untuk menaikkan angka kontras, NEGATIF #6), glow, gradien, negative, RGB split, flash, musik dengan build atau drop (alasan dari nada babak), grafik di atas footage (menyatu atau dunia sendiri).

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
