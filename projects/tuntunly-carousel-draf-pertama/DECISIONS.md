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
