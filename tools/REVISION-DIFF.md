# Membandingkan revisi lokal

Lihat perbedaan yang perlu ditinjau bila ingin menjaga bagian yang sudah disetujui. Alat ini tidak memberi nilai kreatif atau memutuskan apakah perubahan layak diterima. Perubahan besar bisa tepat jika unsur lain memang bergantung pada bagian yang direvisi.

~~~sh
python3 tools/revision_diff.py asli.html revisi.html
python3 tools/revision_diff.py asli.html revisi.html --json
python3 tools/revision_diff.py sumber/ kandidat/ --json
~~~

Gunakan Python 3 standar dan dua masukan lokal tepercaya yang sudah selesai ditulis. Letakkan hasil perbandingan di luar kedua folder. Simpan laporan secara privat karena nama berkas, ID, slot, dan selector dapat mengandung informasi internal. Kode tidak menjalankan HTML atau memanggil jaringan. Keluaran 0 berarti perbandingan berhasil, termasuk bila isi berubah.

## Membaca hasil

- SHA-256 membandingkan isi berkas. Untuk folder, hash dihitung dari peta jalur relatif ke hash isi berkas. Isi tersembunyi ikut dihitung, folder kosong dan metadata tidak. Symlink dan berkas khusus ditolak. Perbandingan struktur HTML berlaku untuk pasangan berkas, bukan seluruh isi folder.
- Teks UTF-8 menampilkan rentang baris sebelum dan sesudah, dimulai dari nol dengan batas akhir eksklusif. Perubahan akhir baris dapat hanya terlihat di hash. Berkas biner atau di atas 32 MiB dibandingkan berdasarkan hash. Untuk foto tersemat yang besar, pilih template sumber agar hasil mudah ditafsirkan.
- HTML memakai section terluar dan ID. Tanpa section, seluruh dokumen dianggap satu halaman. Tanpa ID unik, pencocokan berdasarkan posisi bersifat perkiraan. Lihat old_order, new_order, added, removed, reordered dan notes. Pergantian ID dibaca sebagai penghapusan dan penambahan. shell_changed mencakup judul dokumen dan markup di luar slide.
- text_changed menandai perbedaan potongan teks setelah normalisasi spasi. Pembungkus inline yang memecah teks dapat ikut terdeteksi. markup_changed mencakup atribut, struktur, gaya inline dan SVG. asset_changed mencakup slot dan sumber media, dengan digest untuk URL. Gambar yang berubah pada jalur sama perlu perbandingan folder. Bandingkan dua template atau dua ekspor yang setara.
- local_changed mengelompokkan selector sederhana yang diawali ID section. shared_changed mencakup selector lain dan blok CSS kompleks. order_changed melihat perubahan urutan selector bersama. Urutan, pewarisan, variabel global, whitespace, font, foto latar dan skrip bisa mengubah hasil di luar kategori ini. Tinjau render aktual berdampingan.

Misalnya, ketika judul bertambah panjang, ukuran huruf sampul mungkin perlu disesuaikan. Bila selector bersama berubah, lihat apakah judul slide lain ikut terpengaruh dan apakah dampaknya masih sesuai dengan brief. Perubahan sedikit pun perlu ditinjau bila menghilangkan alasan pembaca untuk terus membaca.
