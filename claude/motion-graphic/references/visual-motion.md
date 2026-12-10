# Langkah 3-4 · Beat, makna B-roll, dan audit kode pra-render

Kapan dan kenapa (komposisi, ritme, kamera, transisi): `buku-editor.md` §3–6. File ini berisi cara kerjanya.

Sebagian besar revisi berulang lahir karena model baru sadar cacat warna, posisi, FPS, atau tumpang-tindih *setelah* render penuh. Fase ini mengunci makna visual per kalimat dan memaksa **audit kode sebelum renderer dijalankan**.

## 1. Tabel Beat Sebelum Kode
Peta beat: `peta-beat.md`. Tulis tabel ringkas di `DECISIONS.md` / beat map proyek dengan 3 kolom wajib per adegan:
1. **Kalimat yang diucapkan & rentang waktu** (mengacu pada transkrip VO yang sudah dikunci, bukan draf lama).
2. **Makna visual & B-roll literal (`VIS-02`):** apa yang tampil di layar dan bagaimana ia langsung menjelaskan kalimat tersebut.
3. **Sumber aset & mode tampilan:** apakah full-bleed, split-screen, UI produk asli, atau tipografi di atas wajah.
4. **Transisi masuk ke adegan ini:** maksud sambungan → motif → jenis dan sumber pustaka → kenapa cocok → mekanisme (§1b).

Latar per babak (warna dan material, NEGATIF 2) diambil dari REF-SPEC. Untuk latar HTML/CSS/HyperFrames tanpa anatomi latar dari REF-SPEC, titik awalnya `toolkit/latar/LIBRARY.md` (6 arketipe) lewat `toolkit/latar/latar_gen.py generate`, bukan `radial-gradient` dari nol; Remotion: `LightWaveBg`.

Aturan keras isi visual:
- **Anti-kloning aset identik:** grid, wall, atau montase wajib memakai variasi isi/judul/klip nyata — dilarang mengulang satu kartu atau wajah pembicara `1→4→16` untuk menggambarkan produksi massal.
- **Anti B-roll tempelan:** hindari kotak B-roll melayang kecil di atas talking head yang terasa seperti stiker tempelan; gunakan penuh layar, layar terbagi yang proporsional, atau menyatu dalam UI editor.
- **UI produk asli:** ambil komponen nyata dari repo (`UI/tuntunly-canvas-v16/`, `projects/tuntunly-canvas-remake/remotion/src/blok/`) dan pastikan isi layar sesuai topik kalimat yang diucapkan.

## 1b. Transisi dipilih dari makna kalimat (tabel transisi)
Kosakata transisi sudah ada di skill: tabel hubungan → jenis di `buku-editor.md` §6, preset `pustaka/preset/transisi-*.json`
(`flash`, `grid-flash`, `mosaic`, `whip`, `cut-in-punch`, `scene-chain`, `zoom-through`), dan kartu cookbook M01 (rantai
zoom/object-match), 14 (tile grid), 25 (jembatan dunia), 65 (masuk ke UI), M02 (montase beat, flicker siluet). Yang
membuat video monoton bukan kurangnya pustaka, tetapi tidak ada saat untuk MEMILIH. Maka sebelum kode, per sambungan:

Kolomnya mengikuti struktur pengamatan (`buku-editor.md` §0): maksud dan motif adalah *apa yang terjadi*, lalu fungsi,
kenapa cocok, dan mekanisme.

| t | Kalimat VO | Maksud | Motif | Jenis · sumber pustaka | Fungsi · kenapa cocok di video ini | Mekanisme |
|---|---|---|---|---|---|---|
| 9,0 | "...tiga bulan kemudian" | lompat waktu | makna → tempat | sapuan kalender + fisheye · M01 | waktu jadi ruang yang dilewati; video ini memang tentang proses berbulan-bulan | kartu mengecil masuk kalender, kamera menyapu hari, lensa di keluaran kamera, berhenti di kartu lalu masuk |

Maksud diambil dari daftar pendek: lanjut, masuk detail, keluar konteks, lompat waktu/tempat, kontras/vonis, daftar
atau akumulasi, kembali ke pembicara, klimaks. Motif salah satu dari tiga sumber di bawah; kolom motif yang kosong
berarti transisinya masih bawaan. Lalu baca tabelnya sebagai satu kalimat: jenis yang sama berturut-turut terasa
sebagai mesin kecuali memang ritme (tiga cut pada daftar); ritme ditulis di kolom fungsi. Contoh gagal: R16
Tuntunly, 38 transisi = 23 geser kamera + 12 cut, karena adegan dibangun di satu panggung kamera virtual dan setiap
sambungan otomatis menjadi "kamera pindah panel".

**Transisi bermotif.** Di referensi editorial terbaik (siirfannih Dgq7) tidak ada transisi bawaan; tiap sambungan
punya motif dari salah satu dari tiga sumber:
- **Objek pembawa.** Benda terakhir di adegan A bergerak searah dan menutup bingkai; adegan B muncul dari balik benda
  yang sama atau serupa (match on action): tangan meraih lalu menjadi tangan di pegangan kereta; orang lewat menutup
  lensa menjadi wipe ke kota berikut. Di UI produk, pembawanya kartu adegan, klip di timeline, playhead, kursor,
  panel, tombol, jendela app (M01; vault 20).
- **Makna kalimat menjadi tempat.** "Di awal tahun ini" → kartu adegan mengecil masuk ke UI kalender, kamera menyapu
  hari (waktu berlalu), berhenti di kartu berikut lalu masuk. Kata vonis sendiri bisa menjadi transisi: kata raksasa +
  kilat menyapu layar ("THE LEAP", `transisi-flash`). Di Tuntunly: "3 bulan" → kalender/timeline waktu; "produksi
  massal" → grid flash/mosaic; "bekerja proper" → cut-in punch; kembali ke pembicara → kartu UI mengecil/terbuka ke
  a-roll (match zoom), bukan geser kamera lagi.
- **Jembatan netral.** Tilt ke langit lalu turun ke tempat baru (`transisi-whip`, kartu 25), dip hitam saat suasana
  berubah, sapuan kuas berwarna motif. Dipakai saat tidak ada benda atau makna yang bisa membawa.
Kamera bergerak SEARAH aksi isi, bukan menggantikan transisi (`kamera.md` §1).

## 1c. Nyawa, kedalaman, dan motif penjahit
- **Selalu ada aksi di dalam bingkai.** Footage selalu bergerak (drift/genggam), dan di atasnya selalu ada yang sedang
  ditulis, masuk, atau berubah: kursor bekerja, klip ditarik, teks dibangun. Kamera yang menggeser bidang yang sudah
  jadi bukan aksi: penonton melihat gambar diam yang berpindah (R16 4-6 dtk: timeline selesai dibangun di 4 dtk, lalu
  kamera hanya menggesernya). Bangun bertahap mengikuti VO; diam hanya disengaja (jeda baca, punchline, dip) dan
  ditulis di `tahan` peta beat.
- **Kedalaman tiga lapis** bila adegannya memungkinkan: latar (paling lambat), subjek/UI, lapisan depan (teks,
  coretan, elemen kabur) paling cepat, sehingga gerak kamera menghasilkan parallax (`kamera.md` §2 lapis 3D). Di
  a-roll: teks besar di belakang subjek bila ada matte, di sampingnya bila tidak; tidak menutup wajah.
- **Motif penjahit.** Pilih satu motif dan pakai dari awal sampai akhir: warna coretan (mis. biru + kuning), campuran
  huruf yang tetap perannya, gaya kartu, dan satu bentuk transisi khas yang muncul lagi di titik penting. Motif inilah
  yang membuat adegan berbeda terasa satu dunia. Bila sebagian video sudah dinilai paling hidup oleh pemilik, ambil
  motifnya dari bagian itu.
- **Lensa sebagai identitas.** Sapuan cepat di atas UI memakai lensa fisheye yang sama setiap kali (`kamera.md` §2b);
  lensa digital yang sama dengan lensa footage membuat dunia UI dan dunia nyata terasa satu.

## 1d. Logika efek: setiap efek punya pemicu dan alasan
Efek (di transisi, di objek, atau pada gerak gambar: fisheye, flash, invert, blur, glitch, desaturasi, shake) muncul
karena ada pemicu spesifik di cerita atau gambar, bukan supaya frame terlihat ramai. Sebelum kode, tiap efek ditulis
satu baris di `DECISIONS.md`:

| t | Efek | Pemicu (kata/aksi) | Fungsi | Kenapa cocok di video ini | Mekanisme |
|---|---|---|---|---|---|
| 82,4 | fisheye | sapuan cepat ke panel Canvas | UI datar terasa ruang yang dilihat lewat lensa; mata ditarik ke tengah | identitas lensa yang sama di setiap sapuan UI; tidak dipakai di a-roll | distorsi di keluaran kamera, kekuatan ikut kecepatan sapuan (`kamera.md` §2b) |

Efek yang kolom fungsinya atau kolom kenapa-cocoknya kosong dibuang. Efek yang sama di kalimat biasa dan di puncak
cerita kehilangan dayanya: simpan efek kuat untuk momen yang memang memintanya (`buku-editor.md` §6).

## 2. Tipografi, Coretan & Kamera
- Gunakan `:root` dan CSS dari `taste/<slug>/index.html`. Huruf mengikuti matriks peran di `teks.md` (Display, Aksen, Subtitle, Mikroteks; satu keluarga per peran, peran tetap). Subtitle: y 86 % + bayangan lembut (KEPUTUSAN #4).
- **Kontras latar terang vs gelap:** warna tinta teks di dinding terang harus punya kontras tinggi tanpa mengandalkan bayangan gelap raksasa/halo; warna cerah hanya di latar gelap atau di atas video/panel redup.
- **Keseragaman tekstur coretan:** jika teks memakai tulisan tangan, coretan/panah/lingkaran wajib memakai goresan *hand-drawn* bertekstur sepadan — bukan garis vektor lurus tipis mekanis.
- **Teks mengikuti elemen target:** highlight, garis bawah, atau coretan harus berada di dalam wadah elemen teksnya sendiri (CSS/transform relatif), bukan koordinat absolut terpisah. Teks menempel dunia, skala mengikuti tekanan bicara, dan coretan yang menempel subjek: `teks.md` Posisi dan Ukuran.
- **Kamera:** preset dan keyframe di `kamera.md` dan `spec/kamera-preset.json`.
- **Kamera mengalir & terbaca di HP:** fokus UI/teks harus cukup besar di layar 360 px tanpa menyisakan bidang kosong `> 60%`; teks hero tidak boleh tertutup kepala atau bertabrakan dengan subtitle.

## 3. Audit Kode Pra-Render (Wajib Sebelum Render Penuh)
Periksa langsung dari berkas sumber dan aset sebelum menjalankan render video penuh:
1. **Audit Kontras Warna vs Latar:** cek nilai hex warna teks di kode terhadap warna piksel area latar pada 1 still sumber; tolak kombinasi kontras rendah sebelum render.
2. **Audit Struktur B-Roll & Anchor Aksen:** pastikan nol B-roll kartu melayang tanpa alasan dan semua highlight/coretan menempel pada DOM/grup teks targetnya.
3. **Audit Timeline Tween & Transisi ↔ SFX:** cek tidak ada dua animasi kamera/efek (misal fisheye vs zoom-out) yang durasinya bertabrakan di tengah jalan, serta cocokkan 100% timestamp transisi/flash visual dengan daftar cue di skrip mix audio. HyperFrames: `adaptor/hyperframes/lint/tween_tabrakan.py <index.html>` (`--runtime` untuk waktu yang dihitung saat jalan) mencetak tabrakan per baris.
4. **Audit FPS & Kualitas Klip Sumber (`ffprobe`):** pastikan tidak ada klip B-roll ber-FPS ganjil (misal `18 fps` dengan frame ganda tiap 4 frame) yang masuk mentah ke timeline (fps proyek dibaca dari media, mis. 24 untuk Tuntunly) tanpa dedup/interpolasi gerak.
5. **Lint latar sumber:** `toolkit/latar/latar_gen.py audit <berkas>` (= `adaptor/hyperframes/lint/latar_lint.py`) mencetak radial tengah, radial 2-3 stop, grid/grain terlalu tebal. Kedua lint ini membaca kode, bukan meteran dan bukan pemblokir: temuan dibereskan atau diberi izin tertulis, lalu hasilnya tetap ditonton di MP4.
6. **Tonton di skala layar HP** (teks, subtitle, UI, komposisi; `scripts/gerbang/keterbacaan_hp.py` mengukur, mata memutuskan).
7. **Audit tampilan HTML (`measure.mjs`):** jika memakai komponen berbasis HTML/CSS (`taste/` atau blok UI), jalankan `node tools/taste/measure.mjs` atau snapshot still awal untuk memastikan nol font gagal muat, nol kotak kosong, dan nol *edge clipping* saat kamera bergerak.

## 4. Kata gaya brief jadi keputusan yang bisa dilihat (NEGATIF 3)
Dipakai tanpa referensi; dengan referensi, terjemahan dari ref-spec.
| Kata | Terjemahan visual |
|---|---|
| "premium" | ruang kosong, satu fokus, hierarki jelas, sedikit elemen |
| "kedalaman" | skala, oklusi, parallax dulu; bayangan dan blur menyusul sebagai bagian satu sistem material |
| "Apple" / "bersih" | huruf sans presisi, ruang negatif, satu aksen, gerak halus tanpa bounce |
| "energik" | potongan pendek, kata per kata, transisi bervariasi 1-5 frame, SFX menempel |
| "editorial" | skala huruf ekstrem, teks di belakang subjek, satu aksen script |
Tulis terjemahan di `DECISIONS.md` sebelum mendesain.
