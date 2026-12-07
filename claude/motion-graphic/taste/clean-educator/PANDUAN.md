# Taste: clean educator (calon arah `CLEAN_EDUCATOR`)

> PANDUAN R&D, bukan aturan. Tidak mengikat gerbang atau SKILL.md.

Sumber: `zeeeljain_DgXEeArt0BW.mp4` (723,6 dtk, 1280x720, 25 fps). **Memakai bedah lama** `/mnt/storage/render/siirfan_ulang/bedah/BEDAH_ZEEL.md` (tidak diulang) + melihat ulang 4 still kunci (`t_0105`, `t_0234`, `u_205.6`, `t_0018`) untuk memeriksa. Kolom `[ukur]` = nilai dari bedah (piksel PIL, 5/25 fps), `[≈]` = mata/perkiraan bedah. Nilai di `tokens.css`.

**Rasa:** terang, bersih, pendidik; pembicara studio rak hijau + layar UI putih/krem sebagai bukti; teks sedikit, kartu mini.

## Koreksi terhadap angka amandemen
Amandemen menulis palet `#FAF9F6` / `#D97757`. Data bedah memberi **krem aplikasi `#faf8f4`** dan **aksen `#d77657` (tombol) / `#d46c4f` (bilah) / `#d67c61` (sunburst)**. Selisih ≤ 3 digit heks; tidak ada nilai persis `#FAF9F6`/`#D97757` di bedah. Pakai angka bedah bila ingin mendekati; keduanya bukan aturan.

## Palet per peran
| Peran | Nilai | Dimana |
|---|---|---|
| kanvas UI | `#ffffff` [ukur] + kisi titik samar | ≈28 % durasi; diagram, alur, daftar |
| jendela aplikasi | `#faf8f4` [ukur] | ≈20 % durasi; kartu putih di atasnya |
| ink | `#2b2b2b` [ukur] | teks UI; pudar `#bdbdbd` |
| aksen utama | `#d77657` [ukur] | tombol, bilah sorot, sunburst; tint baris aktif `#f6e9e5` |
| aksen dingin | `#0d83f0` [ukur] | panah putus-putus, angka langkah, pil aktif |
| kartu bab | gradien `#dbf5ff` -> `#fdffff`, judul `#2d505b` | 6 kartu, 3,2 dtk |
| kartu roadmap | `#060606`-`#1c1a1b`, tepi `#58a886` | 2x muncul |
| garis tepi kartu | `#e8e8e8`, bayangan ≈0 | |

## Huruf (perkiraan bentuk; bukan identifikasi pasti)
- Judul bab/UI: neo-grotesk semibold-bold, tracking rapat. **Padanan: Inter (ADA) / Geist (ADA).**
- Judul jendela aplikasi (serif) transisional. **Padanan: Source Serif 4 (ADA) / Fraunces (ADA).**
- Timestamp dan kode: mono. **Padanan: JetBrains Mono / IBM Plex Mono (ADA).**

## Skala tipe @720 tinggi (dari bedah §3, §7; diganti ke % tinggi frame supaya portabel)
| Peran | px@720 | % H |
|---|---|---|
| judul bab panjang | 78 (lebar 1024 px = 80 % W) | 10,8 |
| judul bab satu kata ("Setup") | 156 | 21 |
| label `Stage N` | 28-30 | 4 |
| rel progres label | 20 | 2,8 |
| teks bawah (lower-third) | 24-26 | 3,4 |
| baris prompt UI | 11-13 | 1,7 |
| judul kartu UI | 21-24 | 3,2 |
| mono kecil (timestamp) | 10 | 1,4 |

## Momen signature (versi 12:03, timestamp dari bedah; ± 1 frame untuk 25 fps)
| t | Momen |
|---|---|
| 0:18, 1:12, 2:38, 3:30, 5:24 | **Rel progres bawah** (garis putih tipis di y≈75 %, titik Ø10-12 px, label 20 px y≈83 %, item aktif putih, lain ±40 %) di atas scrim gradien hitam; BUKAN pil di atas |
| 2:38-2:47, 5:24-5:30 | PiP vertikal 9:16 (≈11,7 % W x 36 % H, bingkai putih 2 px, radius ≈10) + label pil di bawah; masuk fade+naik ±0,4 dtk |
| 1:38-1:49 | Alur 3 kolom (tulis kode -> pratinjau -> render) dengan **konten nyata** (kode, preview, hasil), panah putus-putus biru; judul langkah ±2,5 % H |
| 2:21-2:36 | Jendela Finder dengan 4 folder muncul bergantian tiap ±3 dtk |
| 3:51-4:03 | Cut list: video vertikal kiri + kartu daftar kanan, lencana Keep/Cut/Pause, baris peringatan amber, tombol aksen; ringkasan `14.3 s -> 13.2 s` |
| 84,2 / 204,0 / 331,0 / 419,6 / 498,4 / 540,6 s | Kartu bab layar penuh 3,2 dtk: sunburst aksen Ø8,75 % H, chip `Stage N`, judul tebal, baris 6 ikon monokrom dengan ikon aktif berwarna |
| 0:59-1:09, 10:48-10:58 | Roadmap 6 kartu hitam tegak (9,5 % W x 40,8 % H, pitch 159 px) dengan nomor dan UI mini hijau |
| 339,6-352,4 | Split sejati: pembicara 39,6 % W, kanan putih 60,4 %; wipe putih dari kanan 11 frame; sekali saja |
| 1:20-1:27, 10:19-10:24 | Lower-third satu baris di tengah bawah + panah, di atas scrim |
| 10:06-10:14 | Kartu mengambang di talking-head (450x323 px, radius ≈14, tepi tegas) dengan baris masuk tiap ±0,2 dtk |

## Kamera / gerak
- Talking-head: ≈11 pulsa punch-in/zoom ≥2,5 % antara 0:09-3:24 (durasi tiap 0,6-1,6 dtk, langkah puncak 2-5 % per 0,2 dtk, masuk (+) lalu keluar (-) bergantian); **setelah 3:24 nol** (maks 0,8 %). Diam terpanjang 65,4 dtk.
- Cut keras 58 dalam 12:03 (≈4,8/menit). TH↔UI semuanya cut; tidak ada jump cut di dalam shot TH.
- UI: hold 57 % waktu, burst 6-14 frame; yang bergerak saat dibaca: kursor, sorot baris, bar progres kecil.
- Entri kartu: pop/fade semi-transparan ke opak ±0,4-0,6 dtk; baris isi berurutan ±0,2 dtk; teks prompt disorot per baris (bukan mengetik).
- SFX tegas jarang (7 dalam 12 menit, prom ≥18 dB); bed musik satu lagu, musik median 12 dB di bawah VO. (Angka audio dari bedah, alat SFX tidak andal.)

## Pola yang bisa dipakai
1. **Rel progres di bawah talking-head** sebagai penanda daftar topik, bukan pil di atas.
2. **Kartu mini berisi konten nyata** (kode, alur, daftar) di kanvas putih berkisi titik; garis tepi 1px, tanpa bayangan.
3. **Chapter card** sebagai jeda bab (ikon aktif berwarna) dan **roadmap kartu gelap** untuk peta.
4. **Satu aksen hangat** (oranye-terakota) untuk tombol dan sorot baris; biru hanya untuk panah/langkah.
5. **Punch-in di awal, tenang di belakang:** banyak punch pada 3 menit pertama, lalu kamera diam panjang.
6. **Sorot baris prompt** satu per satu (baris aktif tinta + tint + bilah kiri), bukan mengetik.

Catatan: ini bukan aturan. Tidak ada frame/logo/teks sumber di worktree.
