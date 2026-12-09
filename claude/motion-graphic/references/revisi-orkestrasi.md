# Fase 4 · QC Otonom 2-Lapis, Revisi Diff & Pola Delegasi

Tujuan fase ini: **pemilik cukup meninjau hasil akhir yang sudah matang**, bukan mengoreksi satu per satu kesalahan mendasar yang seharusnya tertangkap di dalam sesi produksi.

## 1. Pola 1 Head Agent (Anti-Distorsi & Anti-Kompaksi)
- **1 Head Agent utama:** sesi yang dibuka user memegang kendali penuh atas taste, urutan cerita, dan keputusan `DECISIONS.md`, lalu men-spawn subagen lebih murah per tugas (rough-cut/transkrip, visual beat, sound design, penilai steril).
- **Dilarang rantai beberapa Head bertingkat** (Head Mac → Head PC → Subagen) karena merusak konteks asli dan membakar kuota.
- **Anti-penurunan kecerdasan (batas konteks):** jangan biarkan satu sesi kerja menumpuk kompaksi berulang hingga detail visual pudar. Setelah satu putaran besar atau revisi selesai, segarkan sesi baru dengan hanya membawa `DECISIONS.md`, `taste/<slug>/index.html`, `kontrak-wajib.md`, dan berkas kode/audio terakhir.

## 2. QC Otonom 2-Lapis Sebelum Mengirim ke Pemilik
Sebelum merender video penuh atau mengirim ke pemilik, wajib lulus dua lapis pemeriksaan berikut:

### Lapis 1 · Satpam Skrip Deterministik (0 Token · Bebas Engine)
Jalankan pada artefak universal (`WAV`, `MP4`, `JSON`):
- **Audio:** `mix_check.py` dan `audio_phone.py --gate` (pastikan nol gagal musik tenggelam, nol lantai bising `> -55 dBFS`, nol cue tanpa waktu).
- **Kunci Adegan Revisi:** `scripts/baseline_lock.py check` langsung pada MP4 hasil render (wajib di HyperFrames, Remotion, maupun FFmpeg; tidak boleh dilewati meski di luar folder standar).

### Lapis 2 · Subagen Penilai Steril (Model Lebih Murah)
Head merender cepat **3–5 still kunci + klip sampel 15 dtk** (dan untuk revisi: potongan rentang yang berubah + lembar before/after), lalu menyerahkannya ke **1 Subagen Penilai terpisah** yang **tidak membaca catatan build atau alasan pembangun** — ia hanya membawa:
1. Gambar/klip sampel + transkrip kalimat pada detik tersebut.
2. `references/kontrak-wajib.md` + `taste/<slug>/index.html` + `DECISIONS.md`.

Penilai wajib menolak dan mengembalikan ke pembangun (maks 2–3 putaran internal) bila menemukan:
- *Edge clipping* teks hero **saat kamera bergerak**, teks tertumpuk wajah/subtitle, atau blank putih/*ghosting* transisi.
- Kontras warna tidak terbaca, coretan mekanis tipis di atas tulisan tangan, atau skala UI terlalu kecil untuk HP.
- Kloning kartu identik di grid/wall, B-roll kartu melayang tempelan, atau isi B-roll/UI tidak nyambung dengan ucapan.
- Hilangnya keputusan gaya yang sudah dikunci sebelumnya di `DECISIONS.md`.

## 3. Aturan Revisi = Diff Terarah (`toward the middle`)
- **Kelola revisi sebagai diff:** catat kata user verbatim + cakupan di `DECISIONS.md`. Bagian yang tidak disebut tetap utuh (`baseline_lock.py approve` pada adegan yang sudah disetujui).
- **Dilarang over-koreksi global & melompat ke kutub ekstrem:** memperbaiki keluhan fokus pada satu adegan tidak boleh menyuntikkan elemen/gimmick baru ke semua frame, dan memperbaiki warna/volume tidak boleh melompat ke ekstrem sebaliknya; jaga pilihan gaya terkunci di `DECISIONS.md` tetap hidup setelah relayout.
- **"Selesai" diukur oleh bukti:** tulis *"siap ditinjau"* beserta ringkasan hasil Lapis 1 & Lapis 2 hanya setelah semua gerbang lulus.
