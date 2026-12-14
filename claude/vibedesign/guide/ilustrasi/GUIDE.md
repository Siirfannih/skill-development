# Ilustrasi: detail adalah pekerjaannya, bukan sisa waktu

## Cara
- **Balik urutan kerjanya.** Render pertama baru setengah jalan. Model cenderung berhenti begitu gambarnya "sudah kebaca", padahal yang membedakan ilustrasi profesional dari ilustrasi AI justru sambungan, bayangan, dan ujung bentuk yang hanya terlihat saat diperbesar. Sisakan waktu untuk lintasan detail (§Lintasan detail) sebelum menganggap slide selesai.
- **Tentukan cahaya sebelum menggambar.** Tulis satu arah cahaya per adegan di RESEP (contoh: "jendela kiri atas"). Semua bayangan diturunkan dari arah itu dengan `engine/core/ilustrasi.js` (`adegan({dari})`), bukan ditaruh dengan mata.
- **Bayangan = bentuk yang sama dengan bendanya**, digeser searah cahaya sejauh jarak benda ke bidang penerima, di-multiply ke bidang itu saja (clip ke penerima). Makin jauh dari bidang: makin bergeser, makin lembut, makin pucat. Benda yang menyentuh bidang selalu punya bayangan kontak sempit dan gelap di titik sentuhnya.
- **Bentuk sewarna yang menumpuk** (lengan di depan badan, tangan di pipi) dipisah dengan oklusi + bayangan jatuh berwarna gelap transparan (multiply), bukan garis kontur warna latar.
- **Anggota badan dan lipatan dibangun dari geometri**: lengan sebagai bidang tabung (`tabung`), sudut kertas terlipat sebagai pantulan sudut terhadap garis lipat (`lipatSudut`). Bentuk yang dibangun dari geometri tidak punya patahan di sambungan.

## Lintasan detail (wajib per slide berilustrasi)
1. Jalankan `node claude/vibedesign/juri/detail_zoom.js --html <slide.html>` (atau `--proyek`). Ia memotret slide 2× dan memotong setiap ilustrasi jadi petak 200 % plus empat strip tepi kanvas.
2. Buka setiap petak. Per petak, jawab lima pertanyaan di `qc/detail/<slide>.md`: (a) ada fitur yang terpotong tanpa niat? (b) bayangan searah cahaya yang ditulis di RESEP? (c) ada garis kontur warna latar di dalam figur? (d) ada patahan, celah, atau garis rambut di sambungan? (e) semua benda yang menyentuh bidang punya bayangan kontak?
3. Perbaiki, render ulang, potong ulang. Slide tanpa `qc/detail/<slide>.md` yang semua jawabannya "tidak ada" (atau berisi alasan pengecualian) belum boleh dikirim.

## Cara memutuskan
- **[ILS-01] Satu arah cahaya per adegan** · kelas P · cek: lintasan detail
  - Pemicu: ada bayangan apa pun di slide (benda di meja, figur di depan dinding, lengan di depan badan).
  - Anti-pola: bayangan ditempel sebagai kotak atau goresan abu-abu dengan geseran asal; arah geser berbeda antar benda; bayangan monitor jatuh ke kanan bawah seperti drop shadow UI padahal monitor berdiri di meja; benda di meja tanpa bayangan kontak sehingga terlihat melayang.
  - Invarian: RESEP menulis arah cahaya; setiap bayangan dibuat dari bentuk bendanya dengan arah geser yang sama (selisih sudut ≤ 10°); besar geser sebanding jarak benda ke bidang penerima; bayangan di-clip ke bidang penerima; benda yang menyentuh bidang punya bayangan kontak.
  - Karena: mata menilai benda "ada di ruang" dari konsistensi cahaya. Satu bayangan yang tidak cocok sudah cukup membuat seluruh adegan terasa seperti tempelan.
  - Boleh: bayangan UI di dalam layar (kartu, artboard) mengikuti aturan antarmuka, bukan cahaya ruangan.
  - Gerbang: petak lintasan detail + arah cahaya di RESEP.
- **[ILS-02] Tumpukan sewarna dipisah bayangan, bukan garis kontur** · kelas P · cek: lintasan detail
  - Pemicu: dua bagian figur yang sewarna saling menumpuk (lengan bersedekap, tangan di depan badan, kaki bersilang).
  - Anti-pola: garis kontur warna latar (putih atau krem) di sekeliling bagian depan, sehingga bagian itu terlihat seperti stiker yang ditempel, bukan bagian tubuh yang sama.
  - Invarian: bagian depan memakai `oklusi` + `bayangan` (warna gelap transparan, multiply, clip ke bagian belakang); di dalam figur tidak ada garis berwarna latar kecuali detail yang memang digambar (lipatan, kilau).
  - Karena: bayangan gelap tipis mempertahankan warna bahan dan menunjukkan kedalaman; garis terang memutus figur menjadi potongan.
  - Boleh: gaya garis (line art) yang konsisten di seluruh figur, bila ditulis di profil merek.
  - Gerbang: petak lintasan detail.
- **[ILS-03] Fitur tidak terpotong tanpa niat** · kelas P (kandidat H) · cek: lintasan detail (strip tepi + petak)
  - Pemicu: figur berada dekat tepi kanvas atau tepi wadahnya (viewBox SVG), atau dua bagian figur berdekatan (mulut di atas lengan, tangan di tepi).
  - Anti-pola: ujung tangan atau bahu dipotong garis lurus oleh tepi viewBox; mulut tertutup sebagian oleh lengan; tepi wadah SVG lebih sempit dari bentuk yang digambar di dalamnya.
  - Invarian: wajah (mata, alis, mulut) dan ujung tangan utuh, dengan jarak ≥ 12 px dari bagian lain yang menutupinya; bentuk hanya terpotong oleh tepi kanvas (bukan tepi wadah), dan potongannya dicatat sebagai crop yang disengaja di RESEP.
  - Karena: potongan yang tidak disengaja terbaca sebagai kesalahan, bukan sebagai komposisi.
  - Boleh: badan yang terpotong tepi kanvas sebagai crop sinematik (kamera dekat).
  - Gerbang: strip tepi + petak lintasan detail.
- **[ILS-04] Sambungan bentuk mulus** · kelas P · cek: lintasan detail
  - Pemicu: lipatan kertas, sudut melengkung, pangkal lengan, bentuk yang dibangun dari dua path atau lebih.
  - Anti-pola: lidah lipatan berangkat dari sudut yang sudah dibulatkan sehingga lekuknya patah; tepi badan dan tepi lidah dari dua kurva berbeda sehingga tersisa celah atau garis rambut di antaranya.
  - Invarian: tepi yang bertemu memakai satu kurva yang sama (dibagi, bukan digambar dua kali); lidah lipatan dibangun dengan `lipatSudut` (pantulan sudut terhadap garis lipat); garis rambut antialias ditutup dengan stroke tipis berwarna isian.
  - Karena: patahan kecil di sambungan adalah tanda paling cepat bahwa gambar dibuat terburu-buru.
  - Boleh: patahan yang disengaja sebagai gaya (sobekan zigzag), bila ditulis di profil merek.
  - Gerbang: petak lintasan detail.

- **[ILS-05] Emosi besar dibangun dari kedalaman, bukan dari tanda** · kelas P · cek: still + lembar sanding
  - Pemicu: slide puncak atau penutup yang harus terasa megah, bangga, lega, atau euforia.
  - Anti-pola: figur datar di latar datar, lalu "emosi" ditambahkan lewat garis aksi, bintang, atau konfeti (HND-02).
  - Invarian: minimal tiga dari lima lapis kedalaman hadir dan saling cocok dengan satu cerita cahaya: (1) sumber cahaya di dalam adegan yang bermakna (layar, api, lampu) dan menyinari wajah karakter, (2) latar berkomitmen yang memberi ruang untuk cahaya (gelap dengan gradasi jatuh dari sumber), (3) bentuk bervolume: gradasi badan dari sisi terang ke sisi bayangan + garis tepi terang (rim light) di sisi yang menghadap cahaya, (4) lapisan jarak: latar kabur/redup, karakter tajam, benda depan paling dekat, (5) crop dekat yang membuat penonton berada di adegan. POV kamera dipilih dulu, karena POV menentukan bagian benda yang terlihat (contoh: kamera di depan karakter yang menatap layar = yang terlihat punggung monitor dan cahayanya di wajah).
  - Karena: penonton merasakan emosi dari cahaya, skala, dan jarak; tanda hanya memberi tahu emosinya.
  - Boleh: gaya datar tanpa volume bila profil merek memang datar; lapis (1), (2), (4), (5) tetap bisa dipakai tanpa gradasi badan.
  - Gerbang: still + daftar lapis yang dipakai di RESEP.

Prototipe kodenya: `engine/core/ilustrasi.js` (telur, tabung, lipatSudut, adegan → bayangan, oklusi, kontak, klip, volume, pendar). Sumber cahaya di dalam adegan memakai `adegan({dari})` yang sama: cahaya dari layar di bawah wajah = `dari: [0, 1]`, sehingga bayangan kacamata dan lengan jatuh ke atas. Penerapan nyata: carousel Tuntunly "draf pertama" slide 2, 4, 5, 6 (`projects/tuntunly-carousel-draf-pertama/DECISIONS.md` D-006).
