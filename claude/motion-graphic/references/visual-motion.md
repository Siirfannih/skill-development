# Langkah 3-4 · Beat, makna B-roll, dan audit kode pra-render

Kapan dan kenapa (komposisi, ritme, kamera, transisi): `buku-editor.md` §3–6. File ini berisi cara kerjanya.

Revisi berulang lahir karena cacat warna, posisi, FPS, atau tumpang-tindih baru disadari *setelah* render penuh. Fase ini mengunci makna visual per kalimat dan memaksa **audit kode sebelum render**.

## 1. Tabel Beat Sebelum Kode
Peta beat: `peta-beat.md`. Tulis tabel ringkas di `DECISIONS.md` / beat map proyek dengan 3 kolom wajib per adegan:
1. **Kalimat yang diucapkan & rentang waktu** (mengacu pada transkrip VO yang sudah dikunci, bukan draf lama).
2. **Makna visual & B-roll literal (`VIS-02`):** apa yang tampil di layar dan bagaimana ia langsung menjelaskan kalimat tersebut.
3. **Sumber aset & mode tampilan:** apakah full-bleed, split-screen, UI produk asli, atau tipografi di atas wajah.
4. **Transisi masuk:** maksud → motif → jenis/sumber → kenapa cocok → mekanisme (§1b).

Latar per babak (warna dan material, NEGATIF 2) diambil dari REF-SPEC. Untuk latar HTML/CSS/HyperFrames tanpa anatomi latar dari REF-SPEC, titik awalnya `toolkit/latar/LIBRARY.md` (6 arketipe) lewat `toolkit/latar/latar_gen.py generate`, bukan `radial-gradient` dari nol; Remotion: `LightWaveBg`.

Aturan keras isi visual:
- **Anti-kloning aset identik:** grid, wall, atau montase wajib memakai variasi isi/judul/klip nyata — dilarang mengulang satu kartu atau wajah pembicara `1→4→16` untuk menggambarkan produksi massal.
- **Anti B-roll tempelan:** hindari kotak B-roll melayang kecil di atas talking head yang terasa seperti stiker tempelan; gunakan penuh layar, layar terbagi yang proporsional, atau menyatu dalam UI editor.
- **UI produk asli:** ambil komponen nyata dari repo (`UI/tuntunly-canvas-v16/`, `projects/tuntunly-canvas-remake/remotion/src/blok/`) dan pastikan isi layar sesuai topik kalimat yang diucapkan.

## 1b. Transisi dipilih dari makna kalimat (tabel transisi)
Kosakata transisi sudah ada: tabel hubungan → jenis (`buku-editor.md` §6), preset `pustaka/preset/transisi-*.json`
(`flash`, `grid-flash`, `mosaic`, `whip`, `cut-in-punch`, `scene-chain`, `zoom-through`), kartu M01, 14, 25, 65, M02. Yang
membuat video monoton bukan kurangnya pustaka, tetapi tidak ada saat untuk MEMILIH. Maka sebelum kode, per sambungan
(kolom = struktur pengamatan `buku-editor.md` §0):

| t | Kalimat VO | Maksud | Motif | Jenis · sumber pustaka | Fungsi · kenapa cocok di video ini | Mekanisme |
|---|---|---|---|---|---|---|
| 9,0 | "...tiga bulan kemudian" | lompat waktu | makna → tempat | sapuan kalender + fisheye · M01 | waktu jadi ruang yang dilewati; videonya tentang proses berbulan-bulan | kartu mengecil masuk kalender, kamera menyapu hari, berhenti di kartu lalu masuk |

Maksud diambil dari daftar pendek: lanjut, masuk detail, keluar konteks, lompat waktu/tempat, kontras/vonis, daftar
atau akumulasi, kembali ke pembicara, klimaks. Motif salah satu dari tiga sumber di bawah; kolom motif yang kosong
berarti transisinya masih bawaan. Lalu baca tabelnya sebagai satu kalimat: jenis yang sama berturut-turut terasa
sebagai mesin kecuali memang ritme (tiga cut pada daftar); ritme ditulis di kolom fungsi. Contoh gagal:
`buku-editor.md` §6 "Kesalahan umum" (kamera virtual sebagai transisi bawaan).

Tiga sumber motif (objek pembawa, makna jadi tempat, jembatan netral): `buku-editor.md` §6 "Dari mana motifnya". Kamera bergerak SEARAH aksi isi, bukan menggantikan transisi (`kamera.md` §1).

## 1c. Nyawa, kedalaman, motif penjahit
Direncanakan di tabel beat sebelum kode: `buku-editor.md` §5 (akhir).

## 1d. Logika efek: setiap efek punya pemicu dan alasan
Efek (fisheye, flash, invert, blur, glitch, desaturasi, shake) muncul karena pemicu spesifik di cerita atau gambar,
bukan supaya frame ramai. Sebelum kode, satu baris per efek di `DECISIONS.md`:

| t | Efek | Pemicu (kata/aksi) | Fungsi | Kenapa cocok di video ini | Mekanisme |
|---|---|---|---|---|---|
| 82,4 | fisheye | sapuan cepat ke panel Canvas | UI datar terasa ruang yang dilihat lewat lensa; mata ditarik ke tengah | identitas lensa yang sama di setiap sapuan UI; tidak dipakai di a-roll | distorsi di keluaran kamera, kekuatan ikut kecepatan sapuan (`kamera.md` §2b) |

Kolom fungsi atau kenapa-cocok kosong = efek dibuang. Efek kuat disimpan untuk momen yang memintanya (`buku-editor.md` §6).

## 2. Tipografi, Coretan & Kamera
- Gunakan `:root` dan CSS dari `taste/<slug>/index.html`. Huruf mengikuti matriks peran di `teks.md` (Display, Aksen, Subtitle, Mikroteks; satu keluarga per peran, peran tetap). Subtitle: y 86 % + bayangan lembut (KEPUTUSAN #4).
- **Kontras latar terang vs gelap:** warna tinta teks di dinding terang harus punya kontras tinggi tanpa mengandalkan bayangan gelap raksasa/halo; warna cerah hanya di latar gelap atau di atas video/panel redup.
- **Keseragaman tekstur coretan:** jika teks memakai tulisan tangan, coretan/panah/lingkaran wajib memakai goresan *hand-drawn* bertekstur sepadan — bukan garis vektor lurus tipis mekanis.
- **Teks mengikuti elemen target:** highlight, garis bawah, atau coretan harus berada di dalam wadah elemen teksnya sendiri (CSS/transform relatif), bukan koordinat absolut terpisah. Teks menempel dunia, skala mengikuti tekanan bicara, dan coretan yang menempel subjek: `teks.md` Posisi dan Ukuran.
- **Kamera:** preset dan keyframe di `kamera.md` dan `spec/kamera-preset.json`.
- **Kamera mengalir & terbaca di HP:** fokus UI/teks harus cukup besar di layar 360 px tanpa menyisakan bidang kosong `> 60%`; teks hero tidak boleh tertutup kepala atau bertabrakan dengan subtitle.
- **Transisi *overlap* nyata tanpa tirai kosong & pemisahan `<Sequence>`:** sambungan antar-`<Sequence>` transisi diperpanjang *overlap* 10 frame (di akhir adegan keluar tanpa menggeser `from` adegan masuk) agar adegan tujuan menyapu/membuka langsung di atas adegan sebelumnya yang masih aktif (`WhipOut`/`WhipIn`, `PortalZoomOut`/`PortalRevealIn`, `WipeIn`, `CardExpandIn`); hindari pembungkus luar `<AbsoluteFill style={{ background: ... }}>` opaq dan tirai putih/gelap yang memunculkan kilat kanvas kosong, serta pisahkan transisi ke `<Sequence>` sendiri tanpa menumpuk `C07` di awal adegan.
- **Kontinuitas lingkaran pembicara & keaslian UI:** PiP lingkaran pembicara pojok kanan harus ditempatkan di komponen akar babak dengan rentang waktu kontinyu antar sub-adegan visual agar tidak berkedip atau menghilang di tengah visual; panel UI produk wajib direkonstruksi autentik mengikuti tampilan aplikasi aslinya (bukan jendela abstrak/bayangan).

## 3. Audit Kode Pra-Render (Wajib Sebelum Render Penuh)
Periksa langsung dari berkas sumber dan aset sebelum menjalankan render video penuh:
1. **Audit Kontras Warna vs Latar:** cek nilai hex warna teks di kode terhadap warna piksel area latar pada 1 still sumber; tolak kombinasi kontras rendah sebelum render.
2. **Audit Struktur B-Roll & Anchor Aksen:** pastikan nol B-roll kartu melayang tanpa alasan dan semua highlight/coretan menempel pada DOM/grup teks targetnya.
3. **Audit Timeline Tween & Transisi ↔ SFX:** cek tidak ada dua animasi kamera/efek (misal fisheye vs zoom-out) yang durasinya bertabrakan di tengah jalan, serta cocokkan 100% timestamp transisi/flash visual dengan daftar cue di skrip mix audio. HyperFrames: `adaptor/hyperframes/lint/tween_tabrakan.py <index.html>` (`--runtime` untuk waktu yang dihitung saat jalan) mencetak tabrakan per baris.
4. **Audit FPS & Kualitas Klip Sumber (`ffprobe`):** pastikan tidak ada klip B-roll ber-FPS ganjil (misal `18 fps` dengan frame ganda tiap 4 frame) yang masuk mentah ke timeline (fps proyek dibaca dari media, mis. 24 untuk Tuntunly) tanpa dedup/interpolasi gerak.
5. **Lint latar sumber:** `toolkit/latar/latar_gen.py audit <berkas>` (= `adaptor/hyperframes/lint/latar_lint.py`) mencetak radial tengah, radial 2-3 stop, grid/grain terlalu tebal. Kedua lint ini membaca kode, bukan meteran dan bukan pemblokir: temuan dibereskan atau diberi izin tertulis, lalu hasilnya tetap ditonton di MP4.
6. **Tonton di skala layar HP** (teks, subtitle, UI, komposisi; `scripts/gerbang/keterbacaan_hp.py` mengukur, mata memutuskan).
7. **Audit tampilan HTML (`measure.mjs`):** jika memakai komponen berbasis HTML/CSS (`taste/` atau blok UI), jalankan `node tools/taste/measure.mjs` atau snapshot still awal untuk memastikan nol font gagal muat, nol kotak kosong, dan nol *edge clipping* saat kamera bergerak.
8. **Validasi preset kamera & strip transisi 6-fps:** validasi seluruh array cue gerak terhadap batas durasi/parameter di `spec/kamera-preset.json` (`kamera_inti.js`) sebelum bundling, lalu periksa strip 6-fps di titik sambungan transisi untuk memastikan nol pita hitam sebelum render penuh.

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
