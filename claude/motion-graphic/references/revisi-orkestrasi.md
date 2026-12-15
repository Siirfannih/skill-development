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
- **Keluhan soal selera: tanya pemilik dulu, selalu, juga saat merasa yakin.** Hanya pemilik yang tahu maksudnya, dan
  salah tafsir tidak terasa seperti ragu: begitu versi lama terlihat, model mencari beda teknis dengan draft.
  - **Selera** = font, warna, grade, layout, gerak, musik. Satu pertanyaan per atribut dengan pilihan tetap, satu frame
    (atau potongan bunyi) per pilihan di samping draft: **A** referensi · **B** konsep awal · **C** versi sebelumnya ·
    **D** bukan semuanya. Buka dulu bahan A dan B, lalu sebut dengan kata biasa apa yang terlihat di tiap frame. Satu
    sumber sering memuat lebih dari satu gaya: tiap gaya jadi pilihan sendiri (A1, A2) dengan frame-nya. Pilihan tanpa
    bahan dilewati. Jangan memberi rekomendasi: saranmu condong ke versi lama.
  - **Teknis** = benar-salahnya jelas tanpa selera (subtitle telat, salah ketik, kedip): langsung kerjakan.
  - Jawaban dicatat di tabel acuan: **frame + gaya yang terlihat**, hanya untuk atribut itu (memilih font ≠ mengganti warna). Mengeluh lagi soal atribut yang sama: tanya lagi.
  - Pertanyaan satu ronde digabung satu pesan; sambil menunggu, kerjakan yang teknis.
- **Acuan dicatat per atribut, bukan per versi**: tabel `atribut | acuan | kutipan pemilik` di `DECISIONS.md` (font,
  warna, grade, layout, gerak, audio, ...), termasuk "versi yang diterima". Tanpa kutipan = "dugaan": titik awal, bukan
  kunci. Bagian yang tidak disebut tidak ikut diubah, tetapi diam bukan persetujuan. "Kembalikan/lanjutkan kode X"
  mengganti basis kode saja; keputusan visual dan audionya tetap dari tabel. Contoh: R23 dibangun dari berkas putaran
  lama dan ikut membawa `bgm_r19`, padahal mix yang diterima pemilik R22; baris `audio | mix R22` yang menentukan.
- **Brief menilai rasa keseluruhan dulu, baru keluhan** (`buku-editor.md` §8 "Rasa keseluruhan"). Orkestrator menonton
  render utuh dan referensinya sendiri (`bedah-referensi.md` "Menonton sebagai orkestrator"). Daftar keluhan saja
  membuat pekerja menambal titik demi titik (R16: 23 dari 38 transisi geser kamera; ragam tidak pernah diminta).
- **Struktur warisan diperiksa.** Di putaran besar: keputusan apa yang ikut tanpa pernah dipilih
  (transisi, lapisan, ritme; mis. satu panggung mewariskan geser kamera)? Bila ada, brief meminta tabel transisi baru
  (`visual-motion.md` §1b) dan memisahkan adegan dari panggung bersama.
- Tiap keluhan dengan timestamp masuk `keluhan.json` dan diuji ulang di fase 4 (strip + catatan tonton); perbaikan per **mekanisme**, bukan per timestamp, supaya bug tidak kembali. Keluhan dibaca sebagai kelas lalu diperiksa di seluruh video dengan meterannya: flash/glitch → `scripts/gerbang/kedip.py`, frame diam → `frame_statis.py`, teks kecil → `keterbacaan_hp.py`.
- **Tambalan maks 1 lapis**: patch di atas keluaran patch dikonsolidasikan ke sumber sebelum putaran berikut
  (`rantai_tambal.py`); overlay ditambat ke elemen target, bukan koordinat tangan (`sorot_koordinat.py`).
- Dilarang over-koreksi global atau melompat ke kutub sebaliknya. Contoh R14: keluhan "SFX spam" dijawab dengan mengurangi gerak, hasilnya kartu workflow bisu; yang diperbaiki mekanismenya (sambungan bunyi, `audio-editor.md` §2b; cek `gerak_sfx.py`).
- **Kunci antar-iterasi.** Komponen yang divalidasi pemilik disimpan di satu `locks/` proyek yang aktif: frame adegan
  (`baseline_lock.py approve`) dan berkas seperti BGM, konfigurasi mix, posisi teks (`approve-berkas <komponen>
  <berkas,...> --note "<keputusan>"`). Kunci menjaga atribut yang dikutip di `--note`, bukan mengesahkan seisi frame.
  `baseline_lock.py check [render.mp4] --dir locks --json qc/locks_cek.json` jalan SEBELUM render final; hasilnya masuk
  laporan. Brief bukan izin: kunci hanya dibuka dengan `unlock` + catatan keputusan pemilik.
- "Selesai" diukur bukti: tulis "siap ditinjau" hanya setelah serah selesai lewat `serah_gate.py`.

## 4. Format brief orkestrator (taste dulu, baru kode)
Orkestrator menonton, pekerja membangun dan mengukur. Ini isi TUGAS.md untuk `brief_pekerja.py`; urutannya tetap supaya
pekerja menerima cara pandang, bukan hanya angka dan daftar keluhan. Sebelum menulis, periksa tiga penyebab monoton
(`buku-editor.md` §0).

````markdown
# BRIEF <putaran> · <proyek> (dari render <path> md5 <8 digit>)

## 1. Rasa keseluruhan (hasil menonton, dengan kata)
Ragam transisi · nyawa (aksi di bingkai) · kedalaman (latar/subjek/depan) · motif penjahit · bagian yang pemilik nilai
paling hidup dan dijadikan standar.

## 2. Temuan (akar, bukan gejala)
| # | Keluhan pemilik / temuan | Atribut · acuan (§3) | Apa yang terjadi di render | Akar (mekanisme di kode atau alur) |

## 3. Bedah referensi (hanya bila ada referensi; video tidak diberikan ke pekerja)
Per momen kunci: apa yang terjadi → fungsi → kenapa cocok di referensi → mekanisme (blok REF-SPEC §5a).

## 4. Terjemahan ke proyek ini
Untuk adegan yang berubah, tulis apa yang harus dipahami penonton tanpa suara, bukti visual dari bahan proyek, dan apa yang tetap. Cek dengan mematikan suara. Bila perbedaannya hanya terbaca dari penjelasan editor, ubah aksi atau komposisinya.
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
