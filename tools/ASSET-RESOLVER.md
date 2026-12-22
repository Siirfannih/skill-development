# Foto lokal yang bisa diganti

Pakai bila foto membantu pembaca melihat situasi atau bukti. Bila cerita lebih jelas lewat ilustrasi, tipografi atau objek lain, lanjutkan tanpa alat ini. Tidak ada kuota gambar. Pilih foto dari isi gambarnya. Hasil pencarian hanya kandidat.

Python 3 di Linux atau macOS dengan Pillow. Pada PC gunakan `~/work/mg-venv/bin/python`. Contoh di bawah dijalankan dari proyek lokal tepercaya yang sudah ada. Atur `TOOLS` ke folder tools di repo. `--root` sebelum subperintah mengganti folder proyek. Semua jalur template dan keluaran relatif ke proyek, sedangkan berkas masukan untuk add dibaca relatif ke direktori kerja atau dari jalur absolut pilihan pengguna.

## Dari foto ke halaman

~~~sh
TOOLS=/path/to/skill-development/tools
foto() { python3 "$TOOLS/asset_resolver.py" "$@"; }
foto add halte ./foto-pilihan.jpg --kind user --source "Pilihan pemilik untuk uji" --tags "halte hujan malam"
foto add terminal /path/to/library/terminal.webp --kind library --source "Koleksi studio" --tags "terminal bus malam"
foto search "hujan malam"
foto slot pulang --intent "Jam pulang di halte yang mulai sepi" --asset halte --focus .3 .6
~~~

Di template HTML statis yang dipercaya, tentukan sendiri ukuran serta posisi bingkai dengan CSS. Satu nama slot dapat muncul di beberapa slide.

~~~html
<img data-asset-slot="pulang" alt="Halte menjelang malam" style="width:480px;height:600px">
~~~

~~~sh
foto render template.html hasil.html
foto slot pulang --replace --asset terminal --fit contain
foto render template.html versi-2.html
python3 "$TOOLS/asset_editor.py" hasil.html editor.html
~~~

Ekspor biasa menyematkan gambar. Buka editor lokal untuk pratinjau, ganti foto dan unduh draf atau editor. Untuk produksi simpan foto pengganti sebagai aset baru dengan sumber dan izin yang sesuai, lalu ikat ulang di proyek. Hasil render membaca pilihan di manifest. Perhatikan potongan foto, perubahan makna, kontras, teks alternatif dan persetujuan atas hasil yang berubah. Ekspor menolak menimpa berkas lama.

## Bila yang ada hanya referensi

~~~sh
foto add ide --kind reference --source "https://www.pinterest.com/pin/123/" --tags "halte malam"
foto slot bukti --intent "Bukti tanggal tiba"
foto search "malam"
foto search "peron Jakarta" --discover
~~~

Search menelusuri ID, sumber dan tag lokal hingga 12 kandidat. Opsi --discover juga mencetak tautan kueri Pinterest, Pexels dan Unsplash tanpa akses jaringan. Buka dengan browser atau gunakan alat pencari gambar bila perlu. Tinjau foto, konteks dan izin di halaman sumber sebelum impor. Tidak ada pengunduhan otomatis. Tautan Pinterest, Pinimg dan pin.it dicatat sebagai referensi. Cari asal foto, pilih berkas yang boleh dipakai dan catat sumber aslinya dengan ID lain. Slot tanpa aset tersedia untuk perencanaan. Bila template merujuknya, hasil belum diekspor. Pilih aset dengan `slot bukti --replace --asset ID`, minta berkas khusus bila dibutuhkan, atau ubah konsep dan hilangkan img dari template. Slot yang tidak dipakai tidak menghambat ekspor.

## Asal dan izin

Default add adalah test. Simpan catatan izin yang bisa diperiksa bila aset memang boleh dipakai dalam konteks tujuan. Contoh berikut memakai lokasi bukti ilustratif.

~~~sh
foto add halte-ok ./foto-pilihan.jpg --source "Fotografer studio" --rights release --proof "arsip izin kampanye, dokumen 17"
foto slot pulang --replace --asset halte-ok --fit cover
foto search --release
foto render template.html final.html --release
~~~

Release memeriksa deklarasi untuk slot foto dan menolak img tanpa slot atau source alternatif. Alat tidak membuktikan hak, menilai isi gambar, mengaudit CSS, font, video atau aset luar slot, maupun memberikan izin tayang. Gunakan foto yang sudah aman dibagikan. Byte asli termasuk metadata lokasi bila ada ikut disalin dan disematkan. Hindari URL bertoken, identitas sensitif dan isi dokumen privat pada metadata.

Untuk juri Vibedesign, gunakan `foto render template.html versi-tautan.html --linked --release` di akar proyek dan `foto juri halte-ok` untuk mencatat ID yang digunakan di gambar dalam `assets/manifest.json`. Perintah juri mempertahankan catatan lain dan menolak konflik izin pada path sama. Jalankan pemeriksaan juri seperti biasa pada halaman proyek yang memakai hasil bertaut. Editor menggunakan versi tersemat.

## Kontrak lokal

- `assets.json` versi 1 memuat assets dan slots yang dikunci per ID. Nama ID memakai angka, huruf ASCII, tanda hubung dan garis bawah. Aset baru memakai ID baru. Penggantian slot mempertahankan intent, fit dan focus yang tidak disebutkan.
- Slot memuat intent, asset, fit (cover atau contain), focus [x,y] pada rentang 0–1 dari kiri atas. Ini posisi objek CSS. Tinjau hasil nyata pada ukuran tujuan.
- Berkas PNG, JPEG dan WebP diam disalin tanpa perubahan ke assets berdasarkan SHA-256. Ukuran maksimal 24 MiB dan 32 megapiksel per foto, 128 MiB byte foto per ekspor. Periksa sumber yang dirujuk setelah perubahan. HTML tersemat bisa jauh lebih besar dari template.
- Alat bekerja di direktori lokal yang dikuasai pengguna. Manifest dapat disunting oleh pemilik mesin. Jangan membuka template yang tidak dipercaya sebagai halaman aktif. Direktori proyek bukan tempat bagi proses tidak tepercaya yang menukar berkas ketika alat bekerja.
