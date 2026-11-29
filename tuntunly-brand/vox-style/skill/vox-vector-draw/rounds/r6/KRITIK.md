# Kritik putaran 6 (final)

Bukti: `banding.png`, `motion-strip.png` (baru: transisi stand→point→wave tiap 5 frame + satu langkah jalan dalam 10 fase), `zoom-a.png` (lengan terangkat 100 %), `zoom-b.png` (lima pose 100 %).

Berhasil dari r5: lampu meja menghadap menjauhi tiang dan kerucut cahaya keluar dari kap; pivot bahu digeser ke dalam (±100, −258) sehingga tutup lengan tidak menonjol di atas garis bahu saat lengan menggantung.

## Strip gerak
- Transisi pose dengan pegas + idle: sendi siku, bahu, pergelangan tetap tertutup di setiap frame; tidak ada celah atau ujung segmen yang terlihat. Tidak ada lompatan warna/bentuk kecuali bentuk tangan yang berganti di t = 0,5 (disembunyikan oleh gerak cepat).
- Jalan: kaki selalu menapak (kontak tanah dihitung dari kaki terendah), lutut menekuk di fase ayun, kaki jauh lebih gelap.

## Cacat besar
Tidak ada.

## Kelemahan yang diterima (dicatat di SKILL.md)
- Lengan terangkat > 60°: tutup lengan berwarna bayangan terbaca sebagai bantalan bahu di atas torso. Dapat diterima di gaya ini; hindari close-up bahu.
- Lengan jalan berayun kecil (±16°) dan tubuh samping tanpa rotasi pinggul: cukup untuk tokoh kecil, kaku bila tokoh memenuhi frame.
- Laptop/ponsel memakai UI generik bila prop `screen` tidak diisi.
- Tampak samping hanya untuk duduk/jalan; tidak ada tampak belakang (ref 40,5 s punya tokoh dari belakang).
