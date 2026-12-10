# Bedah referensi: reverse engineering jadi REF-SPEC

Dibuka di langkah 2 setiap kali user membawa referensi (video, gambar, link), **sebelum** storyboard. Referensi adalah desain yang sudah dipilih user. Tujuan bedah: spesifikasi **terukur dan bisa diterapkan ulang** dengan **alasan** per pilihan. Yang dipindahkan alasan dan sistemnya; bentuknya hanya bila alasan itu berlaku di proyek ini. Bedah dikerjakan sekali, oleh sesi pembedah. Pekerja pembangun menerima hasilnya (`spec/ref-spec/<proyek>.json` dan `REF-SPEC.md`), bukan videonya.

**Empat hal yang dikerjakan**: dengar audionya, bedah frame visual, bedah frame gerak, dan transkrip kata per kata (alat: `~/.config/skill-development/alat.md`; cek mesin `tools/doctor.sh`). Bila satu tidak terlaksana karena alat hilang, pasang alatnya; analisis tanpa itu belum dilakukan dan tidak boleh disimpulkan.

Alat: `python3 scripts/ref_spec.py <video|folder still>` mengekstrak still per adegan, palet, luma, saturasi, anatomi gradien, luas objek ke `REF-SPEC.json` + kerangka `REF-SPEC.md`. Angka skrip adalah bahan; alasannya diisi dengan mata. Setiap klaim punya bukti: contact sheet + timestamp. Fps dan durasi dibaca dari media.

## Menonton sebagai orkestrator: kenapa + mekanisme, angka untuk pekerja
Bedah yang hanya mengukur (warna, luma, kepadatan cut, level SFX) menghasilkan video yang angkanya mirip tetapi rasanya
tidak: R16 Tuntunly memakai REF-SPEC kiblat yang sama, lalu 23 dari 38 transisinya geser kamera, padahal di kiblat
tidak satu pun transisi tanpa motif. Yang hilang adalah taste, dan taste hanya didapat dengan menonton. Maka sesi yang
memegang referensi (orkestrator) mengerjakan ini sendiri, sebelum menulis brief:
1. Tonton utuh dengan suara, lalu pilih momen kunci: setiap transisi, kata hero, perubahan suasana, tempat kamera
   bergerak, dan bagian yang paling terasa hidup.
2. Buat strip padat di tiap momen (8-12 fps, ±0,5 dtk; mis. `ffmpeg -ss <t-0.5> -t 1 -vf fps=12,scale=480:-1,tile=6x2`)
   dan tonton geraknya, bukan satu still.
3. Untuk tiap momen tulis struktur pengamatan (`buku-editor.md` §0): **apa yang terjadi** (benda, arah, urutan, siapa
   menutupi siapa), **fungsi** (apa yang dirasakan penonton, apa yang dibawa dari adegan sebelumnya), **kenapa cocok**
   (kondisi footage dan cerita referensi yang membuatnya bekerja), **mekanisme** (lapisan, arah gerak, objek pembawa,
   kapan kata jatuh, bunyinya). Contoh: kata "LEAP" raksasa + kilat invert menyapu layar → kata vonis sendiri menjadi
   transisi; tulisan tangan bergeser ke kiri saat kamera ke kanan → teks menempel dunia.
4. Terjemahkan ke proyek: kenapa cocok (atau tidak) di video kita, objek pembawa kita apa, makna mana yang bisa menjadi
   tempat, motif penjahit apa (`visual-motion.md` §1b, §1d; `buku-editor.md` §5-6; `teks.md`; `kamera.md` §2b).
Hasilnya ditulis di REF-SPEC.md §5a (templat di bawah). Angka (`ref_spec.py`, meteran) tetap dibuat, tetapi untuk
pekerja dan pemeriksa: pekerja tidak menerima videonya, jadi yang ia butuhkan adalah kenapa dan bagaimana, bukan hanya
berapa. Menilai referensi hanya lewat skrip atau angka membuat editing mengejar angka (`buku-editor.md` §0 "Kenapa
video menjadi monoton").

Petakan **peran tiap referensi** dulu (acuan gaya, acuan workflow, acuan motion). Referensi yang digabung tanpa peran saling bertabrakan; kulitnya dari satu kiblat. Konflik antar-referensi diputus lewat keputusan pemilik, dicatat di ref-spec.

## Lima lapis bedah
1. **State machine naratif**: kapan dan kenapa latar berubah (hex + peran, anatomi gradien, luma, saturasi). Latar berganti saat argumen berpindah, bukan selang-seling.
2. **Fungsi objek dan material**: tiap objek menonjol dicatat materialnya dan uji hapus ("kalau dihapus, alur putus?"). Mekanismenya diekstrak; objek tanpa makna tidak dibawa.
3. **Kontrak dominasi per frame**: satu mode fokus (TYPO_HERO, UI_PROOF, SYSTEM_FLOW) dan satu ukuran shot per shot; luas fokus, bleed, margin, ukuran teks UI di 1080.
4. **Rantai sebab-akibat kamera dan transisi**: bagaimana akhir shot A melahirkan shot B; elemen jangkar; rasio hold vs burst; tipe transisi dan cara masuk teks dengan timestamp. Per transisi catat sumber motifnya (objek pembawa, makna menjadi tempat, jembatan netral; `visual-motion.md` §1b) dan apakah kamera bergerak searah aksi atau menggantikan transisi.
5. **Peta upgrade ke storyboard**: tiap beat ke satu strategi konkret (abstrak: tipografi kinetik; sistem: UI nyata atau node flow, bukan kartu dummy).

## Templat `REF-SPEC.md` (isi yang terlihat; sisanya "tidak terlihat")
Tiap bidang: nilai, **Alasan** satu kalimat, **Toleransi** bila dibandingkan dengan `scripts/banding.py`.

````markdown
# REF-SPEC · <proyek>

## 0. Peran tiap referensi
- Kiblat (satu): <referensi>: sumber tunggal warna, huruf, tata letak, overlay talking-head, transisi, genre musik, kepadatan SFX.
- Mekanik saja: <referensi lain>: tempo dan struktur; kulitnya tidak diambil.

## 1. Warna per jenis frame
| Jenis | latar | tinta | aksen | gradien | luma min-maks | saturasi median / p95 |
Alasan / Toleransi (luma, saturasi p95, ΔE palet)

## 2. Huruf
Utama (keluarga, bobot, rasio tinggi huruf/frame, kapital, tracking); kedua: **peran** dan **frekuensi**. Alasan / Toleransi.

## 2a. Porsi teks (dengan mata)
% frame berteks, kapan (subjek / penanda babak / angka / CTA), peran dan ukuran (px @1080). Build memberi tiap beat mode TEKS | VISUAL | MENYATU (NEGATIF 6).

## 3. Layout, ukuran shot, bleed
Margin, grid, distribusi macro/close/medium/wide, luas fokus per jenis shot, bleed, fokus raksasa per beat, dinamika kejenuhan. Semua medium di tengah = presentasi slide.

## 4. Material
Bayangan, arah cahaya, kilau, jumlah sistem (1 per jenis benda).

## 5. Gerak
Tipe transisi, kamera, cara masuk teks, hold vs burst, dengan timestamp; kamera di panel UI juga.

## 5a. Taste (hasil menonton orkestrator)
Satu blok per momen kunci, strukturnya tetap (`buku-editor.md` §0):

### <t> · <nama momen, mis. "LEAP" jadi transisi>
- **Apa yang terjadi:** <benda, arah, urutan, siapa menutupi siapa, kapan kata jatuh, bunyinya>
- **Fungsi:** <apa yang dirasakan penonton; apa yang dibawa dari adegan sebelumnya>
- **Kenapa cocok di referensi:** <kondisi footage/cerita yang membuatnya bekerja>
- **Mekanisme:** <lapisan, arah, kurva, pemicu, objek pembawa, bunyi>
- **Terjemahan ke proyek:** <dipakai/tidak + kenapa cocok di video kita; objek pembawa kita; mekanisme di engine kita>

Momen kunci wajib mencakup: sumber motif tiap transisi (objek pembawa, makna jadi tempat, jembatan netral) dan arah
kamera terhadap aksi, efek dan lensa, skala dan jenis huruf terhadap tekanan dan nada, teks world-locked atau layar,
coretan, motif penjahit, dan apa yang selalu bergerak di bingkai.

## 6. State machine babak
## 7. Dominance contract dan upgrade mapping
## 8. Diadopsi / ditolak (alasan berlaku atau tidak)

## 9. Gerbang final (mesin-baca; dibaca scripts/lego/gerbang.py, path relatif ke folder REF-SPEC)
```gerbang
talking_head: ya                 # ya | tidak. ya = cek kartu vs wajah + kamera diam
kamera_diam_maks: 2.0            # dtk; kamera diam terpanjang di kiblat. Wajib bila talking_head: ya
kartu_wajah: *                   # pola id lapisan yang menjauh 40 px dari wajah (b*,kt_*), atau `tidak ada`. Wajib bila talking_head: ya
musik: ya                        # ya | tidak
musik_rencana: audio/music_plan.json   # {cues: [{file, t0, t1, src_start}]}. Wajib bila musik: ya
musik_stem: audio/stem_music.wav # stem musik final sebelum dijumlah VO. Wajib bila musik: ya
musik_vo: audio/stem_vo.wav      # stem VO final. Wajib bila musik: ya
peta_beat: peta_beat.json        # selalu: peta beat proyek (references/peta-beat.md)
sfx_cue: audio/cue_sfx.json      # cue SFX final (turunan events), atau `tidak ada`
sfx_max_gap: 8                   # dtk; celah tanpa SFX terpanjang di kiblat; bukan 0
seragam_maks_dtk: 1.0            # opsional (bawaan 1,0): frame hitam/putih polos terlama
```
````

Kunci wajib yang tidak ditulis membuat gerbang gagal dengan pesan "nyatakan di REF-SPEC"; gerbang tidak menebak. Kamera dan celah SFX diukur dari kiblat; batas musik dan fokus ditulis di peta beat dengan dasarnya (`peta-beat.md` §7). Tanpa referensi, REF-SPEC diisi dari profil merek + tema dengan alasan yang sama.

## Data ref-spec
Versi mesin-baca REF-SPEC ada di `spec/ref-spec/<proyek>.json` dengan skema `spec/schema/ref-spec.schema.json`: tiap baris `[aspek, target, toleransi, cara_cek]`, per peran (editing, subtitle, motion). Contoh lengkap: `spec/ref-spec/tuntunly.json`. `cara_cek` berisi nama meteran atau `"mata"`.
