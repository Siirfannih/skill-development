# Cek 4d: kotak fokus dan waktu tahan diukur dari lapisan terender

Proyek: siirfan-claude-edit-ulang (6 Des 2026).

**Masalah.** `peta_beat.py` cek 4d mengukur gerak sebagai rata-rata selisih seluruh lapisan (10 fps, skala 0,25). Peristiwa kecil di panel layar penuh (sorot satu baris, klik kursor, ketikan) tidak melewati GERAK_MIN 0,5, sehingga gerbang melaporkan "bergerak tanpa gerak". Sebaliknya, `tahan` bawaan (masuk +0,7 dtk) jatuh di tengah masuk bertahap (baris berurutan), sehingga dilaporkan "tahan tetapi bergerak".

**Yang dibuat.** `projects/siirfan-claude-edit-ulang/storyboard/ukur_fokus.py`:
- `kotak` per baris `bergerak` = kotak piksel yang berubah (> 12) di jendela ±toleransi peta;
- `tahan` = setelah sampel gerak terakhir sebelum baris berikutnya elemen itu.
Hasil ditulis ke `storyboard/fokus_ukur.json` dan dibaca `buat_peta.py`. Tidak ada perubahan di jendela = tidak ada kotak, sehingga gerbang tetap menolak timing yang salah.

**Usul.** Pindahkan alat ini ke `claude/motion-graphic/scripts/lego/` sebagai langkah standar: render lapisan → ukur_fokus → peta → gerbang. Dokumentasikan di `references/peta-beat.md` bahwa kotak dan tahan berasal dari ukuran lapisan, bukan tebakan.
