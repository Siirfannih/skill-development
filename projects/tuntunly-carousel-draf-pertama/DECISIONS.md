# DECISIONS · tuntunly-carousel-draf-pertama

## D-001 · 14 Des 2026 · koreksi alur v5 (nilai 6/10)
Kata Irfan (ringkas): penerapan maskot sudah lumayan, alur carousel belum. Slide 1 belum langsung memberi tahu topiknya (bandingkan "The anatomy of a good idea"). Slide 2 tidak menjelaskan maksudnya, jadi pembaca kehilangan konteks. Slide 3 ("1 yang jalan, sama-sama sore ini") adalah kesimpulan AI yang optimistis tanpa logika; konteks waktu tidak relevan. Konten berhasil kalau bercerita dan dipahami.
Sebab di proses: gerbang Pesan (BRIEF) dilewati; angka "12 draf" dan "sore ini" dikarang (melanggar script-workshop aturan mutlak 1); diagram tanpa label node.
Keputusan: BRIEF v2 ditulis dulu dan disetujui sebelum visual dibangun ulang. Maskot kertas, sistem dua tinta, dan kerangka slide dipertahankan.

## D-002 · 14 Des 2026 · copy final dari Irfan
- Slide 1: "Kenapa draf pertama selalu jelek?" + kecil "Dan kenapa ini justru jadi hal baik buat kamu?" ("ini" karena draf sudah jelas didefinisikan; "hal baik" lebih langsung terbayang daripada "lagi jalan" yang universal).
- Slide 2: "Draf jelek ga selalu jelek bisa jadi ini jalan yang terbaik buat kamu" (berirama seperti pantun, dibaca sebagai lelucon; maskot berpose memakai kacamata seperti ninja/motivator untuk memecah suasana flat).
- Slide 3: "Pixar aja ngaku kalau" "Di awal semua film kami jelek." + foto Ed Catmull, salah satu pendiri Pixar.
- Slide 4: "Halaman kosong ga bisa direvisi." (tetap)
- Slide 5: "Jadi target draf pertama bukan desain yang ~~bagus~~." "Tapi ada halaman yang bisa kamu revisi" (menyelesaikan kalimat menggantung slide 4).
- Slide 6: judul "Desain yang jelek adalah cikal bakal desain yang bagus dan perfect"; teks kecil "jadi mending kita buat yang jelek dulu terus dibagusin daripada bikin yang bagus tapi ga jadi jadi." Tujuan penutup: kiasan/lelucon, audiens dibiarkan bertindak (aturan situasional).
- Catatan produksi: foto Ed Catmull tidak dibuat atau diambil oleh model; slide 3 diberi slot foto yang diisi Irfan dengan foto berlisensi.

## D-003 · 14 Des 2026 · maskot situasional dan sudut kamera
Kata Irfan (ringkas): maskot dipaksakan ada di semua slide, padahal karakter juga situasional. Slide 3 nanti berisi foto Ed Catmull, jadi cukup teks + foto; maskot di sana berebut perhatian dan gambarnya tidak punya dimensi. Slide 5 idealnya dilihat dari belakang maskot (wajah hanya sekilas) karena tangannya sedang mencoret "bagus"; wajah di depan membuat gambar flat.
Layout dari Irfan di canvas dipertahankan: slide 2 (teks "Padahal" + headline di tengah, maskot di bawah), slide 3 (slot foto kanan, tanpa maskot).
Perubahan: slide 2 maskot bersedekap + kacamata hitam; slide 3 sisa garis lipatan bola dihapus; slide 5 maskot dilihat dari belakang, lebih dekat ke kamera, mata hanya terlihat sekilas di tepi, bayangan lengan jatuh ke latar.
Sebab di proses: aturan KRK-01 ("karakter tidak wajib ada di setiap slide") sudah ada di vibedesign `guide/karakter/`, tapi tidak dibuka saat produksi.

## D-004 · 14 Des 2026 · slide 4 jadi situasi nyata
Kata Irfan (ringkas): "Halaman kosong ga bisa direvisi" artinya kondisi saat kita membuka editor desain dan isinya halaman putih kosong; visualnya maskot di depan layar komputer yang menampilkan editor dengan satu halaman kosong, dengan kedalaman seperti di sebuah ruangan. Kesalahan ini sengaja tidak disebut di feedback sebelumnya untuk menguji apakah model menemukannya sendiri.
Sebab: bukti visual diambil dari metafora bahan maskot (lembar kosong vs lembar coretan), bukan dari situasi penonton; pertanyaan "artinya apa?" (PSN-01) berhenti di jawaban pertama yang bisa digambar.
Perubahan: slide 4 jadi adegan ruangan (dinding, meja berperspektif, monitor dengan bayangan, editor desain generik tanpa merek, satu halaman putih dengan kursor menunggu); maskot dilihat dari belakang di depan kamera, tangan di mouse, pensil menganggur di meja.

## D-005 · 14 Des 2026 · pemisahan universal vs Tuntunly, foto narasumber, hierarki slide 6
- Vibedesign tetap universal (komposisi, cara memutuskan, layout, kerangka berpikir). Nilai khusus Tuntunly (maskot, warna, sistem dua tinta, motif) dipindah ke profil merek `tuntunly-brand/merek/tuntunly/` (BRAND.md + DESIGN.md + aset + contoh), mekanisme profil merek yang sudah dibaca DESIGN-CORE.
- Slide 3: kutipan narasumber wajib disertai fotonya; tanpa foto itu justru salah. Foto belum dipasang model pada sesi ini; slot foto diisi Irfan (catat sumber dan izin di manifest).
- Slide 6: kepala, teks kecil, dan maskot terlihat sama berat dengan ruang kosong di tengah, sehingga mata ragu mulai dari mana. Perubahan: headline 108 px jadi titik masuk, teks kecil rapat di bawahnya, maskot lebih kecil di kanan bawah sebagai titik akhir pola Z; lolos uji juling 300 px + blur.
- Irfan menghapus header (tuntunly.com + nomor halaman) di slide 3, 4, 6 lewat canvas; status header untuk merek belum diputuskan.

## D-006 · 14 Des 2026 · detailing ilustrasi dan slide 6 yang sebenarnya
Kata Irfan (ringkas): detailing ilustrasi bermasalah. Slide 2: lengan pakai garis kontur putih sehingga terlihat beda (cukup diberi sedikit warna gelap sebagai bayangan), tangan terpotong, mulut terpotong, lipatan kertas di kepala masih terlihat patah. Slide 4: bayangan tidak mengikuti arah cahaya, jadi terlihat seperti tempelan. Penyebabnya bias model menyelesaikan pekerjaan secepat mungkin; prinsipnya perlu dibalik. Slide 6: maksud feedback D-005 adalah ruang kosong di tengah; mengecilkan maskot justru menambah ruang kosong. Pelajari tiga referensi (poster maskot oranye + skyline, cover maskot pink "more features", still maskot burung + kata raksasa): cara maskot dipadukan dengan teks utama, layout yang punya kelas editorial dan membangun panggung, dan cara ekspresi dibentuk.
Sebab di proses: tidak ada langkah yang memaksa melihat ilustrasi di ukuran 200 % sebelum kirim; bayangan ditaruh dengan mata tanpa arah cahaya tertulis; lengan digambar sebagai stroke sehingga tidak bisa diberi bayangan yang di-clip; tepi viewBox SVG slide 2 lebih sempit dari lengan; lidah lipatan berangkat dari sudut yang sudah dibulatkan; di slide 6 aku membaca "sama berat" sebagai "maskot terlalu besar".
Perubahan:
- Slide 2: lengan bersedekap jadi bidang `tabung`, dipisah oklusi + bayangan gelap multiply (tanpa kontur), bahu tidak lagi terpotong (viewBox diperlebar), mulut utuh di atas lengan, kacamata memberi bayangan kecil di wajah, lipatan sudut jadi lidah krem di atas badan tanpa celah. Ikon "Jadi" di diagram ikut diperbaiki.
- Slide 4: satu cahaya dari jendela kiri atas. Bayangan monitor jatuh ke dinding (geser ±30 px, lembut), bayangan kontak di alas monitor, mouse, dan pensil; badan maskot dan lengannya memberi bayangan ke meja; lidah lipatan dibangun dengan `lipatSudut`. Kotak bayangan dan goresan abu-abu lama dihapus.
- Slide 5: lipatan sudut yang sama diperbaiki; mata dan alis diturunkan 34 px supaya tidak tertutup lidah lipatan.
- Slide 1: lipatan sudut diperbaiki (konsisten dengan slide lain); sisanya tidak disentuh.
- Slide 6: judul terpusat, "dan perfect" di bidang kobalt miring −3°, teks kecil rapat di bawah; maskot besar masuk dari bawah dengan dua lengan terangkat membingkai teks, pupil menatap kata kunci, tanda gerak kobalt di kedua tangan, bekas remasan di badan (lembah gelap + punggung terang), tiga cincin tint kertas sebagai panggung, bayangan maskot jatuh ke panggung. Uji juling: judul → bidang "dan perfect" → teks kecil → maskot (pandangannya kembali ke kata kunci). Tidak ada pita kosong di tengah: jarak teks kecil → tangan ±40 px.
- Universal: `vibedesign/guide/ilustrasi/` (ILS-01…04 + lintasan detail), `engine/core/ilustrasi.js`, `juri/detail_zoom.js`, DESIGN-CORE §1.4b + gerbang 0b, KRK-03, KMP-05, kartu cookbook 07. Merek: DESIGN.md (cahaya default kiri atas, lipatan krem, garis lipatan) dan `aset/kode/riso.py`.
Lintasan detail sesi ini: petak 200 % slide 1, 2, 4, 5, 6 dibuka; temuan tambahan yang diperbaiki: ikon "Jadi" slide 2 masih bergigi di lipatan, mouse slide 4 hampir hilang di bawah tangan.

## D-007 · 14 Des 2026 · garis aksi dilarang, slide 6 butuh kedalaman (rencana, belum dieksekusi)
Kata Irfan (ringkas): tiga garis kecil di tangan maskot slide 6 adalah tanda AI slop dan cuma jadi noise; sebaiknya dilarang eksplisit karena sangat jarang desain butuh itu. Euforia dibangun dari kedalaman desain dan ilustrasi, bukan dari variabel noise. Pose maskot tersenyum menatap ke atas sambil mengangkat tangan kurang dekat ke pesan; pose santai berkacamata hitam dengan gestur tangan (referensi maskot burung hijau) lebih dekat. Untuk versi yang lebih dalam, ikuti poster maskot memegang api: apinya diganti komputer/kanvas yang menampilkan desain yang sudah bagus, atur POV-nya. Bila POV seperti sekarang (kamera di depan maskot), yang terlihat hanya punggung layar dan cahaya dari layar, jadi latar dibuat gelap dengan gradasi cahaya. Adegan ruangan seperti slide 4 kemungkinan terlalu sulit untuk slide ini.
Juga dari sesi ini: foto narasumber tidak dipasang oleh Claude karena batasan di sisi model (tidak mengambil/menempel foto orang nyata ke file); foto diisi Irfan.
Langsung dikerjakan: garis aksi di slide 6 dihapus dari canvas.
Rencana slide 6 berikutnya (kartu cookbook 08):
- Pose: bangga santai berkacamata hitam, satu tangan menunjuk/menahan layar; mata (di balik kacamata) ke arah layar.
- Benda cerita: layar/kanvas yang menampilkan desain yang sudah bagus, sekaligus satu-satunya sumber cahaya.
- POV dipilih sebelum gambar (dua opsi untuk Irfan): (A) kamera di depan maskot, terlihat punggung layar dan cahaya di wajah, latar arang gelap + gradasi dari layar; (B) kamera menyerong dari belakang-samping, desain bagus di layar terlihat, wajah sekilas tersinari.
- Lapis kedalaman ILS-05: sumber cahaya di adegan, latar gelap bergradasi, volume badan + rim light, lapisan jarak, crop dekat.
Pertanyaan terbuka untuk Irfan:
- Latar gelap keluar dari sistem dua tinta di atas kertas. Pengecualian khusus slide penutup, atau tetap kertas dengan cahaya yang lebih halus?
- Kacamata hitam sudah dipakai di slide 2. Diulang di slide 6 sebagai callback, atau slide 6 tanpa kacamata?
- Slide 3: area kiri bawah ±400 × 700 px kosong (KMP-05). Opsi A foto diperbesar terpotong tepi (rekomendasi), B dipertahankan, C foto penuh separuh bawah.

## D-008 · 14 Des 2026 · slide 6 dieksekusi: POV A, latar gelap, kacamata diulang
Jawaban Irfan: (1) POV A. (2) Tidak pernah ada aturan bahwa desain harus selalu latar kertas; yang dibangun adalah design family (DNA sama, adegan boleh berbeda). (3) Kacamata boleh diulang karena pose dan desainnya berbeda.
Sebab kesalahanku di (2): pilihan latar kertas pada karya pertama aku tulis sebagai aturan merek di DESIGN.md.
Perubahan:
- Slide 6: latar arang dengan gradasi cahaya; maskot di balik punggung laptop (terpotong bingkai), satu tangan memegang tepi atas laptop, tangan lain di gagang kacamata; layar satu-satunya cahaya (`adegan({dari:[0,1]})`): bayangan kacamata dan lengan jatuh ke atas, badan terang di dekat tepi layar dan gelap di bawahnya, pendar di tepi atas laptop, bayangan maskot besar di dinding; desain bagus terlihat sebagai pantulan kecil di kedua lensa; judul krem, "dan perfect" di bidang kobalt, teks kecil abu. Tanpa garis aksi. Lintasan detail: footer sempat tertimpa tepi laptop dan badan di bawah layar terlalu terang; keduanya diperbaiki.
- Merek: DESIGN.md menjelaskan Tuntunly sebagai keluarga desain + varian latar arang.
- Universal: `guide/warna/` profil merek = keluarga desain, bukan satu template; `ilustrasi.js` + `volume` dan `pendar`.
Masih terbuka: layout slide 3 (A/B/C), header tuntunly.com.

## D-009 · 14 Des 2026 · edit Irfan di canvas: kata sambung slide 4, slide 6 lebih dekat
Irfan menambahkan sendiri di canvas (disebut "1 bagian penting, berkaitan dengan detailing"):
- Slide 4: kata sambung "Masalahnya" (40 px, kiri atas, rapat di atas judul); judul digeser sedikit (left 107, top 159). Kini slide 2–5 sama-sama dibuka kata sambung: "Padahal" → "Pixar aja ngaku kalau" → "Masalahnya" → "Jadi …".
- Slide 6: maskot diperbesar ±15 % dan digeser (kamera lebih dekat, laptop dan badan lebih terpotong bingkai); pantulan desain di kedua lensa kacamata dihapus; teks kecil dinaikkan ke top 570 dan dipersempit (lebar 751).
Pelajaran yang disimpan: kata sambung per slide sebagai detail cerita (script-workshop `guide/struktur/` §Carousel, vibedesign `guide/hierarki/`).
Catatan untuk sesi berikutnya: slide 6 belum punya kata sambung; putuskan bersama Irfan apakah penutup butuh (mis. "Intinya") atau sengaja tanpa. Pantulan di lensa dihapus Irfan tanpa komentar; jangan dipasang lagi tanpa bertanya.
Selesai di sesi ini; yang masih terbuka: layout slide 3 (A/B/C) + foto Ed Catmull, header tuntunly.com, kata sambung slide 6.

## D-010 · 14 Des 2026 · kode final ikut di-commit
Kata Irfan: kenapa kode dari gambar final tiap slide tidak di-commit juga? Itu bisa menguatkan konteks pembelajaran.
Sebab: aku hanya meng-commit aturan, kartu, dan contoh gagal; kode final aku anggap cukup hidup di canvas, padahal sesi lain tidak bisa membuka canvas itu.
Perubahan: `slides-claude-design/` (kode final 6 slide dari canvas versi 1797236049-71a4, termasuk edit Irfan), `output/` (render + lembar sanding), `src/` (resep build7/build8 + render.py), `README.md` folder ini. Universal: vibedesign DESIGN-CORE §1.6 dan `templates/proyek/README.md` (serah terima = kode final + render + resep di-commit, juga bila desain dikerjakan di canvas lain).
