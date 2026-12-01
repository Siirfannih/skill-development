# REPORT · TASK-R7-bgm · D-460

**Hasil terbaru: [Ronde 2](#ronde-2), TASK-R7-bgm-r2: QA teknis PASS, 13/13 pemeriksaan.** Pembuka Holiday Party 119–120 BPM; bed tiap babak −24,84…−23,61 LUFS; median kejernihan 14,61 dB; true peak WAV/AAC −1,10/−1,06 dBTP. [Mix terbaru](../audio/r7/mix_final_bgmbaru.wav) · [mux uji terbaru](../audio/r7/cek_final_bgmbaru.mp4).

Bagian sebelum **Ronde 2** berikut adalah riwayat Ronde 1, termasuk angka peak dan perintah verifikasi lama.

**Siap ditinjau. QA teknis TASK lolos, 12/12 pemeriksaan.** Dua track lokal mengganti bed R4; suara dan SFX R6 tetap ×1,0. Pratinjau dipasang pada visual R6 sesuai TASK.

- [Pratinjau BGM baru](../audio/r7/pratinjau_bgmbaru.mp4)
- [Stem musik R7](../audio/r7/stem_musik_r7.wav)
- [Mix BGM baru](../audio/r7/mix_r7_bgmbaru.wav)
- [Mix BGM lama, salinan persis R6](../audio/r7/mix_r7_bgmlama.wav)
- [Pembangun](../audio/r7_bgm.py), [verifikasi](../audio/r7/verification.json), [grafik level](../audio/r7/qa_levels.png)

**Batas QC publikasi:** true peak WAV **-0.3 dBTP** dan AAC **-0.3 dBTP**, sehingga gerbang master −1 dBTP belum lolos. Puncak sampel yang diminta TASK sudah lolos. Laporan R6 mencatat −0,2 dBTP pada basis lama. Detail ini diteruskan kepada Sutradara sebelum master publikasi.

## Cakupan dan dasar pilihan

Ledger **D-460**, “BGM terlalu slow dan kurang cocok”: hanya BGM baru, mix pembanding, mux, kredit, dan bukti di `audio/r7/`. `handoff/R7-BERSAMA.md`, merek siirfan, dan `REPORT-R6-audio.md` dibaca. `profil_cek.py` LULUS. Pemeriksaan awal repo sudah dilakukan Sutradara menurut handoff; tidak menjalankan doctor --fix, PETA, commit, atau push repo proyek.

`pace_read.py` pada visual R6: **83,817 dtk; 3,3 kata/detik; gerak 6,0; 48 event visual/menit; 5 hard cut = 3,6/menit. Kategori energi, 100–140 BPM.** Hard cut tidak mewakili seluruh gerak UI. `edit/words.json` memakai `s/e`; salinan `words_pace.json` memakai `start/end` agar alat bisa membaca waktu yang sama. Sumber asli tetap.

Pilihan: **Relax, Peyruis**, untuk lega-bangga, tokoh, parodi, dan penutup; **Holiday Party, Infraction**, untuk fokus UI, kartu angka, dan puncak kerja agen. Tempo grid sumber terukur **105,00 / 117,99 BPM**. Aransemen hasil bergerak sekitar **102–120 BPM**, dengan pitch dipertahankan; suara tetap ×1,0.

## Kandidat, 20 judul dari dua sumber

Katalog `Asset/musik/MUSIK.md`, kredit proyek, `~/sfx`, dan bank lokal ditelusuri. Bank yang dipakai: **YouTube lokal** di `~/work/behindwork/groups/{S1,S3}/music/` beserta `SOURCES.md`, dan **Epidemic lokal** di `~/work/behindwork/music/epidemic/`. Berkas sumber hanya dibaca. Kandidat dianalisis dari potongan 40 dtk, bukan nama genre pada berkas.

BPM tabel adalah keluaran `music_fit.py`; kunci adalah **estimasi chroma STFT + korelasi profil**, bukan metadata komposer. `(?)` berarti selisih dua estimasi teratas <0,05. Nilai mentah dan hash sumber ada di [candidates.json](../audio/r7/candidates.json) dan [key_estimates.json](../audio/r7/key_estimates.json).

| Judul · artis | Sumber | Offset sumber | BPM alat | Estimasi kunci | Skor | Putusan awal pada level rencana |
|---|---|---:|---:|---|---:|---|
| [Energy · Bensound](https://www.youtube.com/watch?v=rfYbb6WcX1Y) | YouTube lokal | 24–64 s | 117.5 | F major | 100 | masking / dinamika |
| [Feel Good · MBB](https://www.youtube.com/watch?v=wIDKJeLXO5Q) | YouTube lokal | 30–70 s | 123.0 | G major (?) | 100 | masking / dinamika |
| [Champagne Ocean · Ehrling](https://www.youtube.com/watch?v=K1kz8Wf4Wts) | YouTube lokal | 25–65 s | 123.0 | D minor | 100 | masking / dinamika |
| [Movements · Vexento](https://www.youtube.com/watch?v=cxp6FQ0LLtg) | YouTube lokal | 30–70 s | 123.0 | E minor | 91 | masking / dinamika |
| [Holiday Party · Infraction](https://www.youtube.com/watch?v=oD8Bqq8ldgI) | YouTube lokal | 24–64 s | 117.5 | A minor (?) | 100 | PAKAI + EQ |
| [Relax · Peyruis](https://www.youtube.com/watch?v=R74UaQUr1Hw) | YouTube lokal | 24–64 s | 103.4 | A minor | 87 | PAKAI + EQ |
| [Keep Going · Dyalla](https://www.youtube.com/watch?v=2Uq-0CUZ5jk) | YouTube lokal | 24–64 s | 107.7 | D major (?) | 80 | PAKAI |
| [Ascend · Declan DP](https://www.youtube.com/watch?v=wJi7WTRcrUo) | YouTube lokal | 25–65 s | 129.2 | G major | 93 | masking / dinamika |
| [Daydream · Infraction](https://www.youtube.com/watch?v=N1C9gq_554c) | YouTube lokal | 10–50 s | 89.1 | A major | 91 | gugur bpm |
| [Sydney’s Skyline · ALBIS](https://www.youtube.com/watch?v=C9b6YoU5GLc) | YouTube lokal | 24–64 s | 117.5 | B major | 80 | PAKAI |
| [Something Elated · Broke For Free](https://www.youtube.com/watch?v=kxh4S2A8Q4U) | YouTube lokal | 32–72 s | 117.5 | D major (?) | 100 | masking / dinamika |
| [Kyoto · Pratzapp & Another Kid](https://www.youtube.com/watch?v=798Z_3O8r38) | YouTube lokal | 24–64 s | 99.4 | E major (?) | 88 | gugur bpm |
| [Sthlm Sunset · Ehrling](https://www.youtube.com/watch?v=uoEhoGt4mIw) | YouTube lokal | 25–65 s | 123.0 | E minor | 100 | masking / dinamika |
| [Funkorama · Kevin MacLeod](https://www.youtube.com/watch?v=dmIO-dT5BFw) | YouTube lokal | 24–64 s | 99.4 | D major (?) | 100 | gugur bpm |
| [What Comes Next · Ice Cream Cult](https://www.youtube.com/watch?v=Fh7UyRKXPFE) | YouTube lokal | 24–64 s | 89.1 | C# minor | 91 | gugur bpm |
| [Funky Element · Bensound](https://www.youtube.com/watch?v=zDWZUugBGQc) | YouTube lokal | 24–64 s | 95.7 | C minor | 97 | gugur bpm |
| Lens Flare 3 · Peter Sandberg | Epidemic lokal | 24–64 s | 117.5 | C# major | 80 | PAKAI |
| Closer (Instrumental) · Kylie Dailey | Epidemic lokal | 24–64 s | 92.3 | F major | 82 | gugur bpm |
| I Will Be Ok (Instrumental) · OTE | Epidemic lokal | 24–64 s | 86.1 | D# major | 82 | gugur bpm |
| Open Road · Lennon Hutton | Epidemic lokal | 24–64 s | 99.4 | D# major (?) | 80 | gugur bpm |

Profil resmi energi tetap: BPM 100–140, onset 3–8/s, skor ≥70, dan SNR minimum 12 dB. Pada level uji standar −22 LUFS mono, seluruh kandidat menutupi suara; hasil tersebut disimpan di `music_fit_raw.json`. Pengujian kedua memakai **level rencana −30,5 LUFS mono, sekitar −27,5 stereo**, dalam salinan profil lokal. Hanya nilai level berubah; seluruh ambang kecocokan dan SNR tetap, dibuktikan `profile_delta.json`. Alat dan profil resmi tidak diubah.

Sumber Epidemic juga diperiksa lewat ID3: Lens Flare 3 = contemporary classical/romantic; Closer = indie folk; I Will Be Ok = pop/sentimental; Open Road = ambient/suspense. Metadata ini ikut menjelaskan kenapa mereka kalah untuk brief modern, percaya diri, dan playful. Tempo mesin pada instrumen non-drum dapat ambigu.

## Potongan terpilih yang benar-benar digunakan

Offset dipilih ulang untuk melewati breakdown. `music_fit.py` dijalankan kembali pada **22 potongan dari 20 judul**: 18 kandidat lain + empat potongan terpilih. Pool ≥8 dan dua sumber lolos; `earshot rank` aktif, tanpa `--no-earshot`. [Hasil dan alasan per fitur](../audio/r7/logs/music_fit_used_offsets.log).

| Potongan | Sumber asli | Timeline | BPM alat | Estimasi kunci | Skor | SNR uji sebelum EQ |
|---|---|---|---:|---|---:|---:|
| relax_open | 55.730–78.844 s | 0.00–23.600 s | 103.4 | A minor | 90 | 10.8 dB, PAKAI + EQ |
| holiday_main | 112.436–142.946 s | 23.60–53.900 s | 117.5 | A minor | 100 | 9.2 dB, PAKAI + EQ |
| holiday_drive | 32.094–50.400 s | 53.90–72.100 s | 117.5 | A minor (?) | 100 | 9.2 dB, PAKAI + EQ |
| relax_close | 56.557–68.582 s | 72.10–83.817 s | 103.4 | A minor | 84 | 10.8 dB, PAKAI + EQ |

**Holiday Party memperoleh skor tertinggi, 100, untuk kedua potongan utama.** Kandidat lain yang sama-sama mendapat 100 membutuhkan penurunan level/EQ lebih besar pada level rencana. **Relax 90/84** dipilih untuk pembuka dan CTA: lebih ringan dan kurang terang, sesuai ruang bagi tokoh dan punchline; groove tetap >100 BPM. Skor yang lebih rendah berasal dari kecerahan di bawah profil energi, dengan alasan per babak ini dicatat, bukan diabaikan.

`earshot describe` pada potongan terpilih: Relax mengarah ke playful/quirky (z +3,5), confident (z +3,3); Holiday Party confident/cool (z +4,1). AudioSet teratas = Music/House/Dance/Disco; Speech/Singing tidak muncul pada label teratas. [Relax](../audio/r7/describe_relax_used.json), [Holiday Party](../audio/r7/describe_holiday_used.json).

| Klaim | Sumber yang mendukung | Perbedaan sumber | Putusan |
|---|---|---|---|
| Groove modern dan percaya diri | `earshot`, BPM, onset 5,1–6,7/s | Halaman Infraction menyebut funk rock, model menyebut house/tech-house | Sebut funk/electronic groove; label genre mesin bukan fakta mutlak |
| Pembuka/penutup playful | `earshot`, katalog Peyruis dance/funky, groove sumber 105 BPM | Kecerahan Relax lebih rendah dari profil energi | Dipakai untuk konteks ringan, Holiday Party membawa puncak |
| BGM baru lebih dekat ke brief | A/B stem musik lokal: z lama -0.23, baru +2.45 | Penilaian model; selera tetap ditinjau Sutradara/Irfan | Bukti pendamping, bukan persetujuan kreatif. [A/B](../audio/r7/ab_music.json) |

## Alasan per babak

| Pesan | Maksud | Alasan pilihan | Bentuk audio |
|---|---|---|---|
| 0–4,3: finally selesai | Lega dan bangga | Mulai bergerak sejak frame 0, tanpa intro lambat | Relax dari groove stabil, ketukan pembuka pada FINALLY |
| 4,3–13,8: workflow dan tokoh | Ringan dan akrab | Perkenalan tokoh dan candaan memerlukan ruang | Relax; musik turun 0,7 dtk sebelum DECISION |
| 13,8–23,6: AI slop/viral | Parodi konten yang berlebihan | Kontras cukup dari warna bunyi; groove tidak putus | Relax diberi campuran bandwidth lebih sempit; stop-down sebelum “putus-putus” |
| 23,6–36,3: app Claude, cara dibalik | Penjelasan terasa terarah | Groove rapat, midrange diberi ruang untuk kata | Holiday Party, level UI 1 dB lebih rendah |
| 36,3–53,8: workflow, balik modal, kartu | Percaya diri dan lucu | Dorong energi saat manfaat dan angka muncul | Holiday Party naik relatif 1,5 dB dari bagian UI |
| 53,9–72,1: lintas agent dan workflow | Puncak kerja | Potongan drum yang stabil menjaga dorongan | Potongan baru Holiday Party pada ketukan 53,9; stop-down sebelum 57,0 |
| 72,1–76,4: Blender 100% FULL AI | Reveal hasil | Ruang sebelum hero, lalu kembali ke ketukan | Kembali ke Relax di 72,1; stop-down sampai hit 72,6 |
| 76,4–83,817: IG dan gratis | CTA ringan, satu punchline akhir | Kembali ke motif pembuka lalu menutup | Relax; stop-down 81,95–82,65, ketukan “gratis”, ekor 1,167 dtk |

## Sambungan, stop-down, dan ketukan

Track berganti pada **23,6 dan 72,1 dtk**; pada **53,9** Holiday Party berpindah ke frasa baru dari track yang sama. Sambungan memakai handle, crossfade musik 90 ms dan pencocokan ketukan dengan atempo. Semua perubahan ini hanya pada musik.

Stop-down nominal masing-masing **0,7 dtk**: **11,30–12,00; 22,10–22,80; 56,30–57,00; 71,90–72,60; 81,95–82,65**. Gain musik turun 6 dB dengan campuran low-pass 480 Hz; musik tetap berbunyi. Duck ucapan maksimum 1,5 dB dengan envelope 510 ms. Level sumber diratakan sebelum ducking, termasuk penguatan bass asli rekaman pada lembah pendek, agar bed tidak kosong; tidak ada pad sinus/noise atau track ketiga.

Ketukan terukur dari stem R7 terbaru dengan onset detector 5,8 ms; tanda negatif berarti lebih awal. Satu frame = 33,367 ms.

| Momen | Target | Onset musik terdeteksi | Selisih |
|---|---:|---:|---:|
| FINALLY | 0.850 | 0.830 | -19.9 ms |
| DECISION | 12.000 | 11.981 | -18.5 ms |
| putus-putus | 22.800 | 22.814 | +13.6 ms |
| join 23.6 | 23.600 | 23.586 | -14.3 ms |
| join 53.9 | 53.900 | 53.894 | -6.5 ms |
| LINTAS AGENT | 57.000 | 56.976 | -24.0 ms |
| join 72.1 | 72.100 | 72.104 | +3.8 ms |
| 100% | 72.600 | 72.591 | -8.6 ms |
| gratis | 82.650 | 82.651 | +1.4 ms |

Maksimum selisih **24.0 ms**, di bawah satu frame. Ini pengukuran onset musik, bukan pengesahan kreatif atau pengukuran ulang puncak SFX.

Suara + SFX R6 tanpa musik sudah mencapai −0,886 dBFS. Headroom dicapai lewat **offset musik**: 19,7–22,3 dimajukan 54,708 ms; 23,6–53,9 diundur 6,875 ms; 53,9–72,1 dimajukan 1,854 ms. Bagian lain 0 ms. Offset disambung halus dan diukur kembali pada tabel di atas. Tidak ada limiter atau kompresor pada suara/master; gain suara dan SFX tetap ×1,0. [Bukti offset](../audio/r7/music_headroom_offsets.json).

## Hasil gerbang dari hasil terbaru

| Gerbang | Hasil | Bukti |
|---|---|---|
| Format dan durasi | PASS: 48 kHz stereo FLOAT; **4.023.219 sampel = 83,8170625 dtk** | `mix_report.json`; selisih terhadap 2.512 frame hanya −4,17 µs |
| Puncak sampel mix | PASS: **-1.005856 dBFS**, 0 sampel >−1 | `verification.json`; stem musik sendiri -9.26 dBFS |
| Loudness terhadap R4 | PASS: **-15.801981 LUFS**, R4 -15.859987; Δ **+0.058006 LU** | Toleransi TASK ±1 LU; tidak ada normalisasi master |
| Gain suara dan SFX | PASS: mix = suara×1 + SFX R6×1 + musik R7, identik PCM dengan penjumlahan tersebut | Pemulihan suara galat maks 2.98e-08; gain regresi 1.000000000008 |
| `voice_level.py` | PASS, exit 0 | `logs/voice_level.log`; perbandingan mono→mix stereo bukan gain pada stem suara |
| `music_fit.py` | PASS pool dan pilihan: main 100/100; Relax 90/84 beralasan | `music_fit_used_offsets.json`, `profile_delta.json` |
| `audio_phone.py` | PASS target median: **17.3 dB ≥12**; worst 5.8 dB di 80.0; 5 jendela <8 | `logs/audio_phone.log`; bunyi SFX tajam 0 |
| Kontinuitas musik | PASS: mulai frame 0, 100 ms awal **-32.8 dBFS**; **0** jendela 100 ms <−45 di luar stop-down/ekor | `bed_windows.json`; jendela −46,9 pada 56,8 adalah stop-down terencana; ekor setelah gratis dibiarkan mereda |
| Pembanding | PASS: mix lama identik byte dengan `audio/r6/mix_r6.wav` | SHA-256 73714899730a5f8d4e0bd8d74be4b3d5c63c4d4a6ef87af45f81644c216a1591 |
| Input yang dilindungi | PASS: kedelapan hash input awal tetap sama | `inputs_sha256.json`, `verification.json` |
| Mux | PASS: **2.512 paket H.264 beserta PTS/DTS identik** dengan visual R6; AAC 320 kb/s, 48 kHz stereo | `video_copy_proof.json`, `preview_ffprobe.json` |
| Rebuild | PASS: PCM stem musik dan mix identik bit saat pembangun standar dijalankan ulang | `rebuild_identity.json` |

[Verifikasi lengkap](../audio/r7/verification.json), [grafik yang sudah diperiksa](../audio/r7/qa_levels.png), [log HP](../audio/r7/logs/audio_phone.log).

### Batas yang diteruskan ke Sutradara

- **True peak master belum lolos −1 dBTP:** WAV dan AAC -0.3 dBTP. Angka dBFS di tabel adalah puncak sampel, sesuai butir TASK; keduanya dilaporkan terpisah. Default: pertahankan suara dan SFX R6 ×1,0, jangan memasang limiter master. Penanganan true peak publikasi memerlukan peninjauan pada tahap mix/master R7.
- HP 50%/100%: **42/65** SFX terdengar; HP 20% **40/65**. Median kejernihan TASK lolos, tetapi semua SFX warisan belum lolos uji keterdengaran. Rentang lemah suara tercetak pada log HP; cue dan level SFX tidak diubah oleh TASK BGM.
- Pratinjau memakai visual R6. Setelah visual/SFX R7 dirakit Sutradara, jalankan kembali audit sinkron dan mix di atas sumber R7 tersebut. `sfx_density` warisan R6 dan persetujuan kreatif tetap berada pada alur Sutradara.

## Lisensi, kredit, dan biaya

**Biaya baru 0; tidak memakai ElevenLabs/generasi berbayar, tidak membeli langganan, tidak mengunduh ulang lagu.**

- **Peyruis, Relax:** [ketentuan artis](https://peyruis.com/use-my-music) mengizinkan penggunaan media sosial dengan kredit untuk cakupan personal dalam brief. Kredit clickable: `Music by @peyruismusic: Relax.`
- **Infraction, Holiday Party:** [halaman track resmi](https://inaudio.org/track/holiday-party-funk-rock/) memuat ketentuan penggunaan gratis, rujukan CC BY 3.0, dan teks kredit `Music from #InAudio: https://inaudio.org/`, lalu nama track. Katalog resmi juga mengonfirmasi 118 BPM dan funk rock.
- Musik dipotong, disambung, diberi EQ dan penyesuaian tempo; perubahan ini disebut di kredit. [Kredit siap tempel](../musik/KREDIT.md) ditambah tanpa menghapus kredit musik lama. Kandidat berbayar/Epidemic hanya dibandingkan; izin penggunaannya tidak diklaim untuk soundtrack ini.

## Reproduksi dan status serah-terima

Dari folder proyek:

```bash
~/work/mg-venv/bin/python audio/r7_bgm.py --mux
~/work/mg-venv/bin/python ~/work/skill-development/claude/motion-graphic/scripts/audio/audio_phone.py --root audio/r7/phone --list > audio/r7/logs/audio_phone.log
~/work/mg-venv/bin/python audio/r7/verify.py
```

Jalankan berurutan agar penguji tidak membaca log audio_phone yang belum selesai. `arrangement.json` menyimpan offset sumber, kurva, EQ, dan tempo; `source_beats.json` menyimpan grid terukur. Sumber lokal disebut lengkap di `candidates.json`. Rebuild bit-identik memakai pembangun standar, tanpa pengganti cache pada fungsi pembangun.

File kerja diserahkan ke Sutradara untuk digabung. Tidak ada commit/push repo proyek, perubahan visual, lego, remotion, edit, stem/mix R4/R6, atau file pekerja lain.

Token: alat pemakaian token sesi tidak tersedia; tidak ditaksir.

## Ronde 2

**Siap ditinjau; gerbang audio TASK-R7-bgm-r2 PASS.** Dasar delta: **D-473, temuan audit #13**, meneruskan D-460. Pembuka 0–23,6 s memakai Holiday Party; Relax hanya untuk penutup 72,1–83,817 s. Stem musik dan mix BGM baru dibangun ulang; suara, stem SFX R7, cue, serta mix/mux BGM lama mempertahankan SHA-256 awal.

- [Stem musik R7](../audio/r7/stem_musik_r7.wav), [mix WAV](../audio/r7/mix_final_bgmbaru.wav), [mux AAC uji](../audio/r7/cek_final_bgmbaru.mp4).
- [Verifikasi hasil terbaru](../audio/r7/r2/verification.json), [ketukan dan kontinuitas](../audio/r7/r2/beat_continuity.json), [rebuild PCM](../audio/r7/r2/rebuild_identity.json).
- [Baseline sebelum edit](../audio/r7/r2/baseline.json), [ukuran sebelum](../audio/r7/r2/before_measurements.json), [reproduksi kegagalan sebelum perbaikan](../audio/r7/r2/red.json).

### Pilihan per babak

| Pesan | Maksud | Alasan pilihan | Bentuk audio |
|---|---|---|---|
| Pembuka, tokoh, AI slop/viral · 0–23,6 s | Energi hadir sejak awal | Pembuka lama lebih lambat dan 1,9 LU di bawah pembanding | Holiday Party dari ketukan sumber 32,093587 s; 120,00 lalu 118,97 BPM; efek parodi dan stop-down tetap |
| App Claude, manfaat, kartu · 23,6–53,9 s | Penjelasan tetap terbaca sambil bergerak | Musik perlu hadir tanpa menutup ucapan dan klik UI | Potongan Holiday Party utama; target bed −24,8 LUFS |
| Lintas agen/workflow · 53,9–72,1 s | Dorongan menuju puncak kerja | Drum stabil membantu ritme tindakan agen | Potongan Holiday Party kedua; target −23,6 LUFS |
| 100% FULL AI, IG, gratis · 72,1–83,817 s | Reveal dan penutup terasa ringan | Perubahan warna bunyi membedakan penutup | Relax, target −24,7 LUFS; stop-down dan ekor tetap |

### Loudness per babak, sebelum/sesudah

Semua angka **LUFS stereo**, diukur dengan meter yang sama pada batas sampel yang sama. Kolom bed terpakai membaca `logs/sfx/music_used_bgmbaru.wav`, yaitu musik **setelah** envelope peak yang benar-benar dijumlah ke mix. Kolom stem membaca `stem_musik_r7.wav` sebelum envelope peak.

| Babak s | Stem sebelum | Stem sesudah | Bed terpakai sebelum | Bed terpakai sesudah | Kenaikan bed |
|---|---:|---:|---:|---:|---:|
| 0–23,6 | −30,23 | −24,20 | −30,25 | **−24,21** | +6,03 LU |
| 23,6–53,9 | −27,42 | −24,80 | −27,42 | **−24,84** | +2,58 LU |
| 53,9–72,1 | −25,54 | −23,60 | −25,55 | **−23,61** | +1,94 LU |
| 72,1–83,817 | −29,31 | −24,70 | −29,31 | **−24,71** | +4,60 LU |

Keempat babak memenuhi **−25…−22 LUFS**, baik pada stem maupun bed yang masuk mix. Pembuka terukur 119–120 BPM menggantikan 102–103 BPM hasil aransemen lama. Kredit pemakaian di [KREDIT.md](../musik/KREDIT.md) sudah diperbarui.

Kalibrasi dilakukan **setelah** EQ, efek parodi, duck ucapan, dan stop-down; nilai −27,5 pada metadata potongan hanyalah level tahap awal. Gain antarbabak berubah dengan ramp 500 ms. Duck ucapan tetap maksimum 1,5 dB, envelope 510 ms, dan kantong EQ tetap −2 dB @450 Hz, −1,5 dB @1,6 kHz, −4 dB @3,15 kHz. Stop-down musik 0,7 s tetap berbunyi.

Peak ditangani di jalur mix `--mix-bgm-only`: suara dan SFX R7 menjadi basis tetap, lalu envelope musik dihitung terhadap penjumlahan oversampled 4×. Envelope ini menyentuh total **469 ms**, dengan reduksi lokal maksimum **16,41 dB** pada konflik peak; tidak ada pemrosesan master. [Bukti otomasi](../audio/r7/r2/mix_checks.json). Jalur ini melewati perencanaan/pembangunan aset SFX dan hanya menulis varian BGM baru.

### Sambungan di ketukan

Knots sumber jatuh tepat pada grid beat terukur; hasil audio juga diuji dengan onset detector resolusi 5,8 ms. Tidak ada offset musik tambahan sesudah perakitan.

| Sambungan s | Onset terdeteksi s | Selisih |
|---|---:|---:|
| 12,000 · perubahan tempo pembuka | 11,993107 | −6,9 ms |
| 23,600 · frasa Holiday Party utama | 23,608889 | +8,9 ms |
| 53,900 · frasa Holiday Party kedua | 53,887710 | −12,3 ms |
| 57,000 · perubahan tempo | 56,981769 | −18,2 ms |
| 72,100 · Holiday Party → Relax | 72,103764 | +3,8 ms |
| 72,600 · hit reveal | 72,591383 | −8,6 ms |
| 82,650 · hit penutup | 82,645624 | −4,4 ms |

Maksimum selisih **18,3 ms**, kurang dari satu frame 33,37 ms. Musik 100 ms pertama **−24,79 dBFS RMS**; nol jendela 100 ms <−45 dBFS di luar stop-down/ekor yang direncanakan; nol digital silence.

### Gerbang hasil terbaru

| Pemeriksaan | Hasil | Bukti |
|---|---|---|
| Gerbang TASK | **PASS 13/13**, tanpa kegagalan | `r2/verification.json` |
| Loudness empat babak | **PASS −24,84…−23,61 LUFS** pada bed terpakai | tabel di atas |
| `audio_phone.py` | **PASS median 14,6121 dB ≥12**; sebelum 16,7201 dB | `r2/audio_phone.log` |
| True peak WAV | **PASS −1,10 dBTP**; resampling 4× −1,09999983 dBFS | `r2/verification.json` |
| True peak AAC | **PASS −1,06 dBTP** | `r2/cek_final_bgmbaru_loudness.log` |
| Sample peak WAV | **−1,105527 dBFS** | `r2/mix_checks.json` |
| Integrated WAV / AAC | **−15,47 / −15,48 LUFS** | `r2/verification.json` |
| Suara ×1,0 | **PASS**; gain regresi 0,999999999973; galat pemulihan ≤2,98e−08 | `r2/verification.json` |
| `voice_level.py` | **PASS**, −16,2→−16,2 LUFS; crest 14,8→14,8 dB | `r2/voice_level.log` |
| `sfx_density.py` | **PASS**, 73 cue, 0,87/s | `r2/sfx_density.log` |
| Mix lama dan input dilindungi | **PASS 13/13 SHA-256 tetap**, termasuk WAV/mux lama, stem SFX, cue, objek, suara, musik R4/mix R6 | `r2/baseline.json`, `r2/verification.json` |
| Format dan mux | **PASS** 48 kHz stereo FLOAT, 4.023.219 sampel; 2512 paket H.264, payload/PTS/DTS identik sumber | `r2/verification.json` |
| Rebuild | **PASS PCM identik** pada stem, bed terpakai, dan mix baru | `r2/rebuild_identity.json` |

Pengujian HP memakai model lokal. **65/73 cue** terdengar pada 20/50/100%, bunyi SFX tajam **0**. Median TASK lolos; ukuran jendela tetap dilaporkan utuh: minimum **−1,45 dB**, **29** jendela <8 dB, dibanding 27 sebelum revisi. Ini kelulusan median yang diminta, belum pemeriksaan perangkat HP fisik atau kelulusan semua jendela.

`audio_qa.py` juga diukur ulang: mix tidak memiliki jendela hening 100 ms; LRA 3,4 LU. [Ukuran lengkap](../audio/r7/r2/audio_qa.json). Target kelulusan sesi ini mengikuti TASK; tidak mengubah profil atau gerbang global.

### Sumber dan reproduksi

Folder sumber lama `~/work/behindwork` sudah diarsipkan. Dua MP3 dipulihkan ke `audio/r7/r2/sources/` dari arsip lokal, dan **kedua SHA-256 persis cocok dengan `candidates.json` Ronde 1**. Pembangun memakai salinan itu bila path lama tidak tersedia dan menolak hash yang berbeda. [Bukti pemulihan](../audio/r7/r2/source_restore.json).

Dari folder proyek, berurutan:

```bash
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 ~/work/mg-venv/bin/python audio/r7_bgm.py --stem-only
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 ~/work/mg-venv/bin/python audio/r7_sfx.py --mix-bgm-only --mux
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 ~/work/mg-venv/bin/python audio/r7/r2/verify_r2.py
PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$PWD/audio/r7/numba" OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 ~/work/mg-venv/bin/python audio/r7/r2/check_music.py
```

Uji rebuild terpisah: jalankan `audio/r7/r2/rebuild.py` dengan interpreter dan env di atas, lalu verifikasi kembali. WAV FLOAT menulis timestamp pada chunk `PEAK`; pemeriksaan awal seluruh byte menangkap perubahan header tersebut. Karena itu identitas rebuild dinilai pada **PCM terdekode**, sedangkan file lama yang dilindungi tetap dibandingkan seluruh byte.

R7-BERSAMA diikuti: tidak menjalankan doctor --fix, tidak mengubah PETA, tidak commit/push proyek. Profil siirfan `profil_cek.py` LULUS. Scope TASK selesai; penggabungan visual/publication tetap pada Sutradara. Token pemakaian sesi tidak tersedia; tidak ditaksir.
