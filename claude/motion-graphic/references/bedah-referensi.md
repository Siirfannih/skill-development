# Bedah Referensi · reverse engineering jadi REF-SPEC

Wajib dijalankan setiap kali user membawa referensi (video, gambar, link), **sebelum** storyboard dibuat atau di-upgrade. Referensi adalah desain yang dipilih user sebagai **bahan belajar selera**, bukan hukum. **Hasil bedah = panduan, bukan aturan**: `REF-SPEC.md` tidak mengikat proyek, tidak menjadi gerbang, dan tidak menentukan warna/huruf/tata letak; warna dan huruf proyek berasal dari `BRAND.md` (lewat `tema.ts`), tata letak split dihitung dari kotak wajah (`FaceAwareSplit`), dan angka piksel dari referensi (mis. split 0–760, zoom, palet) tidak disalin ke proyek. Tujuan bedah: mengubahnya jadi spesifikasi **terukur dan bisa diterapkan ulang** (`REF-SPEC.md`), dengan **alasan** untuk setiap pilihan. Yang dipindahkan adalah alasan dan sistemnya; bentuknya dipakai bila alasan itu berlaku di proyek ini.

**Menganalisis video berarti empat hal**: mendengar audionya, membedah frame visual, membedah frame gerak, dan transkrip narasinya (alat dan cara pakainya: `~/.config/skill-development/alat.md`). Bila satu tidak terlaksana, analisis belum dilakukan: katakan begitu, jangan menyimpulkan.

Alat: `python3 ../scripts/ref_spec.py <video|folder still>` mengekstrak still per adegan, palet, rentang luma, saturasi, anatomi gradien kasar, luas objek, ke `REF-SPEC.json` + kerangka `REF-SPEC.md`. Angka dari skrip adalah bahan; **alasannya diisi dengan mata**. Bukti tetap wajib: contact sheet + timestamp untuk setiap klaim (lihat sendiri, jangan menebak dari nama file).

Sebelum mulai, petakan **peran tiap referensi**: apa yang dipelajari dari masing-masing. Referensi yang digabung tanpa peran saling bertabrakan (*style bleeding*), jadi kulitnya hanya dari satu kiblat (templat §0). Kata gaya di brief ("Apple", "premium") diterjemahkan dari REF-SPEC; tanpa referensi, dari `dunia-visual.md`.

## Lima lapis bedah

### Lapis 1 · State machine naratif (alasan di balik warna dan latar)
Jangan hanya mencatat "latar biru / putih / gelap". Petakan **kapan dan kenapa** suasana visual berubah, dan ukur tiap state: hex + peran (latar, tinta, aksen), anatomi gradien (warna awal → akhir, arah, letak zona pekat, % luas), rentang luma, saturasi median dan p95.
- Pemicu babak: mis. gelap pekat hanya di babak masalah; masuk babak solusi, latar flip ke terang dengan satu zona warna tegas.
- Aturan untuk video baru: latar berganti saat argumen berpindah (Masalah → Titik balik → Solusi → Bukti), bukan selang-seling tiap slide.

### Lapis 2 · Audit fungsi objek dan material
Untuk setiap objek menonjol (bola, garis vektor, pil, kartu, kursor, tekstur), catat jenis material (bayangan: offset, blur, opasitas; arah cahaya; kilau; satu atau banyak sistem) **dan** jawab uji: "kalau objek ini dihapus, apakah alur atau transisinya putus?"
- **Mekanisme**: cara objek bekerja (garis yang menuntun kamera, toggle sebelum-sesudah, split aksi-reaksi). Diekstrak.
- **Makna objek**: apa yang diwakilinya (pil = entitas di jaringan). Bila alasannya berlaku, bentuknya sah dipakai.
- **Objek tanpa makna** (bola, gelombang, ikon generik yang bila dihapus pesan tidak berkurang) tidak dibawa.

### Lapis 3 · Kontrak dominasi per frame
Klasifikasikan setiap shot ke **satu** mode fokus dan satu ukuran shot (macro/close/medium/wide); ukur luas objek fokus (% frame), apakah bleed keluar tepi, margin, grid, ruang kosong, ukuran teks UI di 1080:
- **TYPO_HERO**: tipografi kinetik 100 % visualnya. Catat keluarga, bobot, rasio ukuran terhadap tinggi frame, kapital/tracking; huruf kedua bila ada: perannya dan seberapa sering.
- **UI_PROOF**: antarmuka/produk/data nyata jadi fokus penuh, dipandu kursor atau macro zoom.
- **SYSTEM_FLOW**: hubungan antar-elemen jadi panggung utama.

### Lapis 4 · Rantai sebab-akibat kamera dan transisi
Bagaimana akhir shot A secara fisik melahirkan shot B: elemen jangkar yang bertahan melintasi potongan; rasio hold vs motion burst (6-12 frame); tipe transisi dan cara masuk teks, dengan timestamp.

### Lapis 5 · Peta upgrade ke storyboard asal
Petakan setiap beat ke satu strategi konkret: beat abstrak → tipografi kinetik dan state shift; beat sistem → UI nyata, progressive staging, atau node flow, bukan kartu dummy.

## Templat `REF-SPEC.md` (isi yang memang ditunjukkan referensi)

Isi bidang yang terlihat di referensi; sisanya tulis "tidak terlihat". Bidang yang diisi membawa nilai, **Alasan** satu kalimat, dan **Toleransi** bila dibandingkan dengan `banding.py`.

````markdown
# REF-SPEC · <proyek>

## 0. Peran tiap referensi
- Kiblat (satu, **panduan, bukan aturan**): <referensi> — bahan belajar untuk tata bahasa transisi, overlay talking-head, genre/energi musik, kepadatan SFX. Warna dan huruf TIDAK diambil dari sini: dari `BRAND.md` proyek. Tata letak (split/PiP) dihitung dari kotak wajah dan aturan proyek, bukan piksel referensi. Pilihan yang diambil dicatat dengan alasannya; referensi tidak mengikat.
- Mekanik saja: <referensi lain / gambar koreksi> — hanya tempo dan struktur; kulitnya tidak diambil.

## 1. Warna per jenis frame (hero teks / UI / sistem; gelap / terang)
| Jenis | latar | tinta | aksen | gradien (awal→akhir, arah, zona pekat, % luas) | luma min-maks | saturasi median / p95 |
- Alasan: ...
- Toleransi: luma ±..., saturasi p95 ±..., ΔE palet ≤ ...

## 2. Huruf
- Utama: keluarga, bobot, rasio tinggi huruf/tinggi frame, kapital, tracking. Alasan: ... Toleransi: ...
- Kedua (bila ada): keluarga, **peran**, **frekuensi** (kemunculan per frame / per video). Alasan: ...

## 2a. Porsi teks (diisi dengan mata; skrip tidak menebak)
- % frame berteks: ... · kapan teks muncul (timestamp: teks itu subjeknya / penanda babak / angka / CTA) · peran dan ukuran tiap kemunculan (px @1080) · sisanya dibawa VO + visual. Alasan: ... Toleransi: % frame berteks ±... Build memberi tiap beat mode TEKS | VISUAL | MENYATU sesuai ini (NEGATIF 6).

## 3. Layout, ukuran shot & bleed
- Margin, grid, ruang kosong. Alasan: ... Toleransi: ...
- **Ukuran shot & bleed**: distribusi macro / close / medium / wide (% durasi atau jumlah shot); luas objek fokus per jenis shot (% lebar dan tinggi frame); apakah objek bleed keluar tepi (bubble raksasa terpotong, panel terpotong, close-up produk ekstrem) dan seberapa sering; ukuran teks UI di 1080 (px). Alasan: ... Toleransi: distribusi ±... , luas fokus ±... Build mencocokkan distribusi ini (storyboard memberi tiap beat jenis shot); semua frame medium di tengah dengan skala seragam = presentasi slide.

- **Fokus raksasa per beat**: objek apa yang raksasa di tiap beat/jenis frame (% tinggi frame) dan apa yang mengecil di sekitarnya. Satu per beat; beberapa elemen sama berat = menyimpang. Alasan: ...
- **Dinamika kejenuhan**: di beat mana latar penuh jenuh (kunci cerita) dan mana pastel/netral, dan kenapa (klimaks, pergantian babak). Model cenderung hanya pastel. Alasan: ...

## 4. Material
- Bayangan (offset, blur, opasitas), arah cahaya, kilau, kaca/blur; jumlah sistem (harus 1 per jenis benda). Alasan: ... Toleransi: ...

## 5. Gerak
- Tipe transisi, kamera, cara masuk teks, hold vs burst, dengan timestamp. Kamera diukur juga di panel UI dan kartu (push/zoom/pan per panel, berapa lama frame benar-benar beku), bukan hanya di talking-head. Alasan: ...

## 6. State machine babak
- State A (masalah) / B (solusi) / C (bukti): palet, material, pemicu naratif. Aturan flip: ...

## 7. Dominance contract & upgrade mapping (storyboard lama → baru)
- Scene / VO: ... · Mode fokus (SATU): ... · Strategi upgrade: ... · Causality link ke scene berikutnya: ...

## 8. Diadopsi / ditolak
- Bentuk referensi yang diadopsi: alasan berlaku di proyek ini karena ...
- Ditolak: tidak ada alasan yang bisa diucapkan / alasan tidak berlaku karena ...

## 9. Gerbang final (mesin-baca; dibaca scripts/lego/gerbang.py, path relatif ke folder REF-SPEC)
```gerbang
talking_head: ya                 # ya | tidak. ya = cek kartu vs wajah + kamera diam (hanya video lego)
kamera_diam_maks: 2.0            # dtk; kamera diam terpanjang di kiblat. Wajib bila talking_head: ya
kartu_wajah: *                   # pola id lapisan yang menjauh 40 px dari wajah (b*,kt_*), atau `tidak ada` bila kiblat membungkus wajah dengan teks. Wajib bila talking_head: ya
musik: ya                        # ya | tidak
musik_rencana: audio/music_plan.json   # {cues: [{file, t0, t1, src_start}]} (cek 4c). Wajib bila musik: ya
musik_stem: audio/stem_music.wav # stem musik final, sebelum dijumlah dengan VO. Wajib bila musik: ya
musik_vo: audio/stem_vo.wav      # stem VO final (cek 4a). Wajib bila musik: ya
peta_beat: peta_beat.json        # selalu: peta beat proyek (references/peta-beat.md), cek 4a-4d
sfx_cue: audio/cue_sfx.json      # cue SFX final, atau `tidak ada`
sfx_max_gap: 8                   # dtk; celah tanpa SFX terpanjang di kiblat. Video tenang boleh besar, bukan 0. Saran (bukan penentu): scripts/audio/sfx_profile.py -> saran_sfx_max_gap
seragam_maks_dtk: 1.0            # opsional (bawaan 1,0): frame hitam/putih polos terlama yang sah
```
````

Kunci wajib tidak ditulis = gerbang gagal dengan pesan "nyatakan di REF-SPEC"; gerbang tidak menebak. Kamera dan celah SFX diukur dari kiblat; batas musik dan fokus ditulis di peta beat dengan dasarnya (`peta-beat.md` §7).

Tanpa referensi: isi REF-SPEC dari profil merek + tema, dengan alasan yang sama.

## Style frame dan 5 uji biner

Style frame langkah Arah gaya (per lapis L0-L3, bandingkan berdampingan, `banding.py`) dan 5 uji biner per frame ditulis satu kali, di `dunia-visual.md` §7-8. REF-SPEC di atas adalah patokan yang dipakai gerbang itu; hasil ujinya dicatat di `REF-SPEC.md` atau `STORYBOARD.md`.
