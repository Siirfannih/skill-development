# Teks di layar: kapan, huruf, posisi, subtitle, gerak

Dibuka di fase 2 (kunci huruf) dan fase 3 (gerak teks: huruf melayang per huruf, tulisan yang ditulis, §8). Ringkasan dari V1 (bunyi lengkap: `archive/riwayat/LANTAI.md` A1-A9a). Sistem huruf diatur NEGATIF 1 dan tidak diulang. Angka ukuran dan kontras hanya ditulis di sini. Angka target per proyek ada di `spec/ref-spec/<proyek>.json`; bila beda, ref-spec menang.

## Kapan teks tampil: keputusan per beat (NEGATIF 6)
- Tiap beat punya mode dan alasan satu baris. **TEKS**: teks adalah isi beat (subjeknya, penanda hook/babak, angka atau kata yang tak bisa ditunjukkan visual, CTA). **VISUAL**: VO + visual membawa beat. **MENYATU**: teks bagian objek (label, UI).
- Dengan referensi, porsi mengikuti REF-SPEC §2a. Tanpa referensi, default VISUAL.
- Video tanpa narator: teks adalah naskahnya.
- Teks hanya dari ucapan atau isi produk yang ditunjukkan. Kata yang sudah jadi penekanan tidak diulang di tempat lain pada saat yang sama.

## Huruf
Peran huruf adalah satu matriks, bukan dua aturan: **satu keluarga per peran, peran tidak berganti sepanjang video, dan huruf kedua (aksen) paling banyak satu kemunculan per frame**. Total paling banyak empat peran (tiga keluarga + mono). Lapisan kinetik memakai paling banyak dua keluarga (Display + Aksen); Subtitle adalah lapisan tetap sendiri, bukan huruf kedua. Font datang dari referensi atau profil merek; verifikasi PostScript name, muat dari file (`fonts/README.md`). Ukuran dari REF-SPEC menang atas tabel ini.

| Peran | Fungsi | Pilihan (contoh Tuntunly) | Ukuran @1080 |
|---|---|---|---|
| Display | Kata kinetik, judul, slam; huruf kecil, tracking rapat | Poppins ExtraBold (atau Black) | 54-151 px (5-14 % H) |
| Aksen | Satu kata emosional per frasa, tulisan tangan atau script | Caveat Bold | 1,5-2x Display di barisnya sendiri |
| Subtitle | Lapisan ucapan: kuning, bold italic, huruf kecil | Inter Bold Italic | 34-38 px |
| Mikroteks | Kutipan atau definisi sebagai tekstur, opsional | JetBrains Mono Regular | 12-14 px |

- Karya di dalam dunia video (iklan, poster, UI di layar) memakai huruf aslinya: itu isi.
- Condensed caps gaya rel boleh hanya untuk flash maksimal 3 frame per kata.
- Sentence case untuk narasi; kapital hanya kata vonis 1-2 kata dan label mono. Non-Latin/RTL: keluarga yang mendukung, arah animasi mengikuti arah tulis.
- Warna: satu kata aksen per frasa, hex dari palet proyek. Palet final proyek tidak diganti; yang diperbaiki komposisinya.

## Posisi
- Posisi lahir dari komposisi shot: dekat subjek, di ruang kosong, di belakang subjek (oklusi), atau menempel permukaan. Tiga tampilan berturut-turut di pita sama tanpa alasan = template.
- Jarak ke subjek yang dirujuk maksimal ±8 % tinggi frame. Teks tidak menutupi wajah; objek boleh menutup maksimal 10 % huruf, bukan huruf pertama.
- Ruang kosong dibiarkan kosong.
- **Teks menempel dunia, bukan layar (T22 world-locked + parallax).** Tulisan tangan yang ditulis di atas pemandangan
  bergeser bersama pemandangan saat kamera bergerak, kadang sedikit lebih cepat atau lambat dari latarnya. Kenapa:
  tulisan terasa seperti anotasi yang benar-benar ditulis di tempat itu, gerak kamera menjadi terasa karena ada acuan,
  dan arah berlawanan (teks ke kiri saat kamera ke kanan) menambah energi. Teks di lapisan overlay layar justru diam
  sementara dunia bergeser, dan terbaca sebagai stiker. Mekanisme: taruh teks di dalam `.mg-lapis` yang ikut transform
  kamera (`kamera.md` §3), dengan `data-z` sedikit di depan bidangnya supaya parallax-nya 0,8-1,2x latar; atau terapkan
  transform kamera terbalik × faktor parallax pada kontainer teks. Subtitle tetap lapisan layar.
- **Coretan menempel pada subjek.** Isi coretan pada orang berjalan, garis tepi berlapis di sekeliling grup, objek
  dicoret: coretan mengikuti subjek (transform yang sama dengan subjek atau matte-nya, bukan koordinat layar), digambar
  dengan tekstur tangan dan waktu bertingkat ±12 fps (step), memakai warna motif video. Kenapa: mengarahkan mata dan
  memberi suara pribadi. Tidak menutup wajah; bila tidak ada matte, coretan di tepi subjek, bukan di atasnya.
- **Tulisan tangan dan teks aksen hanya dipakai bila ada tempat** (cara pandang, bukan penolak). Ada tempat berarti teks terbaca jelas di atas latarnya dan tidak menimpa yang sedang ditonton: wajah/bibir, UI yang sedang diperagakan, kursor, thumbnail, teks lain, gelombang suara. Bila tidak ada tempat, jangan memaksa: pindahkan ke ruang kosong yang masih bermakna (dekat hal yang dirujuk), atau buang aksen itu beserta bunyinya. Subtitle bawah adalah lapisan wajib yang terbaca dari awal sampai akhir; tulisan tangan hanya bonus, jadi ia yang mengalah. Contoh gagal: hook "bagaimana sebuah video diedit?" di pembuka R15 Tuntunly 4-5,8 dtk menimpa UI/timeline CapCut dan terbaca sebagai tabrakan, bukan penekanan. Cara memeriksa: lihat frame terpadat aksen itu di lembar kontak dan skala HP (`scripts/gerbang/keterbacaan_hp.py`), lalu tanya apa yang tertutup.

## Ukuran dan bentuk blok
Cara mengamatinya di referensi dan menurunkannya ke proyek: struktur `buku-editor.md` §0 (apa yang terjadi → fungsi →
kenapa cocok → mekanisme), per kata hero.
- **Skala mengikuti tekanan bicara, jenis huruf mengikuti nada.** Seperti dinamika musik: kata penghubung kecil ("is
  the", "from this"), kata inti raksasa ("little box", "THE LEAP"), kontras skala 5-7:1 di kiblat editorial (siirfannih
  Dgq7). Nada memilih peran huruf, bukan kata acak: Aksen serif italic/script untuk yang emosional-reflektif, Display
  sans tebal untuk pernyataan konkret, tulisan tangan untuk catatan pribadi, mono/mesin ketik kecil untuk suara batin
  atau subtitle (tetap satu keluarga per peran, NEGATIF 1). Teks besar mengisi ruang kosong dan sering berada di
  BELAKANG subjek, atau mengambil bentuk ruang (melingkar mengikuti meja, termasker ke jendela, menumpuk mengikuti
  tubuh), sehingga teks menjadi bagian kedalaman, bukan lapisan di atasnya.
- Dua kutub ukuran dengan kontras skala minimal 2x dalam satu tumpukan. Maksimal 2 baris, 1-3 kata per tampil (kinetik 1-6 kata di layar), blok seimbang, tanpa kata yatim.
- Satu baris satu ukuran dan satu sistem penekanan. Kata terpenting masuk terakhir.

## Keterbacaan
- Kontras minimal 4,5 : 1 terhadap latar lokal, tanpa halo. Uji lebar 360 px. Teks yang dimaksudkan dibaca minimal ±24 px @1080.
- Selesaikan dengan komposisi dulu (pindah ke ruang kosong, redupkan latar); kotak atau scrim hanya bila kontras tetap gagal. Blur tidak pernah pada teks yang dibaca.

## Subtitle (KEPUTUSAN #4)
Gaya albertusaxel: kuning, bold italic, huruf kecil semua tanpa tanda baca, satu baris, sekitar 3 kata per potongan (median 2-4), hard cut masuk dan keluar tanpa fade atau pop, satu warna tanpa highlight kata aktif. Posisi pusat **y 86 % ±2 %** pada 16:9 tanpa letterbox, dengan **bayangan lembut gelap** (blur ±6 px, opasitas ±60 %) karena tidak ada latar hitam. Awal potongan ±2 frame dari kata pertama. Caption pixel gaya sii tidak dipakai: satu sistem subtitle. Angka dan cara cek: grup S di `spec/ref-spec/tuntunly.json`.

## Teks 3D
Default datar; kedalaman dari skala, overlap, parallax, dan gerak kamera. Teks bervolume hanya bila ada di REF-SPEC atau diminta user, 1-2 kata hero per video, satu arah cahaya.

## 7. Gaya teks G
| Kode | Gaya | Spesifikasi |
|---|---|---|
| G1 | Slam | Display besar, satu baris; masuk T03; keluar T15/T14 |
| G2 | Headline | Maksimal 2 baris; kata kuncinya G3 |
| G3 | Aksen | Satu kata per kalimat, masuk terakhir: berat paling kontras atau 1,5-2x di barisnya |
| G4 | Color flash | Isi huruf warna aksen + motion blur, tahan ±6 f, settle 2-3 f (geser/opacity, bukan pop skala) |
| G5 | Berperspektif | Layer 3D menempel bidang ruang; blur hanya dari gerak kamera |
| G6 | Dalam adegan | Di antara latar dan objek depan |
| G7 | Label/pil | SemiBold kecil; bukan fokus kedua |

### 7.5 G8 kilat cahaya
Gradien atau pita cahaya sah bila ada di REF-SPEC dengan alasan dan satu keluarga hue. Tanpa REF-SPEC: satu kata hero diberi penekanan sekali (aksen solid + gerak `land`), maksimal 1 per 10 dtk. Bukan footage atau tekstur di dalam huruf.

## 8. Gerak teks per peran
Peran dibedakan lewat gerak; peran yang sama bergerak sama sepanjang video. Per blok diputuskan **peran, kode T, gaya G, posisi**, ditulis di `teks.json` dengan alasan (`scripts/lego/teks_plan.py`, `scripts/lego/kt_check.py`). Fade hanya untuk peran `sub`. Waktu masuk dari timestamp kata VO (±2 frame).

### 8a. Peran ke gerak
| Situasi | Peran | A | B | C |
|---|---|---|---|---|
| Narasi berjalan | R1 | T33 huruf melayang | T01 word rise | T28 flip-up X |
| Kata hero | R6 (maks 2x/video) | T02 blur-to-focus + G8 | T04 scale-down | T03 slam |
| Kata kunci | R2 | G4/T20 | T03 kecil | T13 converge |
| Klaim keras | R3 | T03 + shake | T25 chaotic | T14 scatter |
| Angka | R2 | T16 counter | T27 naik dari bar | - |
| Daftar, langkah | R4 | T10 card stack / G7 | T09 sticker | T18 silinder |
| A jadi B | R2 | T07 slot swap | T32 word swap 3D | T24 anchor |
| Layar aplikasi | R5 | T11 typewriter | T12 big type | T21 decode |
| Label objek | R4 | T23 diegetik | G6 | - |

### Pustaka T (24 fps; masuk 3-8 f, keluar lebih pendek)
T01 rise 24-40 px dari mask, 10-14 f, stagger 2-3 f · T02 blur 12→0 px dalam 3 f, maksimal 1 per 15 dtk · T03 slam 2,0x→1,3x→1,0x dalam 3 f + motion blur, maksimal 1 per frase · T04 scale 300→100 % dalam 8-10 f · T05 marquee select · T06 cursor activate · T07 slot swap 3-4 f, yang lama hilang ≥95 % sebelum baru mendarat · T08 inline icon · T09 sticker drop · T10 card stack · T11 typewriter 1-2 karakter/f (hanya UI/prompt) · T12 big type typing · T13 tracking converge 15 f · T14 letter scatter 12-20 f · T15 smear exit 4-6 f · T16 counter 12-27 f · T17 text on arc · T18 silinder · T19 word-pop +1…+4 f setelah onset kata, 3-4 f · T20 color flash/settle · T21 decode 5 f · T22 world-locked · T23 diegetik · T24 anchor word · T25 chaotic maksimal 1,5 dtk · T26 distorsi + transisi 5-6 f · T27 naik dari objek · T28 flip-up X 8-12 f tanpa overshoot · T29 swing Y · T30 spin Z + scale · T31 depth push · T32 word swap 3D · T33 huruf melayang: per huruf, stagger 0,02-0,035 dtk, y 12-24 px + opacity (+ blur tipis ≤ 4 px), power2/3.out, tanpa scale (`pustaka/preset/teks-huruf-melayang.json`) · T34 tulis tangan: write-on per huruf kiri→kanan ±0,04-0,07 dtk/huruf, bunyi goresan sepanjang tulisan (`pustaka/preset/teks-tulis-tangan.json`).

Memakainya:
- Variasi datang dari peran, bukan mengacak gerak. Tiap 15 dtk biasanya ≥3 gerak berbeda dan ≥1 penekanan; teknik penekanan sama maksimal 2x berturut.
- Tanpa bounce atau overshoot pada teks besar. Keluar bersama transisi shot (2-6 f) atau lewat mask, bukan fade.
- Efek pada huruf adalah gaya terdefinisi (G8), bukan footage dalam huruf. Kurva: `spec/kurva.json`.

### 8b. Melayang, ditulis, atau di-pop (cara pandang, KEPUTUSAN #24/#25)
- **Teks hidup karena hurufnya bergerak berurutan.** Huruf yang naik satu per satu (T33) memberi mata gerak kecil yang terus berjalan dan terasa ringan; satu blok yang di-pop sekaligus (scale 0,8→1 + rotasi) terasa dipaksa, seperti stiker ditempel. Karena itu pop skala bukan bawaan untuk teks: T19 word-pop dan T03 slam dipakai hanya bila referensi memakainya atau kata itu memang dibanting.
- **Tulisan tangan yang ditulis** (T34) memang ditulis: huruf muncul kiri→kanan dengan kecepatan tangan, dan bunyinya goresan sepanjang tulisan itu muncul (`teks.tulis`). Tulisan tangan yang di-pop bukan menulis; kelasnya `teks.blok_muncul` dan bunyinya tick/klik, bukan pensil (R14: Caveat di-scale 0,84→1 dalam 0,17 dtk diberi d_pensil/h_pen, terdengar seperti tempelan).
- **Bunyi mengikuti apa yang terlihat**: melayang = satu swell/udara halus untuk seluruh kata, tulis = goresan, pop/geser = tick. Rinci di `audio-editor.md` §2b.
