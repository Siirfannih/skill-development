# Gerak: smooth, tidak kaku, cutout rapi

**Tujuan.** Setiap perpindahan terasa punya arah dan alasan; tidak ada yang "nongol" atau patah.

## Cara (pilih yang cocok)
- Kosakata untuk menamai apa yang kurang dari sebuah gerak (elemen, kamera, visual): 13 prinsip animasi di `PRINSIP-ANIMASI.md`. Jawab tiga pertanyaan per beat (gerak utama + bobot, sebelum/sesudah, ke mana mata) sebelum menulis kode.
- Kapan elemen bergerak dan kapan diam: peta beat (`../../references/visual-motion.md`); di bawah ini caranya.
- Cut di ketukan: kata, beat musik, atau puncak gerak.
- Easing ekspresif (spring / ease-out kuat); linear hanya untuk drift dan loop. Kurvanya dipilih per gerak dari `spec/kurva.json` (Lantai B13a; adaptor membacanya: HyperFrames lewat `adaptor/hyperframes/`, Remotion lewat `toolkit/gerak/curves.ts`): tentukan dulu geraknya apa (dilempar masuk, mendarat berat, ganti keadaan, keluar), baru kurvanya; satu gerak utama + reaksi berjeda tidak rata.
- Motion blur di gerak cepat. Teks masuk dengan blur→tajam atau mask, bukan fade polos.
- Footage diam terlalu lama → beri drift/zoom kecil.
- Cutout: matte bersih (rambut, tepi), feather 1–2 px, warna & cahaya disamakan, atau beri outline sebagai gaya. Cek di 100 %.
- Transisi dari logika ruang: masuk ke dalam = push-through; mundur = pull-back; ganti topik = whip.
## Cara memutuskan (alasan dari koreksi Irfan; rujukan menimbang, bukan aturan)
- **[GRK-02] Teks dunia tetap di posisinya saat kamera bergerak** · kelas P · cek: lembar kontak gerak kamera sebelum render penuh
  - Pemicu: kamera pindah atau zoom dari satu objek ke objek berikut sementara teks yang terkunci di dunia masih diucapkan.
  - Anti-pola: menjepit atau menggeser teks di layar supaya tidak keluar frame, sehingga teks bergerak sendiri terhadap dunianya.
  - Invarian: beri teks dunia transform yang sama dengan bidangnya (selisih posisi teks terhadap bidang 0 px sepanjang gerak); bila teks perlu terbaca lebih lama, atur jendela bacanya lewat TKS-02, bukan dengan memindahkan teks.
  - Karena: teks yang ikut bergeser terbaca melayang dan memutus ilusi satu dunia (Lantai 12).
  - Boleh: teks layar (caption terkunci layar, HUD) yang sejak awal tidak ditaruh di dunia.
  - Gerbang: lembar kontak awal, tengah, dan akhir gerak dengan garis bantu bidang; teks bergeser terhadap bidangnya = GAGAL.
- **[GRK-01] Kata kerja masuk/transisi = definisi per frame** · kelas P · cek: lembar per frame sebelum render penuh
  - Pemicu: brief, storyboard, atau revisi menamai cara elemen masuk atau berpindah (ditulis/writing, diketik, pop, terbang, cut, flash, whip).
  - Anti-pola: mengganti dengan varian yang terasa lebih hidup, atau menambah peralihan (pudar, ease) yang tidak dikandung kata kerjanya.
  - Invarian: sebelum membangun, tulis definisi per frame kata kerja itu lalu ikuti: ditulis = glif terungkap berurutan di posisi akhirnya mengikuti ucapan per kata, frame pertama belum utuh; cut = 0 frame peralihan; flash = N frame intensitas penuh tanpa naik/turun, lalu shot baru. Event diskret dihitung dari indeks frame bulat `round((t − t0) × fps)` dan batas adegan dibanding setengah frame, bukan perbandingan detik float. Bunyi mengikuti kata kerja yang sama (ditulis → ketukan per kata, bukan whoosh).
  - Karena: kata kerja itu spesifikasi pemilik; varian lain terbaca sebagai salah eksekusi walau rapi, dan perbandingan float diam-diam membuat 1 frame menjadi 2.
  - Boleh: kata kerja tidak disebut atau ambigu → ambil dari kartu kiblat dan catat pilihannya di ledger.
  - Gerbang: lembar per frame ±3 f di sekitar tiap event: jumlah frame peralihan dan keadaan frame pertama cocok dengan definisi tertulis.

## Cek cepat
- Putar 0,5×: ada lompatan, frame kosong, atau objek berhenti mendadak?
- Still 100 % di tepi cutout: ada halo/potongan kasar?
- Ada crossfade/fade polos sebagai transisi? Ganti dengan gerak.
- Still awal, tengah, akhir punya framing sama? Video datar: tambah push-in pelan, punch-in di kata kunci, kamera di dalam ilustrasi, cutout subjek (Lantai B10).
- Overlay/gradien gelap nongol mendadak? Naik dari bawah ease-in-out, turun saat keluar (Lantai B13).

## Bebas diputuskan
Kecepatan, gaya easing, jenis transisi, kamera, jumlah overshoot. Energi gerak mengikuti tempo video (lihat `../audio/`).

## Detail lanjut
`../../references/visual-motion.md` · `PRINSIP-ANIMASI.md` (13 prinsip + latihan `../../toolkit/gerak/latihan-13-prinsip.html`)
