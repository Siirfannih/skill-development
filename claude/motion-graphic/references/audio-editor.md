# Audio untuk editor: SFX, mix, dan meterannya

Panduan ini untuk editor. Isinya kapan memakai SFX apa dan alasannya, lalu cara mengukur hasilnya. Alat di sini berperan sebagai meteran, mirip loudness meter: angkanya jujur, dan keputusan tetap di tangan editor. Pemblokir serah hanya satu, yaitu serah_gate (paket I2).

Angka diambil dari audit E (`E-sound-transisi.md` §6.3/§6.4) dan KEPUTUSAN-IRFAN 10 Des #1/#1b. Sumber tiap angka tercatat di `../spec/sfx-kelas.json`.

## 1. Prinsip: bunyi mengikuti gambar

1. **Bunyi hanya karena event visual** (cut, gerak, kamera, teks, objek). Tidak ada SFX per kata ucapan, tidak ada waktu literal.
2. **Satu event, satu bunyi.** Tumpukan 3–7 file per event (R13) membuat tiap lapis kecil lalu tenggelam; pilih satu file yang tepat. Pengecualian: zoom-through (riser + hit).
3. **Yang disinkronkan adalah puncak, bukan awal file:** `t_mulai = t_puncak − puncak_ms`. R13 menaruh awal file di frame, puncaknya meleset median +168 ms (E §3.2).
4. **Level relatif VO saat event, di pita 300–2500 Hz.** R13 men-carve pita ini 14 dB selama 99 % durasi, jadi SFX ada tetapi tidak terdengar (E §3.3).
5. **Per segmen.** Talking head/footage: teks muncul, transisi, gerak kamera wajib berbunyi (#1b; tanpa itu terasa sunyi seperti R13 1:34–1:46). Motion graphic: padat, setiap gerak bermakna berbunyi (#1).

## 2. Kapan memakai SFX apa

| Event | Segmen wajib | SFX | Puncak/onset jatuh di | Level vs VO (300–2500 Hz) | Durasi | Anti-monoton |
|---|---|---|---|---|---|---|
| Cut keras / flash / negatif | semua | 1 hit atau klik, **bukan** whoosh | puncak 0…+1 f setelah frame potong | −4…0 dB | 0,2–0,6 dtk (ekor ≤ 0,9) | 3–4 varian, tidak sama berturut-turut, pitch ±4 % |
| Whip / slide / push / swing / iris / wipe | semua | 1 whoosh | puncak di kecepatan maksimum gerak ±60 ms | −8…−4 | durasi gerak + 0,1 | 1 keluarga whoosh per video, panjang mengikuti durasi gerak |
| Zoom-through | semua | riser + hit | ujung riser = frame potong | riser −12…−8, hit −4…0 | riser = durasi zoom | 2 varian |
| Punch / jump-zoom | semua | whoosh pendek atau thump mid (bukan sub murni) | puncak di frame lompat ±60 ms | −10…−6 | 0,15–0,35 | ≥ 3 varian bergilir, punch lebih besar = pitch lebih rendah |
| Push/zoom kamera halus (≥ 0,4 dtk) | semua | swell udara | puncak di kecepatan maksimum | −14…−10 | = durasi gerak | 2 varian |
| Drift lambat (> 0,6 dtk) | – | **tidak berbunyi** | – | – | – | – |
| Teks blok/kalimat muncul | semua | 1 tick/goresan per blok atau kata kunci, bukan per kata | onset +1…+2 f setelah frame pertama terlihat | −14…−10 | ≤ 0,25 | 4 varian + pitch 0,95–1,05; kata kunci memakai pluck |
| Subtitle (lapisan teks berjalan) | – | **tidak berbunyi** (kelas `teks.subtitle`) | – | – | – | – |
| Kata kinetik penuh layar | hanya bila `kt_tick: per-word` | tick per kata | onset +1 f | −16…−12 | ≤ 0,12 | maks 1 per 0,25 dtk |
| Objek / kartu / UI | motion graphic | 1 pop per objek | onset +1…+2 f | −14…−8 | ≤ 0,3 | grid = satu rangkaian bernada naik |

**Subtitle tidak berbunyi** (KEPUTUSAN #16, default yang menunggu konfirmasi Irfan). Subtitle tampil ±84 % durasi dan berganti tiap ~3 kata, sehingga satu bunyi per potongan menjadi spam dan melampaui batas kepadatan talking head. Di events.json, potongan subtitle tidak diekspor sebagai `teks.blok_muncul`; bila diekspor, pakai kelas `teks.subtitle` dengan `wajib_bunyi:false`. Teks blok/kalimat yang muncul sebagai aksen di talking head tetap wajib berbunyi (#1b a).

**Batas kepadatan:** maks 2 bunyi per 100 ms; talking head maks 4 cue per 2 dtk, motion graphic maks 8 cue per 2 dtk; berkas yang sama tidak diulang dalam 1 dtk; whoosh maks 1 per detik. Kalau kepadatan terlampaui, artinya event visualnya terlalu rapat. Kurangi geraknya, jangan dibisukan diam-diam.

Kelas teks melampaui referensi (siirfannih hanya membunyikan 18 % teks, E §2.5), sehingga levelnya paling halus.

**Aturan mix** (E §6.3):
- Jangan carve SFX di 300–2500 Hz.
- Duck musik per kata dengan release ≤ 250 ms, hanya di pita VO.
- Potong 80–200 Hz hanya saat kata aktif.
- Pan SFX dan lebarkan musik (side ≥ −14 dB). VO tetap di tengah.

## 3. Alur kerja

```
timeline engine ──► events.json ──► turunkan_cue.py ──► cues.json ──► mix_cues.py ──► MP4 + stem
                         ▲                 ▲                                         │
                 (ekspor adaptor)   sfx_katalog.json ◄── katalog_sfx.py              ▼
                                                                         g01_g10_audio.py (meteran)
```

1. **events.json** diekspor dari timeline lewat adaptor engine (paket I2). Formatnya `../spec/schema/events.schema.json`, berisi segmen, event, `wajib_bunyi`, `v_max_frame`, serta `struktur.babak_batas`/`engsel` untuk busur BGM. Kalau kelas wajib diberi `wajib_bunyi:false`, berkas akan ditolak.
2. **Katalog SFX** diukur sekali per pustaka:
   `python ../scripts/audio/katalog_sfx.py --keluar sfx_katalog.json audio/sfx/hit:hit audio/sfx/whoosh_kamera:whoosh_pendek …`
   Hasilnya `puncak_ms`, `onset_ms`, LUFS, dan isi pita 300–2500 Hz (`../spec/schema/sfx_katalog.schema.json`). Ukur berkas yang benar-benar diputar mixer. File panjang dipotong dulu dengan `../scripts/audio/sfx_potong.py`; contohnya Pergantianfoto.mp3 yang panjangnya 13 dtk.
3. **cues.json** diturunkan, tidak ditulis tangan:
   `python ../scripts/audio/turunkan_cue.py --events events.json --katalog sfx_katalog.json --keluar cues.json`
   Alat ini menolak (exit 1, cues tidak ditulis) bila menemukan cue tanpa event, dua cue untuk satu event, event wajib tanpa bunyi, drift yang diberi bunyi, kepadatan yang terlampaui, atau varian yang kurang.
   cues.json yang disunting tangan dicek dengan `--periksa cues.json`. Pitch = varispeed, offset dibagi pitch.
4. **Mixer resmi** memutar cues.json, bukan angka waktu yang ditulis tangan:
   `python ../scripts/audio/mix_cues.py cues.json --vo vo.wav --bgm bgm.wav --out mix.wav --stem-dir audio/mix --events events.json --ref-angka ref.json --ref-spec ../spec/ref-spec/<proyek>.json`
   - Sebelum mix, cues.json divalidasi terhadap `../spec/schema/cues.schema.json` dan `turunkan_cue.periksa`. Cue tanpa berkas di katalog atau di disk, cue rusak, atau `t_mulai` yang bukan turunan membuat alat ini **menolak** (exit 1, mix tidak ditulis).
   - Berkas diputar mulai `t_mulai` (melewati `mulai_dalam_berkas`, pitch = varispeed), tanpa fade-in tambahan, pada `level_target_db_vs_vo`. Pan bergantian, kecuali cue membawa `pan`.
   - BGM diatur relatif VO menurut referensi (`nonvokal_vokal_db`). BGM di-duck per kata: kata diambil dari `kata` di events.json, `--kata`, atau selubung VO. Aturan bawaan mengikuti E §6.3: pita VO 300–2500 Hz −6 dB, bass 80–200 Hz −6 dB, release 120 ms. Aturan bisa diubah dengan `--ducking "kunci=nilai"`.
   - Loudness akhir mengikuti ref-spec (butir "Master loudness"), bisa ditimpa `--lufs`. Limiter memakai satu kurva gain untuk semua stem, sehingga `stem_vo + stem_music + stem_sfx = mix` dan meteran bisa membaca stem.
   - Hasilnya deterministik: masukan sama menghasilkan berkas yang sama.
   - **Dilarang** menulis literal waktu cue di skrip mix proyek atau menambal `abs(t − X) < …`. Perubahan waktu dilakukan di timeline, lalu ekspor ulang events.json dan turunkan ulang cues.json.
   - Sample rate keluaran mengikuti berkas `--vo` (ditimpa `--sr`).
   - Aturan bawaan ini dalam target G6, karena G6 mengukur pemulihan musik di pita yang sama dengan pita duck (300–2500 Hz, `ukur.g6_ducking.pita_hz`). Ini default yang menunggu konfirmasi Irfan; pilihan lain adalah duck pita lebar (`--ducking lebar_db=…`) atau target relatif ref.
5. **Meteran** dijalankan pada MP4 final:
   `python ../scripts/gerbang/g01_g10_audio.py semua --video final.mp4 --events events.json --stems-dir audio/mix --ref-angka ref.json`
   FPS dibaca dari ffprobe; md5 MP4 dicetak dan ditulis ke `--json` sebagai `render_md5` (serah_gate mengikat laporan audio ke render lewat kunci ini). Stem lengkap (vo+musik+sfx) harus berkorelasi ≥ 0,98 dengan audio MP4. Meteran tunggal boleh diberi stem parsial, mis. `g7 --stem-vo vo.wav`; korelasinya hanya dicetak karena tidak bisa diverifikasi tanpa stem lengkap. `--ref-angka` berisi `sub_db`, `badan_db`, `nonvokal_vokal_db` referensi segenre (Dgq7: −8,9, −5,8, −2,4; E §3.4) dan blok `bgm_busur` untuk G10. Blok ini dibuat sekali per referensi:
   `python ../scripts/gerbang/g01_g10_audio.py g10-ref --ref-bgm <ref utama> --ref-engsel <dtk> --ref-segenre <ref2> <ref3> --ref-angka ref.json --keluar ref.json`
   Ref boleh berupa folder demucs, WAV BGM, atau MP4. MP4 dipisah dulu dengan demucs. Bila demucs tidak ada atau gagal, meteran berhenti dengan "PASANG DULU" (exit 2); pemisahan sederhana REPET-SIM hanya dipakai dengan `--izinkan-repet`, dan angkanya ditandai kurang andal. Parameter G10 dibaca dari `../spec/sfx-kelas.json` (`ukur.g10_busur`); blok `bgm_busur` yang dibuat dengan parameter lain ditolak (exit 2). Contoh Dgq7: `../scripts/tests/data/ref_bgm_busur_dgq7.json` (engsel 17,6 dtk, E §4). Output "UKUR: dalam target / di luar target" plus baris `saran:` berwaktu; exit 1 bila di luar target, 2 bila alat/masukan belum ada.

## 4. Membaca meteran

| Meteran | Yang diukur dari MP4/stem | Target | Saran bila di luar target |
|---|---|---|---|
| G1 cakupan | event wajib ↔ bunyi stem SFX (satu-satu); event tampak di render ±1 f. Wajib = `wajib_bunyi` **atau** kelas×segmen di spec, jadi `wajib_bunyi:false` pada kelas wajib tetap dihitung (dan dicatat di luar target); 0 event wajib = tidak terukur (exit 2), juga untuk G3 | transisi & kamera 100 %, teks/objek ≥ 95 % | tambahkan SFX kelas yang sesuai di rentang waktu yang disebut |
| G2 offset | puncak (onset untuk teks/objek) vs frame/v_max | 100 % dalam jendela kelas (resolusi 5 ms) | turunkan ulang t_mulai dari katalog, buang fade-in |
| G3 terdengar | puncak SFX ±80 ms, pita 300–2500 Hz: SFX−VO ≥ −15, SFX−BGM ≥ −6 dB | transisi/kamera ≥ 95 %, teks/objek ≥ 90 % | naikkan ke rentang kelas, hapus carve pita tengah |
| G4 menonjol | kekuatan onset non-vokal di cut keras vs p70 titik acak | ≥ acak + 20 poin (≥ 50 %) | satu hit tegas, kosongkan bunyi lain di sekitarnya |
| G5 yatim/spam | bunyi SFX tanpa event; bunyi kedua per event; kepadatan per segmen | yatim ≤ 5 %, lapis berlebih 0, batas §2 | hapus bunyi yatim atau tambah event-nya di timeline |
| G6 ducking | di pita 300–2500 Hz (pita duck): duck > 3 dB vs kata aktif; musik pulih di tiap jeda ≥ 300 ms | duck ≤ kata aktif + 10 poin; pulih ≥ 4 dB dalam 400 ms | release ≤ 250 ms; stop-down yang disengaja dicatat sebagai keputusan |
| G7 sub & badan | 20–60 / 60–150 Hz relatif total | total & jeda ≥ ref − 3 dB, saat kata ≤ ref + 2 dB | cabut low-shelf/HPF global |
| G8 stereo | side − mid mix dan non-vokal | mix ≥ −16 dB, non-vokal ≥ −12 dB | pan SFX, lebarkan musik |
| G9 bed:VO | non-vokal − VO saat bicara | ref ± 4 dB | naikkan/turunkan bed |
| G10 busur BGM | kontur energi BGM (median per bar 2,5 dtk, rata-rata makro 8 dtk) dibandingkan dengan kontur ref yang dilengkungkan ke engsel; porsi gerak makro; rentang makro p90−p10; build ke engsel. Novelty spektral di batas babak/engsel dicetak sebagai angka saja | korelasi bentuk, porsi makro, rentang, dan build ≥ nilai terendah di antara ref utama dan ref segenre (Dgq7 + rel/edl/alb: ≥ 0,25 / ≥ 0,47 / ≥ 3,7 dB / ≥ 2,2 dB) | susun lagu/lapisan yang memuncak di engsel lalu mereda; kurangi lompatan level per blok |

Batas yang tidak bisa dibaca dari stem, yaitu 2 bunyi/100 ms, berkas sama dalam 1 dtk, dan whoosh per detik, ditegakkan oleh `turunkan_cue.py`. Ambang "event tampak di render" di G1 masih kalibrasi implementer dan menunggu keputusan.

Hasil pada R13 (diuji ulang oleh `../scripts/tests/test_audio_v3.py` kelas `NegatifR13`): di luar target di G1, G2, G3, G5, G6, G7, G8, dan G9; G4 dalam target. G4 terbukti bisa di luar target pada kasus sintetis cut tanpa hit di atas bed padat (`../scripts/tests/test_audio_temuan_a.py` kelas `F004G4Negatif`).

G10 versi I1 (build antar-bar + novelty kroma di atas p80 lagu itu sendiri) menyatakan R13 dalam target, padahal BGM R13 datar. Versi I8 mengukurnya di luar target (diuji ulang oleh `../scripts/tests/test_audio_v3b.py` kelas `G10Busur`):
- korelasi bentuk +0,00, target ≥ 0,25;
- porsi gerak makro 0,28, target ≥ 0,47. Naik-turunnya berupa lompatan level per blok, bukan busur.

Ref Dgq7 terhadap dirinya sendiri dalam target (tes yang sama).

## 5. Alat lama yang tidak dipakai lagi sebagai penentu serah (deprecated)

Berkasnya dibiarkan; angkanya jangan dipakai untuk menyatakan audio siap.
- `../scripts/audio/audio_phone.py --gate`: audibilitas SFX tidak masuk syarat lulus dan diukur di awal file; R11 "lulus" dengan 113/205 SFX (E §5). Diganti G2/G3.
- `../scripts/audio/mix_check.py`: whoosh vs puncak VO global, buta pita/sub/stereo, melonggar ke −18 dB bila ada `peta_beat.json`. Diganti G3, G6–G9.
- `../scripts/gate/sfx_density.py`: selalu keluar 0. Diganti G5 + `turunkan_cue.py`.
- `../scripts/audio/sync_cues.py`, `../scripts/audio/visual_coverage.py`: FPS 30 di-hardcode. Diganti G1/G2 + events.json.

Tidak ada berkas (peta beat, catatan proyek) yang boleh melonggarkan target `../spec/sfx-kelas.json`; pengecualian dicatat sebagai keputusan editor/pemilik.
