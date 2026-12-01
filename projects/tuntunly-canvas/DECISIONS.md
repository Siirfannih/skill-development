
## R4 · 30 Nov 2026 · Revisi pembuka V01 (koreksi Irfan di chat)
- F00 baru: Buddy plan naik dari bawah frame, memenuhi frame (~100% tinggi), lalu mengecil ke posisi istirahat. V01 jadi 135 frame; semua adegan sesudahnya geser +30 frame; total 1920 frame (64,0 s). VO belum dipasang di komposisi: F00 = pre-roll sebelum VO.
- Kamera: dunia (langit, matahari, awan, Buddy) hanya digerakkan SATU transform kamera (dolly eksponensial ke awan kanan bawah). Awan tidak digeser/diubah bentuk sendiri (koreksi Irfan atas F01b R3). Lapis lebih dekat = zoom camZoom^k (k>1), jadi lapis depan membesar lebih cepat (parallax kamera, bukan gerak objek).
- Teks: "EVERY STRONG" lapis paling depan, muncul duluan, menimpa kepala Buddy; "IDEA" dipecah jadi 4 huruf acak di baris lain, di lapis lebih dalam (di belakang EVERY STRONG), muncul belakangan; kamera melewati huruf-huruf IDEA.
- Huruf kedua (sah per NEGATIF 1, atas permintaan eksplisit Irfan + referensi "WHIMSICAL FONTS"): Londrina Solid (OFL, Google Fonts) 400/900. Peran tunggal: tipografi hero pembuka. Warna hijau merek #7EBB3C + stroke ink ~5 px terlihat (permintaan Irfan: "hijau + stroke hitam sedikit, biar playful"). Ritme acak per huruf (ukuran, rotasi, baseline) tetap deterministik.
- Matahari pindah ke (1150, 250), tidak lagi di belakang teks (hindari halo di belakang teks). Speed-pill dekoratif dibuang (uji hapus).
- Maskot: digambar ulang oleh subagent → src/components/TuntunlyBuddy2.tsx (menunggu review).
- R4b (30 Nov, koreksi Irfan ke-2): IDEA pindah ke TENGAH, baris sendiri, ~2x ukuran EVERY STRONG (aturan aksen G3 di teks.md: kata ditekankan masuk terakhir, baris sendiri, 1,5-2x). Susunan vertikal: EVERY STRONG (atas) → IDEA (tengah) → Buddy (bawah tengah).
- Warna huruf diganti agar kontras dengan langit biru dan lebih playful: EVERY STRONG krem #FEFCF6, IDEA kuning aksen #FFE14D; keduanya stroke ink + bayangan offset datar ink searah bayangan awan (+x,+y) = satu sistem material dengan awan (bukan glow/halo).
- Kamera: dolly ke awan kecil di belakang celah D|E, terbang DI ANTARA huruf IDEA. Matahari pindah ke (1650,150) agar tidak di belakang teks.
- Maskot: brief "rapikan" dibatalkan; subagent baru membuat 3 arah karakter (bentuk boleh berubah) untuk dipilih Irfan.

## R5 · 30 Nov 2026 · Referensi baru dari Irfan (bedah ringkas, frame di scratch sesi)
- grokbot (faizintifada, 79 s): maskot minimal (siluet blob + 2 mata pil miring, tanpa mulut, gradien halus satu arah cahaya), tiap bot beda siluet+warna, terbaca dari makro sampai avatar 24 px. Pembuka 0,6-2 s: kepala raksasa makro naik dari bawah (hanya puncak kepala + mata terlihat) di latar gradien ungu gelap→lavender, lalu mengecil menjadi avatar di kartu notifikasi UI. Tipografi: SATU baris di tengah, sans bersih, ukuran sedang, kata per kata ("Introducing" → "Introducing Grok Bot" + pil beta); kadang makro teks terpotong tepi.
- faisalintech (36 s), teks "Workflow" 5,5-8,5 s: masuk lewat wipe halftone dot ungu, huruf masuk satu per satu dengan gaya campur, kilau tepi (rim light putih tipis di tepi atas-kiri huruf) MENYAPU kiri→kanan ±0,5 s + bloom lembut di sekitar tepi; huruf kedua kata putih dengan kotak seleksi UI.
- addxstudio (123 s): gradien biru-putih sangat halus (tanpa banding), teks satu baris kata per kata dengan aksen kata (bobot/warna/script), kamera dolly melewati kartu UI, garis jaringan, pil, mockup miring 3D. Dipakai untuk kamera/transisi/interaksi adegan lain.
- Koreksi Irfan: F06a, F08a harus 1 baris (teknik Grok); F07 jadi 3-4 frame: "Result" kinetic typography → "AI slop" di tengah dikelilingi desain AI slop; glow F08b (bintang) masih kasar/banding, harus halus karena jadi flash transition.
- R5 V01 (jawaban Irfan 30 Nov): Buddy = prinsip maskot Grok (subagent membuat 3 arah, Irfan memilih). F00 makro ala Grok (hanya kepala+mata) di depan matahari. Matahari = tujuan kamera (bukan awan): Buddy TERSEDOT ke matahari, kamera zoom masuk → putih → F02 putih. IDEA RAPAT dulu (terbaca IDEA, bukan IDOEA), baru TERBELAH saat Buddy tersedot (koreksi Irfan). Matahari: inti padat + tepi radial bertingkat (tanpa lingkaran keras) supaya zoom = flash halus.
- Huruf hero (src/v2/heroType.tsx): Londrina Solid + stroke ink + bayangan offset + rim light kiri-atas + kilau menyapu kiri→kanan dengan bloom lembut (acuan faisalintech "Workflow"). Hanya untuk momen hero: pembuka, AI slop, CTA. Narasi lain 1 baris Geist kata per kata (Grok/addx).
- F06a/F07/F08a/F08b dikerjakan subagent B; Buddy 3 arah oleh subagent A.

## R6 · 30 Nov 2026 · Pembuka V01: huruf hero diganti KT writing (koreksi Irfan)
- Banding font hero (Bricolage Grotesque, Fredoka, Baloo 2, Londrina Solid; still di out/qc-r5/font-*.png): Irfan menolak semua. Konsep diganti: KT writing sederhana-elegan, acuan lockup OpenAI (sans bersih, ink, satu baris di tengah, dekor di tepi).
- F01a: "Every strong idea" satu baris di (960,400), Geist 152 px, tracking -0,045em, ink #141414. 2 bobot satu keluarga: "Every strong" 500, "idea" 800. Huruf ditulis satu per satu: naik dari mask + blur 10→0, kurva reveal, 14 f per huruf, jeda 1,6 f; kata mulai f44/f54/f66.
- Coretan tangan hijau merek #7EBB3C (stroke 16 px, round) tergambar di bawah "idea" f80-96.
- Teks = lapis depan k=1,7: saat dolly ke matahari, kamera melewati teks (teks keluar atas + memudar dollyT 0,3→0,6). IDEA terbelah dan huruf Londrina/HeroGlyph dihapus dari V01 (heroType.tsx tetap untuk AI slop/CTA sampai diputuskan lain).
- Buddy F00 (naik penuh frame → mengecil), dunia awan, matahari, dolly tidak berubah.

## R7 · 30 Nov 2026 · V01 dirombak: "Creator Studio x OpenAI" (koreksi Irfan)
- Buddy dan langit awan DIHAPUS dari pembuka. Komponen baru src/v2/V01ToolsOpener.tsx (V01CloudOpener.tsx disimpan, tidak dipakai). Latar paper #F9F7F3 (satu sistem dengan V02 light linear). Satu keluarga font: Geist saja (600 dasar, 800 aksen).
- "Every strong idea" satu baris 176 px, ditulis huruf per huruf (mask + blur, stagger 3 f). Huruf jadi alat kerja Tuntunly (acuan Apple Creator Studio): v ungu, e + playhead biru, y hijau + crop grid, s di sticky note kuning, t + kotak seleksi desain, o = tombol play, g oranye, i = pensil, d di kartu storyboard "Frame-01", e pink, a + kilau AI.
- Dekor tepi ala lockup OpenAI dengan palet merek: titik warna, coretan zigzag oranye, panah hijau, ledakan garis biru; tidak masuk pita teks.
- Kamera (koreksi Irfan ke-2): mulai dekat di tengah (zoom 1,6) → mundur ke 1,0 selama writing (f0-72, kurva land) → tahan → slide cepat ke kiri 2600 px f119-133 (kurva leave) + directional blur sebanding kecepatan → V02 (searah pan kiri→kanan V02). Kursor klik kartu + dolly masuk kartu dibuang.
- Status subagent R5: A (Buddy 3 arah) selesai (out/buddy-concepts/). B (F06a/F07/F08a/F08b) TIDAK menghasilkan perubahan (V05/V06 masih versi 28 Nov).

## R7b · 30 Nov 2026 · Audit storyboard penuh + sinkron jangkar VO (arahan Irfan: fix semua storyboard dulu, transisi/cut pas; gerak cepet ikut referensi; VO tetap megan v3 walau beda naskah)
- Hasil subagent B (F06a/F07a-d/F08a/F08b, Geist saja) dicek orkestrator: lolos (still di out/qc-r7-sub/).
- Audit 30 keyframe (out/layout-r7/, sheet-1..5): F03a-c UI kecil + garis abu placeholder (F03b); F06b jendela utuh tanpa push-in; F09a "MeetTuntunlyCanvas" tanpa spasi; F10a-c masih isi "F01 Cloud Opener" (langit+Buddy) & UI kecil; F11 label "Sky + Clouds". Dikerjakan: subagent A (V03 + F06b), subagent B2 (V07 + V08), orkestrator (V09 label -> Tools Opener / Paper BG / Edge Doodles / Tool Letters).
- VO megan v3 = naskah lama di babak 1 (tanpa "AI slop" / "Tools don't speak"); visual F06b-F08b tetap (Irfan: frame memperjelas pesan).
- Visual babak 1 telat ±11 s dari VO ("Meet" VO 17,15 s vs visual 28,5 s); babak 2 VO 27 s vs visual 13,5 s. Keputusan: sinkron di JANGKAR adegan (awal adegan = kata kunci VO), bukan per kata. VO mulai f45 (pre-roll 1,5 s). Jangkar global = 45 + t*30: V02 "starts" f75, V04 "Then" f191, V05 "Most" f301, V07 "Meet" f560, V08 sesudah "It" ~f680, V09 "Your" f1440, V10 "Canvas" f1645, akhir 1920.
- Babak 1 dipercepat lewat src/v2/TimeMap.tsx (Freeze piecewise; hanya kemiringan >=1 atau tahan statis, tidak pernah 0<k<1 agar gerak tidak patah). V08 dibangun ulang ke ±760 frame dengan beat sesuai VO fitur (notes/sketches -> design -> React storyboards -> rendered video; AI/MCP; copy as prompt; taste gates/director).

## R7c · 30 Nov 2026 · VO v5 + timeline final (keputusan Irfan)
- Irfan memilih "Generate ulang VO" (bukan ubah visual), lalu minta script dibuat lebih alami sebelum VO. VO v4 (SCRIPT-V2 apa adanya, 72,9 s) sempat dibuat lalu diganti. Script v5 disetujui Irfan: 6 baris diubah (pile of disconnected boxes; Your tools don't…; from first note to final video…; Powered by…; Copy any card as a prompt. No extra AI subscription. No token markup.; A canvas for builders. Educators. Students. Anyone.). Cadangan: vo/SCRIPT-V2.vo-v4.bak.
- VO v5: vo/tuntunly_canvas_vo_megan_v5.mp3 (Megan 1FmDfZG0Nx2dCk793S1a, eleven_v3, 67,68 s, 169 kata), words_v5.json; generator vo/gen_vo.py (kunci dari ~/.config/elevenlabs, tidak dicetak). Dipasang di komposisi mulai f45, suara utuh.
- Timeline final (shared.tsx V2_TIMELINE, total 2106 f = 70,2 s): V01 0/76 (src 135), V02 76/48 (90), V03 124/75 (120), V04 199/122 (180), V05 321/195, V06 516/123 (135), V07 639/150, V08 789/758 (dibangun ulang subagent), V09 1547/230, V10 1777/329. Percepatan lewat TimeMap (Sequence from=frame-target; Freeze 4.0.380 absolut).
- Teks layar F06a dan F08a ikut v5; F06a 56 px agar satu baris muat.
- R7c (lanjutan, koreksi Irfan): "pastikan setiap text rata tengahnya sesuai ... terlalu dibawah ... keatasin lagi dikit". Aturan: teks tengah di TENGAH OPTIS = pusat bbox piksel huruf ±47 % tinggi frame. Diukur (/tmp/textbbox.py) lalu dinaikkan: Every strong idea 50,5→46,9 % (paddingBottom 76), Result 49,4→46,9 % (52), AI slop 50,0→47,0 % (64), Your tools… 49,7→46,9 % (60), Meet Tuntunly Canvas 51,6→47,0 % (−50 px; origin zoom & kursor ikut). V09/V10 dan F06a diteruskan ke subagent.
- F06a dievaluasi ulang (Irfan: "F06 perlu dievaluasi lagi dan disesuaikan sama script"): visual hanya baris teks yang menyalin VO; pesan "pile of disconnected boxes" tidak terlihat. Dikerjakan subagent D: tumpukan kartu kerja nyata + konektor putus, teks 1 baris dipendekkan. F06b sudah sesuai script (tidak diubah).

## R7d · 30 Nov 2026 — pemulihan C/D + tengah optis + end card
- Subagen C (V09/V10) dan D (F06a) gagal karena API timeout di akhir; hasil kerja mereka di PC diperiksa lewat render penuh dan dipakai (tsc v2 bersih).
- Tengah optis 47%: V02 "starts messy." paddingBottom 80, V04 "Then you bounce" paddingBottom 76, V08 "No extra AI subscription / No token markup" top -40. Terukur 46.7–46.9%.
- V10 end card diperbesar (buddy 156, wordmark 2.05, tagline 56 px, pil 42 px); baris canvas.jadisatu.cloud dihapus supaya CTA cuma satu URL sesuai VO "tuntunly.com"; kursor C diarahkan ulang ke pil.
- Render: out/r7/tuntunly_canvas_r7d.mp4 (2106 f, 70.2 s, VO v5).

## R8 · 30 Nov 2026 — kamera, transisi, sinkron VO, huruf (arahan Irfan: "gerakan kamera, transision, frame dengan audio … mengikuti panduan skill-development")
- Ukur (bedah-kamera.py) r7d vs referensi: bergerak 38 % (ref 55–91 %), gerak rata 0,36 dtk (ref 0,78–1,91), kecepatan 68,6 px/f (ref 27–34), jerk p95 88 (ref 32–54).
- Sinkron VO (kamera-gerak §Transisi: mendarat di kata pertama frasa ±3 f): V02→V03 124→106/115 ("a quick"), V04→V05 321→302 ("Most"), F06a→F06b 396→416 ("Ask"). F06a dijadwal ulang ke VO (kartu jatuh di "Most canvases", lempar di "a pile of", konektor putus di "disconnected"); F06b dipadatkan 1,2× (frame float, bukan TimeMap).
- Transisi (B13, tanpa crossfade, tanpa tipe sama berurutan): 106 X02 mask dari titik "messy." · 232 X07 seam vertikal (dunia gelap→terang) · 284–302 pan lateral ke dunia gelap F06a (latar disamakan, tanpa frame kosong) · 416 X06 whip (ganti blur+fade) · 1547 X06 whip (ganti push-through supaya tidak 2 push-through berturut dengan 1777). Komponen: src/v2/whip.tsx, src/v2/dotMask.tsx.
- Frame hidup (B10/C18/C19): kamera drawer MCP V08 ikut kursor baris per baris (sebelumnya tahan statis 6,2 dtk); V09 drift 1→1,07; SpatialAnchorCamera diberi `smooth` gaussian σ 3,6 f (kamera-gerak §Smooth camera) dipakai V02/V08.
- Hasil ukur draft r8b: jerk p95 88→75, kecepatan 69,7→61,2 px/f, bergerak 38→47 %; V02 jerk 82→32, V08 12→5. Sisa jerk di V03/V06 = whip/zoom-through yang disengaja.
- Huruf (Irfan): selain "Every strong idea" pakai huruf ala Grokbot → Inter (OFL), dipilih dari banding piksel vs teks Grokbot (Inter 400 −0,03em paling dekat lebar & bentuk G/k/t). Geist tetap untuk "Every strong idea" (V01 + render di V08) dan wordmark logo Tuntunly.
- CTA: baris canvas.jadisatu.cloud dikembalikan (REF-SPEC §2 Beat 4.4) sebagai baris sekunder kecil di bawah pil tuntunly.com.
- NEGATIF: border dashed seleksi "tools" V04 → solid (P-DASHED).

## R8 audio · 30 Nov 2026 — mix final (mode konten: suara → visual → SFX → musik)
- Musik per babak (music_fit, pilihan teratas): Babak 1 tegang "Constellations (Instrumental)" Oakside dari 123 dtk (0–21,1 dtk) · Babak 2–3 hangat/fokus "þu" bomull dari 44 dtk (21,1–51,6) · Babak 4 hangat "Seaside Siesta" Jobii dari 102 dtk (51,6–70,2). Epidemic Sound. EQ: cekungan 2,5 kHz −3 dB + saran music_fit per babak; duck automation −6 dB saat bicara (ramp 250 ms, naik hanya di jeda ≥ 0,3 dtk); level −14 dB relatif VO.
- SFX: 64 cue + bed ruang, dari kolam yang lolos sfx_vet (audio/sfx/SFX_POOL.json), satu peran satu file, cue sheet audio/render/cues.json (peran, pilar, alasan, label dengar). Cue non-aksen yang menimpa kata −2 dB; puncak cue dibatasi relatif puncak VO per pilar.
- Suara: utuh, gain 0 dB (voice_level PASS). Build: tools/audio_build_r8.py + audio/mix_plan.json.
- Gerbang: delivery_probe 6/6 PASS (−14,9 LUFS, TP −1,5 dBTP, bt709 tv, faststart) · voice_level PASS · audio_phone LULUS (harsh 0, kejelasan VO median 19,7 dB) · sfx_density tanpa catatan (0,91 cue/dtk) · NEGATIF LULUS · palette_check 3 keluarga aksen (ungu brand, merah babak AI slop, kuning sticky; disengaja).
- Penyimpangan: jendela kejelasan VO < 8 dB = 12 (acuan ≤ 5). 4 di antaranya jeda tanda pisah VO (VO diam); sisanya SFX yang sengaja jatuh di kata (whoosh 9,8 dtk, glitch 18,9, klik UI 39,5–40, checklist 48, push 59, tick 62, logo 63,2). Menurunkan cue −4 dB hanya mengurangi jadi 10 tapi SFX terdengar di HP turun 55→47/65; dipilih keterdengaran.
- Kirim: deliver/tuntunly_canvas_r8.mp4 (70,2 dtk).

## R8b · 30 Nov 2026 — koreksi Irfan (sinkron VO pembuka, transisi primitif, satu frame satu pesan, SFX per objek, end card 2 lapis)
- VO mulai f24 (bukan f45); seluruh timeline maju 21 f (total 2085). V01 ditulis kata per kata TEPAT di onset VO (Every 24, strong 33, idea 43); pra-gulung hanya caret. Kamera ikut kata (C18) → mundur (C06) → menyelam ke "idea" (C03) dan dipotong di puncak kecepatan ke "starts" raksasa V02 (bukan slide PPT).
- V03 F03c: prompt diketik "Make me a launch video", tombol kirim aktif, selam ke caret di ujung teks; judul pergi saat mengetik.
- V04: kamera fokus "five" → "different" → "tools" di onset VO, lalu zoom out; objek (komentar, chip, toolbar, export, logo) masuk satu per satu.
- V08: Copy as prompt → langsung ke tab Storyboard, prompt di-paste ke panel Claude kiri, Claude merevisi; selingan kertas teks harga dihapus, klaim jadi label MENYATU di panel Claude tepat di onset VO.
- V10: penutup jadi tiga beat berurutan (slot swap T07), maks 2 lapis: Buddy+logo → tagline → pil tuntunly.com + kursor. canvas.jadisatu.cloud dihapus (arahan Irfan menggantikan REF-SPEC).
- SFX dibangun ulang dari ~/sfx/SFXIrfan (nama file = fungsi): kata pertama, kata per kata, whoosh tiap gerak kamera, kertas, ketik, pop, klik, konfirmasi, balasan AI, sukses, label, rentetan, kurva, riser, slam, logo, ting penutup. tools/audio_build_r8b.py + audio/mix_plan_r8b.json, 118 cue + bed.
- Gerbang: delivery_probe 6/6 PASS (−14,8 LUFS, TP −1,6 dBTP) · voice_level PASS (gain 0) · audio_phone LULUS (harsh 0, median 18,2 dB, jendela < 8 dB = 6) · NEGATIF LULUS · sfx_density: kepadatan 1,70/dtk (> acuan 0,65; disengaja sesuai arahan Irfan "satu SFX untuk satu objek/visual", tanpa tabrakan < 100 ms, whoosh ≥ 1 dtk).
- Kirim: deliver/tuntunly_canvas_r8b.mp4 (69,5 dtk).

## R8c · 30 Nov 2026 — musik terdengar sepanjang video (koreksi Irfan: "musik hanya terdengar diawal lalu menghilang")
- Sebab: musik −14 dB relatif VO + duck −6 dB saat bicara, VO hampir terus-menerus → musik tenggelam setelah VO masuk; babak 2–3 (lo-fi) paling tenggelam (13–15 dB di bawah VO).
- Perbaikan: level per babak −7,5 / −6,5 / −7 dB relatif VO, duck −4 dB, ekor fade 1,2 dtk. Hasil ukur: musik 9–12 dB di bawah VO di semua bagian (0–69 dtk).
- Didengar earshot timeline (via earshot_aman.py): musik terdeteksi di 5/5 bagian, skor AST music 0,57–0,67 (r8b: 0,47–0,53).
- Gerbang: delivery_probe PASS (−14,8 LUFS, TP −1,6) · audio_phone LULUS (harsh 0, median kejelasan VO 14,2 dB; jendela < 8 dB = 14, naik karena musik lebih hadir — ditukar sadar dengan keterdengaran musik).
- Kirim: deliver/tuntunly_canvas_r8c.mp4.

## R9 audio · 30 Nov 2026 — audit forensik & perbaikan penuh audio R8c (Antigravity / Gemini)
- Temuan audit R8c (`deliver/tuntunly_canvas_r8c.mp4`, `audio_build_r8b.py`):
  1. Suara mesin berisik berasal dari `ruang-freesound-329569.wav` (85,6 % energi < 120 Hz, dengung AC/kipas konstan sepanjang 69,5 dtk), `scanning.mp3` (5×, 99,9 % energi > 2,5 kHz / flatness 1,0 seperti bunyi mesin scanner), `katapertama.mp3` + `cut.mp3` (digital buzz kasar), `pembuka.mp3` (`ES_Particle Emission` 2,2 dtk), dan `pergantianfoto.mp3` (potongan 2,6 dtk berbunyi seperti printer). (`ruang-freesound-625771.wav` juga ditolak karena mengandung suara orang bicara.)
  2. Bleed melewati batas gerak: `rentetan` 2,6 dtk di `f255/333/522/1575`, `slam` `bassdive.mp3` 2,2 dtk di `f511`, `logo` `basmenyebar.mp3` 3,0 dtk di `f1873` (menenggelamkan tagline sampai VO `-7,9 dB` di `63,5s`), serta `ketik` tetap 0,9 dtk di `f128/f156` (padahal ketik visual hanya 0,57 dtk).
  3. Gerak aktif tanpa bunyi / hilang di HP: `SFXIrfan/Woosh.mp3` (94,9 % energi < 120 Hz) tidak terdengar di HP pada 11/12 transisi (hanya 77/119 SFX audible di HP); celah kosong di V02 (`starts messy.`), V03 (`f85–f108`), V08 (`sketchDraw` `f792–f820`, `payUnderline` `f1008–f1030` = celah 3,1 dtk), dan V09 (pullback `f1654–f1684`, Render progress `f1706–f1733`).
  4. BGM R8c (`ep-constellations` → `ep-thu` → `ep-seaside-siesta`) terlalu keras (`-7,5/-6,5/-7 dB`, duck `-4 dB` → 14 jendela VO < 8 dB) dan jatuh ke lo-fi lambat saat *"Meet Tuntunly Canvas"*.
  5. Evaluasi audio unggahan `Oblivion - Grimes.mp3` (4:11, `℗ 2012 Arbutus Records / 4AD Ltd`): TIDAK dipasang karena (a) vokal perempuan + lirik bernuansa gelap mulai `0:12` menabrak pita vokal Megan, (b) tone minor-gelap bertentangan dengan arahan optimis Tuntunly (`guide/audio/GUIDE.md`), dan (c) rekaman berhak cipta komersial penuh.
- Perbaikan R9 (`tools/audio_build_r9.py` + `audio/mix_plan_r9.json` → `audio/render_r9/` → `deliver/tuntunly_canvas_r9.mp4`):
  - Bed diganti ke `phonograph-vinyl-noise-crackle-turntable-01-408c4ead.wav` (HPF 150 Hz, crossfade loop 150 ms, `-38,0 LUFS`).
  - Palet SFX diganti ke stok bersih audible di HP (Epidemic + Mixkit + Freesound CC0 + SFX bersih `SFXIrfan`) dengan dukungan `sampai_f` + `tail_ms` (setiap SFX berhenti halus tepat saat gerak visual berakhir) dan `potong=[start, end]` sesuai kontrak `sfx_span.py`.
  - BGM 3 babak instrumental (Epidemic Sound lokal `audio/music/kandidat/epidemic/`, 48 kHz; ID tercatat di `list.tsv` untuk swap HQ WAV bila perlu):
    - Babak 1 (`0,0–20,6 dtk`): `ep-radar-focus.mp3` (offset `10,0s`, `-11,5 dB`, id `6f90c76d-de15-4a4d-9d51-cbea2cbbe75f`)
    - Babak 2 (`20,6–50,87 dtk`): `ep-starting-something-new.mp3` (offset `65,0s`, `-11,5 dB`, id `e65dd800-ded8-4935-ac35-b463684e152a`)
    - Babak 3–4 (`50,87–69,5 dtk`): `ep-on-my-way.mp3` orchestral hybrid piano + strings swell (offset `50,0s`, `-11,3 dB`, id `0d14b474-c8f7-479b-8743-d92d34664505`)
    - EQ kantong VO (`-4 dB @ 2,2 kHz`, `-3,5 dB @ 1 kHz`, `-2,5 dB @ 480 Hz`), auto-RMS leveling (±3 dB), crossfade `0,6s`, duck automation `-5,5 dB` (ramp 280 ms, lookahead 80 ms), fade akhir `1,1s`.
- Verifikasi & Gerbang R9:
  - `voice_level.py`: PASS (VO `-14,9 LUFS`, gain `+0,0 dB`, crest `11,5 -> 11,5 dB`).
  - `sfx_density.py`: `tidak ada catatan` (137 cue, kepadatan 1,97/dtk, cakupan event visual 71 %, celah terpanjang 0,0 dtk).
  - `sfx_span.py`: 0 `HABIS`.
  - `audio_phone.py`: 102/138 SFX audible @ 50 %/100 %, 88/138 @ 20 %, `harsh SFX: 0`, `VO clarity median 17,6 dB` (R8c: `14,2 dB`), `windows < 8 dB: 12` (R8c: `14`; sebaran RMS musik per 3 dtk `3,0 dB`).
  - `audio_qa.py`: `I -15,3 LUFS`, `LRA 2,2 LU`, `TP -2,1 dBTP`, `silent_100ms: 0`.
  - Didengar langsung (`r9_mix.mp3`, `r9_stem_sfx.mp3`, `r9_stem_music.mp3`): bersih dari dengung mesin/scanner/glitch, BGM orchestral akhir menyatu mulus, VO dominan dan jernih.

## R10 full visual + audio + delivery · 1 Des 2026 — perbaikan visual menyeluruh + VO clarity pocket (Antigravity / Gemini)
- Audit visual 7 contact sheet (`2 fps`) R9 & juri otomatis (`tsc --noEmit`, `motion_lint.py --ketat`, `negatif_cek.py`), lalu perbaikan 10 komponen TSX di `remotion/src/v2/`:
  - `V01ToolsOpener.tsx` & `V01CloudOpener.tsx` & `narrationLine.tsx`: `PULL_FROM_ZOOM` diturunkan `1.8 -> 1.32` (`pullStart: 20, pullFrames: 24`) agar kiri `"Every"` aman dari klipping saat settle, jarak margin alat `sticky`/`pencil`/`card` dirapikan, blur-fade masuk dihilangkan (`motion_lint.py --ketat` -> 0 catatan).
  - `V03EmptySurfaces.tsx`: prompt bar disesuaikan (`w: 1640`, `fontSize: 82`, `PROMPT_TEXT_W = 910`) dan origin zoom `hold` (`W/2, H/2`) dipisah dari `dive` (`caretX`) agar `"Make me a launch video"` tidak terpotong di tepi kanan.
  - `V04BounceAndChaos.tsx`: lintasan kamera `fz`/`fy` diturunkan agar `"five / different / tools"` mendarat bersih di bawah topbar Figma; komentar biru, slider, chip, toolbar, badge ekspor, dan kursor `[1120, 1260, 1245]` digeser menjauhi pita teks; stagger linear diganti `react(idx, fps, 1.1)`.
  - `V05StaticAndClaudeDeadEnd.tsx`: `PILE_DY` digeser `-22 -> 38` dan kartu atas diturunkan agar sticky kuning `"who's it for?"` tidak menabrak kata `"disconnected"`.
  - `V06NotWeakAndChain.tsx`: `lineOpacity` selesai di `[T.lineExit, T.lineExit+4]` sebelum `.fig`/`.mp4` merge (`T.mergeStart: 104`, `T.flashStart: 108`).
  - `V08RealCanvasSimulation.tsx`: teks node Sketch ditata di `top: 52, fontSize: 42` dengan underline rapi bebas tabrakan huruf; durasi diseragamkan `135 f / 4.5s -> 55 f / 1.83s`; `DRAWER.left` `2860 -> 2980` + kamera drawer `1.48..1.52` + `tuntunly.com/mcp`; `STAGE` (`top: 274, 980x551`) diturunkan di bawah bar `Taste gates` 4-kolom agar stage bersih; kursor `Approve` digeser ke `{ x: APPROVE_C.x - 42, y: APPROVE_C.y + 18 }` (`directorScale` maks `1.05`) supaya badge `"You · director"` tidak menutup `"Export storyboard"`; stagger diganti `react(i, fps, 0.7)`.
  - `V09InteractiveProcess.tsx`: label `launch.mp4` (`fontSize: 34`) & tombol `Render` (`fontSize: 30`) dipisah agar tidak bertumbukan; `stripOut` selesai lebih awal (`T_CTRL - 7`); kursor `cP2` digeser dari teks widget.
  - `V10ClosingTypographyAndCta.tsx`: caret ungu & ghosting kata sebelumnya (`1 - fall`) dihapus, buddy diperbesar `56 -> 76`, tagline memakai `<NarrationLine fontSize={86} />` rata tengah, `MindsparkleBuddy` + `TuntunlyWordmark` ditampilkan di atas pill CTA `tuntunly.com`.
- Pemolesan audio R10 (`tools/audio_build_r10.py` + `audio/mix_plan_r10.json` → `audio/render_r10/` → `deliver/tuntunly_canvas_r10.mp4`):
  - Pengukuran dua tahap *VO clarity pocket* (`300–4000 Hz`): pass 1 pada `stem_music` (dip hingga `-10 dB`, ramp `160 ms`) lalu pass 2 pada `stem_sfx` aktif saat beririsan vokal (dip hingga `-10 dB`, ramp `140 ms`).
  - Hasil juri akhir R10:
    - `delivery_probe.py`: 6/6 PASS (`h264/High`, `yuv420p`, `bt709/bt709/bt709/tv`, `faststart`, `aac LC 48000 Hz 2 ch`, `I -14,9 LUFS`, `TP -1,6 dBTP`).
    - `voice_level.py`: PASS (`-14,9 LUFS -> -14,9 LUFS`, gain `+0,0 dB`, crest `11,5 -> 11,5 dB`, puncak `-3,4 dBFS`).
    - `audio_phone.py --gate`: LULUS (`120/138` audible @ 50 %/100 %, `105/138` @ 20 %, `harsh: 0`, `VO clarity median 16,9 dB`, `windows < 8 dB: 1` pada `+5,0 dB @ 63,5s` turun dari `13` pada `-1,1 dB`).
    - `sfx_density.py`: `tidak ada catatan` (137 cue, `1,97/dtk`, cakupan event visual `71 %`, celah tanpa SFX `0,0 dtk`).
    - `sfx_span.py`: `0 HABIS`.
    - `audio_qa.py`: `I -14,9 LUFS`, `LRA 2,3 LU`, `TP -1,6 dBTP`, `silent_100ms: 1` (`63,8s`).
    - `gerbang_produksi.sh`: exit 0.
  - Verifikasi langsung: seluruh 7 *contact sheet* (`2 fps`, 140 ubin + `f2084`) serta 3 MP3 (`r10_mix.mp3`, `r10_stem_sfx.mp3`, `r10_stem_music.mp3`) diinspeksi dan didengar langsung.

## R11 SaaS launch polish (visual, motion, kinetic SFX, BGM swells) · 1 Des 2026 — upgrade standar SaaS Launch (Antigravity / Gemini)
- Peningkatan visual & animasi (`remotion/src/lib/curves.ts`, `components/InteractiveCursor.tsx`, `v2/V01`–`V10`):
  - **Opening hook `f0–f23` (`V01ToolsOpener.tsx`):** menghilangkan jeda kosong awal lewat bingkai artboard vektor `FRAME 01 · CANVAS` + kursor `tactileArc` mengklik titik ketik sebelum kata `"Every"` (`f24`), lalu keluar dengan `DirectionalBlur` tersinkron ke perlambatan masuk `V02StartMessy.tsx` (`f0–f8`).
  - **Kohesi light/dark & container morphing (`V03`–`V05`):**
    - `V03EmptySurfaces.tsx`: mengganti hard cut dengan *container morph* transparan (`ART -> DOC -> BAR`), `buttonPress` tombol kirim `↑`, serta penghapusan fade hitam akhir agar `V01–V04` (`00:00–09,3 dtk`) mengalir utuh di tema terang (*paper/lightBottom*).
    - `V04BounceAndChaos.tsx`: mengubah `"Then you bounce"` ke `lightBottom`, menyesuaikan `fy`/`top` sehingga `"five / different / tools"` bersih penuh di bawah tab bar Figma di setiap frame, plus parallax grid dan kurva kursor `tactileArc`.
    - `V05StaticAndClaudeDeadEnd.tsx`: memindahkan jendela chat Claude ke Dark Studio (`#161420` / `#1B1826`) sehingga seluruh babak masalah `09,3–20,6 dtk` konsisten gelap tanpa kilat putih menyilaukan.
  - **Glitch & Flash Burst (`V06NotWeakAndChain.tsx`):** glitch RGB cyan/crimson + slice `clipPath` + `skewX` deterministik memakai `Math.floor(frame - T.slopPop)` di bawah `TimeMap`, parallax 3 lapis, serta SVG *starburst* & ring kejut saat merge `.fig × .mp4`.
  - **SaaS Demo Living UI & Keterbacaan Mobile (`V07`–`V10`):**
    - Kursor `tactileArc` (kurva Bézier kuadratik + kemiringan kecepatan) & mikro-animasi tekan `buttonPress` (`0,93 -> 1,025 -> 1,0` + ripple glow) di seluruh tombol.
    - `V08RealCanvasSimulation.tsx`: zoom kamera diperdekat ke node (`2,02×` dengan pegas responsif), drawer MCP (`1,66–1,72×`), dan Claude Bridge/Taste gates (`1,62–1,72×`), kenaikan font mikro (`19–22 px`), kabel SVG elastis dengan titik pulsa cahaya berjalan, elevasi kartu node aktif, serta parallax latar `0,55×`.
    - `V09` & `V10`: grid parallax, elevasi kartu, dan kontinuitas blur gerak mulus melintasi `00:57–00:58`.
- Peningkatan audio R11 (`tools/audio_build_r11.py` + `audio/mix_plan_r11.json` → `audio/render_r11/` → `deliver/tuntunly_canvas_r11.mp4`):
  - Suara kertas (`kertas-slide`/`kertas-drop`) dibatasi ketat hanya untuk 3 momen kertas/sketsa nyata (`V03` sketsa, `V05` sticky notes jatuh, `V08` gambar di node Sketch).
  - *Opening hook* mekanik + glide (`f2–f19`), *kinetic whooshes* lebih bertenaga (`-6,5` s.d. `-5,8 dB` rel VO), layer impact+glitch `AI slop` (`f511–f515`, LPF `4,5 kHz`), *flash starburst* `riser-glass` + `flash-shimmer` (`f597/f614`, tanpa kertas), kunci kabel naik nada (`ting-pluck` `0,98× -> 1,02× -> 1,05×`), *ascending triad* `Connected ✓` + chime reward, serta *BGM swell* lembut di `20,2–22,3 dtk` (`+3,8 dB`, terukur `-27,9 dB` di detik 20) dan penutup `61,6–69,45 dtk` (`+4,2/+4,4 dB`, terukur `-28,8 / -24,7 dB`).
  - Hasil juri akhir R11:
    - `tsc --noEmit`: 0 error · `motion_lint.py src/v2 --ketat`: `tidak ada catatan` · `negatif_cek.py src/v2`: `LULUS NEGATIF`.
    - `delivery_probe.py`: 6/6 PASS (`h264/High`, `yuv420p`, `bt709/bt709/bt709/tv`, `faststart`, `aac LC 48000 Hz 2 ch`, `I -14,9 LUFS`, `TP -1,7 dBTP`).
    - `voice_level.py`: PASS (`-14,9 LUFS -> -14,9 LUFS`, gain `+0,0 dB`, crest `11,5 -> 11,5 dB`, puncak `-3,4 dBFS`).
    - `sfx_density.py`: `tidak ada catatan` (`134` cue, `1,93/dtk`, cakupan event visual `69 %`, celah `0,0 dtk`).
    - `sfx_span.py`: `0 HABIS`.
    - `audio_phone.py --gate`: LULUS (`123/135` = `91,1 %` audible @ 50 %/100 %, `108/135` @ 20 %, `harsh: 0`, `VO clarity median 17,0 dB`, `windows < 8 dB: 1`).
    - `audio_qa.py`: `I -14,9 LUFS`, `LRA 2,2 LU`, `TP -1,7 dBTP`, `silent_100ms: 0`.
    - `gerbang_produksi.sh`: exit 0.


## R12 · 1 Des 2026 · Audit Independen (Claude 1), Pembacaan Aturan Skill Wajib & Tanggapan Orkestrator (Antigravity / Gemini)

### 1. Daftar aturan `skill-development` yang dibaca sebelum memperbaiki apa pun
Sumber inventaris: branch `origin/inventaris/motion-graphic-20261201` (`steward/inventory/motion-graphic-rules-2026-12-01.md`) dan file `claude/motion-graphic/references/` di `HEAD b223839f`.
- **aturan R217 (`references/audio.md` §14.10)** dibaca, isinya target stem musik berada di kisaran `-22…-25 LUFS` (tidak terkubur hingga `-31 LUFS`).
- **aturan R158 (`references/audio.md:140`)** dibaca, isinya menyebut musik `-16…-22 dB` di bawah ucapan (`konflik K10` dengan `R217`); konflik prosa tidak diubah sendiri dan diajukan ke Irfan lewat PR, sementara mix R12 menjaga musik musikal hadir sesuai acuan 3 referensi + `R217`/`R8c`.
- **aturan R176 (`references/audio.md:187`)** dibaca, isinya melarang hening digital dan melarang musik turun menjadi 0 di bawah klip (jeda ditopang room tone halus, bukan crackle kasar).
- **aturan R112 (`references/audio.md:11`, Lantai E25)** dibaca, isinya musik mengikuti tempo & suasana per babak (`music_fit.py`), bed ada sejak frame 0, dan ducking memakai automation ber-ramp `>= 250 ms` (bukan kompresor atau pemotongan mid brutal).
- **aturan R113 (`references/audio.md:12`, Lantai E25a)** dibaca, isinya SFX harus terdengar dan nyaman di speaker HP tanpa desis/harshness dan bed `<= -35 LUFS` tanpa distorsi.
- **aturan R205 (`references/audio.md:313-315`)** dibaca, isinya larangan auto-gain/pompaan di jeda dan urutan wajib: normalisasi loudness musik dulu sebelum automation ducking ber-ramp `>= 250 ms`.
- **aturan R210, R211, R215, R218 (`references/audio.md` §14.10)** dibaca, isinya konsistensi stem VO `-14…-16 LUFS`, bed `-36 LUFS`, SFX terukur relatif VO tanpa menenggelamkan musik, dan kurva HP.
- **aturan R054 (`references/alur-teknis.md:66`)** & **aturan R180 (`references/audio.md:204`)** dibaca, isinya pemilihan musik dengan `music_fit.py` sambil mendengar preview + ukur metrik nyata (level R8c yang disetujui pemilik tidak boleh dibalik diam-diam oleh metrik).
- **aturan R792 (`references/three-segment-gate.md:30`)** dibaca, isinya **Gerbang kedip teks per frame wajib**: melarang `DULUAN HILANG` (teks tidak boleh hilang sebelum VO selesai mengucapkan kata terakhirnya `+ 0,25 dtk`).
- **aturan R608 (`references/pola-salah.md:63`, S-T12)** & **aturan R779 (`references/teks.md:120`)** dibaca, isinya teks tidak boleh hilang sebelum sempat dibaca/diucapkan (selain batas `three-segment-gate.md:30`, keduanya dicatat dalam konflik K13 di inventaris).
- **aturan R171 (`references/audio.md:171`)** dibaca, isinya SFX kata/objek tidak pernah mendahului onset visualnya (`@30 fps`).
- **aturan R477 (`references/kamera-gerak.md:56`, B13)** & **aturan R609 (`references/pola-salah.md:68`, S-V1/S-V12)** dibaca, isinya transisi lahir dari logika ruang, **nol crossfade polos** (kecuali micro-blend `<= 4 f` di puncak zoom `>= 3x`), dan tidak boleh memakai crossfade/dissolve untuk ganti halaman UI.
- **aturan R479 (`references/kamera-gerak.md:88`)** & **aturan R089 (`references/analysis-qa.md:104`)** dibaca, isinya variasi transisi non-monoton, blur-in-place maksimal 1x, dan transisi dipicu di akhir frasa VO.
- **aturan R465 & R468 (`references/kamera-gerak.md:6,9`)** dibaca, isinya larangan flat frame (`> 2 dtk` diberi gerak kamera disengaja), jeda baca `>= 4 dtk` sesudah UI reveal lalu pan/push tegas.
- **aturan R347 (`references/build.md`)** & **aturan R422 (`references/direction.md`)** dibaca, isinya anggaran fokus & jumlah penanda per frame agar tidak berlebih.
- **aturan R167 (`references/audio.md:164`)**, **aturan R170 (`references/audio.md:170`)**, **aturan R173 (`references/audio.md:181`)**, **aturan R174 (`references/audio.md:183`)**, **aturan R197 (`references/audio.md`)** dibaca, isinya whoosh **hanya** untuk gerak cepat terlihat, **satu event satu bunyi** (tanpa layering), **satu file = satu peran bermakna**, UI micro-pop hanya pada perubahan state bermakna, dan wajib lolos `sfx_density.py`.
- **aturan R375 (`references/direction.md:56`)**, **aturan R728 (`references/storyboard.md:88`)**, **aturan R737 (`references/storyboard.md:138`)**, & **aturan R937 (`RETRO.md:61`)** dibaca, isinya antarmuka produk dan merek publik (Claude) **wajib tampil autentik sesuai UI aslinya**, proses yang dianimasikan harus proses yang benar-benar terjadi (`Copy as a prompt` menyalin anotasi perbaikan UI → paste ke chat Claude → Claude eksekusi), dan dilarang menyuntik klaim marketing/harga ke dalam chat UI pihak ketiga.
- **aturan R013 (`SKILL.md:31`, NEGATIF 6)**, **aturan R744 (`references/teks.md:6`)**, & **aturan R339 (`references/copywriting.md`)** dibaca, isinya keputusan per beat (`TEKS | VISUAL | MENYATU`) tidak boleh menyuntik teks klaim harga ke UI pihak ketiga secara tidak logis.
- **aturan `references/revisi.md`** dibaca, isinya revisi dilakukan satu putaran terarah terhadap keluhan pemilik, bagian yang sudah disetujui tetap utuh, dan ukuran perubahan dicatat sebelum/sesudah.

### 2. Ringkasan Audit Independen Claude 1 (`qc/audit_r11_claude1.json`) & Sikap Orkestrator
Audit lengkap tersimpan verbatim di `projects/tuntunly-canvas/qc/audit_r11_claude1.json`:
1. **Kesalahan #1 (`gerbang_salah`)**: Sepakat penuh. Bukti terkonfirmasi: `audio_build_r11` menumpuk `-11.2 dB` + 3 notch EQ mid + `-5.8 dB` duck + Pass-1 pocket sampai `-10 dB` (`stem_music -31.3 LUFS`), plus vinyl crackle `-38.5 LUFS` + SFX `-27.0 LUFS`; `audio_phone.py --gate` hanya memeriksa `harsh == 0` dan `median VO clarity >= 8 dB` sehingga BGM hilang justru menghasilkan skor clarity tinggi (`17.0 dB`). Tindak lanjut R12: gerbang di `audio_phone.py` ditambah batas bawah BGM (`mu_lufs` & `mu_lufs - vo_lufs`), larangan `mu_lufs < sfx_lufs`, dan batas silent window musik; di mix R12 vinyl crackle dibuang dan BGM dinaikkan ke kisaran R8c/referensi.
2. **Kesalahan #2 (`skill_tidak_dibaca`)**: Sepakat penuh. Bukti terkonfirmasi: `F08A_WORDS` memakai offset manual `lineStart+1..+28` yang terlalu cepat & `lineExit 99` + `TimeMap 135/123` membuat teks lenyap di global `f585..589`, padahal `"language."` di `words_v5.json` berakhir di `f609.6`. Tindak lanjut R12: turunkan timestamp kata dari `words_v5.json`, tahan teks hingga `>= f612` (`> f609.6`), dan buat gerbang `vo_scene_sync.py`.
3. **Kesalahan #3 (`skill_tidak_dibaca`)**: Sepakat penuh. Tindak lanjut R12: hapus `seamT` dolly-blur di `V07` dan `seamInBlur` di `V08`, lakukan switch langsung ke halaman kanvas baru tanpa fade, dan tambah cek blur/crossfade batas Sequence di `motion_lint.py`.
4. **Kesalahan #4 (`penilaian_aset`)**: Sepakat penuh. Tindak lanjut R12: ganti `<div>` kotak oranye menjadi SVG path marker organik di bawah descender tepat pada `"you already pay for"`, pilih 1 file SFX marker/sweep non-angin yang terdengar di HP 50% (satu event satu bunyi sesuai `R170`), dan perkuat `sfx_density.py role_issues` + `audio_phone.py`. (Catatan: untuk `audio.md` §14.8 `R170`, kita menjaga satu file lengkap tanpa layering dua file).
5. **Kesalahan #5 (`skill_tidak_dibaca`)**: Sepakat penuh. Tindak lanjut R12: satukan board + sidebar chat Claude ke dalam satu dunia `<SpatialAnchorCamera>` di mana chat Claude sudah terbuka di kiri sejak frame 0, dan setelah `Copy as prompt` kamera cukup pan halus ke kiri tanpa zoom-blur/crossfade.
6. **Kesalahan #6 (`penilaian_aset`)**: Sepakat penuh. Tindak lanjut R12: hapus `"Your Claude plan"` & `"0% token markup"` dari dalam chat Claude (pindahkan info harga VO ke elemen Tuntunly di luar chat), bangun ulang sidebar chat sesuai UI `claude.ai` asli + alur nyata `Copy as a prompt` (anotasi revisi UI → paste prompt → Claude merespons & mengedit Frame 01).

### 3. Hasil Eksekusi & Verifikasi R12 (1 Des 2026)

#### Ringkasan Perbaikan 6 Kesalahan R11 -> R12
1. **BGM & Audio (#1)**: Mengganti `ep-radar-focus` (`cent=415 Hz`) menjadi `ep-constellations.mp3` (`offset=123.0`, `117.5 BPM`, `cent=1398 Hz`), membuang `phonograph-vinyl-noise-crackle` (`flat=0.078`) dan memakai room tone `ruang-freesound-625771.wav` (`-44.0 LUFS`, `flat=0.00099`), mengganti 3 notch EQ brutal dengan 1 pocket ringan `-3.0 dB @ 2.4 kHz (Q=1.0)`, ducking `-3.5 dB` (`ramp >= 250 ms`), dan membatasi Pass-1 pocket musik maksimal `-1.5 dB` (`audio_build_r12.py` + `audio/mix_plan_r12.json`).
2. **VO vs Teks 019–020 (#2)**: `V06NotWeakAndChain.tsx` disinkronkan ke `words_v5.json` (`F08A_WORDS [55, 70, 80, 88, 95, 98, 107]`, `lineExit 128`, `mergeStart 128`, `flashStart 129`, `wash [131, 134]`), menjaga `"language."` tajam melewati `f609.6` sampai `f611.6`.
3. **Klik `+ Add a note` (#3)**: `V07MeetTuntunly.tsx` menghapus `seamT` (zoom `3.2x`) dan `uiBlur` fade-out; mulai `local 110` halaman UI langsung berganti ke papan Canvas baru (`1.92x` pada `N1`) dan tersambung mulus ke `V08 f0` tanpa `seamInBlur`.
4. **Garis Oranye `"you already pay for"` (#4)**: `V08RealCanvasSimulation.tsx` mengganti `<div>` kotak menjadi kurva `<svg>` stroke organik dengan ujung membulat di bawah descender huruf (`f242..276`), dipasangi SFX khusus non-angin `v17_glide_2.mp3` (`pilar: taktil`, `peran: garis-sorot`) di `f1010..1044`.
5. **Kamera Pan Kiri Copy as a Prompt (#5)**: Menyatukan `ClaudeSidebar` (`x: 0..640`, terbuka sejak frame 0) dan papan node Tuntunly ke dalam **satu `<SpatialAnchorCamera>`** tanpa `pushBoard`/`swap`/`storyBlur`. Setelah klik `Copy as a prompt` (`f428`) pada 2 pin catatan `Frame 01`, kamera pan mulus ke kiri (`1.24x`) sehingga chat Claude dan `Storyboard · Frame 01` tampil berdampingan.
6. **UI Claude Asli & Pemisahan Harga (#6)**: Menghapus `"Your Claude plan"`, `"0% token markup"`, `"MCP WRITE"`, `"YOU · PASTED FROM COPY AS PROMPT"`, dan daftar `BUILT-IN DESIGN RULES` dari dalam chat Claude; mengganti `ClaudeSidebar` menjadi UI `claude.ai` (`#FAF9F5`, composer `+`, `Sonnet 5.5`, mic, tombol `#C16248 ↑`, bubble `#F0EEE7`, block tool `tuntunly_mcp · apply_frame_revision`) sementara Frame 01 berubah live dan chip harga tampil di papan/topbar Tuntunly di luar chat.

#### Perbandingan Audio R11 vs R12
| Metrik | R11 | R12 | Referensi (`faisalintech` / `invideo` / `addxstudio`) |
| --- | --- | --- | --- |
| VO (`stem_vo`) | -14.9 LUFS | -14.9 LUFS | — |
| BGM (`stem_music`, build / `audio_phone`) | -31.3 / -32.1 LUFS | -24.3 / -25.2 LUFS | ~-23.8..-25.5 dBFS di jeda |
| BGM relatif VO | -16.4 / -17.2 dB | -9.4 / -10.3 dB | — |
| SFX (`stem_sfx`, build / `audio_phone`) | -27.0 / -28.2 LUFS | -30.1 / -31.2 LUFS | — |
| Selisih `SFX - BGM` | +3.9 LU (SFX menang) | -6.0 LU (BGM dominan) | — |
| `phone_mu_vs_vo` (320-11kHz) | -22.7 dB (mati) | -14.5 dB | ~-10..-15 dB |
| Mix akhir (`I` / `LRA` / `TP`) | -14.9 LUFS / 2.2 / -1.7 dBTP | -14.8 LUFS / 2.1 / -1.5 dBTP | -14.2..-14.5 LUFS |
| `abrupt_drops` (`audio_qa`) | 41 | 12 | — |

#### Output Verifikasi Verbatim (Semua Lulus Exit Code 0)
```
$ tsc --noEmit -> EXIT 0
$ motion_lint.py remotion/src/v2 --ketat -> tidak ada catatan (EXIT 0)
$ negatif_cek.py remotion/src/v2 -> ringkasan: 18 berkas permukaan, 0 error, 0 warn, 58 info -> LULUS NEGATIF (EXIT 0)
$ gerbang_produksi.sh . audio/render_r12:
  GERBANG audio_phone: LULUS (harsh 0, median VO clarity 13.1 dB, BGM -25.2 LUFS, sfx-mu -6.0 LU)
  GERBANG vo_scene_sync: LULUS (11 adegan)
  sfx_density --ketat: durasi 69.5 dtk · cue 136 · kepadatan 1.96/dtk · event visual 113 · cakupan 73 % · tidak ada catatan
  RC=0
$ delivery_probe.py deliver/tuntunly_canvas_r12.mp4:
  PASS codec h264 / High | PASS pix_fmt yuv420p | PASS warna bt709/bt709/bt709/tv
  PASS faststart moov sebelum mdat | PASS audio aac LC 48000 Hz 2 ch | PASS loudness I -14.8 LUFS, TP -1.5 dBTP
  RC=0
$ voice_level.py vo/tuntunly_canvas_vo_megan_v5.mp3 audio/render_r12/stem_vo.wav:
  sumber -14.9 LUFS -> hasil -14.9 LUFS (gain +0.0 dB) · crest 11.5 -> 11.5 dB · puncak -3.4 dBFS -> PASS (RC=0)
$ test_r11_regression.py --r11-audio audio/render_r11 --r12-audio audio/render_r12 --r11-scenes qc/r11_baseline_scenes.json --r12-scenes qc/scene_timing_r12.json --words vo/words_v5.json:
  R11 audio_phone (wajib GAGAL) | rc=1 -> PASS
  R12 audio_phone (wajib LULUS) | rc=0 -> PASS
  R11 vo_scene_sync (wajib GAGAL) | rc=1 -> PASS
  R12 vo_scene_sync (wajib LULUS) | rc=0 -> PASS
  RC=0
```

- Deliverable MP4: `deliver/tuntunly_canvas_r12.mp4` (28 MB, juga disalin ke `/Users/igedeirfankusumaputra/Documents/Khusus Editing/KhususAG/tuntunly_canvas_r12.mp4`)
- Bukti visual R11 vs R12: `qc/proof_r11_vs_r12/proof_01_f608_language.jpg` s.d. `proof_04_f1240_f1315_claude.jpg`
- Catatan akhir: keputusan **PASS/LULUS video R12 sepenuhnya milik Irfan**.

## R13 · 1 Des 2026 · Perbaikan Akar Masalah di `skill-development` Pusat, Gerak Vektor Hidup, Kontinuitas Kamera, Hitbox Kursor & Penebalan SFX Kinetik

### 1. Perbaikan Pusat (`perbaikan/gerbang-dari-r11` -> PR #14)
- `references/kamera-gerak.md` (§Disiplin gerak lanjutan): kontinuitas kamera tanpa stop-start (`dampTrack`), larangan transisi PPT (`scale >= 3x + fade-in`), satu sumber geometri kursor (hitbox lock), dan gerak sekunder hidup pada elemen vektor DOM/SVG (bukan membeku seperti PNG).
- `references/pola-salah.md`: tambah `S-V18..S-V22` dan `S-A13`; `references/teks.md`: kedekatan optis teks–objek & pembuatan progresif; `SUMBER.md`: asal-usul aturan.
- `scripts/juri/motion_lint.py`: tambah aturan otomatis **`ppt zoom fade`** (terbukti menolak `V07MeetTuntunly.tsx` R12 `exit 1` dan meloloskan whip-pan R13 `exit 0`), ditambah tes unit baru di `scripts/tests/test_r11_regression.py` (`148 tests OK`, `tools/sumber_cek.py: 0 tanda sumber di 446 file`).

### 2. Perbaikan Video `tuntunly-canvas` R13
- **Bukti Arsitektur (Bukan PNG Datar):** Tidak ada adegan `remotion/src/v2/` yang memperlakukan frame sebagai PNG tunggal datar (satu-satunya `<Img>` hanya ikon merek kecil di `shared.tsx:162`); huruf, alat (`playhead`, `crop`, `sticky`, `select`, `play`, `pencil`, `spark`), 11 lingkaran tepi, zigzag, panah, dan burst adalah komponen DOM/SVG vektor terpisah.
- **`V01ToolsOpener.tsx`:** Menghidupkan semua elemen vektor setelah masuk — orbit 2D & morph lingkaran <-> squircle (`DOTS`), burst biru berputar & berdenyut, panah hijau memantul elastis, zigzag bergoyang halus, plus gerak sekunder alat huruf (`playhead` scrub, `crop` napas, `sticky` goyang, `play` denyut, `pencil` menulis, dual `spark` berputar berlawanan).
- **`V05StaticAndClaudeDeadEnd.tsx`:** Menurunkan `NarrationLine` `"A pile of disconnected boxes."` dari `top: 92` -> `196` (`PILE_DY 38 -> 18`) agar dekat menyatu dengan objeknya, serta menjaga kabel putus berayun kontinu.
- **`V07MeetTuntunly.tsx`:** Menghapus transisi PPT (`openerScale 4.2x` + `openerOpacity` + `uiTransition` fade-in) dan menggantinya dengan **whip-pan kamera sinematik** (`frame 52..63`, `CURVE.whip` + `perspective(1600px) rotateY`).
- **`V08RealCanvasSimulation.tsx`:** `N1 Sketch · F01` kini mulai kosong bertanda caret (`f0`) lalu menulis `"Every strong idea"` progresif (`f2..24`) & menggambar sketsa live (`f18..48`); menghapus micro-key stop-start di MCP Drawer & hop `0->12` menjadi satu aliran kamera kontinu (`smooth={4.4}`).
- **`V09InteractiveProcess.tsx`:** Hitbox lock dari konstanta tombol widget `Style` & `Export`: klik tepat di tengah **`Semibold`** (`f46`), **`Focus`** (`f82`), **`Export`** (`f116`), dan **`Render`** (`f176`), dengan kurva mundur–dorong tumpang-tindih tanpa henti kaku.
- **Audio R13 (`tools/audio_build_r13.py` + `audio/mix_plan_r13.json`):** Mempertahankan BGM `-24.4 LUFS` & bed `-44.0 LUFS`, menebalkan word-by-word `"Every / strong / idea"` (`f24/33/43`, `-5.8 dB`), `verdict-hit` sub bass di `"Result"` (`f496`, `-5.5 dB`), glitch `"AI slop"` kuat (`f515`, `-4.5 dB`), whip-pan `f672`, serta ketik & goresan pensil live `f770/f786`.

### 3. Verifikasi R13 (Semua Exit Code 0)
- `tsc --noEmit`: `EXIT 0` | `motion_lint.py remotion/src/v2 --ketat`: `tidak ada catatan` (`EXIT 0`)
- `gerbang_produksi.sh . audio/render_r13`: **`RC=0`** (`audio_phone LULUS`: `harsh 0`, `VO clarity median 12.8 dB`, `BGM -25.2 LUFS`, `SFX -30.4 LUFS`, `sfx-mu -5.1 LU`, `66/138 SFX audible @50% phone`, `phone_mu_vs_vo -14.5 dB`, `silent_win 0/69`, `flatness 0.0000`; `vo_scene_sync LULUS (11 adegan)`; `sfx_density --ketat: tidak ada catatan`)
- `delivery_probe.py deliver/tuntunly_canvas_r13.mp4`: **`RC=0`** (`h264/High`, `yuv420p`, `bt709/bt709/bt709/tv`, `faststart`, `aac 48000 Hz`, `I -14.8 LUFS`, `TP -1.6 dBTP`)
- `voice_level.py`: **`PASS` (`RC=0`)** | `audio_qa.py`: **`RC=0`** (`abrupt_drops 12`) | `test_r11_regression.py` (R11 vs R13): **`RC=0`**
- Deliverable MP4: `deliver/tuntunly_canvas_r13.mp4` (`28M`, disalin ke `/Users/igedeirfankusumaputra/Documents/Khusus Editing/KhususAG/tuntunly_canvas_r13.mp4`) & bukti `qc/proof_r12_vs_r13/*.jpg`.
