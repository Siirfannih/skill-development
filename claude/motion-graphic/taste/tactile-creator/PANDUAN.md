# Taste: tactile creator (calon arah `TACTILE_CREATOR`)

> PANDUAN R&D, bukan aturan. Tidak mengikat gerbang atau SKILL.md.

Sumber: `editlobby.mp4` (38,2 dtk, 1276x718, 24 fps). Metode: still 4 fps seluruh video, lembar kontak tiap 2 dtk, 4 still penuh (3, 8, 14, 24 dtk), cut `scene>0.25`, palet PIL. `[ukur]`= piksel, `[≈]`= mata. Nilai di `tokens.css`.

**Rasa:** permainan, kerajinan tangan, "kertas dan lilin"; satu warna ungu mendominasi; pembicara dibingkai benda 3D; kamera bergerak terus.

## Palet per peran
| Peran | Nilai |
|---|---|
| ground | `#ebe8f0` [ukur], vinyet `#cfccd4` [ukur]; fase kertas berkisi `#dcd8dd` [ukur] |
| permukaan panel | `#8f79d3` [ukur] |
| chip label | `#9d85f3` [ukur, tepi chip] |
| bevel dalam | `#6f58b0` [≈] |
| pastel | `#b19cc2` [ukur] |
| teks di chip | putih |
Hanya **satu hue (ungu)** selain netral; tidak ada aksen kedua. Fase live-action (28-38 dtk) tanpa grafis ungu: teks putih + satu teks neon pink-lilac berpendar.

## Huruf
- Chip: **bold neo-grotesk putih huruf kecil**, ±17-24 px pada 1276 [≈]; bagian lain: **tulisan tangan spidol/pena** pada kata aksen (`content`, `video editing`, `Content Creators`). Padanan sans: Inter/Geist (ADA). **Padanan tulisan tangan: Caveat atau Kalam (Google Fonts; BELUM ada di `fonts/`).**
- Caption fase live-action: sans putih tipis huruf kecil ≈18 px, muncul kata demi kata kiri/kanan wajah [≈].

## Momen signature (timestamp; cut terukur, lainnya ±0,5 dtk)
| t (dtk) | Momen |
|---|---|
| 0-3 | Dua tangan ungu hasil gambar membingkai wajah dengan fokus blur ke tajam; wajah di dalam kerangka bergelombang tangan |
| 2-6,9 | Pembicara dalam **bingkai garis bergelombang** (garis ungu "bergetar") + kerucut pensil di latar + chip bertulisan tangan; 4 dtk: pita spiral dengan teks mengikuti jalur |
| 6,9 (cut) | Amplop kertas lipat dengan logo tulisan tangan |
| 10,4 (cut) | **Tembok 3D**: tiga bingkai ekstrusi tebal berperspektif + dua balok vertikal; chip melayang di atasnya; kamera turun/mundur |
| 12 | Potret bulat dengan cincin orbit, kerucut gelap |
| 14-18 | Grid bingkai kosong, satu terisi pembicara; kotak-kotak kecil di kanan |
| 18,1 (cut) | Close up bingkai miring masuk penuh layar |
| 20-26 | **Triptych 3 panel yang terlipat** (ilustrasi di panel samping, pembicara di tengah) dengan kamera melayang pelan; latar kertas berkisi |
| 26,1 (cut) | Live-action penuh (rak studio), caption putih dan teks neon pink berpendar di 36 dtk |
| 37,3 (cut) | Penutup |

**Cut keras:** 6,875; 10,375; 18,083; 26,125; 37,29 (5 dalam 38 dtk). Adegan lain = **gerak kamera/transformasi kontinu**, bukan cut.

## Kamera / gerak
- Satu "dunia 3D" yang dilewati kamera: bingkai ekstrusi, perspektif, bayangan lembut, tepi putih tipis di dalam bevel [≈].
- Mikro-gerak terus-menerus (garis bergelombang, drift triptych) sehingga hampir tidak ada frame mati.
- Kurva panjang mulai-akhir lembut ≈ `cubic-bezier(.76,0,.24,1)` [≈, tidak dapat dipastikan].

## Pola yang bisa dipakai
1. **Bingkai garis bergelombang** menggantikan kotak tegas untuk video/foto.
2. **Chip label dua lapis:** sans bold kecil untuk fungsi, tulisan tangan untuk kata kunci.
3. **Tembok bingkai 3D** (ekstrusi tebal + rim putih + bayangan) sebagai penyusun galeri; bingkai kosong sebagai "slot menunggu isi".
4. **Triptych lipat** (3 panel) untuk 3 pilihan/audiens, dengan drift kamera.
5. **Kerucut pensil/segitiga** sebagai latar bertekstur yang bergerak lambat.
6. **Satu hue + netral** supaya cepat dibaca; fase live-action sebagai jeda.
7. **Teks neon berpendar** hanya sekali, untuk ajakan akhir.

Catatan: ini bukan aturan. Gambar tangan ilustrasi, wajah, merek di bingkai tidak disalin.
