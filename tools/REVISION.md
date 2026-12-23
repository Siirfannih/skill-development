# Revisi dengan acuan

Untuk perubahan kecil yang jelas, edit bagian itu dan lihat hasilnya. Bila proyek melibatkan beberapa putaran atau ada risiko merusak hal yang sudah berfungsi, pilih bantuan di bawah sesuai kebutuhan. Gunakan revisi acuan asli dan kerjakan kandidat terpisah bila perlu. Arahan terbaru pemilik menentukan cakupannya. Redesign besar bisa tepat bahkan untuk masalah lokal, misalnya menata ulang seluruh sampul supaya konflik terbaca di ponsel.

## Mulai dari hasil yang diminta

Pakai tools/revision-intent.txt sekali bila lingkungan belum menyertakan arahan serupa. Jalankan dari akar repo. Perintah context menghasilkan data untuk koordinator atau pemanggil model.

~~~sh
python3 tools/revision.py context
python3 tools/revision.py context --source acuan.html --scope seri-1 --record DECISIONS.md
python3 tools/revision.py context --source acuan.html --scope seri-1 --packet intake.json
~~~

Konteks keputusan opsional. Pada proyek mandiri, baca satu catatan proyek. Pada host dengan memori seperti Seira, gunakan proyeksi dari pin yang berwenang, sesuai REVISION-MEMORY.md. Pilih jalur yang sama sepanjang satu giliran. Jika pin lengkap sudah masuk ke model, jangan tambahkan salinannya. Untuk memilih satu keputusan sebelum pengiriman, simpan paket asli di host dan ganti isi yang disertakan dengan proyeksi bernama terpisah. Jangan mengubah bukti asal, memuat profil pribadi, atau menulis database kedua. Bila pengenal atau revisi acuan tidak cocok, abaikan konteks yang tak terverifikasi dan rujuk permintaan terbaru.

## Penilaian independen

~~~sh
python3 tools/revision.py review acuan.html calon.html --request "Perjelas konflik di sampul dan alur cerita" --renders ekspor-lama ekspor-baru
python3 tools/revision_diff.py acuan.html calon.html --json
~~~

Perintah review menghasilkan paket ringkas dengan sidik berkas. Sertakan kedua karya asli beserta ekspornya kepada peninjau lain, tanpa label model atau penilaian pembuat bila memungkinkan. Hash ekspor mendeteksi perubahan byte, termasuk metadata. Periksa piksel dan konteks pengguna untuk menilai akibatnya. Lihat REVISION-DIFF.md untuk batas deteksi.

Tinjau apakah perubahan membantu tujuan atau mengikuti kebutuhan nyata dari bagian lain. Jangan memulihkan bagian yang lebih baik hanya demi mengecilkan selisih. Sebaliknya, bila masalah tetap ada atau kualitas yang penting hilang, sampaikan dampaknya kepada pembuat. Beri ruang untuk sanggahan. Bila revisi diperlukan, simpan versi awal, lakukan perubahan terkait dan bandingkan kembali dengan acuan. Gunakan QC-RECOVERY.md untuk penolakan formal. Pembuat tidak mengesahkan hasilnya sendiri. Bila peninjau independen tidak tersedia, sebutkan batas pemeriksaan.

Contoh perbedaan perlakuan dapat dicari melalui creative_review.py find R01 atau kueri masalah terkait. Tidak ada skor estetika atau kewajiban mengganti suatu elemen hanya karena terdeteksi.
