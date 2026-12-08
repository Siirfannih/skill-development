# Font: peran, pasangan, skala, keterbacaan

Dibuka saat memilih huruf, memasangkan dua keluarga, menyusun skala ukuran, atau saat teks terasa sulit dibaca atau "jomplang".

## Inti

Huruf membawa tiga hal sekaligus: informasi (bisa dibaca), hierarki (tingkat terlihat tanpa membaca isinya), dan suara (rasa merek). Tipografi statis harus benar dulu; gerak tidak menyelamatkan huruf yang salah ukuran, salah jarak, atau salah pasangan.

Setiap keluarga huruf punya **peran tetap** (judul, isi, label, angka). Masalah paling sering bukan hurufnya, melainkan huruf kedua yang muncul tanpa peran: satu kata "emosional" berganti gaya di banyak tempat, sehingga kalimat pecah menjadi dua suara.

Gambaran kasar jenis huruf (klasik, bergantung konteks): **sans** netral dan jelas di layar; **serif** terasa editorial atau tradisional dan nyaman untuk teks panjang cetak; **mono** untuk kode, data, dan label teknis; **display** untuk ukuran besar saja; **script/tulisan tangan** untuk sentuhan personal, jarang dan pendek.

## Cara memutuskan

1. **Cek merek workspace.** Huruf merek dipakai sesuai perannya; jangan diganti karena selera model.
2. **Daftar peran yang dibutuhkan**: display, judul, isi, label, angka. Hasil sederhana sering cukup dua atau tiga peran.
3. **Pilih keluarga sesedikit mungkin.** Satu keluarga dengan beberapa berat sering cukup. Dua keluarga bila perbedaannya jelas dan perannya terpisah (mis. serif untuk judul, sans untuk isi). Dua sans yang mirip terbaca sebagai kekeliruan.
4. **Huruf kedua hanya sebagai sistem**: satu peran tetap di seluruh hasil, frekuensi tertulis, sumbernya merek atau keputusan yang dicatat.
5. **Penekanan kata** lewat berat, ukuran, warna, atau wadah (bidang warna di belakang kata), bukan dengan mengganti keluarga.
6. **Susun skala peran** dengan rasio tetap (angka di bawah); judul tingkat bawah tidak boleh lebih besar dari induknya.
7. **Setel jarak baris dan jarak huruf menurut ukuran**: makin besar huruf, makin rapat; satu nilai untuk semua ukuran pasti salah di suatu tempat.
8. **Atur panjang baris dan pecah baris**: pecah di jeda makna, bukan di tengah frasa; judul dibuat seimbang (`text-wrap: balance` di web), isi dicegah menyisakan satu kata di baris terakhir (`text-wrap: pretty`).
9. **Angka yang berubah atau disusun dalam kolom** memakai digit tabular supaya lebarnya tidak bergoyang.
10. **Pastikan huruf benar-benar termuat** (file font dan lisensinya ada), bukan jatuh ke huruf cadangan sistem tanpa disadari.

## Angka bawaan

Bawaan, bisa diubah per proyek dan per huruf.

- Keluarga per hasil: 1 sampai 2 (mono dihitung).
- Jarak baris (tanpa satuan): display 1,0 sampai 1,15; judul 1,15 sampai 1,3; isi 1,4 sampai 1,6.
- Jarak huruf: display -0,01 sampai -0,03 em; isi 0; label kapital kecil +0,05 sampai +0,1 em.
- Panjang baris isi: 45 sampai 75 karakter, sasaran sekitar 60 sampai 70.
- Rasio skala: UI dan dokumen 1,125 sampai 1,333 per langkah; konten statis dan video lompatan ≥ 2x antara tingkat 1 dan 2 (`hierarki-visual.md`).
- Ukuran minimum: isi web 16 px; teks UI 12 px hanya untuk data padat; berat ≥ 400 di bawah 18 px.
- Teks yang harus dibaca di HP pada sisi pendek kanvas 1080: tidak di bawah sekitar 22 sampai 24 px.
- Kapital penuh: hanya label pendek atau satu sampai dua kata penegas; tidak untuk paragraf.

## Salah vs benar

| Salah | Benar | Kenapa |
|---|---|---|
| Kalimat sans tebal dengan satu kata diganti serif miring tipis | Kata itu tetap sans, diberi warna aksen atau bidang warna di belakangnya | Kalimat tetap satu suara |
| Dua sans geometris yang hampir sama untuk judul dan isi | Satu sans dengan dua berat, atau sans + serif dengan peran jelas | Perbedaan kecil terbaca sebagai salah |
| Isi 120 karakter per baris di layar lebar | Kolom dibatasi sekitar 65 karakter | Mata kehilangan awal baris berikutnya |
| Judul besar dengan jarak huruf bawaan | Jarak huruf dirapatkan sedikit | Huruf besar tampak renggang tanpa koreksi |
| Judul pecah "Cara membuat / desain yang" | "Cara membuat desain / yang mudah dibaca" | Pecah di jeda makna |

## Cara mengecek

- **Inventaris huruf**: daftar keluarga, berat, dan ukuran yang benar-benar dipakai; hitung kemunculan huruf kedua per tampilan.
- **Hitung karakter per baris** dari render, di lebar tersempit dan terlebar.
- **Render di ukuran rilis** (HP 360 sampai 390 px lebar untuk konten feed dan web) dan baca tanpa zoom.
- **Cek huruf termuat**: nama huruf yang dirender sama dengan yang direncanakan.
- **Cek kata yatim** (satu kata sendirian di baris terakhir judul) dan pecah baris di tiap lebar.
- Kontras teks: `warna.md`.

## Beda penerapan per lapisan

- **Desain statis:** display boleh membawa suara merek; kontras ukuran tajam; teks pendek.
- **UI:** satu keluarga yang tersetel baik, skala peran tetap di semua layar, kapitalisasi kalimat, angka tabular, menghormati pengaturan ukuran teks pengguna.
- **Slide/dokumen:** judul berupa kalimat kesimpulan; ukuran terbaca di layar terkecil tempat deck dibuka; peran sama di semua halaman.
- **Video:** teks harus terbaca dalam waktu tampilnya; ukuran dan jumlah kata per tampil diatur di `../video/kinetic-typography.md`.

## Kode sumber

L01, L02, L03, L04, L07, D01, D03, D07, R03, R04, K. Arti kode: `../SUMBER.md`.
