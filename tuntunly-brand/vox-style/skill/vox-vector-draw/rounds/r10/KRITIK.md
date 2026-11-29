# r10: kritik-diri tiga adegan uji buta 4 (alur baru)

Perubahan pendekatan, bukan tambah aturan: prop dari spesifikasi (`lib/prop.tsx` `buildProp`, contoh di `lib/props.tsx`), tangan dari pustaka genggaman (`lib/grip.tsx`), lalu lembar kritik otomatis (`render.mjs --kritik` → `harness/kritik.py`) dibandingkan dengan jangkar (`harness/anchors.sh`: 40,5 s duo di meja + tangan memegang buku, 50,5 s tokoh mendorong map, 5 s roket; lokal saja). Satu draf, satu putaran perbaikan, satu render ulang.

Lembar kritik: `kritik/scene*-draf1.jpg` dan `kritik/scene*-final.jpg` (jangkar = karya sendiri `anchors/own/`, boleh di-commit). Versi dengan frame referensi ada di `kritik/local/` (gitignored).

## Adegan 1: barista menuang kopi untuk pelanggan
Draf 1, tiga cacat terparah:
1. KOMPOSISI: pelanggan terpotong tepi kanan (`--check` EDGE torso 928 px²), jendela tepat di belakang kepalanya (dua bentuk bersaing di pita fokus).
2. PROP: cangkir di pinggir pita fokus, terlalu dekat siku pelanggan (HERO Cup 8 % tertutup, final draf 2 naik ke 16 % = GAGAL).
3. TANGAN: tidak ada cacat besar: `pour` menaruh paruh pitcher tepat di atas bibir cangkir dan kepalan di gagang; tangan bebas barista `restOn` di meja (di uji buta 4 tangan ini lemas di udara).
Perbaikan: pelanggan x 935 → 875 dan tangannya ke ujung counter (x 795), jendela diganti papan menu "KOPI" di atas kepala pelanggan, cangkir x 640 → 615. Final: `--check` LULUS, kosong LULUS.
Sisa: tangan masih lebih kecil dan kurang berjari daripada jangkar 40,5 s (jari terpisah, telapak lebar); uap/latte art kecil di thumbnail.

## Adegan 2: nelayan menarik jaring di perahu, sore
Draf 1:
1. KOMPOSISI: nelayan terpotong tepi kiri (EDGE kepala, torso, lengan), haluan dan buritan di luar frame sehingga perahu terbaca sebagai garis-garis.
2. PROP/latar: laut lilac (`cloth.sky`) terbaca senja ungu, bukan laut.
3. PROP: dayung tegak muncul tepat di belakang kaki: terbaca tiang asing.
Perbaikan: perahu 1,5 H → 1,12 H dengan haluan (mata jukung) di dalam frame, nelayan di titik dek eksplisit `propPoint(BOAT, place, [-90, -70])`, laut dari langit siang tema digelapkan (`shift`), dayung dimatikan (`vars.oar=false`). Final: `--check` LULUS, kosong LULUS.
Sisa: peringatan ramai.py (laut sedikit lebih jenuh dari tokoh, 0,34 vs 0,31), ekor tali turun ke dek tanpa gulungan.

## Adegan 3: membandingkan dua harga sambil membawa keranjang
Draf 1:
1. PROP: kotak di tangan sama kecil dengan kotak di rak dan menumpuk di depan rak; dua harga tidak terpisah jelas.
2. KOMPOSISI: rak berwarna-warni lebih jenuh dari tokoh (ramai.py), mata `down` tidak ke label rak.
3. TANGAN: `carry` dan `gripOn` sudah benar (keranjang menggantung tegak dari kepalan, gagang di telapak; uji buta 4: keranjang miring ±10°, gagang lepas dari tangan).
Perbaikan: kotak di tangan 0,15 H → 0,19 H, digenggam di depan badan, label 12.900 lebih besar; kotak rak lain warna kalem (sand/cream/sky), hanya pembanding oranye + label 9.800; kepala menoleh, mata ke rak. Final: `--check` LULUS, kosong LULUS.
Sisa: peringatan saturasi tipis (0,18 vs 0,18); jempol pada kotak terbaca "jempol ke atas" di crop 100 %.

## Penilaian sendiri
Kenaikan nyata ada di prop dan tangan, dua hal yang gagal di uji buta 4: perahu kini punya lambung berlapis, haluan, mata, cadik dan pelampung; keranjang berlubang anyaman dan menggantung dari kepalan; pitcher seukuran tangan dengan paruh; jala berbentuk lonceng dengan pemberat dan ikan. Perkiraan saya 7,5–8/10; yang menahan angka: tangan belum seekspresif jangkar (jari tidak terpisah) dan aturan saturasi latar. Bukti sebenarnya hanya uji buta berikutnya oleh model baru.
