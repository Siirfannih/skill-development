# Kontrak Wajib Pra-Eksekusi (1 Lembar · Bebas Engine)

Standar keras yang berlaku pada semua engine (Remotion, HyperFrames, FFmpeg) dan **wajib disertakan ke setiap brief pekerja**. Ringkasan atau interpretasi Head tidak boleh melonggarkan angka di bawah ini.

## 1. Audio & Rough-Cut
- **BGM wajib terdengar:** selisih `VO − BGM` saat bicara di kisaran `-12…-6 dB`. Jika memakai `peta_beat.json`, lubang/drop terencana tetap diizinkan, tetapi median BGM saat bicara **dilarang turun di bawah `-18 dB`** relatif VO (kecuali di jendela senyap yang tertulis eksplisit).
- **SFX bertenaga:** cue whoosh/swoosh/whip berada dalam rentang **`-6…-18 dB` di bawah puncak VO** dengan fade-in `≥ 30 ms`.
- **VO bersih sebelum mix:** lantai bising di jeda VO harus **`≤ -55 dBFS`** (dibereskan di VO, bukan membenamkan BGM); temuan gagal pada `mix_check.py` tidak boleh diabaikan.
- **Keutuhan kalimat:** audit transkrip rough-cut terhadap sumber sebelum masuk tahap visual — pastikan nol pengulangan (*retake*), nol huruf akhir kata teriris, dan nol lompatan kalimat yang memutus konteks.

## 2. Visual, B-Roll & Tipografi
- **Kesesuaian makna (`VIS-02`):** setiap B-roll dan motion graphic wajib menggambarkan secara literal apa yang sedang diucapkan (tidak menggandakan frame wajah pembicara untuk makna produksi massal atau menaruh klip yang berlawanan konteks).
- **Keterbacaan & lapisan aman:** teks tidak boleh tertutup kepala/tangan subjek hingga kata hilang, tidak boleh bertabrakan dengan subtitle, dan tidak boleh terpotong tepi frame. Teks di atas bidang terang wajib memakai penahan gelap/bayangan agar tetap terbaca kontras.
- **Keseragaman gaya coretan:** jika tipografi memakai font tulisan tangan, coretan/panah/garis penegas wajib memakai tekstur *hand-drawn* yang sepadan (bukan garis tipis mekanis).

## 3. Revisi & Pola Kerja Delegasi
- **Revisi = diff terarah:** saat melanjutkan video yang sudah ada, ikuti [revisi.md](revisi.md) — bagian yang tidak dikeluhkan dibiarkan utuh, perbaikan bergerak ke tengah (*toward the middle*), dan adegan terkunci dicek lewat `baseline_lock.py` langsung pada MP4 hasil render.
- **1 Head + subagen murah:** sesi utama bertindak sebagai **1 Head Agent** yang langsung men-spawn subagen lebih murah per tugas (tanpa rantai beberapa Head bertingkat).

## 4. QC Otonom 2-Lapis (Mass Production)
- **Lapis 1 (Satpam skrip, 0 token):** `mix_check.py`, `audio_phone.py --gate`, dan `baseline_lock.py` wajib lulus pada artefak keluaran (`WAV`/`MP4`/`JSON`).
- **Lapis 2 (Subagen Penilai steril):** sebelum render penuh dikirim ke pemilik, pembangun merender **3–5 still kunci + klip sampel 15 dtk**, lalu 1 subagen penilai terpisah (hanya melihat gambar/audio sampel, transkrip per detik, dan kontrak ini) memeriksa seluruh butir di atas. Perbaikan dikerjakan internal (maks 2–3 putaran) hingga lulus; pemilik hanya menerima hasil akhir.
