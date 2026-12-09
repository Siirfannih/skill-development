# Langkah 5 · Sound design dan mix (cara editor), lalu dengar

Audio bukan angka target di skrip. Tujuannya: ucapan alami, musik mengikuti emosi cerita, setiap aksi visual punya bobot fisik. Satu sumber untuk angka dan aturan SFX, level, serta peran meteran adalah `audio-editor.md`; dokumen ini hanya alur kerjanya. Angka master dan imbang VO/BGM proyek ada di `spec/ref-spec/<proyek>.json` (grup editing: loudness, TP, LRA, VO vs BGM). Audio sama di semua perangkat, jadi dengarkan di perangkat apa pun yang kamu punya (headphone lebih baik) dan tulis catatan dengarmu.

## 1. Audit rough cut sebelum menyentuh visual
- **VO tidak dipercepat, fonem tidak dipotong.** Potong hanya di jeda mati; cek jendela ujung potong terhadap audio asli dan transkrip kata supaya akhiran tidak teriris (`scripts/gate/cut_check.py`).
- **Buang retake, jaga jembatan kalimat.** Jangan menyalin daftar potong lama tanpa memeriksa alur bicara.
- **Bersihkan bising pada VO lebih dulu** (peredam ringan + gate lembut di stem VO). Dilarang membungkam BGM untuk menyembunyikan VO kotor.
- **Uji pelafalan TTS** dengan satu kalimat sampel yang memuat nama merek sebelum mengunci seluruh VO.
- Waktu dan frame selalu dalam fps media (ffprobe), bukan angka tetap.

## 2. Dinamika cerita, bukan level rata
1. **VO menang saat bicara**; BGM menopang sebagai lantai energi yang hidup. Level asli VO tidak diturunkan (NEGATIF 9).
2. **Naik saat transisi dan montase**, mengisi momentum tanpa vokal utama.
3. **Stop-down** sesaat sebelum kalimat penekanan lalu masuk lagi di resolusi.
4. **Ganti cue atau energi saat pindah babak**; jangan satu loop datar.
5. **Loudness master mengikuti ref-spec** (target dan toleransi di sana, true peak aman). Naikkan dengan bersih; jangan bayar loudness dengan me-limit VO. Mengejar angka tanpa mendengar bukan editing: selesaikan dulu dengan telinga, lalu ukur.
6. **Bed musik dan ruang bass**: musik tidak hilang (lubang), tidak mono (lebar stereo cukup), dan bass tidak dipotong sepanjang video; ruang VO dibuat dengan level dan durasi, rincian di `audio-editor.md`.

## 3. SFX (keputusan Irfan #1 dan #1b; rincian di `audio-editor.md`)
- **Segmen motion graphic**: setiap gerak bermakna diberi SFX yang menempel, padat.
- **Segmen footage atau talking head**: SFX **wajib** saat (a) teks atau kalimat muncul, (b) transisi, (c) kamera bergerak. Di luar tiga kelas itu hanya aksen di momen kunci.
- Setiap SFX punya event visual; event dari tiga kelas itu tidak boleh sunyi. Daftar event diekspor dari timeline engine, cue **diturunkan** darinya (`scripts/audio/turunkan_cue.py`), tidak ditulis per kata atau dengan waktu literal.
- Waktu yang dicocokkan adalah puncak bunyi, bukan awal berkas (katalog: `scripts/audio/katalog_sfx.py`, kelas: `spec/sfx-kelas.json`).
- Pustaka nyata (`SFXIrfan`, `Kenyset`, `Epidemic`); detail famili: `guide/sfx/GUIDE.md`.

## 4. Meteran dan dengar
Meteran membaca WAV/MP4 final dan menghasilkan angka untuk keputusanmu: `scripts/gerbang/g01_g10_audio.py` (G1–G10: SFX per event, keterdengaran, ducking, imbang VO/BGM, stereo, busur BGM; daftar dan cara pakai di `audio-editor.md`). Alat lama di `audio-editor.md` §5 tidak dipakai sebagai penentu. Audio sama di semua perangkat; yang diperiksa di skala HP adalah visual dan keterbacaan (`scripts/gerbang/keterbacaan_hp.py`, KEPUTUSAN #10). Angka merah dibereskan atau diberi alasan tertulis. Lalu **dengar**: bagian yang diubah, semua transisi, semua momen kunci. Laporan dengar (earshot atau catatan telinga) dari md5 render yang diserahkan adalah bukti untuk `serah_gate.py`. Earshot atau alat dengar yang belum terpasang dipasang dulu (`tools/doctor.sh`); ia bukan alasan untuk melewati. Bila sesi berjalan di Mac tanpa numpy/earshot, jalankan di server render (`tools/doctor.sh --pc`), jangan mengaku sudah mendengar.
