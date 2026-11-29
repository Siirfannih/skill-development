# Tuntunly Vox-style

Gaya explainer vektor datar ala Vox untuk Tuntunly: tanpa outline, grain kertas, palet merek, tokoh tanpa mulut, kamera statis dengan wipe/iris/kolaps. Brief asli menyebut "fox animation"; tafsirnya di sini adalah Vox-style. Dibuat 28-29 Nov 2026 (branch lokal `tuntunly-vox-20261128`), dipublikasikan atas permintaan Irfan.

## Struktur
| Folder | Isi |
|---|---|
| `skill/vox-vector-draw/` | Skill: `SKILL.md` (untuk model besar), `EASY.md` (model kecil), `SURVEI.md`, `SUMBER.md`, `references/`, `lib/` (komponen SVG, kamera, templat shot), `library/` (8 tokoh x 3 tampak x 15 pose, 41 prop; 40 lolos; `catalog.json`, `CATALOG.md`, thumbs), `harness/` (render, cek, kritik), `examples/`, `rounds/` (PROGRES.md + KRITIK + hasil r1-r11 sebagai JPG), `anchors/own/` |
| `library-sheets/` | Lembar cast, pose, prop, interaksi, ws, demo, dan sheet putaran (JPG terkompres) |
| `blind-tests/t1..t7/` | Adegan uji buta (JPG <= 720 px), kode adegan, `CATATAN.md` |
| `ep01-template/` | Template episode: `kit/` (tokens, Kamera, KineticText, Grain, Transisi, Orang/Benda/vox.ts, `alat/`, `sfx-peta.json`, `STYLE.md`), `remotion/` (src ep01), dok (STORYBOARD, DECISIONS, AUDIT, LOG, RESEP, REF-SPEC, GAP), `renders/` sheet + still v1-v4 (29 JPG) |

Isi repo (dihitung dari `git ls-files`): 355 file, ±19,9 MB. `skill/` 182 file (9,2 MB), `library-sheets/` 28 (3,7 MB), `blind-tests/` 72 (3,7 MB), `ep01-template/` 72 (3,3 MB, termasuk 29 JPG di `renders/` dan `remotion/package-lock.json`), plus README. Semua JPG lebar <= 1080 px; tidak ada file > 1 MB.

## Cara pakai
- **Model besar (Opus)**: baca `skill/vox-vector-draw/SKILL.md`, gambar dan kritik-diri lewat harness.
- **Model kecil (Sonnet)**: baca `EASY.md` + `library/CATALOG.md`; hanya menyusun dari pustaka dan templat shot.
- **Episode baru**: baca `ep01-template/kit/STYLE.md`, salin `ep01-template/` sebagai titik awal.
- Setup: `cd skill/vox-vector-draw && npm ci && npx tsc --noEmit`. Remotion: lihat catatan di bawah.

## Skor uji buta (worker Sonnet baru; skor koordinator, /10)
| Uji | Skill | Skor |
|---|---|---|
| t1 | r6 | ~6,0 |
| t2 | r7 | 6,0 (7/7/4) |
| t3 | r8 | 6,5 (6,5/7,5/5,5) |
| t4 | r9 | **6,7 (puncak)** (7/6,5/6,5) |
| t5 | r10 | 6,3 |
| t6 | r11 | 5,5 |
| t7 | EASY.md + pustaka | ~6,7 (7,5/6/6,5), tidak ada adegan < 6 |

Plateau Sonnet ±6,7; Opus sendiri ±7-7,5. Menambah API skill tidak menaikkan skor model kecil. Jalur yang disarankan: pustaka aset jadi + templat shot (EASY.md); aset baru digambar model kuat, lalu dinilai Irfan.

## Kelemahan diketahui
- Gerbang `audio_order` GAGAL di v1-v4 (VO tidak boleh diubah: "tuh" x3 + jeda pendek).
- Plateau model kecil. Gagal berulang: interaksi tangan-benda, tiga tokoh/anak kecil, prop baru.
- Front vs 3/4 di pustaka hampir identik.
- Prop kecil tertutup tangan, prop kebesaran, benda melayang tanpa permukaan, latar "kafe" kosong.
- Kontras serif aksen belum diukur.
- Penilai skor = koordinator, bukan Irfan.

## PERINGATAN musik
Bed uji `nightfall-future-bass-music-228100.mp3` = Pixabay "Nightfall / Future Bass Music" (SoulProdMusic, Pixabay Content License). Halaman Pixabay menandai "Content ID Registered": ada risiko klaim Content ID di YouTube. Jangan publikasikan dengan trek ini sebelum Irfan memutuskan. Filenya tidak ada di repo.

## Tidak ikut di repo (ada di PC node-c)
Sumber: clone kerja di PC kerja (di luar repo), branch `tuntunly-vox-20261128`.
- Video referensi pihak ketiga dan semua frame/crop darinya (di luar repo, lisensi bukan milik kita).
- Audio: VO ep01 (VO Soalnya Gini, hanya bahan uji, bukan aset Tuntunly final), musik bed, SFX, `mix.wav`: `projects/tuntunly-vox/audio/`, `remotion/public/audio/`.
- Video render v1-v4 (mp4; v4 24 MB > batas): `projects/tuntunly-vox/out/` di clone kerja.
- Font woff2 (Geist, Instrument Serif, JetBrains Mono) tidak ikut karena file lisensi OFL belum disertakan; unduh dari sumber resminya ke `ep01-template/remotion/public/fonts/`.
- `node_modules` (tidak ikut; `ep01-template/remotion/package-lock.json` dibuat dengan `npm install --package-lock-only`, `npm ci` penuh belum dijalankan), `.bundle`, cache `qc/`, PNG asli resolusi penuh dan hasil buta mentah di `claude/vox-vector-draw/blind-test*/` dan `rounds/`.
- Catatan: gambar dikonversi PNG -> JPG; sebagian dokumen .md masih menyebut nama `.png`.
- Path lama `claude/vox-vector-draw` di dokumen/skrip lama kini `skill/vox-vector-draw` (impor kode sudah diperbaiki; teks dokumen belum semuanya).

## Menunggu keputusan Irfan
1. Serif aksen v4 (Instrument Serif, OFL): dipakai atau tidak.
2. Palet turunan (hijau tua, bakar) dari palet merek.
3. Musik bed: ganti trek bebas Content ID.
4. Registrasi folder ini di PETA.md/INDEX repo (tidak diubah oleh worker).
