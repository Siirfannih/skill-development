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
python3 tools/revision.py review acuan.html calon.html --draft sebelum-qc.html --request "Haluskan perpindahan sudut pandang"
python3 tools/revision_diff.py acuan.html calon.html --json
~~~

Perintah review menghasilkan paket ringkas dengan sidik berkas. Sertakan versi yang dibandingkan beserta ekspornya kepada peninjau lain, tanpa label model atau penilaian pembuat bila memungkinkan. Hash ekspor mendeteksi perubahan byte, termasuk metadata. Periksa piksel dan konteks pengguna untuk menilai akibatnya. Lihat REVISION-DIFF.md untuk batas deteksi.

Jika koreksi berisiko melemahkan hasil, simpan draf sebelum QC. Pakai --draft untuk melihat perubahan acuan ke draf dan draf ke kandidat di samping selisih total. Opsi --renders hanya membandingkan ekspor acuan dan kandidat. Untuk memeriksa ekspor ketiganya, jadikan tiga folder ekspor sebagai acuan, draf dan kandidat dalam panggilan terpisah.

Bandingkan pengalaman pembaca di ukuran tujuan. Misalnya, apakah frasa yang lebih alami mengganggu pemenggalan judul? Apakah jembatan baru membuat slide berikutnya kehilangan fungsi? Jawaban awal bisa membantu jika materi berikutnya menjelaskan cara menerapkannya. Pertahankan, sesuaikan atau tolak koreksi sesuai dampaknya. Jika ada keberatan, tunjukkan bagian dan akibatnya. Bila memakai pilihan pemilik sebagai contoh, catat bagian, fungsi dan alasan yang diketahui. Uji dugaan pola pada konteks lain sebelum memakainya kembali. Pilihan sampul tidak otomatis menentukan isi atau keseluruhan seri.

Gunakan QC-RECOVERY.md untuk penolakan formal. Pembuat tidak mengesahkan hasilnya sendiri. Bila peninjau independen tidak tersedia, sebutkan batas pemeriksaan.

Bila ragu tentang sebuah pola, tambahkan misalnya `--focus "keseimbangan baris" --focus "kesimpulan prematur"` pada perintah review. Tiap kueri mengambil paling banyak satu contoh dari library umum menurut kecocokan istilah. Hasil bisa kosong atau kurang relevan. Gunakan konteks dan contoh tandingannya untuk menguji dugaan sendiri. Lewati bila tidak diperlukan.

Contoh perbedaan perlakuan dapat dicari melalui creative_review.py find R01 atau kueri masalah terkait. Tidak ada skor estetika atau kewajiban mengganti suatu elemen hanya karena terdeteksi.
