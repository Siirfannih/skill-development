# Revisi, QC dua lapis, dan pola delegasi

Tujuan: pemilik meninjau hasil yang sudah matang, bukan mengoreksi kesalahan mendasar yang seharusnya tertangkap di sesi produksi.

## 1. Pola 1 Head Agent
- Sesi yang dibuka user memegang taste, urutan cerita, dan `DECISIONS.md`, lalu men-spawn subagen murah per tugas (rough cut, visual beat, sound design, penonton steril). Maksimal 3 subagen berjalan bersamaan di Mac.
- Tidak ada rantai Head bertingkat (Head Mac, Head PC, subagen).
- **Brief pekerja dari `scripts/ops/brief_pekerja.py`**, bukan ditulis bebas: pekerja memuat SKILL.md, buku-editor,
  NEGATIF, DECISIONS, kunci taste, REF-SPEC, keluhan sebelum tugas; orkestrator menulis TUGAS.md (§4) saja. Proyek
  warisan tanpa DECISIONS/kunci taste diisi fase 1-2 dari video terakhir yang disetujui (`--isi-warisan`) dulu.
- Setelah satu putaran besar, segarkan sesi dengan hanya `DECISIONS.md`, `taste/<slug>/index.html`, `kontrak-wajib.md`, dan berkas kode/audio terakhir.
- Beban berat (render, Blender, demucs, whisper) dijalankan di server render, bukan di Mac.

## 2. Dua lapis sebelum serah
**Lapis 1 · meteran** (0 token, membaca MP4/WAV/JSON final): meteran di `scripts/gerbang/` dan `scripts/audio/`, `scripts/baseline_lock.py check` pada MP4 (wajib di semua engine). fps dibaca dari media (Tuntunly 24); `frame_audit.py` diberi `--fps` hasil ffprobe karena bawaannya 30. Meteran memberi angka, bukan putusan selera.

**Lapis 2 · penonton steril** (sesi lain dari pembangun, juga saat revisi): menonton SELURUH render lewat `scripts/gerbang/lembar_tonton.py` + klip rentang yang berubah, **tanpa catatan build dan tanpa daftar keluhan** (brief `--peran penonton`); cacat lama di luar rentang yang diubah hanya tertangkap begitu. Rubrik: satu fokus · overlay menempel ke elemennya · tanpa elemen murah (plat/halo di belakang teks, kotak kosong) · teks terbaca tanpa plat · gerak bermakna · regresi vs versi sebelumnya; `halo_teks.py` dan `sorot_tambat.py` menunjuk lokasi. Keluhan diuji ulang sesudahnya, terpisah. Catatannya (`PENULIS:`) masuk manifest serah. Maks 2-3 putaran internal.

**Siapa yang menang**: penonton steril dan meteran hanya masukan. Bila keduanya lulus tetapi pemilik menolak, pemilik menang; selera diputus user dan dicatat di `DECISIONS.md`.

## 3. Revisi = diff terarah (toward the middle)
- **Brief orkestrator menilai rasa keseluruhan dulu, baru keluhan.** Sebelum menulis brief, orkestrator menonton
  render utuh dan menilai ragam transisi, nyawa (aksi di bingkai), kedalaman, dan motif penjahit (`buku-editor.md` §8
  "Rasa keseluruhan"), lalu membandingkannya dengan referensi yang ia tonton sendiri (`bedah-referensi.md` "Menonton
  sebagai orkestrator"). Brief yang hanya berisi daftar keluhan per timestamp membuat pekerja menambal titik demi titik
  sementara rasa keseluruhannya tidak pernah diminta: R13-R16 Tuntunly tidak sekali pun meminta ragam transisi, dan
  R16 berakhir dengan 23 dari 38 transisi geser kamera. Brief menyebut rasa yang dituju beserta mekanismenya, lalu
  keluhan sebagai contoh. Format brief: §4.
- **Struktur warisan diperiksa, bukan diwarisi diam-diam.** Komposisi yang dibangun di putaran awal membawa
  keputusannya ke setiap iterasi. Komposisi R13 Tuntunly dibangun sebagai satu panggung kamera virtual, sehingga setiap
  iterasi mewarisi geser kamera sebagai transisi bawaan. Di setiap putaran besar, orkestrator bertanya: keputusan apa
  yang dibawa struktur ini tanpa pernah dipilih (transisi, lapisan, ritme)? Bila ada, brief meminta tabel transisi
  baru (`visual-motion.md` §1b) dan memisahkan adegan dari panggung bersama bila perlu. Kunci (`locks/`) tetap
  menjaga yang sudah disetujui pemilik; struktur yang tidak pernah disetujui bukan kunci.
- Catat kata user verbatim + cakupan di `DECISIONS.md`. Bagian yang tidak disebut tetap utuh (`baseline_lock.py approve` untuk adegan yang sudah disetujui).
- Tiap keluhan dengan timestamp masuk `keluhan.json` dan diuji ulang di langkah 6 (strip + catatan tonton); perbaikan per **mekanisme**, bukan per timestamp, supaya bug tidak kembali. Keluhan dibaca sebagai kelas lalu diperiksa di seluruh video dengan meterannya: flash/glitch → `scripts/gerbang/kedip.py`, frame diam → `frame_statis.py`, teks kecil → `keterbacaan_hp.py`.
- **Tambalan maks 1 lapis**: patch di atas keluaran patch dikonsolidasikan ke sumber sebelum putaran berikut
  (`rantai_tambal.py`); overlay ditambat ke elemen target, bukan koordinat tangan (`sorot_koordinat.py`).
- Dilarang over-koreksi global atau melompat ke kutub sebaliknya. Contoh R14: keluhan "SFX spam" dijawab dengan mengurangi gerak demi angka kepadatan, hasilnya kartu workflow bisu. Perbaiki mekanismenya (sambungan bunyi, `audio-editor.md` §2b), dan pastikan gerak yang tersisa tetap berbunyi (`gerak_sfx.py`).
- **Kunci antar-iterasi.** Komponen yang sudah divalidasi pemilik disimpan di `locks/` proyek dan tidak boleh berubah
  diam-diam: frame adegan (`baseline_lock.py approve`), dan berkas non-visual seperti BGM, konfigurasi mix, data posisi
  teks (`baseline_lock.py approve-berkas <komponen> <berkas,...> --note "<keputusan>"`, md5). Setiap iterasi menjalankan
  `baseline_lock.py check [render.mp4] --dir locks --json qc/locks_cek.json` SEBELUM render final dan menyalin hasilnya
  ke laporan iterasi: berapa kunci, mana yang berubah, dan keputusan pemilik yang membukanya. Brief iterasi yang
  menunjuk komponen lain dari yang terkunci (R15: brief supervisor menunjuk BGM bervokal yang sudah diganti, dan teks
  "Januari 2027" yang sudah divalidasi turun ke zona subtitle) bukan izin: kunci hanya dibuka dengan `unlock` + catatan
  keputusan pemilik. Folder `locks_r8`/`locks_r9`/`locks_r10` per putaran boleh, tetapi satu `locks/` aktif yang dirujuk
  laporan, supaya iterasi berikut membandingkan dengan yang terakhir disetujui.
- "Selesai" diukur bukti: tulis "siap ditinjau" hanya setelah serah selesai lewat `serah_gate.py`.

## 4. Format brief orkestrator (taste dulu, baru kode)
Orkestrator adalah head: ia menonton, pekerja membangun dan mengukur. Ini isi TUGAS.md untuk `brief_pekerja.py`. Brief memakai urutan di bawah supaya pekerja
menerima cara pandang, bukan hanya angka dan daftar keluhan. Mekanismenya berbeda per video; urutannya tetap.

Sebelum menulis, orkestrator memeriksa tiga penyebab monoton (`buku-editor.md` §0): (1) apakah brief sebelumnya hanya
menambal keluhan; (2) apakah adegan dibangun di satu panggung atau satu lapisan kode yang mewariskan transisi bawaan;
(3) apakah penilaian referensi atau render bersandar pada angka, bukan pada yang ditonton.

````markdown
# BRIEF <putaran> · <proyek> (dari render <path> md5 <8 digit>)

## 1. Rasa keseluruhan (hasil menonton, dengan kata)
Ragam transisi · nyawa (aksi di bingkai) · kedalaman (latar/subjek/depan) · motif penjahit · bagian yang pemilik nilai
paling hidup dan dijadikan standar.

## 2. Temuan (akar, bukan gejala)
| # | Keluhan pemilik / temuan | Apa yang terjadi di render | Akar (mekanisme di kode atau alur) |

## 3. Bedah referensi (hanya bila ada referensi; video tidak diberikan ke pekerja)
Per momen kunci: apa yang terjadi → fungsi → kenapa cocok di referensi → mekanisme (blok REF-SPEC §5a).

## 4. Terjemahan ke proyek ini
Objek pembawa transisi kita, makna yang bisa menjadi tempat, jembatan netral, efek yang dipakai dan kenapa cocok di
video ini (`visual-motion.md` §1b, §1d), perlakuan teks (tekanan, nada, world-locked), motif penjahit.

## 5. Prinsip putaran ini (cara pandang, bukan ambang)
3-6 butir; tiap butir: rasa yang dituju → mekanisme → contoh dari render atau referensi.

## 6. Pembagian kerja dan batas berkas
Siapa menulis apa; komponen terkunci (`locks/`) yang tidak boleh berubah.

## 7. Bukti wajib di laporan
Tabel transisi (§1b) dan tabel efek (§1d) dengan kolom fungsi dan kenapa cocok; strip setiap transisi baru (sebelum,
tengah, sesudah); daftar rentang diam yang tersisa dan alasannya; bunyi penonjol vs pengiring; meteran (angka untuk
pekerja); gesekan skill.
````

Angka di brief (dB, detik, jumlah cut) hanya di bagian 2 dan 7, sebagai bukti dan bahan pemeriksa. Bagian 1, 3, 4,
dan 5 ditulis dengan kata: apa yang dilihat dan kenapa.
