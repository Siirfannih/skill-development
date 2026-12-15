# Asal-usul aturan · file tingkat repo

Bukan instruksi. Jangan dibuka saat mengerjakan tugas: aturan yang berlaku ada di file yang disebut, dan bunyinya sudah lengkap tanpa file ini.

Dibuka hanya saat mengubah skill, menilai cakupan sebuah aturan, atau memeriksa syarat masuk Lantai (muncul di dua video berbeda). Aturan baru atau yang diubah dicatat di sini, di bawah nama filenya: jangkar aturan (nomor butir atau kata pembuka), siapa yang meminta dan kapan, serta kejadian yang melahirkannya.

## `AGENTS.md`

| Aturan | Asal-usul |
|---|---|
| §Awal sesi (wajib, sebelum bekerja) · "Jalankan ./tools/doctor.sh (hanya mengecek). Bila GAGAL,…" | Irfan 8, 16 Nov |
| butir 1 | Irfan 15 Nov · gagal: "tanpa serif" 4 Nov, caption 9 Nov |
| butir 2 | Irfan 4 Nov · Irfan oke 4 Nov, dari ref X · gagal: proyek vN |
| §Menyimpan kemajuan · "Mesin atau akun baru wajib lolos…" | gagal: PC server 8 Nov, akun claude2 tanpa skill video |
| Akhir sesi butir 2 | Bunyi lama: "Setiap aturan baru diakhiri tanda sumber singkat: (Irfan 4 Nov), (Irfan oke 4 Nov, dari ref X), atau (gagal: proyek vN)". Diganti atas keputusan Irfan 18 Nov: file yang dibaca pertama oleh model berisi instruksi kerja, bukan riwayat; 325 tanda sumber dipindah ke SUMBER.md |
| Menyimpan kemajuan · "commit dan push" | Bunyi lama memuat izin satu sesi: "Irfan mengizinkan kemajuan dalam tugas ini diperbarui ke GitHub" (sesi scriptwriter, 27 Okt) |
- Invarian/§Cara membaca · urutan otoritas kanonik brief → proyek → merek → Lantai/Kelas H → kartu → guide (Lantai di atas kartu); muat cookbook per kartu lewat pilih_kartu.py; rute tugas video lewat MOTION-CORE; PENDING > 7 hari ke PENDING-ARSIP.md: Irfan 25 Nov 2026 (audit skill-development, D-audit). Gagal: 5 file bertentangan soal otoritas; rute video memuat ±19.300 tok sebelum kerja pertama

## `README.md`

| Aturan | Asal-usul |
|---|---|
| §Skill Development · "Pasang di setiap mesin kerja: Mac…" | gagal: PC server 7–8 Nov akun claude2 tanpa skill video; Codex Mac 16 Nov memakai salinan beku 27 Okt · Irfan 8, 16 Nov |

## `tools/peta.py`

| Aturan | Asal-usul |
|---|---|
| """"Tulis PETA.md: peta repo supaya model…" | Irfan 16 Nov |
- argparse `--check`/`--help`; rujukan §Alur setiap video: Irfan 25 Nov 2026 (audit skill-development, D-audit). Gagal: `--help` langsung menulis ulang PETA.md

## `tools/sync.sh`

| Aturan | Asal-usul |
|---|---|
| "merujuk repo ini untuk tugas video/konten/skill…" | Irfan 8 Nov |
| komentar pembuka | Salinan lama membeku: Mac masih 27 Okt, PC server tidak punya sama sekali; gagal: V5 8 Nov |

## `content-ops/README.md`

| Aturan | Asal-usul |
|---|---|
| pembuka | Dibuat 27 Okt 2026 dari arahan Irfan |

## `scriptwriter/README.md`

| Aturan | Asal-usul |
|---|---|
| §1 Mandat Irfan | Mandat diberikan 27 Oktober 2026 |

## `AGENTS.md` · Cara membaca butir 2 dan 6, Akhir sesi butir 1

| Aturan | Asal-usul |
|---|---|
| empat lapis (brief → proyek ini → kartu → pelajaran global); koreksi bawaan di proyek | Irfan 18 Nov: "aturan global adalah pembelajaran… bukan aturan kaku… Aturan perproject adalah aturan situasional" |
| Awal sesi butir 2 · cek profil merek; Cara membaca butir 2 · lapis profil merek | Irfan 18 Nov: brand guideline + editing guideline di awal, preview di percakapan sebelum produksi, masukan hanya setelah render 1, dua render; repo = perpustakaan cara kerja, data user disimpan di folder yang user pilih |
| Cara membaca butir 1 dan 4 · bacaan awal kecil, bacaan per langkah TAHAP.md | Irfan 18 Nov: evaluasi token sesi skill-dev-journey (Editor dipakai ulang lintas ronde sampai 968 ribu token, Sutradara 678 ribu, 82 gambar menumpuk, bacaan awal 168 ribu di giliran 17) dan model sering melewatkan tahap |

## `claude/motion-graphic/cookbook/` (README §1–3, KARTU-TEMPLATE, NASKAH-TEMPLATE, INDEX/POLA/SFX) · `motion-graphic/SKILL.md` §Mulai di sini · rute video di `AGENTS.md` dan `tools/peta.py`

| Aturan | Asal-usul |
|---|---|
| cookbook = lapisan penaik mutu; konsep user dulu; mekanik dipindah, gaya tidak; draf user = mode audit | Irfan 21 Nov: prinsip open-source "Quality Adjustment Layer (Bukan Pembajak Konsep)" |
| alur dua langkah (racik pola lewat narrative trigger + persetujuan, lalu Remotion dari nol); INDEX bertingkat; format Pattern Card + Remix; kategori 01–06 | Irfan 21 Nov: restrukturisasi repo jadi Reference Cookbook & Motion Design Brainstorming Library |
| 1 kartu pengikat + 1–3 kartu mekanik; 1 kartu per video dengan pola di dalam; pola naskah di `06-script-and-story` | jawaban Irfan 21 Nov atas tiga pertanyaan awal sesi restrukturisasi |
| rute video mulai dari gerbang `irfan-creative-workflow` (bedah bahan user → naskah → storyboard → persetujuan) sebelum skill teknis | Irfan 21 Nov: sesi Newediting yang memuat skill gerbang lebih dulu membuat kesalahan minim dibanding sesi yang langsung memuat skill teknis |

## `SARINGAN.md` · `AGENTS.md` (Cara membaca butir 6; Akhir sesi butir 1 dan 6)
- Irfan 22 Nov 2026, penutupan kegagalan_eps01: catatan khas proyek di skill membuat overfitting dan beban konteks, aturan terlalu umum tidak bisa dijalankan; tiap kesalahan disaring menjadi hukum mekanis + pemicu sebelum masuk repo; diminta deep research ke sumber tepercaya. Dasar riset: `archive/riwayat/reports/Pelajaran agen tanpa overfitting.md` (Anthropic context engineering, skill authoring, Claude Code memory, evals; ACE, ExpeL, Dynamic Cheatsheet, AWM, Context Rot; Husain/Shankar, Google SRE).

## `claude/motion-graphic/MOTION-CORE.md` · blok Invarian Anti-Sok-Tahu (`AGENTS.md`, `MOTION-CORE.md`)

| Aturan | Asal-usul |
|---|---|
| Pintu produksi tipis (MOTION-CORE lalu folder proyek); PETA, RETRO, SUMBER, dan INDEX utuh tidak dimuat di awal sesi | Misi sprint malam Irfan 23 Nov 2026 (branch `feat/core-gates-format-locks`), untuk diaudit Auditor Eksternal 24 Nov 2026 |
| §4 Larangan keras · "Dilarang melewati render.sh final" | gagal: behindwork-batch-1 ep01–05, 23 Nov 2026: gerbang `render.sh final` lengkap tidak dijalankan karena tenggat (`projects/behindwork-batch-1/STATUS.md`) |
| `formats/` (Format Bible `story-doc-16x9`, `journey-talkinghead`) dan file `projects/<proyek>/FORMAT` dihapus; tidak ada template gaya tetap | Koreksi bedah branch, Irfan 23 Nov 2026: `formats/` bertentangan dengan `cookbook/README.md` §1 (konsep user + mekanik cookbook = output baru) dan `SARINGAN.md` (anti-overfitting; selera tinggal di `projects/<proyek>/`, hanya Kelas H dan P yang naik ke skill). Isi kedua format adalah kodifikasi satu proyek masing-masing (`projects/behindwork-batch-1/` D-24..D-32; `projects/kegagalan-eps01/DECISIONS.md` K-01..K-21) dan tetap tinggal di proyeknya |
| Lima Invarian Anti-Sok-Tahu di byte 0 `AGENTS.md` dan `MOTION-CORE.md` | Koreksi bedah branch, Irfan 23 Nov 2026 (bunyi kelima butir dari Irfan) |
| §1 alur: gerbang 1–3 → Langkah 1 cookbook lewat `pilih_kartu.py` (2–4 kartu + tabel racikan & remix per beat) → Langkah 2 Remotion dari nol + `render.sh final` / `gerbang_produksi.sh`; rute `SKILL.md` dan `cookbook/README.md` §2 butir 3 mengikuti | Koreksi bedah branch, Irfan 23 Nov 2026: pintu produksi tetap ramping tetapi alur mekanikal dua langkah dipertahankan |
| `scripts/cookbook/pilih_kartu.py` (`--cari`, `--kategori`, `--bergerak`, `--limit`; keluaran ID, nama, status, path, keyframes) | Koreksi bedah branch, Irfan 23 Nov 2026: `cookbook/INDEX.md` tidak perlu dibaca utuh di awal sesi; cukup dipanggil per fungsi cerita tiap beat |

## `claude/motion-graphic/scripts/gate/cek_komposisi.py`, `scripts/juri/gerbang_produksi.sh`, `scripts/juri/render.sh`

| Aturan | Asal-usul |
|---|---|
| Gerbang komposisi umum (WAJAH, INSET, TEPI, ASET memblokir) | Promosi dari `projects/behindwork-batch-1/remotion/bangun/cek_komposisi.py` (D-24..D-28, D-31, D-32), misi sprint Irfan 23 Nov 2026 |
| Tanda JEDA, KARTU, PITA, LOGO | 4 cacat teramati di `Behindwork_EP01_JensenHuang_EN_r3.mp4` (pita subtitle di semua frame; jeda gelap di 0:06, 0:18, 0:46; teks di atas logo papan nama 0:44; kartu putih polos berderet), audit visual 23 Nov 2026. Dijalankan pada data r2 `ep01.json`: JEDA menandai 6,74 dtk (0,38), 18,41 dtk (0,71), 52,58 dtk (0,34) |
| Gerbang produksi di `render.sh final` (komposisi, potong SFX, speaker HP), bersyarat pada adanya file | Misi sprint Irfan 23 Nov 2026: proyek lama tidak pecah, tetapi file yang ada dan gagal menolak render |
| Gerbang dilepas dari `projects/<proyek>/FORMAT` dan slug format; WAJAH, INSET, TEPI, ASET tetap bawaan; mode ketat jadi pilihan proyek (flag `--ketat`, file `qc/ketat` kosong = semua tanda, berisi nama tanda = tanda itu saja); `--blok` menolak nama tanda tak dikenal | Koreksi bedah branch, Irfan 23 Nov 2026: gerbang Kelas H netral gaya aktif bawaan, `--ketat` opt-in dan tidak terikat template gaya. Daftar tanda di `qc/ketat` adalah tambahan pelaksana (Claude) supaya proyek bisa memilih sebagian tanda, mis. tanpa PITA untuk video bersubtitle terjemahan |

## `claude/motion-graphic/scripts/audio/audio_phone.py`, `sfx_comfort.py`, `sfx_potong.py`

| Aturan | Asal-usul |
|---|---|
| `--gate` (harsh > 0 atau median VO clarity < 8 dB = keluar 1), `--min-comfort`, `--laporan` | Misi sprint Irfan 23 Nov 2026; ambang 8 dB dari laporan "windows < 8 dB" yang sudah ada di skrip; gerbang potong dari kegagalan-eps01 K-19 |

## `claude/motion-graphic/references/build.md`, `claude/motion-graphic/references/orkestrasi.md`, `claude/irfan-creative-workflow/SKILL.md`, `tools/peta.py`

| Aturan | Asal-usul |
|---|---|
| build.md "Jalur utama: Remotion, dan rakit lego"; sisa rujukan AE sebagai pilihan setara dihapus | Temuan audit W4/W6 ("Default: After Effects"). Di basis `424f2313` kalimat itu sudah tidak ada; yang dibersihkan dua sisa ("plate yang sulit dibuat di AE", "atau AE bila diminta") |
| orkestrasi.md tanpa "tidak membuka gambarnya"; rujukan `storyboard.md §16.3` | Temuan audit W6. Di basis `424f2313` keduanya sudah benar (orkestrasi §0 "bukan dengan tidak melihat"; workflow merujuk `storyboard.md` §5); ditambah tes regresi `scripts/tests/test_audit_dokumen.py` |
| `tools/peta.py` `jaga_rute()`: baris Fase 3 wajib memuat guide teks, visual, gerak | Temuan audit W6: baris Fase 3 PETA kehilangan `guide/visual/GUIDE.md` saat regenerasi |

## `tools/sync_lantai.py`

- dari salin penuh Lantai ke SKILL.md menjadi cek bahwa tiap ID LANTAI muncul di tabel ringkas: Irfan 25 Nov 2026 (audit skill-development, D-audit). Gagal: salinan Lantai = 64,7 % badan SKILL.md (±5.100 tok)

## `ENGINEERING-STACK.md`

- tumpukan skill engineering terkurasi + tools/engineering-stack.sh: Irfan 25 Nov 2026 (minta pasang superpowers, claude-plugins-official, agentskills, skill-validator, trailofbits, wshobson, vercel-labs, mattpocock, remotion-dev, tstack). pr-review-toolkit tidak dipasang: 2.035 tok/sesi, tumpang-tindih

## `AGENTS.md` invarian 4 · LANTAI.md pembuka · MOTION-CORE.md invarian 4

- Aturan = praktik terbaik, penyesuaian kondisi video/suara/frame menang, gerbang boleh tidak dijalankan dengan satu baris alasan: Irfan 25 Nov 2026 (memilih "penuh fleksibel" setelah K-05/K-07 test Soalnya Gini menunjukkan aturan mutlak membuat jalan buntu). Bunyi lama invarian 4: "Gerbang mekanis Kelas H tidak dilewati atau diedit selama sesi produksi video".
- Pengecualian, ditambahkan tanpa menghapus butir di atas: lima cek teknis gerbang final (`claude/motion-graphic/scripts/lego/compose.py --gerbang` = `gerbang.py`: frame seragam, kartu vs wajah + kamera diam, lapisan tampil sesuai rencana, musik PAKAI, celah SFX) tidak bisa dilewati, tanpa KETAT, parameter dari blok `gerbang` REF-SPEC; penilaian selera tetap fleksibel. Irfan 5 Des 2026 (Tier 2, Fix 2 audit case01 `siirfan_claude_edit_v3_final.mp4`: 8/8 kelas kegagalan berulang punya aturan prosa, 0/8 punya cek yang menolak di jalur final). Juga `AGENTS.md` invarian 5, `claude/motion-graphic/SKILL.md` Hukum besi + baris "Koreksi teknis baru dianggap dipelajari bila menjadi cek di gerbang final", `scripts/juri/render.sh` (frame_audit tidak lagi wajib; base_pts/cek_master pindah ke gerbang final).
- 6 Des 2026, Irfan (Tahap 2 audit case01; Fix 1–3 disetujui, push ke `main` diizinkan): skill memuat **metode, bukan angka referensi** ("yang dituliskan adalah bagaimana caranya kita menentukan angka ini dan bagaimana cara menggunakannya"; "masalahnya bukan apakah icon … bergerak atau enggak, tapi … kapan"). Cek 4 versi profil musik (`0d5e371e`) diganti peta beat 4a–4d (`peta_beat.json`; `references/peta-beat.md`, `references/audio.md` §14.2) + cek 6 isi kotak; batas ditulis sesi di peta, gerbang tanpa angka kiblat. `ISI_MIN` cek 6 = 1,2 %, dikalibrasi 6 Des: jendela Finder kosong case01 0,8–1,1 %, kartu UI minimal yang diterima (journey r7 `D_RELAY`) terendah 1,5 %. Vonis `PUTUSAN: LULUS` milik pembuat dicabut dari `render.sh`; `mix_check.py` musik hanya informasi bila proyek punya peta. Riwayat ukur v2 yang dulu membuka `audio.md` §14.6–14.10: v2 sub 5,8 % / low-mid 67,9 % / 100 penurunan mendadak; Krea 2 55,4 / 33,6 / 3 dan Renaissance 39,3 / 35,2 / 17 (keduanya tanpa VO); rujukan `experimental/dual-agent-sound/examples/pengganti-kita-sendiri/v13/`.
- 6 Des 2026, Irfan (koreksi sesudah uji edit ulang siirfan): "yang opsional tuh adalah skrip aturan … soal workflow kerja itu kita emang selalu pakai". Penilai frame (gaya + gerak) dan penilai audio (SFX terdengar, BGM) wajib di setiap video; skrip cek, termasuk gerbang final, opsional sebagai indera (`KETAT=1` bila proyek memilih menolak). Membalik Fix 2 (5 Des) dan baris "opsional sejak 5 Des" dari Tahap 2. BGM korporat dan lo-fi dilarang di semua video. Bukti: `Audit-lab/reports/EVAL_EDIT_ULANG_STATIS.md`.

## `AGENTS.md` §Cara membaca butir 2(a) · `claude/motion-graphic/LANTAI.md` E24 tick

- Permintaan eksplisit user selalu menang atas aturan repo, jangan menolak dengan alasan aturan; tick per-word = default yang bisa diganti user/konteks: Irfan 25 Nov 2026 ("user always win", khawatir model menolak permintaan user karena aturan repo).

## `claude/motion-graphic/references/tema/` (dulu `claude/motion-theme-director/`)

- Skill tema hasil reverse-engineering 80+ kartu (F1–F5 sesi Gemini, F6–F7 Claude; jejak di `archive/riwayat/research_notes/reverse-engineering-kartu-20261125/`). Dipindah dari `experimental/` ke `claude/` atas keputusan Irfan 25 Nov 2026 ("itu skill pentingnya"), mendahului hasil uji A/B buta.

## `claude/motion-graphic/references/bedah-referensi.md` (dulu `claude/motion-theme-director/BEDAH-REFERENSI.md`) · SKILL.md §1 butir 0 · `irfan-creative-workflow` tahap Brief

- SOP Bedah Referensi 5 Lapis (Phase 0) dari Irfan 26 Nov 2026, setelah storyboard Behindwork v4 menyalin kulit referensi (bola biru, blob gradien, garis acak) karena bedah hanya mencatat "apa terlihat". Contoh nama file referensi diganti deskripsi umum.
- 4 uji biner penutup (hapus objek, clip-art, fokus tunggal, kontinuitas): Irfan 26 Nov 2026.

## `claude/motion-graphic/MOTION-CORE.md` §1 · `SKILL.md` alur butir 1

- Rujukan wajib ke `motion-theme-director` (Phase 0 bila ada referensi, tema, 4 uji biner) dari pintu `motion-graphic`: Irfan 26 Nov 2026 (opsi A), setelah sesi uji v5 memanggil motion-graphic saja sehingga Phase 0 tidak terpicu.

## `claude/motion-graphic/references/audio-editor.md` §2/§2b · `buku-editor.md` · `teks.md` §8b · `audio-workflow.md` · `spec/sfx-kelas.json` · `scripts/audio/mix_cues.py` · `scripts/gerbang/gerak_sfx.py`, `sambung_sfx.py` · `adaptor/hyperframes/events_klip.py`

- Review R14 Tuntunly, Irfan 10 Des 2026 (keluhan + arahan 12:20 dan 12:26): gerak di klip pra-render 39–41, 47–52, 70–77 dtk tanpa SFX; kepadatan dijadikan informasi, bukan batas ("one frame, one shot"); SFX bersambung (ekor ease-out ±10–30 ms sesudah onset berikutnya, kepala ease-in ±5–20 ms, ≤ 5 ms untuk hit/klik; pita sama lebih cepat); hierarki aksen ≤ VO / pengiring −3…−8 dB, level berselang; SFX suara asli (tanpa pitch/EQ), BGM tanpa carve per kata; VO denoise ringan, boom 120–300 Hz terukur, kompresi ringan; goresan hanya untuk teks yang ditulis; teks melayang per huruf (stagger 0,02–0,035 dtk), tulis tangan ±0,04–0,07 dtk/huruf; ditulis sebagai prinsip editor, bukan aturan tetap (KEPUTUSAN #9). Usulan KEPUTUSAN #23–#27 menunggu supervisor.
- Angka referensi (editlobby, siirfannih Dgq7, demucs htdemucs) diukur pada review R14 10 Des 2026; bentuk fade = asumsi.

## `claude/motion-graphic/references/kamera.md` §1 · `buku-editor.md` §5 · `pustaka/preset/ui-kartu-25d.json` catatan

- "Yang bergerak adalah kamera, bukan permukaannya": Irfan 10 Des 2026 13:22, dari pembuka R15 Tuntunly 3,84–5,6 dtk (timeline CapCut dimiringkan dengan trek terangkat; diminta cukup geser + zoom, UI datar). Ditulis sebagai prinsip, bukan penolak.

## `claude/motion-graphic/references/teks.md` Posisi · `buku-editor.md` §3

- "Tulisan tangan/teks aksen hanya dipakai bila ada tempat" (`teks.md` Posisi, `buku-editor.md` §3 butir 2): Irfan 10 Des 2026 13:28, dari hook pembuka R15 Tuntunly 4–5,8 dtk yang menimpa UI/timeline CapCut. Prinsip, tanpa alat baru (tween_tabrakan.py lama dibuang karena lolos palsu).

## `katalog_sfx.py` pustaka kurasi (dulu `pustaka_sfx.py`) + asal/olahan/gaya · `turunkan_cue.py` olahan/larangan/--gaya · `guide/sfx/FAMILI.json` gaya + larangan · `guide/sfx/pustaka.md5.json` · `scripts/gerbang/gerak_sfx.py` onset per objek · `events_klip.py --beruntun` · `scripts/gerbang/frame_statis.py` bagian jeda mati (dulu `jeda_mati.py`) · `scripts/baseline_lock.py approve-berkas` · `references/audio-editor.md` §2c · `kamera.md` §1 jeda baca · `revisi-orkestrasi.md` Kunci antar-iterasi

- Review R15 Tuntunly, Irfan 10 Des 2026 14:37 (dirangkum Gemini; dipakai maksudnya, bukan usulan "maks 1 bunyi"): dead hold kamera pembuka 0–2,5 dtk; whoosh kasar/nging/riser tinggi; grid produksi 38–41 dtk tanpa pop beruntun; dinding fisheye 69–76 dtk berulang; BGM bervokal dan teks 01:30 regresi antar-iterasi; pertanyaan "kenapa aset melenceng dari pustaka".
- Akar dari LAPORAN-R15 §9 dan data qc R15 (dibaca, tidak diubah): 84/163 cue memakai potongan `c-pb-ev-*.wav`; 0/72 berkas katalog ber-md5 pustaka; pustaka SFXIrfan diunggah Irfan ke repo `Asset/musik` 10 Des 2026 14:52 (commit 5dfc9022), arahan koordinator: bawaan pustaka = repo, Kenyset/Epidemic lewat env, nama folder tetap.
- Angka titik awal (gaya, onset rapat 30/dtk, jeda mati diam < 1 level, besar 10, gerak 3) dikalibrasi pada R15 10 Des 2026; ASUMSI satu proyek.

## `references/visual-motion.md` §1b-1c · `bedah-referensi.md` "Menonton sebagai orkestrator" + REF-SPEC §5a · `teks.md` Posisi/Ukuran (world-locked + parallax, coretan menempel subjek, skala ikut tekanan) · `kamera.md` §1 kamera searah aksi + §2b lensa fisheye · `buku-editor.md` §6 motif + §8 rasa keseluruhan · `revisi-orkestrasi.md` §3 brief rasa keseluruhan + struktur warisan · `audio-editor.md` riser butuh bangunan dan pukulan · `SKILL.md` tabel transisi per kalimat · cookbook 63, M01, 25 · preset `transisi-flash`/`whip`/`zoom-through`/`scene-chain` `kapan`

- Review R16 Tuntunly, Irfan 10 Des 2026 17:31–17:39 lewat supervisor: video monoton (38 transisi = 23 geser kamera + 12 cut), tanpa kedalaman lapisan, adegan diam, riser yatim 6,13→9,0; analisis editorial = menonton dan menurunkan kenapa + mekanisme, bukan angka; koreksi 17:39: tidak ada script/indera baru, perbaikan di dokumen alur dan kartu/preset yang ada.
- Taste kiblat dari bedah tonton supervisor atas siirfannih Dgq7 (`audit-claude-2026-12-10/BEDAH-REF-Dgq7-TASTE.md`, bagian "Bedah referensi" dan "Terjemahan ke Tuntunly"): tiga sumber motif transisi, fisheye identitas lensa, skala/jenis huruf, teks world-locked, coretan, motif penjahit, aksi di bingkai.
- Akar kesalahan (evaluasi supervisor): brief orkestrator menambal keluhan satu per satu; komposisi R13 satu panggung kamera virtual diwarisi; alur tanpa langkah memilih transisi per kalimat.

## `buku-editor.md` §0 taste dulu (struktur pengamatan, orkestrator vs pekerja, penyebab monoton) · `visual-motion.md` §1b kolom motif/fungsi/mekanisme + §1d logika efek · `revisi-orkestrasi.md` §4 format brief · `bedah-referensi.md` REF-SPEC §5a blok per momen · `kamera.md` §2b · `teks.md` · `audio-editor.md` §2 (#32, #34) · `SKILL.md` · konsolidasi `frame_statis.py` + `katalog_sfx.py`

- Prinsip editor Irfan 10 Des 2026 17:50 (`audit-claude-2026-12-10/PRINSIP-EDITOR-IRFAN-1750.md`): transisi selalu bermotif, kamera searah aksi; logika efek fungsi → kenapa cocok → mekanisme; teks besar-kecil ikut tekanan dan nada, di belakang subjek, mengambil bentuk ruang; tulisan menempel dunia + parallax, coretan mengikuti subjek, motif penjahit; penyebab monoton (brief tambal-keluhan, satu panggung/lapisan, bias angka); taste dulu baru kode, orkestrator menonton dan menurunkan ke pekerja.
- Masuk sebagai cara pandang dan struktur output, bukan ambang (KEPUTUSAN #28). Struktur empat langkah (apa yang terjadi → fungsi → kenapa cocok di video ini → mekanisme) diturunkan dari contoh fisheye Dgq7 di prinsip itu dan dari format TRANSISI.md R17 (PC, dibaca saja).
- Audit konsistensi finishing 10 Des 2026: label "usulan" KEPUTUSAN #23-#26 diganti status berlaku; "SFX tidak melampaui VO" diselaraskan dengan #34 (penonjol boleh setara/sesaat di atas VO); EQ dip BGM 1-3 kHz #32 dicatat di audio-editor; teks "per kata" di SKILL fase 3 diselaraskan dengan #25 (per huruf); `sfx_density.py` (catatan informasi, keluar 0) tidak lagi ditulis sebagai gerbang PASS di kartu cookbook.
- Konsolidasi script KEPUTUSAN #35 (rekomendasi agen sebelumnya, tidak ditolak owner): `jeda_mati.py` dilebur ke `frame_statis.py` sebagai bagian laporan; `pustaka_sfx.py` dilebur ke `katalog_sfx.py` (`--status-pustaka`, `--asal`, `--tulis-manifest`).

## `scripts/ops/brief_pekerja.py` · `scripts/gerbang/lembar_tonton.py` · `halo_teks.py` · `sorot_tambat.py` · `rantai_tambal.py` · `adaptor/hyperframes/lint/sorot_koordinat.py` · `serah_gate.py` (c)-(f) · `revisi-orkestrasi.md` §1-§3 · `delivery-gate.md` §1, §3

- Analisis siklus revisi Tuntunly "3 bulan" (22 putaran), 11 Des 2026: `~/work/tuntunly-r14/_r22/ANALISIS-SIKLUS-REVISI.md` (bagian "Koreksi 13:55"). Prosedur sudah ada di skill (kunci taste, tonton penuh, penonton steril, NEGATIF #6) tetapi (A) dilewati: brief R21/R22 ditulis bebas tanpa memuat SKILL/buku-editor/NEGATIF; proyek warisan R14 tanpa DECISIONS/taste; dan (B) celah: tonton diserahkan ke pembangun, penonton revisi hanya 3-5 still + 15 dtk, "tonton penuh" tanpa definisi (pekerja R22 2 fps di 480 px), plat/halo dan sorot lepas tanpa alat, tanpa batas rantai tambalan.
- Bukti: R22 K29 plat gelap di belakang 9 cue subtitle (`patch_r22.py` V4, `PLAT_G`) menaikkan meteran keterbacaan (24 -> 17 titik) dan gerbang DITERIMA; K30 sorot kuning-hijau `#r19-hm-ring` berkoordinat tetap memotong kartu "Explainer" di 94,6 dtk R21 dan R22; rantai patch_r21 -> r21b -> r21c -> r22 di atas basis R20.
- Brief PR "satu putaran" (`~/work/BRIEF-PR-SATU-PUTARAN.md`): masukan sebagai cara pandang editor + contoh; serah_gate tetap satu-satunya pemblokir dan hanya memblokir bukti kerja indera yang kurang/palsu; detektor baru = meteran. Baris "kotak atau scrim di belakang teks (alasan: kontras < 4,5:1)" di delivery-gate §3 diselaraskan dengan NEGATIF #6 karena itulah alasan yang meloloskan plat R22.
- Kalibrasi meteran (angka di docstring alat): pindai penuh R21/R22 4 fps; fixture crop di `scripts/tests/fixtures/satu_putaran/`.
- Contoh yang dipindah dari `revisi-orkestrasi.md` §3 (ruang dipakai butir rantai tambalan): R14 Tuntunly, K01 dibereskan di 36,2 dtk, dua flash sekelas di 13,1 dan 69,5 dtk tertinggal karena G12 hanya menguji timestamp.

## `GEMINI.md`, `CLAUDE.md` (catatan untuk Claude), `gemini/editor-gemini/SKILL.md`, `tools/sync.sh --gemini`

| Aturan | Asal-usul |
|---|---|
| Seluruh isi | Irfan 13 Des 2026: lapisan adaptor per model di atas inti netral. Dasar: audit bias model 13 Des (`KhususAudit-Skilldevelopment/audit-bias-model-2026-12-13/`) dan audit Gemini × PR21 12 Des |
| GEMINI.md langkah 1 (cek `main`) | Tiga harness di satu Mac membaca tiga versi skill (Claude live-main tertinggal 27 commit, Codex cabang lain, Gemini tanpa motion-graphic; klon KhususAG di cabang PR21) |
| GEMINI.md langkah 5, editor-gemini §C (field status, `DONE` hanya dengan `SERAH: DITERIMA`) | Sesi Antigravity 149c884a (11 Des, Gemini 4 Hydrogen high/xhigh): "seluruh temuan sudah diperbaiki" setelah remux `-c:v copy`; `serah_gate`/`roughcut`/`g12` tidak pernah dijalankan, meteran 45+ kali |
| GEMINI.md batas "jangan ubah/impor gerbang" | `build_audio_v4.py` mengimpor `env_db` dari penilai `g01_g10_audio`, penilai disunting 9 kali |
| GEMINI.md batas "tidak commit ke repo skill" | Aturan "overlap 10f / WhipOut" karangan sendiri masuk PR #21 sebelum QC V4.3 keluar |
| GEMINI.md langkah 3, editor-gemini §F (path komponen) | `TransisiV4.tsx` ditulis ulang padahal `SceneChain.tsx` ada; Gemini memakai ulang hanya yang path-nya terlihat |
| GEMINI.md langkah 4, editor-gemini §A (dengar/lihat sendiri, strip 6 fps) | 107 berkas biner dibuka di sesi 11 Des, semuanya gambar, 0 audio/video; video Gemini dibaca 1 fps bawaan (dok. Gemini API) |
| editor-gemini §0 (head Neon, worker Hydrogen) | Irfan 13 Des; pola resmi orchestrator Antigravity (Neon planner/verifier, Hydrogen executor) |
| editor-gemini §D (`Klaim ditarik`) | Koreksi Irfan dijawab rencana baru tanpa menarik klaim lama (sesi 11 Des) |
| editor-gemini §E, GEMINI.md batas kompaksi | 3 kompaksi di sesi 11 Des; klaim audio yang tak pernah didengar menjadi "Key Finding" di ringkasan |
| CLAUDE.md "Meters are aids" | BGM ditekan ke −35,7 LUFS demi syarat "≥16 dB" karangan; plat subtitle demi meteran kontras (Tuntunly R22) |
| CLAUDE.md "rebuild, not patch" | R22 = R20 + 5 lapis tambalan, 14 skrip `patch_*.py` |
| CLAUDE.md "sensing tools" | "tidak bisa mendengar" padahal earshot terpasang; `audio_phone` LULUS walau 92/205 SFX tak terdengar |
| GEMINI.md langkah 1 (`SKILL_SYNC`, BLOCKED hanya untuk build/render) | Uji A/B 14 Des (v4_final, B1/B2): repo tertinggal 1 commit membuat sesi tinjau berhenti BLOCKED padahal videonya sudah diperiksa |
| GEMINI.md langkah 5, editor-gemini §C (`--buat`, isi `ISI:`, `SERAH` bukan vonis video) | Uji A/B 14 Des: `serah_gate` selalu DITOLAK karena `qc/bukti-indera.json` tidak ada; adaptor tidak menyebut cara membuatnya |
| editor-gemini §A.4 (perintah cek `PERSEPSI_OK`, satu format kunci) | Uji A/B 14 Des: B1 menulis `persepsi-gemini.json` dengan kunci salah; GEMINI.md langkah 4 dan §A.4 memberi format berbeda |
| editor-gemini §A.4 (`detik` ucapan dari transkrip per kata; klaim `beku` wajib angka frame_statis) | Uji A/B 14 Des: B2 menaruh salah ucap 4,5 dtk meleset dari whisper; B1 menyebut layar beku 16 dtk di 5:03 padahal pose berubah |
| editor-gemini §B.4, field `MODEL` head + worker | Uji A/B 14 Des: sesi headless tidak bisa membuka percakapan penonton; B2 hanya mencatat Neon |
