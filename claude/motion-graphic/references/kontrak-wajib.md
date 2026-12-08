# Kontrak Wajib Pra-Eksekusi (1 Lembar · Bebas Engine)

Standar keras yang berlaku pada semua engine (Remotion, HyperFrames, FFmpeg) dan **wajib disertakan ke setiap brief pekerja**. Ringkasan atau interpretasi Head tidak boleh melonggarkan alur kerja di bawah ini.

## 1. Workflow & Keputusan Sound Design (Bukan Kunci Angka Mati)
- **Bersihkan & kunci VO dulu:** audit transkrip rough-cut terhadap take asli (bebas pengulangan *retake*, bebas ujung kata teriris, bebas lompatan kalimat) dan bersihkan bising ruangan pada VO terlebih dahulu — jangan pernah membungkam BGM hanya untuk menutupi VO yang kotor.
- **Uji pelafalan nama merek/istilah lokal (TTS):** sebelum men-generate dan mengunci seluruh VO TTS, uji 1 kalimat sampel untuk memastikan nama produk/istilah lokal dilafalkan alami dan benar.
- **Atur dinamika BGM mengikuti cerita (bukan satu level rata):**
  - *VO menang saat bicara:* suara narator selalu jernih di depan, sementara BGM duduk menopang sebagai lantai energi dan ritme (tetap terasa hidup sesuai karakter video, tidak berebut vokal dan tidak diturunkan sampai hilang/sunyi).
  - *BGM naik saat transisi & montase:* angkat energi musik untuk mengisi momentum ketika tidak ada vokal utama atau saat pergantian dunia visual.
  - *BGM dijeda (stop-down) di momen kunci:* turunkan atau hentikan musik sejenak tepat sebelum kalimat penekanan/punchline agar pesan mendarat kuat, lalu masuk kembali pada resolusi.
  - *Ganti cue saat pindah babak:* sesuaikan aransemen dan energi musik dengan perubahan emosi, preferensi, serta tujuan tiap video.
- **Level tayang nyaman & ruang frekuensi:** jangan membiarkan master terlalu pelan hanya karena menghindari limiter; naikkan gain bersih tanpa merusak dinamika, dan beri ruang pada instrumen padat (terutama mid-high) agar tidak berebut kejernihan dengan vokal.
- **Gunakan SFX untuk menopang aksi nyata:** pasang whoosh, klik UI, goresan, atau hit hanya saat ada gerak atau perubahan visual yang memicunya — cukup bertenaga agar terasa fisik tanpa menenggelamkan VO.
- **Peran skrip (`mix_check.py` / `audio_phone.py`):** skrip hanya menjadi pagar pengaman terhadap kesalahan ekstrem (musik lenyap, bising bocor, clipping), bukan pengganti keputusan dinamika sound design.

## 2. Visual, Kamera, B-Roll & Tipografi
- **Kesesuaian makna (`VIS-02`):** setiap B-roll dan motion graphic wajib menggambarkan secara literal apa yang sedang diucapkan (tidak menggandakan frame wajah pembicara untuk makna produksi massal atau menaruh klip yang berlawanan konteks).
- **Anti-kloning aset identik:** grid, wall, atau montase wajib memakai variasi isi, judul, atau visual nyata — dilarang mengulang satu kartu identik berkali-kali.
- **Keterbacaan HP & bebas *edge clipping* saat bergerak:** pastikan teks hero tidak terpotong tepi frame ketika kamera bergerak (bukan hanya saat diam), teks tidak tertutup kepala/tangan hingga kata hilang atau bertabrakan dengan subtitle, fokus UI/teks cukup besar untuk layar HP tanpa bidang kosong mendominasi, dan teks di atas latar terang memakai penahan gelap/bayangan agar kontras terjaga.
- **Transisi bersih & sinkron transkrip:** tidak ada frame blank putih, blur smear kasar, atau *ghosting* wajah tertinggal saat pindah dunia visual; teks layar hanya menampilkan kata yang benar-benar diucapkan pada rentang beat transkrip terbaru; jaga ritme penutup/CTA tetap hidup.
- **Keseragaman gaya coretan:** jika tipografi memakai font tulisan tangan, coretan/panah/garis penegas wajib memakai tekstur *hand-drawn* yang sepadan (bukan garis tipis mekanis).

## 3. Revisi, Delegasi & Infrastruktur
- **Revisi = diff terarah & jaga keputusan terkunci:** saat melanjutkan video yang sudah ada, ikuti [revisi.md](revisi.md) — bagian yang tidak dikeluhkan dibiarkan utuh, perbaikan bergerak ke tengah (*toward the middle*), **dilarang menyuntikkan satu gimmick baru secara global ke semua adegan untuk menjawab keluhan lokal**, pastikan elemen gaya yang sudah dikunci di `DECISIONS.md` tidak terhapus saat merapikan layout, dan kunci adegan lewat `baseline_lock.py` pada MP4 apa pun engine-nya.
- **1 Head + subagen murah:** sesi utama bertindak sebagai **1 Head Agent** yang langsung men-spawn subagen lebih murah per tugas (tanpa rantai beberapa Head bertingkat).
- **Anti-crash infrastruktur:** cek ruang disk kerja sebelum render berat dan **dilarang membuat symlink berantai `node_modules` antar-proyek**.

## 4. QC Otonom 2-Lapis (Mass Production)
- **Lapis 1 (Satpam skrip, 0 token):** `mix_check.py`, `audio_phone.py --gate`, dan `baseline_lock.py` wajib lulus pada artefak keluaran (`WAV`/`MP4`/`JSON`).
- **Lapis 2 (Subagen Penilai steril):** sebelum render penuh dikirim ke pemilik, pembangun merender **3–5 still kunci + klip sampel 15 dtk**, lalu 1 subagen penilai terpisah (hanya melihat gambar/audio sampel, transkrip per detik, dan kontrak ini) memeriksa *edge clipping* saat gerak, variasi aset, kebersihan transisi, serta kepatuhan `DECISIONS.md`. Perbaikan dikerjakan internal (maks 2–3 putaran) hingga lulus; pemilik hanya menerima hasil akhir.
