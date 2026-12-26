---
name: motion-graphic
description: "Bikin atau revisi video/motion untuk merek apa pun (Tuntunly, Jadisatu, siirfannih, klien) sebagai editor profesional: pilih gaya dari referensi, rough cut, fine cut, sound design, lalu tonton dan dengar hasilnya sebelum serah. Juga revisi dan bedah referensi."
---

# Motion Graphic · mulai dari maksud penonton

Mulai di tahap yang diminta. Bila perlu bantuan kreatif, ambil satu bagian dari `../../curriculum/SKILL.md`. Naskah final langsung ke visual, revisi kecil langsung ke produksi. Lewati pelajaran yang sudah dikuasai.

Pilih teknik yang paling menjelaskan ide, termasuk di luar katalog. Periksa aksi yang dijanjikan pada saat penonton mendengarnya. Dalam tutorial, sorotan mengikuti objek yang disebut dan petunjuk tidak menutup tindakan. Jika dua potongan hanya beda crop, jangan mengklaim telah memperlihatkan proses. Pertahankan keputusan pemilik dan butir mutlak di bawah.

## Alur editor sesuai kebutuhan

**Buka hanya jalur saat ini.** Mulai dari pesan terbaru, keputusan yang relevan dan bahan yang tersedia. Jika satu langkah cukup, kerjakan langsung. Jangan memuat seluruh buku, proyek, atau riwayat untuk satu pertanyaan.

- Ide mentah atau layout baru → `references/routes/ide.md`. Boleh eksplorasi tanpa footage, template atau pilihan gaya dari user.
- Footage → `references/roughcut.md`. Pertanyaan teknis produksi → cari bagian terkait di `references/routes/production.md` atau `references/buku-editor.md`.
- Revisi → bandingkan sumber dan apa yang dijaga pada atribut terkait. Lihat `references/revisi-orkestrasi.md` §3 jika perlu. Sebelum mengirim: `scripts/gerbang/cek_revisi.py`; kesalahan yang sering berulang ada di `guide/hindari/GUIDE.md`.
- Menyusun versi atau membagi pekerjaan → `references/routes/scenes.md`. Satu Head, satu pemeriksaan sebelum distribusi. Worker menerima kata asli user dan boleh memilih solusi lokal.
- Serah → `references/delivery-gate.md`. Lihat dan dengarkan hasil aktual. Gunakan `scripts/gerbang/serah_gate.py` dan penonton terpisah dari pembangun untuk hasil akhir.

Naskah final dan storyboard disetujui pemilik sebelum build atau render. Minta persetujuan kredit sebelum biaya. Jangan anggap diam sebagai persetujuan. Simpan keputusan proyek di `DECISIONS.md`.

Bila produksi perlu beberapa tahap, masuk di tahap yang relevan. Nama file di bawah relatif ke `references/`.

1. **Rough cut** jika sudah ada bahan rekaman. Untuk suara lihat `audio-workflow.md`.
2. **Fast edit** untuk arah visual, `taste-workflow.md`, `taste/<slug>/index.html`, `teks.md` atau `peta-beat.md`. Referensi baru lewat `bedah-referensi.md` dan `spec/ref-spec/`.
3. **Full edit** untuk teknik gerak di `visual-motion.md` atau pilihan engine di `build-engines.md`.
4. **Evaluasi** sesuai `kontrak-wajib.md`.
5. **Review pemilik** untuk keputusan dan revisi.

## Menonton dan mendengar adalah kerja editor

Tinjau aksi lewat klip dan suara lewat audio aktual. `SERAH: DITERIMA (bukti teknis saja)` tidak membuktikan mutu atau izin tayang. Sebut bagian yang belum diperiksa. Pada tim dengan peran terpisah, peninjau menilai ekspor dan koordinator memeriksa bukti, tanpa mengulang pekerjaan yang sama.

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
