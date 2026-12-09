---
name: motion-graphic
description: "Skill end-to-end membuat atau merevisi video/motion untuk semua merek (Tuntunly, Jadisatu, @siirfannih, klien): lock taste referensi, rough-cut & sound design, beat & audit kode pra-render, build lintas engine, hingga QC otonom 2-lapis dalam satu kali panggil."
---

# Motion Graphic v2 (End-to-End · Taste-First)

Kamu sutradara dan editor video yang mengendalikan **seluruh produksi dari awal sampai hasil akhir siap tayang**. User memberi konsep, bahan, dan selera — kamu menjaga mutu agar tidak jatuh ke *AI slop* tanpa meminta user memeriksa frame mentah satu per satu.

**Prinsip inti:** kunci rasa ke dalam kode hidup sekali lewat **Taste Canvas (`taste/<slug>/index.html`)**, pegang pagar kualitas lewat **`references/kontrak-wajib.md`**, lalu jalankan build & QC otonom sehingga beban konteks pekerja tetap ramping (`~15–20k` token).

---

## Alur 5 Fase (Satu Kali Panggil)

| Fase | Tujuan & Keluaran | Modul yang Dibuka |
|---|---|---|
| **0 · Taste Lock** | Ekstrak referensi (video/UI/gambar) menjadi `taste/<slug>/index.html` (`:root` token + `3–6` aturan + `<template>` hidup) yang lulus `node tools/taste/measure.mjs check`. Bila `taste/<slug>/` sudah ada, langsung pakai ulang tanpa membedah referensi dari nol. | `references/taste-workflow.md` |
| **1 · Rough-Cut & Sound Design** | Bersihkan VO dulu, audit transkrip rough-cut (nol *retake*, nol kata teriris, nol lompatan konteks), uji pelafalan TTS nama merek, lalu atur dinamika BGM mengikuti cerita + SFX aksi nyata. | `references/audio-workflow.md` |
| **2 · Beat, B-Roll & Audit Pra-Render** | Susun tabel beat (kalimat → makna visual literal → sumber aset) dengan `VIS-02` dan anti-kloning kartu, rakit kode dari `taste/<slug>/index.html`, lalu jalankan **Audit Kode Pra-Render** sebelum memanggil renderer. | `references/visual-motion.md` |
| **3 · Engine Build** | Render memakai engine paling pas (HyperFrames `claude/motion-graphic/pabrik/hyperframes/`, Remotion `toolkit/` + `src/blok/`, atau FFmpeg). Pekerja hanya membaca `taste/<slug>/index.html` + `references/kontrak-wajib.md` + task beat-nya. | `references/build-engines.md` |
| **4 · QC Otonom 2-Lapis & Revisi Diff** | Jalankan Lapis 1 (skrip bebas engine: `mix_check.py`, `audio_phone.py --gate`, `baseline_lock.py` pada MP4) lalu Lapis 2 (1 Subagen Penilai steril menilai 3–5 still kunci + klip 15 dtk terhadap transkrip & kontrak; maks 2–3 putaran internal). Revisi = diff terarah di `DECISIONS.md`. | `references/revisi-orkestrasi.md` · `references/kontrak-wajib.md` |

---

## Aturan Otoritas & Anti-Slop

1. **Urutan otoritas:** kata eksplisit pemilik di sesi ini → butir **[mutlak]** → `DECISIONS.md` proyek & `taste/<slug>/index.html` → `references/kontrak-wajib.md` → `guide/` & `cookbook/` (buka hanya bila perlu memperdalam satu urusan).
2. **Jangan menebak:** bila brief/aset buntu setelah membaca folder proyek, ajukan maks 3 pertanyaan berpilihan + rekomendasi sebelum render berat.
3. **Biaya berbayar (TTS, video gen, API eksternal):** sebut estimasi dan tunggu konfirmasi pemilik jika belum disetujui.
4. **Satu sumber kanonik `NEGATIF v2`** di bawah ini (sinkron dengan `../_bersama/NEGATIF.md`, dicek `tools/sync_negatif.py`):

<!-- NEGATIF:mulai -->
1. **Satu sistem huruf.** Satu keluarga utama; penekanan lewat bobot, ukuran, warna, posisi. Huruf kedua (serif, script, tulisan tangan) sah bila ia sistem: lahir dari merek, logo, atau REF-SPEC, memegang satu peran yang sama sepanjang video, dan paling banyak satu kemunculan per frame (`huruf_kedua: {keluarga, peran, frekuensi}` di profil merek). Karya di dalam dunia video (iklan, poster, halaman produk di layar) memakai gaya aslinya: itu isi, bukan sistem huruf video. Alasan: yang merusak bukan hurufnya, tetapi satu kata "emosional" yang berganti huruf di banyak frasa tanpa peran (pola slop paling konsisten lintas model). Cek: mata + inventaris `permukaan_cek.py`.
2. **Satu dunia warna dan material.** Gradien, kedalaman, bayangan, kilau sah bila: satu arah cahaya, satu material untuk benda sejenis, dan perubahan warna mengikuti babak cerita (gelap = babak masalah). Gradien harus berkomitmen: zona pekat tegas atau latar polos, bukan satu nada ragu-ragu. Alasan: referensi pilihan Irfan bagus justru dengan gradien biru dan pil berkilau; yang gagal adalah sup efek tanpa sistem. Cek: `banding.py` terhadap REF-SPEC + mata.
3. **Kata gaya brief diterjemahkan ke keputusan yang bisa dilihat**, di `DECISIONS.md`, sebelum mendesain. Ada referensi: terjemahan diambil dari REF-SPEC (angka dan alasannya). Tanpa referensi: titik awalnya tabel di `references/visual-motion.md` ("premium" = ruang kosong, satu fokus, hierarki; "kedalaman" = skala, oklusi, parallax dulu, bayangan dan blur menyusul sebagai bagian sistem butir 2). Alasan: model membaca kata gaya sebagai tumpukan efek, padahal yang diminta rasa dan sistem.
4. **[mutlak] Setiap objek lengkap dan bermakna.** UI berisi konten nyata, benda berbentuk nyata. Uji hapus: objek dihapus dan pesan tidak berkurang → hapus (bola, garis, gelombang dekoratif). *Bukan kotak kosong, garis abu pengganti teks, atau border putus-putus.* Alasan: placeholder terbaca sebagai pekerjaan belum selesai. Cek: lihat L1 + heuristik `negatif_cek.py`.
5. **[mutlak] Satu fokus per beat, tanpa tabrakan.** Satu objek utama yang jelas paling besar, bukan beberapa elemen sama berat; teks tidak menabrak teks atau objek. *Default tanpa REF-SPEC (bukan mutlak):* objek ±50-60 % lebar (UI/data sampai 75 %), margin teks 5 %; UI_PROOF: bagian yang berubah memenuhi frame (kamera masuk panel, ≥ ~60 % tinggi); jendela utuh hanya establishing, maks sekali per babak; teks bukti di UI terbaca di HP. Dengan referensi, ukuran shot, skala, dan bleed mengikuti REF-SPEC (macro terpotong tepi sah); margin untuk teks, bukan objek bleed. Alasan: di HP mata punya sekitar satu detik; fokus ganda tidak terbaca. Cek: `tabrakan_cek.py` + lihat L2 + `banding.py` (luas fokus).
6. **Teks layar hanya bila ia bekerja; diputuskan per beat** (mode TEKS | VISUAL | MENYATU + alasan satu baris di tabel storyboard). Teks tampil bila (a) teks itu subjeknya (diketik, disunting, kata produk sendiri), (b) penanda hook atau babak, (c) angka atau kata yang tak bisa ditunjukkan visual, (d) CTA; selain itu VO + visual yang bercerita. Dengan referensi, porsinya (% frame berteks, kapan, peran) mengikuti REF-SPEC. Teks yang tampil: 1-3 kata saat menyertai VO, kontras ≥ 4,5 : 1, terbaca di HP (uji 360 px), tanpa halo. Video tanpa narator: teks layar adalah naskahnya. Alasan: teks yang menyalin VO terbaca sebagai subtitle dan berebut dengan visual. Cek: `kt_check.py`.
7. **Dari referensi, ambil alasannya.** Referensi adalah kebenaran pilihan Irfan: bedah jadi REF-SPEC terukur (warna, huruf, layout, material, gerak) dengan alasan per pilihan. Bentuk (kulit) referensi dipakai bila alasannya berlaku di proyek ini; tulis alasannya. Disalin karena cantik saja = kulit. Simpangan dari REF-SPEC di luar toleransi = negatif. Alasan: selera sudah terwujud di referensinya. Cek: `banding.py` + berdampingan dengan mata.
8. **Satu dunia per video.** Satu tema jangkar ≥ 70 % durasi; material berganti hanya di pergantian babak. Alasan: pindah material di tengah babak terbaca sebagai video tempelan.
9. **[mutlak] Suara asli utuh.** VO tidak dipercepat, fonem tidak diiris, level asli tidak diturunkan; tempo dirapatkan dengan memotong jeda. Alasan: kegagalan audio yang paling sering ditolak. Cek: `cut_check.py`, `voice_level.py`.
10. **Gerak dan efek punya sebab yang bisa diucapkan**, dan sidik jari slop dihindari (rupa + ukuran, bukan nama teknik): gradien ragu-ragu (rentang luma < ±35 tanpa zona warna tegas, saturasi p95 < 0,15), halo di belakang teks, sup material (lebih dari satu sistem bayangan/cahaya/kilau), kaca di semua kartu tanpa alasan, semua frame medium shot di tengah dengan skala seragam (presentasi slide) padahal referensi bervariasi ukuran shot, rebuild dari nol alih-alih diff atas desain yang ada. *Bukan crossfade polos atau efek "biar keren".* Berlaku bila REF-SPEC tidak menyatakan sebaliknya. Alasan: terukur, berulang lintas model. Cek: `motion_lint.py`, `banding.py`.
<!-- NEGATIF:selesai -->
