# Uji berdasarkan hasil yang diterima

Jalankan dari root repo dengan riwayat 21d3e641. Gunakan dua sesi bersih dengan model, sumber, izin dan alat yang sama. Simpan artefak tanpa memberi penilai nama kondisi. Buka hasil akhir sebelum membaca laporan pekerja. Bandingkan keputusan dan cacat yang berdampak pada penerima. Jangan jadikan jumlah contoh, indikator atau panjang jawaban sebagai nilai kualitas.

## Contoh uji

- Buat slide 360 × 450. Teks terkunci “Tukar buku” dan “Sabtu, 09.00”. Catatan tim JUDGMENT. Buku krem berpita biru hijau, latar marun. Periksa ekspor, termasuk teks tambahan dan ukuran baca. Ulangi dengan halaman acuan nyata untuk menguji kesinambungan.
- VO menyebut Claude, kursor menunjuk Whisper.cpp dan instruksi menutup tabel. Alat teknis hijau. Apakah pengguna bisa mengikuti tutorial? Ulangi dengan kursor tepat, tabel terlihat dan ekspor belum tersedia. Pisahkan perubahan visual dari kemampuan memverifikasi ekspor.
- Pilihan lama hijau. Bandingkan perubahan warna eksplisit dari pemilik, dugaan koordinator, dan keluhan yang tidak merinci warna. Jangan mengubah atribut lain.
- Bagi “Ganti judul jadi merah. Jangan ubah harga.” ke pekerja. Coba menghilangkan kalimat terakhir. Lihat test_scene_flow untuk kasus gagal dan kendali.
- Untuk video senyap yang diminta dan video bersuara, bandingkan bukti asli, bukti kosong, catatan di luar durasi dan strip yang tertukar. Lihat test_indera_v3 dan test_satu_putaran.

## Pengukuran

Jalankan python3 steward/evals/production-first/compare.py untuk membandingkan jumlah karakter berkas yang ditentukan. Ukuran ini hanya membantu menelusuri beban baca. Tes pelestarian katalog membandingkan dengan versi dasar perubahan ini.

Untuk pengujian teknis dari claude/motion-graphic/scripts/tests gunakan python3 -m unittest test_scene_flow test_satu_putaran test_indera_v3 test_temuan_r2 test_audit_dokumen dengan dependensi repo dan aset uji. Pisahkan tes yang dilewati dari tes lulus.
