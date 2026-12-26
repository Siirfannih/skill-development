# PETA repo skill-development

Dibuat oleh `tools/peta.py` dari isi file; jangan diedit tangan (ubah RUTE di skrip itu). Tujuannya: model membuka hanya file yang dibutuhkan pekerjaan. Bila file berubah, jalankan `python3 tools/peta.py`; `tools/doctor.sh` menandai peta yang basi.

## Cara membaca (ringkas; pintunya `AGENTS.md`)

- Urutan otoritas: kalimat di `AGENTS.md` (kata Irfan → NEGATIF [mutlak] → `DECISIONS.md` & `taste/<slug>/index.html` → `claude/motion-graphic/references/kontrak-wajib.md`).
- Satu skill end-to-end video: panggil `claude/motion-graphic/SKILL.md` (alur editor 5 fase: rough cut oleh skrip, fast edit, full edit, evaluasi, review pemilik).
- Worker memakai paket focused-v2 dan sumber terkait. Buka bagian yang diperlukan saat ada keputusan yang belum jelas.

## Rute: pekerjaan → buka ini (urut, berhenti bila cukup)

| Pekerjaan | Buka | Jangan buka |
|---|---|---|
| Sesi produksi video (end-to-end) | `claude/motion-graphic/SKILL.md` (alur editor + `NEGATIF v2`) → `projects/<proyek>/DECISIONS.md` → `claude/motion-graphic/references/kontrak-wajib.md` → buka rujukan fase seperlunya | `archive/v1-legacy/`, `PETA.md` selebihnya, `cookbook/CATALOG.md` utuh, `_vault/` |
| Awal sesi lainnya | `AGENTS.md` → `PETA.md` (file ini) | `archive/v1-legacy/` |
| Fase 1 · Rough cut (skrip dulu, model hanya memeriksa) | `claude/motion-graphic/references/roughcut.md` → `claude/motion-graphic/scripts/roughcut/roughcut.py` → baca `cek_model/` saja | memotong ulang dengan tangan sebelum skrip jalan |
| Fase 2 · Fast edit: cerita, gaya, layout, teks, preset | `claude/motion-graphic/references/buku-editor.md` → `claude/motion-graphic/references/taste-workflow.md` → `claude/motion-graphic/spec/ref-spec/<proyek>.json` → `taste/<slug>/index.html` → `claude/motion-graphic/references/teks.md` → `claude/motion-graphic/references/visual-motion.md` → `claude/motion-graphic/references/peta-beat.md` → `claude/motion-graphic/pustaka/README.md` + `claude/motion-graphic/pustaka/INDEX.json` (preset siap sebelum menulis kode baru); latar HTML/CSS: `claude/motion-graphic/toolkit/latar/LIBRARY.md` → `toolkit/latar/latar_gen.py generate`; referensi baru: `claude/motion-graphic/references/bedah-referensi.md` | berkas audio/engine sebelum gaya terkunci |
| Fase 3 · Full edit: kamera, transisi, engine, suara | `claude/motion-graphic/references/kamera.md` + `claude/motion-graphic/references/build-engines.md` + `claude/motion-graphic/references/kontrak-wajib.md` (HyperFrames: `pabrik/hyperframes/`, `adaptor/hyperframes/`, lint sumber pra-render `adaptor/hyperframes/lint/` `tween_tabrakan.py` + `latar_lint.py` (= `latar_gen.py audit`), bukan meteran; Remotion: `toolkit/`, `pabrik/registry.json`) → `claude/motion-graphic/references/audio-workflow.md` → `claude/motion-graphic/references/audio-editor.md` (event → `turunkan_cue.py` → `mix_cues.py`) | merombak engine proyek yang sudah berjalan tanpa izin |
| Fase 4 · Evaluasi: tonton, dengar, meteran, uji ulang keluhan, serah | `claude/motion-graphic/references/delivery-gate.md` → `claude/motion-graphic/scripts/gerbang/lembar_tonton.py` (tonton penuh, penonton steril) → `claude/motion-graphic/scripts/gerbang/` (meteran) → `claude/motion-graphic/scripts/gerbang/serah_gate.py` (`--proyek DIR`) | menganggap angka meteran sebagai putusan, pembangun menonton karyanya sendiri |
| Fase 5 · Review pemilik, revisi, panen preset, ekspor NLE | `claude/motion-graphic/references/revisi-orkestrasi.md` → `claude/motion-graphic/scripts/ops/brief_pekerja.py` → `claude/motion-graphic/pustaka/panen.py` → `claude/motion-graphic/alat/ekspor/README.md` | rantai banyak Head bertingkat, menimpa keputusan terkunci `DECISIONS.md`, brief pekerja ditulis bebas, tambalan berlapis |
| Sesi produksi desain statis (carousel, poster, cover) | `claude/vibedesign/DESIGN-CORE.md` → `projects/<proyek>/` (`BRIEF.md`, `RESEP.md`, `DECISIONS.md`, `TAHAP.md`) → `claude/vibedesign/cookbook/BEDAH.md` | skill video |
| Tulisan konten (caption, hook, copy carousel) | `claude/script-workshop/SKILL.md` | skill video |
| Proyek dengan PRD/QUEUE | `claude/autopilot-prd/SKILL.md` | — |
| Mengubah skill | `claude/skill-steward/SKILL.md` → `python3 tools/sumber_cek.py` dan `python3 tools/peta.py` | menulis nama, tanggal, atau cerita gagal di file instruksi |

## Skill aktif (`claude/`)

| Skill | Pakai saat |
|---|---|
| `claude/autopilot-prd/SKILL.md` | Pakai setiap kali mengerjakan proyek Irfan yang sudah punya PRD, QUEUE, atau rencana tertulis (Pandu/Tuntunly, Hermes, Jadisatu). Eksekusi sampai antrean habis tanpa menunggu "lanjutkan"; berhenti hanya di Tier 2. Mengal |
| `claude/cinedance-block-library/SKILL.md` | Assemble Seedance or Higgsfield prompts from CINEDANCE block codes, TRICK/FORMAT/ASSETS/BLOCKS briefs, or Karima face lock requests, including Russian briefs. |
| `claude/jadisatu-canvas/SKILL.md` | Use when an AI client connects to, reads, edits, or resumes a shared Jadisatu Canvas board, including uploaded references, room resets and stale-context conflicts. |
| `claude/jadisatu-narrator-vo/SKILL.md` | Pengaturan VO narator Inggris Jadisatu yang sudah disetujui Irfan (suara, model, cara baca, cara merakit). Pakai setiap kali membuat voiceover marketing/promo Jadisatu dalam bahasa Inggris. |
| `claude/motion-graphic/SKILL.md` | Bikin atau revisi video/motion untuk merek apa pun (Tuntunly, Jadisatu, siirfannih, klien) sebagai editor profesional: pilih gaya dari referensi, rough cut, fine cut, sound design, lalu tonton dan dengar hasilnya sebelum |
| `claude/script-workshop/SKILL.md` | Menulis konten Irfan dari ide sampai naskah siap take: script reels/video, carousel, caption, thread, ideasi, dan hook, untuk Jadisatu maupun akun pribadinya. Pakai setiap kali Irfan minta ide konten, hook, naskah, carou |
| `claude/skill-steward/SKILL.md` | Use when changing the skill-development repo itself: adding, changing, deleting, cleaning up, translating or auditing a skill, rule, reference, guide lesson, cookbook card, preset entry, AGENTS.md or PETA route, or turni |
| `claude/vibedesign/SKILL.md` | Desain statis untuk carousel Instagram, poster dan cover. Pilih foto, tipografi, ilustrasi atau kombinasinya sesuai pesan. Komposisi HTML/CSS/SVG dan ekspor PNG. Untuk revisi desain statis juga. |
| `claude/working-with-irfan/SKILL.md` | Preferensi komunikasi dan kolaborasi Irfan saat perlu memahami arah, memberi pertimbangan atau menyerahkan hasil. |

## motion-graphic · pintu produksi

| File | Isi / kapan dibuka |
|---|---|
| `claude/motion-graphic/SKILL.md` | **Motion Graphic · mulai dari maksud penonton** — Mulai di tahap yang diminta. |
| `claude/motion-graphic/MIGRASI-LANTAI.md` | **MIGRASI-LANTAI: ke mana tiap butir Lantai pindah** — LANTAI.md dan MOTION-CORE.md sudah dipindah ke archive/riwayat/; pintu aktif adalah SKILL.md (gerbang render & engine kini di references/build-engines.md + references/kontrak-wajib.md). |
| `claude/_bersama/NEGATIF.md` | **NEGATIF: batas keras anti-slop (dipakai motion-graphic dan vibedesign)** — Daftar ini kanonik. claude/motion-graphic/SKILL.md memuat salinan yang sama persis di antara penanda di bawah (dicek tools/sync_negatif.py). |

## motion-graphic · inti dan kamus referensi (opsional di sesi produksi)

| File | Isi / kapan dibuka |
|---|---|
| `claude/motion-graphic/cookbook/INDEX.md` | **Cookbook · INDEX (Router)** — ## 1. Domain Packs |
| `claude/motion-graphic/cookbook/00-core-invariants.md` | **00 · Core Invariants (Lintas Semua Format)** — 1. Teks diputuskan per beat (NEGATIF 6; A1, A3, A5). |
| `claude/motion-graphic/cookbook/CATALOG.md` | **Cookbook · CATALOG (Daftar Invariant Cards)** — File ini dibaca otomatis oleh scripts/cookbook/pilih_kartu.py. |
| `claude/motion-graphic/cookbook/README.md` | **Cookbook: perpustakaan mekanik gerak untuk brainstorming dan Remotion** — Cookbook ini lapisan penaik mutu (*quality adjustment layer*), bukan pembajak konsep. |

## motion-graphic · references (cabang; dibuka saat SKILL.md atau RUTE menyuruh)

| File | Isi / kapan dibuka |
|---|---|
| `claude/motion-graphic/references/audio-editor.md` | **Audio untuk editor: SFX, mix, dan meterannya** — Panduan ini untuk editor. |
| `claude/motion-graphic/references/audio-workflow.md` | **Langkah 5 · Sound design dan mix (cara editor), lalu dengar** — Audio bukan angka target di skrip. |
| `claude/motion-graphic/references/bedah-referensi.md` | **Bedah referensi: reverse engineering jadi REF-SPEC** — Dibuka di langkah 2 setiap kali user membawa referensi (video, gambar, link), sebelum storyboard. |
| `claude/motion-graphic/references/build-engines.md` | **Langkah 4 · Engine build (satu sumber spesifikasi, tangan berganti)** — Otak (taste, alur, spesifikasi) dan meteran bersifat netral; engine hanya tangan yang menggambar. |
| `claude/motion-graphic/references/buku-editor.md` | **Buku editor: cara memutuskan** — Buku ini mengajarkan cara berpikir seorang editor. |
| `claude/motion-graphic/references/delivery-gate.md` | **Serah: laporan yang dikirim bersama video** — Langkah 6. Laporan dikirim bersama video, tiap baris dengan bukti (angka meteran, timestamp, nama still). |
| `claude/motion-graphic/references/kamera.md` | **Kamera: panduan editor** — Kamera adalah mata penonton. |
| `claude/motion-graphic/references/kontrak-wajib.md` | **Kontrak kerja (1 lembar, bebas engine)** — Pilih bagian yang berlaku untuk tugas. |
| `claude/motion-graphic/references/peta-beat.md` | **Peta beat: kapan UI dibuat, bergerak, diam, dan musik naik atau turun** — Satu peta_beat.json per video (templat templates/peta_beat.json) melayani visual dan musik. |
| `claude/motion-graphic/references/revisi-orkestrasi.md` | **Revisi, QC dua lapis, dan pola delegasi** — Tujuan: pemilik meninjau hasil yang sudah matang, bukan mengoreksi kesalahan mendasar yang seharusnya tertangkap di sesi produksi. |
| `claude/motion-graphic/references/roughcut.md` | **Rough cut: fase 1 dari lima fase editing** — Keputusan Irfan #14 (10 Des 2026) membagi editing menjadi lima fase: (1) rough cut, (2) fast edit (peta beat, layout, gaya, subtitle, teks), (3) full edit, (4) evaluasi, (5) review Irfan. |
| `claude/motion-graphic/references/taste-workflow.md` | **Langkah 2 · Pilih gaya dan kunci keputusan (`taste/<slug>/index.html`)** — Prinsip: contoh kode hidup yang terukur, bukan esai aturan panjang. |
| `claude/motion-graphic/references/teks.md` | **Teks di layar: kapan, huruf, posisi, subtitle, gerak** — Dibuka di fase 2 (kunci huruf) dan fase 3 (gerak teks: huruf melayang per huruf, tulisan yang ditulis, §8). |
| `claude/motion-graphic/references/visual-motion.md` | **Langkah 3-4 · Beat, makna B-roll, dan audit kode pra-render** — Kapan dan kenapa (komposisi, ritme, kamera, transisi): buku-editor.md §3–6. |

## motion-graphic · guide (rasa per urusan)

| File | Isi / kapan dibuka |
|---|---|
| `claude/motion-graphic/guide/audio/GUIDE.md` | **Audio: musik mengikuti niat tiap beat** — Tujuan. Musik terasa satu tubuh dengan video: tempo searah dengan cut dan bicara, dan bentuknya (naik, turun, tahan, diam) mengikuti niat emosi tiap beat, bukan satu bed rata. |
| `claude/motion-graphic/guide/gerak/GUIDE.md` | **Gerak: smooth, tidak kaku, cutout rapi** — Tujuan. Setiap perpindahan terasa punya arah dan alasan; tidak ada yang "nongol" atau patah. |
| `claude/motion-graphic/guide/gerak/PRINSIP-ANIMASI.md` | **Prinsip animasi: cara pandang untuk gerak, kamera, dan visual** — ## Kenapa ini ada |
| `claude/motion-graphic/guide/hindari/GUIDE.md` | **Hindari (cek akhir)** — Ini daftar pindai, bukan larangan teknik. |
| `claude/motion-graphic/guide/referensi/18-arthur-brooks-ukuran.md` | **Kartu 18 · Tambahan ukuran: proporsi teks, skala subjek, kedalaman** — Sumber: ~/work/_downloads/g9xoKm5DEeU/video.mp4 (1280×720, 30 fps), 17:56–18:53, frame tiap 0,5 dtk (114 frame, frames/f_NNN.jpg; ts = 17:56 + (NNN−1)×0,5 dtk). |
| `claude/motion-graphic/guide/referensi/README.md` | **Video referensi Irfan (catatan ukur)** — Contact sheet per video di sheets/ (24 frame bertimestamp). |
| `claude/motion-graphic/guide/referensi/baikov.md` | **07 Baikov / Shapes: format product film & onboarding** — Disalin dari Siirfannih/jadisatu-skills skills/jadisatu-motion/references/BAIKOV.md (bedah seluruh 2010 frame, Okt 2026); bagian IHSG di sana khusus proyek lain. |
| `claude/motion-graphic/guide/referensi/ganimate.md` | **17 _ganimate_ · "Editorial Explainer System": guideline editing** — --- |
| `claude/motion-graphic/guide/referensi/jefferson-fisher.md` | **15 jefferson_fisher · "Card Caption Clean": guideline editing** — --- |
| `claude/motion-graphic/guide/referensi/joseph-arthur-brooks.md` | **18 Joseph (Ultimate Editors) · gaya "minimal premium" Arthur Brooks + cara melatih Claude** — --- |
| `claude/motion-graphic/guide/referensi/markbrazil.md` | **16 markbrazil · "Noir Stage Podcast": guideline editing** — --- |
| `claude/motion-graphic/guide/referensi/pedro-andradeok.md` | **14 pedro.andradeok · "Grid Cut Editorial": guideline editing** — --- |
| `claude/motion-graphic/guide/sfx/EPIDEMIC.md` | **Katalog `~/sfx/Epidemic` (diunduh dan diperiksa 21 Nov 2026)** — Stok lokal Tier 1 untuk famili yang tipis di SFXIrfan dan Kenyset, termasuk Master Keyword Matrix pilar (FAMILI.md §0). |
| `claude/motion-graphic/guide/sfx/FAMILI.md` | **Famili bunyi: kebutuhan SFX ditulis sebagai karakter, sumbernya dicari** — Tujuan. Kebutuhan bunyi tiap objek ditulis sebagai famili (karakter bunyi), bukan nama file. |
| `claude/motion-graphic/guide/sfx/GUIDE.md` | **SFX: pilar sound design, satu cue untuk setiap objek/visual penting** — Tujuan. Setiap objek atau visual yang muncul/bergerak punya satu bunyi dari pilarnya: transisi kamera & split, tick KT & UI (mode per proyek, bervariasi), foley taktil, aksen & riser (Lantai E24, FAMILI.md §0). |
| `claude/motion-graphic/guide/sfx/SFXIRFAN.md` | **Katalog pustaka SFXIrfan: `Asset/musik` di repo (didengar 13 Nov dengan `earshot describe`)** — Sumber pertama untuk SFX (Lantai E24), bukan allowlist. |
| `claude/motion-graphic/guide/teks/GUIDE.md` | **Teks: sedikit kata, maks 2 baris, tidak bertumpuk** — Tujuan. Teks membantu menangkap kalimat, bukan dibaca seperti artikel. |
| `claude/motion-graphic/guide/visual/GUIDE.md` | **Visual: rapi, tersusun, hierarki terbaca** — Tujuan. Dalam setengah detik mata tahu: ini yang utama, itu pendukung. |

## motion-graphic · templates

| File | Isi / kapan dibuka |
|---|---|
| `claude/motion-graphic/templates/TAHAP.md` | **TAHAP · <proyek>** — Disalin ke projects/<proyek>/TAHAP.md di awal video. |
| `claude/motion-graphic/templates/cut-sheet.md` | **Timeline Cut Sheet & Visual Mapping · <project>** — One table for the whole video. |
| `claude/motion-graphic/templates/handoff-fase.md` | **Handoff fase <n> · <proyek> · <tanggal>** — Mulai dari kutipan permintaan pemilik dan bagian yang harus tetap utuh. |
| `claude/motion-graphic/templates/merek/BRAND.md` | **<nama merek>** — ## Siapa dan untuk siapa <2–3 kalimat: apa mereknya, penontonnya, kesan yang harus tertinggal setelah video selesai.> |
| `claude/motion-graphic/templates/merek/EDITING.md` | **Editing <nama merek>** — ## Arah yang dipilih user <Tema yang user sebut (mis. |
| `claude/motion-graphic/templates/merek/README.md` | **Profil merek dan folder data user** — Repo ini hanya menyimpan cara kerja dan cetakan kosong. |
| `claude/motion-graphic/templates/roles/devils-advocate.md` | **Creative Devil's Advocate · mata luar sebelum render final** — Pembuat video selalu cenderung meloloskan karyanya sendiri. |
| `claude/motion-graphic/templates/roles/editor.md` | **Prompt Editor (diisi Sutradara, dikirim lewat Agent / SendMessage)** — Ganti <…>. Jangan menambah cerita proses, pendapat, atau kutipan chat Irfan; Editor hanya perlu fakta, keputusan, dan tugas (roles.md §1). |
| `claude/motion-graphic/templates/roles/handoff.md` | **`handoff/` folder skeleton** — Copy the needed sections to projects/<project>/handoff/. |
| `claude/motion-graphic/templates/roles/pemeriksa-audio.md` | **Pemeriksa audio terhadap frame · fase audio (satu agen per potongan ≤ 10 dtk)** — Dipanggil setelah fase visual lulus (pemeriksa-frame.md) dan SFX dikunci (audio_order.py lock sfx). |
| `claude/motion-graphic/templates/roles/pemeriksa-frame.md` | **Menilai frame · fase visual (satu penilai: Sutradara)** — Dijalankan setelah visual selesai disusun dan sebelum SFX dan musik dibuat: render.sh <proyek> frames → scripts/juri/frame_audit.py qc/frames (fase visual). |
| `claude/motion-graphic/templates/sistem-desain/README.md` | **Sistem desain video (satu per proyek)** — Ditulis Sutradara sebelum pekerja adegan mulai, di remotion/src/<…>/bersama/tema.ts proyek. |

## motion-graphic · skrip (alat dan gerbang)

| File | Isi / kapan dibuka |
|---|---|
| `claude/motion-graphic/scripts/audio_qa.py` | Audio QA gate — ukur mix video sendiri dan referensi dengan definisi yang SAMA. |
| `claude/motion-graphic/scripts/banding.py` | banding.py: bandingkan frame dengan frame referensi / REF-SPEC.json (KEBIJAKAN-v2 bagian 1.3 dan 3). |
| `claude/motion-graphic/scripts/baseline_lock.py` | Kunci komponen yang sudah disetujui pemilik (frame adegan, dan berkas non-visual seperti BGM/mix/posisi teks), lalu laporkan setiap iterasi yang mengubahnya. |
| `claude/motion-graphic/scripts/bedah-kamera.py` | Bedah gerak kamera dari video jadi: transform kemiripan antar-frame (ORB + RANSAC) → zoom, geser, putar per frame. |
| `claude/motion-graphic/scripts/jelajah_gaya.py` | jelajah_gaya.py: build the side-by-side sheet for style exploration (dunia-visual.md §7). |
| `claude/motion-graphic/scripts/lihat.py` | Lihat per lapis: render frame HTML atau still Remotion lapis demi lapis, supaya "bangun, lihat, perbaiki" jadi satu perintah. |
| `claude/motion-graphic/scripts/palette_check.py` | QC palet: hitung keluarga warna aksen di sebuah render. Mencetak CATATAN bila keluarga > 2, atau keluarga terbesar < 70 % piksel vivid; keluar 0 (informasi, selera ada di mata). Dengan --ketat (atau K |
| `claude/motion-graphic/scripts/ref_spec.py` | ref_spec.py: bedah referensi jadi REF-SPEC terukur (KEBIJAKAN-v2 bagian 3: referensi = kebenaran selera). |
| `claude/motion-graphic/scripts/audio/audio_phone.py` | DEPRECATED (references/audio-editor.md §5; KEPUTUSAN #10: audio tidak diuji di HP; pakai scripts/gerbang/g01_g10_audio.py). v16 audio QA: does every SFX survive a phone speaker at 20 / 50 / 100 % volu |
| `claude/motion-graphic/scripts/audio/ears.py` | Telinga gabungan: earshot = skor pertama, lalu dicek ukuran independen (audio.md §14.0B). |
| `claude/motion-graphic/scripts/audio/earshot_aman.py` | earshot_aman.py — pembungkus `earshot` untuk semua skrip skill-development (orkestrasi.md §7 Disk). |
| `claude/motion-graphic/scripts/audio/el_music.py` | v15 score: one continuous ElevenLabs Music composition whose sections are timed to the VO acts (vo.json). Usage: python3 tools/el_music.py <out.mp3> [plan.json] — key read from .el_key (never printed) |
| `claude/motion-graphic/scripts/audio/el_sfx.py` | v15: real SFX from ElevenLabs sound generation for the kinds that were code-synthesized. Warm / thock / no ear-fatigue brief baked into every prompt. Writes sfx/el/<kind>_<n>.mp3. Key from .el_key. |
| `claude/motion-graphic/scripts/audio/env.py` |  |
| `claude/motion-graphic/scripts/audio/filler_scan.py` | filler_scan.py: kandidat potong untuk filler yang dibuang Whisper dan diam di tengah kalimat. |
| `claude/motion-graphic/scripts/audio/katalog_sfx.py` | katalog_sfx.py: ukur sekali tiap berkas SFX lalu tulis sfx_katalog.json (spec/schema/sfx_katalog.schema.json). |
| `claude/motion-graphic/scripts/audio/loudness_2pass.sh` | Loudness 2-pass linear untuk MIX AKHIR (bukan stem suara). Lantai E23 / audio.md: suara asli tidak diturunkan, |
| `claude/motion-graphic/scripts/audio/mix_check.py` | mix_check.py (DEPRECATED, bukan penentu serah: references/audio-editor.md §5; pakai scripts/gerbang/g01_g10_audio.py G3, G6-G9): gerbang audio lama berbasis stem. |
| `claude/motion-graphic/scripts/audio/mix_cues.py` | mix_cues.py: mixer resmi. Memutar cues.json (keluaran turunkan_cue.py) di atas VO + BGM, menulis mix dan stem. |
| `claude/motion-graphic/scripts/audio/music_check.py` | Check a generated score against the act plan: duration, loudness per section, energy jump at boundaries. |
| `claude/motion-graphic/scripts/audio/music_fit.py` | Seleksi musik terukur: kandidat diukur dan diberi peringkat terhadap kategori suasana + suara video. |
| `claude/motion-graphic/scripts/audio/music_map.py` | Peta musik (spotting map) dari stem musik + stem suara. Baca-saja; keluaran JSON + ringkasan teks. |
| `claude/motion-graphic/scripts/audio/musik_cari.py` | Kumpulkan kandidat musik per kategori suasana dari Mixkit (Tier 2 musik, guide/sfx/FAMILI.md §4). |
| `claude/motion-graphic/scripts/audio/myinstants_unduh.py` | Unduh SEMUA suara dari hasil pencarian myinstants.com (sumber gratis, guide/sfx/FAMILI.md §2 tingkat 2). |
| `claude/motion-graphic/scripts/audio/pace_read.py` | Baca tempo video lalu usulkan kategori suasana untuk audio (Lantai E25). |
| `claude/motion-graphic/scripts/audio/recut.py` | Terapkan rentang buang ke suara + video wajah (sinkron bibir) dan buat peta waktu lama -> baru. |
| `claude/motion-graphic/scripts/audio/sfx_cari.py` | Cari kandidat SFX per famili bunyi di sumber gratis berlisensi (Tier 2, guide/sfx/FAMILI.md §Sumber). |
| `claude/motion-graphic/scripts/audio/sfx_comfort.py` | Comfort scorecard for SFX files: hiss = share of energy above 6 kHz (desis) bite = share in 2–6 kHz (where harshness lives) rough = envelope modulation 30–150 Hz relative to the mean envelope (grit /  |
| `claude/motion-graphic/scripts/audio/sfx_potong.py` | Potong ujung SFX di batas objeknya tanpa terdengar putus, plus gerbangnya. |
| `claude/motion-graphic/scripts/audio/sfx_profile.py` | Profil SFX referensi: dari stem no_vocals (demucs) cari transien, ukur level relatif VO, durasi, pita, kelas kasar. Pakai: python3 sfx_profile.py <nama> [<nama> ...] (membaca sep/htdemucs/<nama>/{voca |
| `claude/motion-graphic/scripts/audio/sfx_span.py` | Does the sound last as long as the motion? (complements visual_coverage.py, which only checks onsets) |
| `claude/motion-graphic/scripts/audio/sfx_vet.py` | Periksa file SFX sebelum dipasang (Tier 3 sumber SFX, guide/sfx/FAMILI.md §Periksa). |
| `claude/motion-graphic/scripts/audio/sync_cues.py` | v18: SFX must land WITH the object — not before it appears, not after — and not pile up. For every cue in render/cues.json, look at the picture around it (cells of an 8×6 grid, so a small label counts |
| `claude/motion-graphic/scripts/audio/tighten.py` | v14 finishing: shorten the video by tightening the VO — never by cutting speech. 1. tempo: TEMPO is locked at 1.0; the VO is never sped up. Only pauses are tightened. 2. pauses: every quiet run inside |
| `claude/motion-graphic/scripts/audio/tighten_ig.py` | Padatkan jeda mati VO untuk retensi short-form/IG tanpa mempercepat ucapan (TEMPO=1.0). |
| `claude/motion-graphic/scripts/audio/turunkan_cue.py` | turunkan_cue.py: events.json + sfx_katalog.json + spec/sfx-kelas.json -> cues.json. cues.json DILARANG ditulis tangan. |
| `claude/motion-graphic/scripts/audio/visual_coverage.py` | v16 (every object, visual and text gets its own sound, no exceptions). Finds visual events in the rendered picture (frame-difference onsets: something appears, moves off, cuts, lands) and checks that  |
| `claude/motion-graphic/scripts/audio/vo_echo.py` | Cek gema VO (audio.md §14.10): energi ekor 40-150 ms setelah akhir kata, relatif ke level kata. |
| `claude/motion-graphic/scripts/audio/vo_gaps.py` | List every silent run in the assembled VO (from vo.json chunk starts + trim wavs). usage: vo_gaps.py vo.json vodir |
| `claude/motion-graphic/scripts/blender/render_seq.sh` | Wrapper Blender headless: render urutan frame. Blender mengeksekusi argumen BERURUTAN, jadi -a (atau -f) harus |
| `claude/motion-graphic/scripts/cookbook/pilih_kartu.py` | Pemilih kartu mekanik cookbook per beat: baca cookbook/CATALOG.md, kembalikan 2-4 kartu yang cocok dengan fungsi cerita. |
| `claude/motion-graphic/scripts/gate/audio_order.py` | Gerbang urutan sound design: tiap lapisan audio dikunci berurutan ke lapisan sebelumnya. |
| `claude/motion-graphic/scripts/gate/caption_lines.py` | Hitung jumlah baris caption di render. Gagal bila ada caption > 2 baris (Lantai A1) atau terpotong di tepi. |
| `claude/motion-graphic/scripts/gate/cek_komposisi.py` | Gerbang komposisi data episode sebelum build dan sebelum render final (fail-closed). |
| `claude/motion-graphic/scripts/gate/cut_check.py` | Gerbang potongan suara (kunci suara di tahap Storyboard/block out, Lantai E23): sebelum suara dikunci, potongan harus bersih dari kata sampah dan diam saat pembicara berpikir — termasuk diam yang dite |
| `claude/motion-graphic/scripts/gate/delivery_probe.py` | Cek pasca-render profil pengiriman V1 (lihat references/delivery-spec.md). Alat mandiri, belum jadi gerbang wajib. |
| `claude/motion-graphic/scripts/gate/grade_ukur.py` | Ukur hasil color grading footage dengan angka sebelum dinilai dengan mata (`references/visual-motion.md`). |
| `claude/motion-graphic/scripts/gate/music_batch.py` | Gerbang: satu track musik tidak boleh dipakai untuk semua klip/babak dalam satu batch. |
| `claude/motion-graphic/scripts/gate/negatif_cek.py` | Satu pintu cek NEGATIF (KEBIJAKAN-v2: negatif = simpangan dari REF-SPEC + sidik jari slop, bukan larangan teknik). |
| `claude/motion-graphic/scripts/gate/pause_clean.py` | Gerbang jeda bersih (Lantai E23): saat pembicara berhenti/berpikir, stem suara tidak membawa dengung kamar, piring, klik, atau room tone kotor yang ikut dikeraskan. |
| `claude/motion-graphic/scripts/gate/permukaan_cek.py` | Inventaris permukaan: berapa SISTEM huruf, bayangan, gradien, kaca/blur, dan 3D yang dipakai di kode frame (KEBIJAKAN-v2). |
| `claude/motion-graphic/scripts/gate/sfx_density.py` | Pengukur Lantai E24 (pilar sound design, guide/sfx/FAMILI.md §0): SFX menandai momen cerita dan gerak yang terlihat, tiap cue berlabel `pilar` (bed, transisi, tick, taktil, aksen), tanpa spam. |
| `claude/motion-graphic/scripts/gate/tabrakan_cek.py` | Gerbang tabrakan: teks menimpa teks, teks menimpa objek, teks keluar zona aman, diukur dari DOM frame HTML (bukan dari mata). |
| `claude/motion-graphic/scripts/gate/voice_fidelity.py` | Gerbang suara asli pembicara (format klip podcast/wawancara). |
| `claude/motion-graphic/scripts/gate/voice_level.py` | Gerbang level suara asli (Lantai E23): suara asli (narasumber, rekaman sendiri, VO) tidak pernah diturunkan, di-loudness-kan, atau di-limit. Yang boleh: peredam noise, lalu gain NAIK yang bersih sampa |
| `claude/motion-graphic/scripts/gerbang/_bukti_media.py` | Check decodability and sample consistency. Never infer editorial review. |
| `claude/motion-graphic/scripts/gerbang/_indera_umum.py` | Bantuan bersama alat ukur indera paket I2 (frame_statis, kedip, g12, keterbacaan_hp, serah_gate; juga dipakai lint adaptor adaptor/hyperframes/lint/g11_lapisan_duplikat.py). |
| `claude/motion-graphic/scripts/gerbang/_proyek.py` | Bantuan bersama serah_gate.py dan scripts/ops/brief_pekerja.py: syarat proyek (DECISIONS + kunci taste) dan blok skill. |
| `claude/motion-graphic/scripts/gerbang/_pulih.py` | Regenerate only missing viewing sheets in a private staging area. |
| `claude/motion-graphic/scripts/gerbang/cek_revisi.py` | Periksa revisi dari hasil render: kamera maju-mundur, kursor tersendat, bagian lain yang ikut berubah, adegan tanpa SFX, bunyi yang terputus. |
| `claude/motion-graphic/scripts/gerbang/frame_statis.py` | Alat ukur frame diam: bingkai sama lebih dari N dtk, dan jeda mati (kamera beku sebentar di tengah gerak), tanpa alasan di peta beat. |
| `claude/motion-graphic/scripts/gerbang/g01_g10_audio.py` | g01_g10_audio.py: meteran audio G1-G10 untuk editor (seperti loudness meter). Membaca MP4 final (+ stem WAV + events.json). |
| `claude/motion-graphic/scripts/gerbang/g11_lapisan_duplikat.py` | PINDAH: G11 lapisan duplikat sekarang lint adaptor HyperFrames: adaptor/hyperframes/lint/g11_lapisan_duplikat.py. |
| `claude/motion-graphic/scripts/gerbang/g12_regresi_keluhan.py` | G12 alat ukur regresi keluhan (E-sound-transisi.md §6.4 G12): setiap keluhan yang pernah disampaikan diuji ulang pada render INI, frame demi frame, dan diputus oleh editor. |
| `claude/motion-graphic/scripts/gerbang/gerak_sfx.py` | Alat ukur gerak tanpa SFX: detik render yang bergeraknya terlihat tetapi tidak ada satu pun cue SFX. |
| `claude/motion-graphic/scripts/gerbang/halo_teks.py` | Meteran halo_teks: plat atau halo di belakang teks layar (subtitle, judul, label), di SELURUH render. |
| `claude/motion-graphic/scripts/gerbang/kedip.py` | Alat ukur kedip: flash atau dip kecerahan 1-2 frame di SELURUH render (bukan hanya di timestamp keluhan). |
| `claude/motion-graphic/scripts/gerbang/keterbacaan_hp.py` | Alat ukur keterbacaan di HP: seberapa besar dan seberapa kontras teks yang terlihat di MP4 bila ditonton di HP. |
| `claude/motion-graphic/scripts/gerbang/lembar_tonton.py` | lembar_tonton: definisi "tonton penuh" untuk model. Seluruh durasi render jadi lembar kontak rapat + crop 100 %. |
| `claude/motion-graphic/scripts/gerbang/rantai_tambal.py` | Meteran rantai_tambal: berapa lapis skrip tambalan (patch) yang dipakai skrip render proyek sebelum render. |
| `claude/motion-graphic/scripts/gerbang/sambung_sfx.py` | Alat ukur sambungan SFX: di mana bunyi bertumpuk, dan apakah tumpukan itu tersambung atau bertabrakan. |
| `claude/motion-graphic/scripts/gerbang/serah_gate.py` | serah_gate: SATU-SATUNYA pemblokir sebelum render diserahkan. Editor dulu, alat kedua. |
| `claude/motion-graphic/scripts/gerbang/sorot_tambat.py` | Meteran sorot_tambat: kotak sorot (outline aksen jenuh) yang tidak menempel ke elemen yang disorot, di SELURUH render. |
| `claude/motion-graphic/scripts/juri/audio_bus_check.py` | Audio di Remotion hanya lewat satu bus global. <Audio> yang ditaruh di dalam <Sequence> adegan ikut berhenti saat adegan selesai, sehingga ekor kata/SFX/musik terpotong di setiap batas adegan (penyeba |
| `claude/motion-graphic/scripts/juri/frame_audit.py` | Audit SEMUA frame sebelum render MP4, tanpa sampling, dalam dua fase yang terpisah. |
| `claude/motion-graphic/scripts/juri/gerbang_produksi.sh` | Gerbang produksi untuk render final: komposisi episode, permukaan, warna, dan ujung SFX. Netral gaya: tidak ada |
| `claude/motion-graphic/scripts/juri/kt_ocr.py` | Cek teks kinetik sudah lengkap dan terbaca beberapa frame setelah blok masuk (LANTAI A1). |
| `claude/motion-graphic/scripts/juri/motion_lint.py` | Gerak dirancang per gerak, bukan preset (Lantai B13a; diadaptasi dari motion-kit, MIT). |
| `claude/motion-graphic/scripts/juri/profil_cek.py` | Cek profil merek (tahap Brief): BRAND.md dan EDITING.md terisi, nilai pasti benar bentuknya, aset yang dirujuk ada. |
| `claude/motion-graphic/scripts/juri/render.sh` | Satu pintu render Remotion: still dulu, draft kecil, render penuh paling akhir (LANTAI F26). |
| `claude/motion-graphic/scripts/juri/resep_check.py` | Baca RESEP.md sebelum build: 8 bagian terisi, tiga pengikat dari SATU sumber (kartu kiblat dari referensi user, atau REF-SPEC.md bila user tanpa referensi), kartu kiblat atau REF-SPEC.md ada. |
| `claude/motion-graphic/scripts/juri/revisi_cek.py` | Gerbang revisi video lego: lapisan yang berubah sejak versi yang disetujui harus tercakup ledger (Lantai F27, revisi.md §21.2). |
| `claude/motion-graphic/scripts/juri/sandingkan.py` | Lembar sanding: still kita di kiri, frame kiblat di kanan, supaya selisihnya terlihat sebelum render penuh. |
| `claude/motion-graphic/scripts/juri/tahap.py` | Langkah berikutnya dari TAHAP.md proyek: apa yang dikerjakan dan file/bagian mana yang dibaca SEKARANG. |
| `claude/motion-graphic/scripts/juri/teks_cek.py` | Cek teks di still per beat (LANTAI A1-A4, A7): bukan subtitle film, tidak ganda, tidak menyentuh tepi. |
| `claude/motion-graphic/scripts/juri/tema_cek.py` | Baca sistem desain video (informasi, bukan penilai selera): gaya hanya dari tema.ts, warna merek terkendali, warna UI asli di tempatnya. |
| `claude/motion-graphic/scripts/lego/base_pts.py` | Ukur pts tiap frame DASAR (tanpa lapisan, tanpa audio) lewat compose.py yang sama. |
| `claude/motion-graphic/scripts/lego/cek_master.py` | Ukur frame master tempat tiap lapisan ber-alpha benar-benar tampil dan bandingkan dengan rencana lego.json. |
| `claude/motion-graphic/scripts/lego/compose.py` | Rakit video seperti lego: footage dasar + lapisan (teks/KT, visual, overlay) yang sudah dirender TERPISAH dan disimpan di cache digabung SEKALI dengan ffmpeg. Lapisan yang tidak berubah tidak dirender |
| `claude/motion-graphic/scripts/lego/dasar_kamera.py` | Cek 2 gerbang final (talking-head): kartu vs wajah dan kamera diam, diukur dari render lego, bukan dari rencana. |
| `claude/motion-graphic/scripts/lego/gerbang.py` | Gerbang final teknis: indera skrip atas render (asal-usul: SUMBER.md). Opsional sejak 6 Des 2026: temuannya informasi untuk penilai LLM, bukan syarat kirim; yang meluluskan adalah penilai frame/audio  |
| `claude/motion-graphic/scripts/lego/kt_check.py` | Pengukur tipografi kinetik (Lantai A9a): mencetak temuan sebagai informasi. |
| `claude/motion-graphic/scripts/lego/lapisan.py` | Render lapisan lego satu per satu dengan cache. Hanya lapisan yang berubah yang dirender ulang. |
| `claude/motion-graphic/scripts/lego/persepsi.py` | Lapisan persepsi untuk Remotion: footage -> matte orang (RVM, stabil antar frame) + posisi wajah per frame (MediaPipe). |
| `claude/motion-graphic/scripts/lego/peta_beat.py` | Peta beat proyek (`peta_beat.json`) dan cek gerbang yang memeriksanya: 4a-4d (musik + fokus visual) dan 6 (isi kotak). |
| `claude/motion-graphic/scripts/lego/teks_plan.py` | Kerangka teks.json dari transkrip: isi teks = ucapan hanya di beat bermode TEKS (jalankan dengan `--beats beats.json`); yang dihitung mesin hanya WAKTU dan DURASI tiap blok. Peran, kode gerak (T..), g |
| `claude/motion-graphic/scripts/lego/wajah_video.py` | Kotak wajah per frame sebuah video (MediaPipe FaceLandmarker, satu wajah), untuk cek kartu vs wajah di gerbang final. |
| `claude/motion-graphic/scripts/ops/brief_pekerja.py` | Build a focused worker brief or the existing full viewer/legacy brief. |
| `claude/motion-graphic/scripts/ops/cek_handoff.py` | Build an exact, reviewed scene packet. Source spans are UTF-8 byte offsets. |
| `claude/motion-graphic/scripts/ops/paket_konteks.py` | Paket konteks satu tugas pekerja: satu markdown ≤ 6 KB yang menggantikan bacaan dokumen proyek utuh. |
| `claude/motion-graphic/scripts/ops/scenes.py` | Local scene versions. Run from a project, never from a skill directory. |
| `claude/motion-graphic/scripts/ops/serah_terima.py` | Serah-terima antarsesi: SERAH.md ≤ 2 KB di folder proyek, supaya sesi lanjutan (setelah limit/kuota) tidak memuat ulang semuanya. |
| `claude/motion-graphic/scripts/ops/tunggu.sh` | Satu panggilan yang memblok sampai proses selesai, ganti polling (claude, agy, qwen; tanpa notifikasi latar pun jalan). |
| `claude/motion-graphic/scripts/remotion/FlashGrid.tsx` | FlashGrid.tsx — pembungkus kompatibilitas ke komponen kanonik ae-primitives/transisi/GridFlashReveal.tsx. |
| `claude/motion-graphic/scripts/remotion/Kursor.tsx` | Kursor.tsx — blok lego: kursor yang bergerak seperti tangan manusia (cookbook/04-ui-cutout-dataviz-visuals/M18-ui-staged-cursor-and-component-morph.md). |
| `claude/motion-graphic/scripts/remotion/LightSweep.tsx` | LightSweep.tsx — gaya G8 "kilat cahaya" (teks.md §7.5). |
| `claude/motion-graphic/scripts/remotion/Penghitung.tsx` | Penghitung.tsx — blok lego: angka yang naik/turun dan bisa dibaca (cookbook/04-ui-cutout-dataviz-visuals/M20-dataviz-bars-counters-and-tickers.md). |
| `claude/motion-graphic/scripts/remotion/SmoothAudioClip.tsx` | SmoothAudioClip.tsx — audio motion-graphic §14.7 (Modul 2). |
| `claude/motion-graphic/scripts/remotion/TeksBlok.tsx` | TeksBlok.tsx — satu blok teks KT sebagai lapisan lego ber-alpha (Lantai A9a, F26). |
| `claude/motion-graphic/scripts/remotion/curves.ts` | curves.ts — kompatibilitas impor lama (`../curves`). Isi kanonik: toolkit/gerak/curves.ts. |
| `claude/motion-graphic/scripts/remotion/timing.ts` | timing.ts — stagger, pegas berlintasan, van Wijk, timeline. Semua murni terhadap `frame`: |
| `claude/motion-graphic/scripts/remotion/ae-primitives/index.ts` | index.ts — satu pintu impor AE-Primitives. Butuh `curves.ts` di folder induk (../curves). |
| `claude/motion-graphic/scripts/remotion/ae-primitives/presets.ts` | presets.ts — titik awal angka untuk semua primitive: kurva, pegas, durasi, intensitas, token warna netral. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/aksen/FlashCut.tsx` | FlashCut.tsx — kilat di titik potong atau di ketukan: bidang warna penuh N frame tanpa naik/turun (GRK-01), |
| `claude/motion-graphic/scripts/remotion/ae-primitives/aksen/InvertFlash.tsx` | InvertFlash.tsx — inversi warna (negatif) 2–4 frame untuk aksen ketukan atau punchline. Intensitas penuh selama |
| `claude/motion-graphic/scripts/remotion/ae-primitives/inti/DirectionalBlur.tsx` | DirectionalBlur.tsx — blur searah (AE "Directional Blur") + pemisahan kanal RGB tipis, lewat satu filter SVG. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/inti/acak.ts` | acak.ts — angka acak berbiji (deterministik per frame). Math.random dilarang di komponen Remotion: |
| `claude/motion-graphic/scripts/remotion/ae-primitives/inti/aeKeyframe.ts` | aeKeyframe.ts — interpolasi keyframe gaya Graph Editor After Effects (speed graph), murni dari frame. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/inti/gerak.ts` | gerak.ts — kecepatan dari fungsi pose murni (frame → pose) dan blur yang setara shutter kamera. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/kamera/MotionBlurWrapper.tsx` | MotionBlurWrapper.tsx — memindahkan isi menurut fungsi pose murni dan memberi blur searah yang dihitung otomatis |
| `claude/motion-graphic/scripts/remotion/ae-primitives/kamera/SpatialAnchorCamera.tsx` | SpatialAnchorCamera.tsx — satu aset (foto, halaman, kanvas HTML), kamera virtual berpindah antar titik fokus. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/kedalaman/SpatialDepthStage.tsx` | SpatialDepthStage.tsx — panggung 2,5D berlapis: latar jauh buram, hero di bidang fokus, teks di depan. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/teks/HighlighterSweep.tsx` | HighlighterSweep.tsx — sorotan stabilo yang menyapu di belakang kutipan, dari kiri (atau kanan) dengan CURVE.reveal. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/tekstur/Scrim.tsx` | Scrim.tsx — gradien gelap dari satu sisi supaya teks di atas foto lolos kontras. Masuk dan keluar dengan gerak |
| `claude/motion-graphic/scripts/remotion/ae-primitives/tekstur/SelectiveColorSpotlight.tsx` | SelectiveColorSpotlight.tsx — satu bagian aset tetap berwarna, sisanya pudar ke abu, redup, dan sedikit buram. |
| `claude/motion-graphic/scripts/remotion/ae-primitives/transisi/GridFlashReveal.tsx` | GridFlashReveal.tsx — adegan baru terbuka per petak grid, tiap petak boleh menyala sesaat (kilat petak) saat |
| `claude/motion-graphic/scripts/remotion/ae-primitives/transisi/SceneChain.tsx` | SceneChain.tsx — rangkaian adegan dengan transisi bertumpang: adegan lama tetap tampil di bawah selama transisi |
| `claude/motion-graphic/scripts/remotion/ae-primitives/transisi/WhipPanTransition.tsx` | WhipPanTransition.tsx — whip pan: adegan lama terlempar, adegan baru masuk, blur searah + regang + geser RGB tipis. |
| `claude/motion-graphic/scripts/roughcut/banding_edl.py` | Bandingkan rentang buang rough cut skrip vs rough cut pembanding (mis. r7 buatan editor). Bukan gerbang. |
| `claude/motion-graphic/scripts/roughcut/deteksi.py` | Deteksi rentang buang rough cut dari kata Whisper + energi suara (tanpa model bahasa). |
| `claude/motion-graphic/scripts/roughcut/roughcut.py` | Fase 1 dari lima fase editing: rough cut oleh skrip, model hanya membaca kasus meragukan. |
| `claude/motion-graphic/scripts/roughcut/sambung.py` | Render rough cut dari daftar klip sumber (detik, sudah di batas frame) + ukur setiap sambungan. |
| `claude/motion-graphic/scripts/roughcut/transkrip.py` | Langkah 1 rough cut: ambil suara dari rekaman mentah dan transkrip per kata (faster-whisper, lokal). |
| `claude/motion-graphic/scripts/selects/cue_sumber.py` | Pindahkan cue (SFX, aset motion, titik musik) dari timeline lama ke timeline baru lewat WAKTU SUMBER. |
| `claude/motion-graphic/scripts/selects/rakitan_cek.py` | Cek take dobel dan kata terpotong pada rakitan klip dari rekaman talking head mentah. |
| `claude/motion-graphic/scripts/selects/timeline.py` | Timeline untuk editor dari rekaman talking head mentah (paket selects, `references/build-engines.md`). |
| `claude/motion-graphic/scripts/storyboard/board.py` | Storyboard visual: render panel HTML -> PNG, susun papan (pola kanvas Wonder), lalu periksa. |
| `claude/motion-graphic/scripts/warna/palet_keluar.py` | palet_keluar.py: pembungkus tipis untuk `cek-warna.mjs keluar` (GERBANG KELUAR warna (warna nyasar, kontras APCA/WCAG, warna nanggung)). |
| `claude/motion-graphic/scripts/warna/palet_masuk.py` | palet_masuk.py: pembungkus tipis untuk `cek-warna.mjs masuk` (GERBANG MASUK warna (palet HEX nyata + peran dari referensi)). |

## tools/ (perawatan repo)

| File | Isi / kapan dibuka |
|---|---|
| `tools/AFTER-EFFECTS.md` | After Effects bukan jalur bawaan. |
| `tools/ASSET-RESOLVER.md` | Pakai bila foto membantu pembaca melihat situasi atau bukti. |
| `tools/CREATIVE-REVIEW.md` | Open this when choosing between editorial approaches or when a draft feels generic, disconnected or visually crowded. |
| `tools/ELEVENLABS.md` | Kunci API tidak pernah ada di repo ini, di chat, atau di memori. |
| `tools/QC-RECOVERY.md` | Tentukan dulu apa yang diklaim. |
| `tools/REVISION-DIFF.md` | Lihat perbedaan yang perlu ditinjau bila ingin menjaga bagian yang sudah disetujui. |
| `tools/REVISION-MEMORY.md` | Gunakan saat perlu membedakan bagian yang diinginkan pemilik dari bagian yang dipersoalkan. |
| `tools/REVISION.md` | Untuk perubahan kecil yang jelas, edit bagian itu dan lihat hasilnya. |
| `tools/asset_editor.html` | Editor foto lokal untuk carousel, dibuat lewat asset_editor.py. |
| `tools/asset_editor.py` | Turn a static, self-contained carousel into a local photo-slot editor. |
| `tools/asset_resolver.py` | Local still-image catalogue and replaceable slots for trusted static HTML. |
| `tools/cookbook.py` | Alat cookbook motion-graphic (Two-Tier Domain Packs): CATALOG/POLA/SFX, resolver kartu, validasi token & skema. |
| `tools/creative_review.py` | Optional, local, read-only draft comparisons. Project cases require explicit curation. |
| `tools/doctor.sh` | Periksa alat yang dipakai model untuk melihat, mendengar, dan membangun video. |
| `tools/engineering-stack.sh` | Pasang tumpukan skill engineering terkurasi (idempoten). |
| `tools/line_metrics.js` | (el) => { // Measure one horizontal, single-column text block after fonts load. |
| `tools/peta.py` | Tulis PETA.md: peta repo supaya model membuka hanya file yang dibutuhkan. |
| `tools/qc_journal.py` | Append-only local recovery events and optional exact report copies (SQLite). |
| `tools/qc_recovery.py` | Local review queue. No scores, release permissions or external calls. |
| `tools/revision-intent.txt` | Ukur keberhasilan dari ketepatan hasil bagi pengguna. |
| `tools/revision.py` | Prepare scoped revision context or evidence for another reviewer; never grade or edit the work. |
| `tools/revision_diff.py` | Compare two trusted local revisions without executing code or judging suitability. |
| `tools/revision_memory.py` | Read a scoped creative decision from a local file or an Eff216 intake packet. |
| `tools/sumber_cek.py` | Tolak tanda sumber dan cerita kegagalan di file instruksi (`claude/skill-steward/references/writing.md` §3, SKILL.md §5). |
| `tools/sync.sh` | Pasang skill aktif dari repo ke akun Claude Code sebagai SYMLINK, supaya selalu ikut `git pull` |
| `tools/sync_lantai.py` | Cek MIGRASI-LANTAI.md terhadap LANTAI.md. |
| `tools/sync_negatif.py` | Jaga daftar NEGATIF tetap sama di semua tempat. |
| `tools/tunggu.sh` | Jalankan pekerjaan panjang (render, frames, Whisper, mix) lepas dari sesi model, lalu tunggu TANPA polling. |

## projects/ (keputusan per video; buka hanya proyekmu sendiri, isinya bukan aturan untuk video lain)

| Proyek | Isi |
|---|---|
| `projects/ai-change-everything/` | STATUS · ai-change-everything ("Pengganti kita sendiri") · mulai dari STATUS.md |
| `projects/bali-digifest-day1/` | STATUS · Recap Day 1–3 · v11 · mulai dari STATUS.md |
| `projects/behindwork-batch-1/` | STATUS · behindwork-batch-1 · mulai dari STATUS.md |
| `projects/builder-trap-r2/` | STATUS · Builder Trap R2 v6 · 16 Nov 2026 · mulai dari STATUS.md |
| `projects/builder-trap-show-your-work/` | Ledger · Builder trap / show your work (cinematic story) |
| `projects/doac-5-klip/` |  |
| `projects/flat-mirip-mirip/` | STATUS · flat-mirip-mirip · mulai dari STATUS.md |
| `projects/jadisatu-60s/` | STATUS — The Gap (Jadisatu) · Remotion · mulai dari STATUS.md |
| `projects/jadisatu-launch/` |  |
| `projects/jadisatu-trojan-v4/` | Keputusan yang diambil sendiri · Trojan v4 |
| `projects/jensen-pain-suffering/` | STATUS jensen-pain-suffering (orkestrasi.md §2, §9) · mulai dari STATUS.md |
| `projects/kegagalan-eps01/` | Kegagalan eps. 01 · status · mulai dari STATUS.md |
| `projects/pengganti-kita-sendiri/` | STATUS: Pengganti Kita Sendiri (@siirfannih) · mulai dari STATUS.md |
| `projects/personal-brand-day-02/` | Ledger · Personal branding, konten kedua challenge |
| `projects/siirfan-claude-edit-v5/` | Siirfan · Editing video dengan Claude · V5 |
| `projects/skill-development-journey-20261116/` | STATUS · Skill Development journey (siirfan) · titik lanjut sesi baru · mulai dari STATUS.md |
| `projects/tuntunly-canvas-remake/` |  |
| `projects/tuntunly-carousel-draf-pertama/` | DECISIONS · tuntunly-carousel-draf-pertama |
| `projects/vibedesign-meta-carousel/` | STATUS · vibedesign-meta-carousel · mulai dari STATUS.md |
| `projects/video-perkenalan-20261118/` | DECISIONS · video perkenalan v7 |

## Lain-lain

| File | Isi / kapan dibuka |
|---|---|
| `AGENTS.md` | pintu: invarian, urutan otoritas, tabel rute |
| `steward/` | keadaan perawatan skill: backlog, kotak masuk pelajaran, laporan perubahan; bukan aturan |
| `SUMBER.md, claude/<skill>/SUMBER.md` | asal-usul aturan; bukan instruksi, jangan dibuka saat mengerjakan tugas |
| `experimental/` | alur sampingan yang belum terbukti; bukan aturan |
| `archive/` | skill lama; jangan dimuat |
