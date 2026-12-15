# Kontrak kerja (1 lembar, bebas engine)

Pagar yang berlaku di semua engine dan **disertakan ke setiap brief pekerja bersama `taste/<slug>/index.html`**. Ringkasan Head tidak boleh melonggarkannya. Ini batas kerja editor, bukan daftar skrip: nama alat ada di `PETA.md`.

## 1. Suara dan sound design
- Bersihkan dan kunci VO dulu (nol retake, nol ujung kata teriris, nol lompatan kalimat). Jangan membungkam BGM untuk VO kotor.
- Uji pelafalan nama merek TTS dengan satu kalimat sebelum mengunci VO.
- Dinamika BGM mengikuti cerita (`audio-workflow.md`). Level asli VO tidak diturunkan.
- SFX mengikuti KEPUTUSAN #1/#1b: per segmen, setiap SFX berpasangan dengan event visual, dan teks muncul, transisi, serta gerak kamera tidak boleh sunyi (`audio-editor.md`). Dilarang menulis SFX per kata atau dengan waktu literal; cue diturunkan dari daftar event.
- Meteran: `scripts/gerbang/g01_g10_audio.py` (G1–G10 pada MP4 + stem final: SFX per event, keterdengaran, ducking, imbang, busur BGM; rincian `audio-editor.md`). Alat lama di `audio-editor.md` §5 tidak dipakai sebagai penentu.
- Angka loudness, imbang VO/BGM, dan batas kepadatan hanya dari `audio-editor.md` dan ref-spec; dokumen lain tidak menyalinnya.

## 2. Visual, kamera, B-roll
- Pakai `taste/<slug>/index.html`: token `:root`, aturan, komponen. Jangan menebak ulang warna atau font. Peran huruf: `teks.md`.
- Makna (`VIS-02`) dan anti-kloning: tiap B-roll menjelaskan ucapan saat itu; tidak mengulang satu kartu atau wajah `1→4→16`; tidak ada kartu melayang kecil di atas pembicara.
- Teks hero tidak terpotong tepi saat kamera bergerak, tidak tertutup wajah atau subtitle; UI terbaca di skala layar HP (tonton, dan ukur dengan `scripts/gerbang/keterbacaan_hp.py`).
- Footage yang sama tidak dipakai ganda untuk efek lensa (lapisan duplikat).
- **Audit Kode Pra-Render** sebelum render penuh: `visual-motion.md` §3. fps sumber dan fps proyek dibaca dari media; tidak ada klip fps ganjil masuk mentah.

## 3. Revisi, delegasi, sesi
- Revisi = diff terarah; keluhan soal selera ditanyakan dulu, acuan per atribut (`revisi-orkestrasi.md` §3): bagian tak dikeluhkan tidak ikut diubah (kunci adegan di MP4 dengan `scripts/baseline_lock.py`), tidak ada gimmick global untuk keluhan lokal, keputusan di `DECISIONS.md` tetap hidup.
- 1 Head + subagen murah; setelah putaran besar, sesi baru hanya membawa `DECISIONS.md`, `taste/<slug>/index.html`, dan kontrak ini.
- Cek disk sebelum render; tidak ada symlink berantai `node_modules`.

## 4. Serah
Serah hanya lewat `scripts/gerbang/serah_gate.py` (`delivery-gate.md`). Menonton dan mendengar final adalah kerja editor; buktinya terikat md5 render yang diserahkan.
