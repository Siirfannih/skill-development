# Sumber vox-vector-draw

- Permintaan Irfan, 28 Nov 2026: skill untuk menggambar karakter dan objek gaya animasi Vox dengan kode, di-loop sampai hasilnya bagus. Task agent-ops `20261128-vox-vector-draw-skill`.
- Ukuran gaya diambil dari crop `ref.mp4` (promo Indian School of Motion, pihak ketiga) pada 37,5 s, 40,5 s, 42,8 s, 50,5 s. Frame tidak disimpan di repo; bentuknya tidak disalin, hanya rasio dan aturan.
- Konvensi rig (sendi rotasi, idle sinus, kaki menapak) mengikuti `projects/tuntunly-vox/kit/Puppet.tsx`; token warna dari `kit/tokens.ts` dan `BRAND.md` Tuntunly.
- Pola gagal VX01–VX13 berasal dari enam putaran kritik di `rounds/` (lihat `rounds/PROGRES.md`).
- VX20–VX23, `pairAtBoard`, `handAt/pointAt/placeInto`, `--check` dan tabel `FIG_9x16` berasal dari uji buta 2 (model baru, hanya SKILL.md) dan kritik koordinator; lihat `rounds/r8/KRITIK.md`.
- r9 (28 Nov 2026): resep objek baru, aturan luar ruangan, cek HERO/FACE/SCALE/BUSY berasal dari kritik koordinator atas uji buta 3 (`blind-test-3/`, task 20261128-vox-blind-test-3); kalibrasi ambang BUSY 0,8 dan SCALE 0,6 dari adegan uji buta 3 vs r7–r9.
- r10 (29 Nov 2026): perubahan pendekatan atas permintaan Irfan ("loop sampai modelnya bener-bener bisa buat gambar yang bagus") setelah uji buta 4 (`blind-test-4/`, task 20261128-vox-blind-test-4, ±6,7/10): konstruksi prop sebagai spesifikasi, pustaka genggaman, kritik-diri wajib, jangkar visual. Jangkar = frame 40,5 s, 50,5 s, 5 s dari video referensi proyek (lokal saja; timestamp di `harness/anchors.sh`).
- r11 (29 Nov 2026): templat shot, pemecah interaksi, preset suasana dari temuan koordinator atas uji buta 5 (`blind-test-5/`, task 20261128-vox-blind-test-5, ±6,3/10): tokoh kecil di sepertiga bawah, interaksi tanpa kontak, hujan berlangit biru, latar lebih jenuh. Prop `props2.tsx` diturunkan dari `blind-test-5/props5.tsx`. Ukuran templat diukur pada render r11 (`rounds/r11/`).

- `EASY.md` + `library/` (29 Nov 2026): uji buta 1–6 (model kecil, hanya SKILL.md) mentok ±6,7/10; kegagalan berulang ada di aset buatan sendiri (tokoh anak, stetoskop, gembor, kantong) dan kontak tangan, bukan di gaya. Permintaan Irfan: Opus membuat pustaka aset jadi, model kecil hanya merakit.
