# Kritik putaran 2

Bukti: `banding.png` (ref 37,5 s / 40,5 s / 50,5 s + zoom r2), `zoom-a.png`, `zoom-b.png`.

Perubahan r1→r2 berhasil: torso 3× lebar wajah, pinggul 0,48 tinggi, bahu tanpa bola (pivot lengan di dalam siluet torso), kepala 3/4 sebagai bawaan, rambut berjumbai, garis detail tinta, sambungan pinggang bersih, rok + rok panjang, lengan sisi gelap. Kesan "piktogram" hilang; sekarang terbaca ilustrasi editorial.

## Cacat besar (masih)
1. **Tangan terlalu besar dan kotak** (skala 1,45). Tangan menggantung jadi seperti sarung tinju; `relaxed` masih balok. Ref: tangan besar hanya saat bergestur; tangan menggantung ramping.
2. **Pegangan `hold` = capit kepiting.** Dua kepalan menutupi buku. Ref: jempol di depan tepi buku, jari di belakang.
3. **Prop di tangan terlalu kecil.** Ukuran prop dalam `holdBoth/holdL/holdR` memakai satuan rig, bukan px; buku 100 satuan = sebesar telapak. Harus ±260 satuan.
4. **Siku `read` mengembang ke samping setinggi bahu** (tanda tekuk IK terbalik). Ref: siku turun di sisi badan.
5. **Laptop samping salah orientasi**: layar rebah ke kanan, bukan tegak.
6. **Kaki meja menembus lutut** tokoh duduk.

## Cacat sedang
- Lengan baju panjang (hoodie/sweater) masih kurus dibanding ref (lengan hoodie ref tebal).
- Grain masih terbaca noise digital di atas warna gelap; turunkan.
- Pose meditasi: tangan terbuka terbaca "stop" (telapak menghadap kamera), tidak menengadah.
- `walk`: lengan menggantung lurus; torso samping datar seperti papan.
- Lampu meja `on`: segitiga cahaya terlalu besar, mendominasi.
