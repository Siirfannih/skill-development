# Handoff fase <n> · <proyek> · <tanggal>

Mulai dari kutipan permintaan pemilik dan bagian yang harus tetap utuh. Kerjakan fase yang ditugaskan. Nilai hasil sesuai tujuan meski pemeriksaan teknis sudah berhasil. Laporkan bukti yang dilihat serta kekurangan yang masih ada.

## Sumber sesuai tugas
1. Paket `handoff/PAKET-<n>.md` dan `SERAH.md` bila ada. Bila batas penting tidak ikut, periksa kutipan asli sebelum memilih.
2. Blok NEGATIF di `SKILL.md` cukup sekali. Buka cabang terkait bila perlu, misalnya `references/audio-workflow.md`.
   Fase visual dapat memakai acuan gambar yang relevan di bawah.
3. Jika relevan, buka `contract.json` dan `audio/ORDER.json`.

## Contoh brief bergambar untuk teknik yang dipinjam
Bila memakai kartu, pilih bagian yang menunjukkan mengapa teknik cocok dengan bahan proyek.

### <beat · detik>
- **Maksud adegan:** <satu kalimat: apa yang harus dirasakan penonton di sini>
- **Footage kita:** <`qc/kondisi/<beat>.jpg`> · kondisi: <latar gelap/terang, pakaian polos/bermotif, skala wajah, ruang kosong di mana, kamera diam/bergerak>
- **Spine gaya:** <`qc/spine/R2.jpg`, `qc/spine/R6.jpg`>: peran teks yang muncul di beat ini dan wujudnya yang sudah dikunci
- **Teknik yang dipinjam:** <kartu 83 T3b · frame kunci/klip `guide/referensi/sheets/keyframes/83-k8-urutan-pengantar-at.jpg`>
  - Kenapa bekerja di aslinya: <salin dari kartu>
  - Kondisi kita beda di: <mis. latar kita terang> → sesuaikan: <salin "Bila kondisinya beda" yang cocok>
  - Jangan pakai bila: <salin; Sutradara sudah memastikan tidak berlaku di beat ini>
- **Lulus bila:** still sanding (`qc/sanding/<beat>.jpg`: still kita · frame kunci kartu · still spine) dinilai Sutradara dengan pertanyaan "Yang harus terasa sama" dari kartu: <salin 2–4 pertanyaan yang relevan>

Angka dari kartu tidak ditulis sebagai target. Bila pekerja butuh angka awal, tulis "pengamatan di video asli: …" dan biarkan still sanding yang memutuskan.

**Pelajaran yang berlaku di beat ini** (disalin dari `guide/<urusan>/GUIDE.md` §Cara memutuskan, hanya yang kondisinya cocok):
- <bila …, jangan/pilih …, karena …; yang boleh: …>

**Jangan seperti ini** (dari `cookbook/contoh-gagal/`, yang mirip dengan beat ini):
- <nomor entri + satu kalimat sebabnya>

## Tujuan fase
<satu kalimat: apa yang harus benar setelah fase ini>

## Masukan terkunci (jangan diubah)
- <file + sha dari fase sebelumnya>

## Keluaran
- <file yang harus ada, path persis>
- Gerbang yang harus PASS: <perintah persis, mis. `audio_order.py lock suara … --voice-source …`>

## Batas
- Tidak mengubah fase hulu. Bila masukan terkunci salah, berhenti dan catat temuannya di `SERAH.md` (`serah_terima.py tulis … --keputusan`).
- Render hanya draft/still; render final hanya di fase 5. Menunggu render: satu `scripts/ops/tunggu.sh --pid/--log/--job` (≤ 9 menit per panggilan), bukan `sleep` berulang atau cek status.

## Laporan balik (≤ 15 baris)
PASS/FAIL tiap gerbang + bukti angka, file yang dibuat, penyimpangan beserta alasannya, titik lanjut.
