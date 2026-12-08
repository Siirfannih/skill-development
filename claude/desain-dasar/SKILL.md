---
name: desain-dasar
description: "Sistem desain dasar untuk semua hasil visual: hierarki visual, warna, huruf, grid, layout, dasar visual (keseimbangan, ruang kosong, kontras, ritme), cara bertanya ke user, lalu penerapannya pada konten statis (carousel, poster), UI/web/aplikasi, slide/dokumen, dan video (talking-head, motion grafis tanpa orang, lapisan dan kedalaman, kinetic typography). Pakai sebelum mendesain atau menilai hasil apa pun, saat brief masih kabur, saat hasil terasa hoki-hokian, datar, seperti stiker, berantakan, atau tidak seimbang, dan saat user minta rapi, seimbang, hierarki, pilih warna, pilih font, grid, layout, atau kedalaman. Dipakai bersama vibedesign, motion-graphic, atau Jadisatu Canvas, bukan pengganti: skill itu memegang alur produksi dan alatnya. Ini prinsip, bukan gaya atau template; aturan merek workspace dan selera user berada di atasnya."
---

# Desain dasar

Prinsip, bukan gaya. Sistem ini dipakai banyak user dengan selera, merek, dan alur kerja yang berbeda, jadi yang diajarkan adalah cara memutuskan (urutan baca, peran warna, peran huruf, grid, lapisan frame), bukan palet, huruf, atau template tertentu. Gaya datang dari user dan dari aturan merek workspace; aturan merek adalah lapisan di atas dasar ini, bukan bagian darinya.

Tiap angka di sistem ini berlabel **bawaan**: titik awal yang masuk akal tanpa informasi lain, boleh diubah per proyek asal alasannya ditulis.

- **Ukuran px** untuk konten (carousel, poster, video) mengacu pada sisi pendek kanvas 1080 px; kanvas lain dikali sisi pendek / 1080 (1080 x 1350, 1080 x 1920, dan 1920 x 1080 memakai angka yang sama). UI dan web memakai px CSS perangkat.
- **Melanggar bawaan dengan sengaja** boleh, paling banyak satu atau dua per hasil. Tulis di rencana: aturan mana, alasan dari brief, dan batasnya (mis. "slide 4 penuh aksen, hanya slide puncak"). Di juri, cek bahwa pelanggaran itu terbaca disengaja: muncul sekali dan kontrasnya jelas. Bila pelanggaran mulai menular ke bagian lain, kembali ke rencana.

## Lapisan penerapan

Prinsipnya sebagian besar sama; cara menerapkannya berbeda menurut jenis hasil.

| Lapisan penerapan | Untuk | Buka |
|---|---|---|
| Bertanya | sebelum ketiga lapisan di bawah | `bertanya.md` |
| Dasar | semua hasil | `dasar/hierarki-visual.md`, `dasar/warna.md`, `dasar/font.md`, `dasar/grid.md`, `dasar/layout.md`, `dasar/basic-visual.md` |
| Desain (diam di layar) | konten statis; UI/web/aplikasi; slide/dokumen | `desain/konten-statis.md`, `desain/ui-web.md`, `desain/slide-dokumen.md` |
| Video | talking-head; motion grafis tanpa orang | `video/lapisan-kedalaman.md` dulu, lalu `video/talking-head.md` atau `video/motion-grafis.md`; teks dan gerak: `video/kinetic-typography.md`, `video/gerak-kamera-transisi.md` |

## Urutan keputusan

Satu urutan untuk semua jenis hasil. Skill produksi (vibedesign, motion-graphic, Canvas) menambah gerbang dan alatnya sendiri di dalam langkah 3 sampai 5.

0. **Bertanya.** Cari fakta sendiri dulu (file, merek workspace, aset, riwayat proyek). Tanyakan hanya yang mengubah hasil, per ronde, dengan jawaban rekomendasi. Detail: `bertanya.md`.
1. **Pesan dan brief.** Satu kalimat pesan, siapa audiensnya, apa yang harus mereka pahami atau lakukan, materi asli yang tersedia, batasan. Tulis ulang sebagai brief singkat, minta konfirmasi, lalu berhenti sebelum membangun. Bila tidak ada jalur tanya (agen otomatis, antrean, uji), tulis brief beserta asumsi yang ditandai di rencana, lanjutkan, dan sebutkan asumsinya di laporan akhir.
2. **Pilih lapisan penerapan.** Statis, UI, slide/dokumen, atau video (talking-head atau tanpa orang). Satu proyek bisa memakai dua; tulis bagian mana memakai yang mana.
3. **Rencana tertulis**, sebelum piksel pertama:
   - peran hierarki: urutan baca 1 sampai n, satu pemimpin per tampilan atau momen;
   - grid: format, margin, area aman, kolom, skala jarak;
   - peran warna: kanvas, tinta, aksen, status (dari merek bila ada);
   - peran huruf: keluarga, skala peran, satu kalimat alasan;
   - video: peta lapisan frame per momen (lapisan mana fokus, isyarat kedalaman apa, apa yang bergerak).
   Tinjau rencana terhadap brief: bagian yang akan sama untuk brief mirip apa pun direvisi supaya lahir dari isi brief ini.
4. **Bangun** per bagian; render dan lihat sering, jangan menulis semuanya lalu render sekali.
5. **Juri dengan alat ukur**, bukan perasaan: uji juling, rasio kontras, jarak antar-kelompok, render di ukuran rilis, keadaan ekstrem, dan pertanyaan makna/sistem/takaran (`dasar/basic-visual.md`). Tambahkan **cek rasa**: bandingkan hasil dengan terjemahan kata rasa user dari langkah 0 (mis. "tenang" = satu fokus, sedikit warna, tanpa efek cahaya); elemen yang melawan rasa itu cacat walau semua angka lulus. Tambahkan juga **cek makna per elemen**: setiap penunjuk, label, angka, dan ikon menunjuk atau menyatakan hal yang benar, dan tanda baca menempel pada katanya di ukuran display. Yang tidak bisa diukur ditulis "dicek mata" beserta alasannya, bukan "lulus". Bila alat yang dirujuk tidak ada di lingkungan kerja, pakai cara cadangan di file rujukannya dan sebutkan cara yang dipakai.

## Bila … buka …

| Bila | Buka |
|---|---|
| brief tipis, user baru, atau selera user belum diketahui | `bertanya.md` |
| mata tidak tahu harus mulai dari mana; dua elemen berebut | `dasar/hierarki-visual.md` |
| memilih atau menilai palet, aksen, kontras, mode gelap | `dasar/warna.md` |
| memilih huruf, pasangan huruf, skala, panjang baris | `dasar/font.md` |
| tepi tidak sejajar, jarak acak, perlu kolom atau area aman | `dasar/grid.md` |
| menyusun bagian, kelompok, kepadatan, urutan baca | `dasar/layout.md` |
| terasa berat sebelah, sesak, kosong mati, monoton, "kurang rapi" | `dasar/basic-visual.md` |
| carousel, poster, cover, post feed | `desain/konten-statis.md` |
| layar aplikasi, website, dashboard, komponen | `desain/ui-web.md` |
| deck presentasi, laporan, dokumen berhalaman | `desain/slide-dokumen.md` |
| frame video terasa datar atau seperti stiker | `video/lapisan-kedalaman.md` |
| orang bicara ke kamera, rekaman atau editnya | `video/talking-head.md` |
| video tanpa orang: grafis, UI, tipografi | `video/motion-grafis.md` |
| teks bergerak di video atau layar | `video/kinetic-typography.md` |
| easing, durasi, stagger, gerak kamera, transisi | `video/gerak-kamera-transisi.md` |

## Bila aturan bentrok

Yang lebih atas menang:

1. instruksi user di sesi ini;
2. aturan merek workspace (palet, huruf, logo, nada, larangan merek);
3. dasar ini;
4. contoh dan preset (kartu cookbook, tema, preset taste, contoh di file ini).

Bila instruksi user menabrak keterbacaan atau aksesibilitas (mis. kontras di bawah ambang), sebut risikonya dalam satu kalimat, kerjakan, dan catat di keputusan proyek. Di repo yang punya urutan otoritas sendiri (`AGENTS.md`, `claude/vibedesign/DESIGN-CORE.md`), urutan itu tetap berlaku dan dasar ini menempati tingkat `references/`/`guide/` di sana; batas mutlak skill pemakai tidak dilonggarkan oleh file ini.

## Larangan inti

- **Menyalin gaya referensi.** Dari referensi ambil alasannya (kenapa bekerja), lalu terapkan dengan warna, huruf, dan aset milik merek user. Warna, huruf, logo, dan maskot referensi tidak dibawa. Angka yang diukur dari referensi adalah panduan, bukan aturan.
- **Memaksakan selera model.** Bila user atau merek belum menentukan arah, tanyakan atau ajukan beberapa arah dengan alasannya; jangan diam-diam memakai satu gaya favorit sebagai bawaan.
- **Angka tanpa alasan.** Setiap nilai jarak, ukuran, durasi, atau warna bisa dijelaskan: dari skala, dari merek, atau dari pengukuran. Nilai yang tidak bisa dijelaskan diganti dengan nilai dari skala.
- **Mengklaim lulus tanpa melihat.** Hasil yang belum dirender dan dilihat di ukuran rilis belum dinilai.

## Istilah

- **Lapisan penerapan**: Dasar, Desain, Video (tabel di atas). Tidak sama dengan lapisan frame.
- **Lapisan frame**: tumpukan bidang dalam satu frame video, dari belakang ke depan (`video/lapisan-kedalaman.md`).
- **Pemimpin**: elemen urutan baca 1; yang pertama ditangkap mata.
- **Peran**: tugas tetap sebuah warna, huruf, atau elemen (mis. "aksen = satu aksi utama"), lawan dari pilihan per kasus.
