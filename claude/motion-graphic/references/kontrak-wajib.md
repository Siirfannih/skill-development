# Kontrak Wajib Pra-Eksekusi (1 Lembar · Bebas Engine)

Standar keras yang berlaku pada semua engine (Remotion, HyperFrames, FFmpeg) dan **wajib disertakan ke setiap brief pekerja bersama `taste/<slug>/index.html`**. Ringkasan atau interpretasi Head tidak boleh melonggarkan alur kerja di bawah ini.

## 1. Workflow & Keputusan Sound Design
- **Bersihkan & kunci VO dulu:** audit transkrip rough-cut terhadap take asli (bebas pengulangan *retake*, bebas ujung kata teriris, bebas lompatan kalimat) dan bersihkan bising ruangan pada VO terlebih dahulu — jangan membungkam BGM untuk menutupi VO yang kotor.
- **Uji pelafalan nama merek/istilah lokal (TTS):** uji 1 kalimat sampel sebelum men-generate dan mengunci seluruh VO TTS.
- **Atur dinamika BGM mengikuti cerita:** *VO menang saat bicara* (BGM duduk menopang, tidak berebut vokal dan tidak diturunkan sampai sunyi), *BGM naik* saat transisi/montase, *BGM dijeda (stop-down)* di momen kunci sebelum punchline, dan *ganti cue* saat pindah babak.
- **Level tayang nyaman & ruang frekuensi:** jaga volume akhir tetap nyaman tanpa takut menaikkan gain bersih, dan beri ruang mid-high pada instrumen padat agar tidak berebut vokal.
- **SFX menopang aksi nyata:** pasang whoosh, klik UI, goresan, atau hit hanya saat ada gerak visual yang memicunya (`100%` transisi dan flash visual wajib punya pasangan cue SFX).
- **Peran skrip (`mix_check.py` / `audio_phone.py`):** pagar pengaman kesalahan ekstrem (musik lenyap, bising bocor, clipping), bukan pengganti keputusan dinamika rasa.

## 2. Visual, Kamera, B-Roll & Audit Kode Pra-Render
- **Pakai `taste/<slug>/index.html`:** salin token `:root`, aturan, dan gaya komponen hidupnya; jangan menebak ulang warna atau font.
- **Kesesuaian makna (`VIS-02`) & anti-kloning:** setiap B-roll/motion menjelaskan literal ucapan saat itu; dilarang mengulang satu kartu identik atau menduplikasi frame wajah `1→4→16` untuk produksi massal, dan hindari B-roll kartu melayang kecil di atas pembicara.
- **Keterbacaan HP & bebas *edge clipping* saat gerak:** cek teks hero tidak terpotong tepi saat kamera bergerak, tidak tertutup wajah/subtitle, skala UI layak baca di layar 360 px tanpa bidang kosong `> 60%`, dan teks di latar terang memakai kontras tinggi (coretan selaras tekstur font).
- **Audit Kode Pra-Render (wajib sebelum render penuh):** cek kontras hex vs piksel latar, pastikan highlight/coretan terikat langsung ke elemen teks, cek tidak ada tabrakan durasi tween/efek kamera, verifikasi 1:1 timestamp transisi ↔ SFX, dan cek FPS klip sumber (`ffprobe`, nol `18 fps` mentah berframe ganda).

## 3. Revisi, Delegasi & Kesehatan Sesi
- **Revisi = diff terarah & jaga keputusan terkunci:** ikuti [revisi-orkestrasi.md](revisi-orkestrasi.md) — bagian tak dikeluhkan tetap utuh, bergerak ke tengah (*toward the middle*), **dilarang menyuntikkan satu gimmick global untuk keluhan lokal**, jaga keputusan gaya `DECISIONS.md` tetap hidup setelah relayout, dan kunci adegan di MP4 dengan `baseline_lock.py`.
- **1 Head + subagen murah + batas kompaksi:** 1 Head langsung men-spawn subagen murah; setelah satu putaran besar selesai, reset sesi baru dengan hanya membawa `DECISIONS.md`, `taste/<slug>/index.html`, dan kontrak ini agar kecerdasan model tidak turun.
- **Anti-crash infrastruktur:** cek disk sebelum render dan **dilarang membuat symlink berantai `node_modules` antar-proyek**.

## 4. QC Otonom 2-Lapis (Mass Production)
- **Lapis 1 (Satpam skrip, 0 token):** `mix_check.py`, `audio_phone.py --gate`, `baseline_lock.py`, dan `node tools/taste/measure.mjs check` (bila ada perubahan `taste/`) wajib lulus.
- **Lapis 2 (Subagen Penilai steril):** sebelum render penuh dikirim ke pemilik, pembangun merender **3–5 still kunci + klip sampel 15 dtk**, lalu 1 Subagen Penilai terpisah (tanpa catatan build) memeriksa *edge clipping* saat gerak, variasi aset, bebas blank/ghosting transisi, serta kepatuhan `DECISIONS.md` (maks 2–3 putaran internal; pemilik hanya meninjau hasil akhir).
