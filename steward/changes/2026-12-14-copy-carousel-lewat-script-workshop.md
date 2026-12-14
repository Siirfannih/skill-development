# Copy carousel wajib lewat script-workshop

**Masalah.** Carousel Tuntunly "draf pertama" (v5) dinilai 6/10: slide 1 tidak menyebut topik, slide 2 tanpa penjelasan, slide 3 kesimpulan optimistis dengan angka dan waktu karangan, penutup memerintah. Sebabnya struktural: permintaan desain dirutekan ke vibedesign, dan copy ditulis di langkah desain sehingga script-workshop (yang sudah melarang staccato E12, data karangan, dan pola "Bukan A, tapi B") tidak pernah dibuka. Bukti: `projects/tuntunly-carousel-draf-pertama/DECISIONS.md` D-001 dan D-002.

**Perubahan.**
- `vibedesign/DESIGN-CORE.md` §1.1: copy ditulis lewat script-workshop; BRIEF wajib punya baris `cek script-workshop`.
- `vibedesign/templates/BRIEF.md`: baris tujuan konten → bentuk penutup, dan baris cek script-workshop.
- `script-workshop/guide/hindari/`: E8 diperluas (pernyataan menggantung), E23 kata universal, E24 aforisme bertitik dan titik dua, E25 kesimpulan optimistis tanpa sebab, E26 penutup memerintah.
- `script-workshop/guide/struktur/`: carousel (slide 1 menyebut topik, diagram berlabel) dan §Penutup situasional.
- `script-workshop/SKILL.md` §4: satu butir cek E23–E26.
- `script-workshop/evals/cases/sw-003-carousel-maskot.json`.
- `vibedesign/guide/karakter/`: sudut kamera ikut aksi (wajah frontal saat beraksi = datar); anti-pola KRK-01 diperluas ke slide yang fokusnya sudah foto atau bukti. Bukti: D-003.
- `vibedesign/guide/pesan/`: setelah "artinya apa?", tanya "di mana penonton mengalami kalimat ini?"; situasi nyata digambar sebagai adegan berkedalaman, metafora merek hanya bila situasinya tak bisa digambar. Bukti: D-004.

- `vibedesign/DESIGN-CORE.md` §3 gerbang 0: uji juling per slide tercatat di TAHAP sebelum kirim; `guide/hierarki/` petakan titik masuk, jalur, titik akhir; `guide/pesan/` kutipan orang nyata wajib fotonya, produk/karakter nyata pakai gambar aslinya; `guide/komposisi/` motif benang merah + ritme berat–ringan. Bukti: D-005.
- Nilai khusus Tuntunly dipisah dari vibedesign ke profil merek `tuntunly-brand/merek/tuntunly/` (BRAND, DESIGN, EDITING draf, logo, pose maskot SVG, kode generator, contoh bagus/ditolak). `profil_cek.py`: lulus kecuali EDITING (arah video belum dipilih Irfan).

**Cek.** Self-check (lemah, karena aku yang menulis perubahannya): dengan teks lama, rute "desain statis" hanya membuka DESIGN-CORE, dan tidak ada yang menyuruh membuka script-workshop, sehingga copy v5 lolos tanpa evaluasi. Dengan teks baru, DESIGN-CORE §1.1 menahan BRIEF sampai baris cek script-workshop terisi, dan sw-003 menguji 7 butir. Belum diuji dengan subagen segar.

**Dampak.** Sesi desain statis membuka satu file tambahan (script-workshop) sebelum BRIEF. Disetujui: permintaan langsung Irfan ("bagaimana kamu bisa memperbaiki pola ini") pada 14 Des.
