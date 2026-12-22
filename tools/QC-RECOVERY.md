# Ketika QC menolak

Tentukan dulu apa yang diklaim. Nilai hasil dari tugas penerima pada media yang benar. Periksa otoritas alasan, bukti dan dampaknya. Contoh pertanyaan yang berguna adalah “saat diminta mempelajari tabel, apakah tabel terlihat?” Minta peninjau menunjukkan letak masalah. Pertimbangkan apa yang justru akan rusak bila rekomendasi diterapkan. Gunakan uji berdampingan atau data audiens yang sebanding bila membantu. Jumlah kartu, skor, gaya contoh dan metrik sosial tanpa konteks hanya petunjuk. Penilaian pemilik pada satu hasil berlaku pada konteks tersebut.

- **Karya memenuhi tujuan**. Pertahankan versi. Catat sanggahan dan bukti jika ada sengketa. Tunjukkan brief dan artefak ke peninjau independen sebelum memperlihatkan putusan pertama. Peninjau boleh membatalkan penolakan.
- **Produksi**. Ada cacat spesifik yang menghalangi tujuan. Perbaiki bagian itu dan uji ulang ekspor, termasuk bagian yang harus tetap sama. Bila berubah lagi, gunakan versi baru.
- **Integritas**. Bukti dan klaim bertentangan. Tarik klaim, pertahankan sumber, periksa ulang dari bahan asli bersama peninjau lain. Jangan menyimpulkan niat menipu. Jika ada cacat produksi juga, pisahkan kasusnya.
- **Belum terukur**. Lengkapi bukti. Bila pekerjaan tidak dapat dilanjutkan karena selera yang sungguh ambigu, ajukan pilihan dengan contoh. Minta izin untuk biaya, publikasi atau perubahan yang memerlukannya. Jangan minta pemilik menyelesaikan kegagalan alat rutin.

## Menjalankan pemulihan

Dari folder proyek, gunakan path absolut alat di repo. Untuk video arsip berada di folder MP4 pada qc/.qc-recovery. Untuk juri desain dan adegan arsip berada di folder proyek pada qc/.qc-recovery. Gunakan --root sebelum subperintah bila berbeda. Juri terintegrasi sudah merekam hasil. Hindari membuat laporan ganda.

~~~sh
Q=/path/to/skill-development/tools/qc_recovery.py
python3 "$Q" queue
python3 "$Q" history --key work:poster
python3 "$Q" snapshot 1 salinan-baru.json
~~~

Queue menampilkan tindakan terkini tanpa alasan lama agar tidak mengarahkan peninjau. Saat ada tindakan, jalankan dalam sesi ini jika tersedia. Untuk independent, koordinator memberi subagen baru pesan pemilik, sumber asli dan versi artefak, tanpa rubrik atau hasil QC lama. Setelah observasi mandiri, perlihatkan bukti dan sanggahan lalu rekam putusan. Tanpa reviewer lain, pertahankan status terbuka. CLI hanya menyimpan dan merutekan pekerjaan lokal. Ia tidak menjalankan model, menghubungi pemilik, membeli kredit atau memberikan izin.

## Naskah dan laporan editorial lain

Contoh berikut memakai ID ilustratif. Ganti dengan ID terakhir yang dicetak untuk kasus yang sama. Gunakan nama versi yang unik dan pertahankan berkas lama. Sertakan laporan teks asli melalui --report jika ada.

~~~sh
python3 "$Q" report poster --kind production --author editor --by qc1 --artifact poster.png --report temuan.md --reason "Jam acara hilang" --source "Brief pemilik" --impact "Pembaca tidak tahu waktu hadir" --evidence poster.png
python3 "$Q" submit 1 --by editor --artifact poster-v2.png --basis "Jam dikembalikan"
python3 "$Q" decide 2 --by qc2 --decision resolved --basis "Jam terlihat pada ukuran pemakaian" --evidence poster-v2.png
~~~

Untuk sanggahan gunakan jalur alternatif saat versi lama masih tersimpan.

~~~sh
python3 "$Q" appeal 1 --by editor --basis "Teks ada di bawah judul" --evidence poster.png
python3 "$Q" decide 2 --by qc2 --decision keep --basis "Jam terbaca pada ekspor dan sesuai naskah" --evidence poster.png
~~~

Jenis report mencakup production, missing, integrity, indicator, dispute, preference dan permission. Masukkan selera yang sudah diputuskan sebagai konteks, pakai preference hanya bila perlu keputusan baru. Jika alasan produksi tidak menunjukkan sumber, dampak dan bukti, sistem meminta tinjauan sebelum revisi. Jangan mengisi kolom dengan dugaan supaya lolos.

Keputusan keep menutup sengketa editorial atau visual tanpa menimpa angka alat. Untuk repair sebut --source dan --impact. Gunakan owner bila masih ada pilihan pengguna. Hanya setelah menerima keputusan nyata gunakan owner-record dengan bukti jawaban, bukan asumsi. Setelah recheck jalankan alat asal lagi. Untuk laporan manual gunakan submit kemudian pemeriksaan resolved oleh pihak lain. Verifikasi izin di sumber terpisah. Nama yang berbeda hanya deklarasi, host bertanggung jawab memisahkan identitas. Setiap keputusan memakai --by, --basis dan --evidence.

## Pemulihan otomatis dan batas

Jika hanya lembar tonton yang hilang atau tidak terbaca, serah_gate mencoba satu regenerasi lokal pada kandidat baru dan memeriksanya kembali. Gunakan Python dengan Pillow, numpy dan OpenCV serta ffmpeg dan ffprobe. Pada PC gunakan ~/work/mg-venv/bin/python. Batas percobaan otomatis meliputi MP4 hingga 60 detik, luas frame maksimal 3840 × 2160, rasio tinggi terhadap lebar sampai 2,5 dan cadangan disk. Untuk karya lain gunakan generator normal dengan kapasitas memadai. Jangan memotong karya agar masuk batas ini.

Lihat lembar dan crop baru, periksa kembali klaim terhadap klip dan audio. Peninjau lain mencatat decide ID --decision recheck dengan bukti setelah memeriksa. Ulangi perintah serah_gate dengan --manifest yang menunjuk kandidat yang sudah ditinjau. Jangan menyalin persetujuan lama ke hasil baru. Putusan teknis tidak memberikan izin terbit.

Setelah peninjau meminta repair pada adegan yang disengketakan, ulangi checkpoint dengan laporan produksi terkonfirmasi untuk membuka kembali adegan itu. Dua kegagalan berulang pada satu kasus teknis atau produksi mengalihkan pekerjaan untuk pemeriksaan lain. Ini batas pengulangan kerja otomatis, bukan target mutu kreatif. Arsip menyimpan salinan laporan masuk dan riwayat SHA-256 di SQLite lokal privat. File media dan bukti luar tetap di tempatnya. Jaga versi aslinya. Simpan proyek aktif di disk lokal, jangan sertakan basis data atau data sensitif ke Git atau paket penyerahan. Arsip append-only melalui API, tidak kebal perubahan oleh administrator mesin.
