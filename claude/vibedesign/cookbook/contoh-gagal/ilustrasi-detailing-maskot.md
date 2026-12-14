# Ilustrasi: detail yang hanya terlihat saat diperbesar

Kasus nyata: carousel Tuntunly "draf pertama" (`projects/tuntunly-carousel-draf-pertama/DECISIONS.md` D-006). Kiri = dikirim, kanan = perbaikan.

## `ilustrasi-kontur-potong-lipatan.jpg` (maskot bersedekap)
- Salah: lengan dipisah dari badan dengan garis kontur warna latar, jadi terlihat seperti stiker; ujung bahu kanan dipotong lurus oleh tepi viewBox SVG; mulut tertutup lengan; lipatan sudut menyisakan celah tipis antara tepi badan dan lidah lipatan.
- Butir: ILS-02, ILS-03, ILS-04.
- Perbaikan: lengan sebagai bidang `tabung` dengan oklusi + bayangan gelap multiply; viewBox diperlebar; mulut dinaikkan dengan jarak ≥ 12 px dari lengan; tepi badan = garis lipat, lidah krem di atasnya.

## `ilustrasi-bayangan-tanpa-cahaya.jpg` (maskot di depan komputer)
- Salah: bayangan monitor berupa kotak geser kanan-bawah seperti drop shadow UI; goresan abu-abu "bayangan lengan" melintang di dinding dan meja tanpa sumber; benda di meja tanpa bayangan kontak; lidah lipatan berangkat dari sudut yang sudah dibulatkan sehingga lekuknya patah.
- Butir: ILS-01, ILS-04.
- Perbaikan: satu cahaya dari kiri atas; bayangan dari bentuk monitor sendiri, digeser sejauh jaraknya ke dinding dan di-clip ke dinding; bayangan kontak di alas, mouse, pensil; badan dan lengan maskot memberi bayangan ke meja; `lipatSudut`.

## `komposisi-maskot-dikecilkan-ruang-mati.jpg` (slide penutup)
- Salah: untuk mengatasi "tiga elemen sama berat", maskot dikecilkan ke pojok kanan bawah; ruang kosong di tengah makin lebar dan maskot jadi tempelan.
- Butir: KRK-03, KMP-05; kartu 07.
- Perbaikan: maskot besar masuk dari bawah, dua lengan terangkat membingkai teks, pupil menatap kata kunci berbidang kobalt, cincin tint sebagai panggung, bayangan maskot jatuh ke panggung.
