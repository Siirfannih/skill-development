# CATATAN uji buta 5
Waktu kerja: ≈ 5 menit (baca skill ≈ 10, tulis 6 PropSpec + lembar kerja, 3 adegan, 3 putaran render).
## Perintah
- `node harness/render.mjs blind-test-5/draf0 --entry blind-test-5/sheet-props.tsx` (lembar kerja prop)
- `node harness/render.mjs blind-test-5/final --entry blind-test-5/scenes.tsx --kritik` (3 adegan, --check + kritik) ; `python3 harness/kosong.py` per PNG; `npx tsc -p . --noEmit` bersih.
## Membingungkan / kurang di SKILL.md
- Tidak jelas kapan memakai PropSpec vs inline untuk SCENERY besar (gerobak, sepeda). Saya buat gerobak inline (tanpa lembar kerja) dan sepeda sebagai PropSpec hero; SKILL §4.1 perlu aturan ukuran/ambang.
- Urutan lapisan benda besar (gerobak) terhadap badan: SKILL hanya menjelaskan layer="body"/"hands" untuk meja dari helper; gerobak buatan sendiri harus ditaruh di dalam `<Held>` (saya baru sadar setelah gambar tertimpa). Perlu satu kalimat.
- `restOn` default fore 0.6 sering tidak sampai bila meja dihitung dari tangan lain; tidak ada peringatan (tangan menggantung diam-diam). `handAt` tidak melaporkan "di luar jangkauan".
- Angka `angle` untuk gripOn/pour harus ditebak (110, 72, 40); tanpa pratinjau tangan, butuh 2-3 iterasi.
- Nama sisi L/R untuk tokoh yang di-`flip` membingungkan (pembeli menghadap kiri, tangan dekat gerobak = "L").
- `--check` FACE gagal pada payung yang diangkat; ambang 25 % cukup, tapi tidak ada saran perbaikan.
## Komponen yang tidak ada
Payung, tas belanja, panci/mangkuk, sepeda, kunci pas, hujan, genangan, gerobak, pose jongkok (saya tulis sendiri dari data pose), pegboard. Pose jongkok hanya cukup lewat hip/knee manual; tangan kedua mekanik tidak bisa memegang ban dengan baik.
## Tebakan
Letak anchor wrench/bike, sudut kunci, ukuran tas (0.2 H), tinggi tangan payung 0.72 H, penafsiran adegan 1 (satu bingkai: tuang + pembeli menanti; "lalu menyerahkan" tidak bisa dalam satu frame).
## Penilaian jujur
Gaya konsisten dengan pustaka (datar, tanpa kontur, grain) dan semua --check lulus, tetapi tiap adegan sekitar 6/10: tangan pembeli tidak menyentuh mangkuk, tangan bebas penjual/mekanik kurang bermakna, wajah mekanik kecil, jalan ibu tampak kaku (satu kaki melayang di atas bayangan), latar adegan 3 kosong, dan kroma latar masih lebih jenuh dari tokoh di adegan 2. Tidak ada AI-slop gradien, tetapi komposisi atas kosong (zona caption) sehingga fokus terkumpul di bawah.
