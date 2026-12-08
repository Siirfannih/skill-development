# Kontrak Wajib Pra-Eksekusi (1 Lembar · Bebas Engine)

Standar keras yang berlaku pada semua engine (Remotion, HyperFrames, FFmpeg) dan **wajib disertakan ke setiap brief pekerja**. Ringkasan atau interpretasi Head tidak boleh melonggarkan alur kerja di bawah ini.

## 1. Workflow & Keputusan Sound Design (Bukan Kunci Angka Mati)
- **Bersihkan & kunci VO dulu:** audit transkrip rough-cut terhadap take asli (bebas pengulangan *retake*, bebas ujung kata teriris, bebas lompatan kalimat) dan bersihkan bising ruangan pada VO terlebih dahulu — jangan pernah membungkam BGM hanya untuk menutupi VO yang kotor.
- **Atur dinamika BGM mengikuti cerita (bukan satu level rata):**
  - *VO menang saat bicara:* suara narator selalu jernih di depan, sementara BGM duduk menopang sebagai lantai energi dan ritme (tetap terasa hidup sesuai karakter video, tidak berebut vokal dan tidak diturunkan sampai hilang/sunyi).
  - *BGM naik saat transisi & montase:* angkat energi musik untuk mengisi momentum ketika tidak ada vokal utama atau saat pergantian dunia visual.
  - *BGM dijeda (stop-down) di momen kunci:* turunkan atau hentikan musik sejenak tepat sebelum kalimat penekanan/punchline agar pesan mendarat kuat, lalu masuk kembali pada resolusi.
  - *Ganti cue saat pindah babak:* sesuaikan aransemen dan energi musik dengan perubahan emosi, preferensi, serta tujuan tiap video.
- **Gunakan SFX untuk menopang aksi nyata:** pasang whoosh, klik UI, goresan, atau hit hanya saat ada gerak atau perubahan visual yang memicunya — cukup bertenaga agar terasa fisik tanpa menenggelamkan VO.
- **Peran skrip (`mix_check.py` / `audio_phone.py`):** skrip hanya menjadi pagar pengaman terhadap kesalahan ekstrem (musik lenyap, bising bocor, clipping), bukan pengganti keputusan dinamika sound design.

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
