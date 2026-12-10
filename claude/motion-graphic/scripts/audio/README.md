# Audio & sync QA kit (lahir di The Gap, v14–v18)

Alat umum untuk video Remotion/motion apa pun. Set `MG_ROOT` ke folder proyek (berisi `render/`, `tools/`, `video/src/vo.json`).
Untuk proyek baru: cue sheet ada di `render/cues.json` (list of `{t, kind, db, visual, align, kw}`), stem di `render/stem_{vo,music,sfx}.wav`, mix di `render/mix.wav`.

| Skrip | Fungsi | Aturan skill |
|---|---|---|
| `vo_gaps.py vo.json vodir` | daftar semua jeda diam di VO (diukur di audio, −42 dB) | 33 |
| `filler_scan.py suara.wav words.json` (`--selftest`) | kandidat potong: filler bersuara yang dibuang Whisper (≥ 120 ms di sela kata), kata eee/emm, diam > 0,35 dtk di tengah kalimat | 23 |
| `vo_echo.py vo.wav words.json` | gema VO: ekor 40–150 ms setelah kata relatif ke kata (lulus ≤ −25 dB) | §14.10 |
| `tighten.py` | Padatkan jeda VO (tempo terkunci 1,0: VO tidak pernah dipercepat), tulis vo.json baru — sesuaikan `CH`/`OVR`/`CHUNK_GAP` per proyek | 33 |
| `pace_read.py video.mp4 [--words w.json]` | tempo video: cut/menit, event visual, laju bicara → kategori suasana + rentang bpm musik | 45 |
| `music_fit.py --category <k> --voice v.mp4 kandidat/*` | peringkat musik terhadap kategori suasana: tempo, kepadatan, kecerahan, build, mayor/minor, benturan dengan suara; `--calibrate <k> ref…` dari track yang Irfan setujui | 45 |
| `el_music.py cues` | musik ElevenLabs per babak (peran tiap babak, durasi dikunci ke VO, minta +3–6 dtk lalu potong) | 34 |
| `music_check.py`, `env.py` | cek envelope/dinamika cue musik (fade, lubang) | 34 |
| `el_sfx.py <kind>` | SFX ElevenLabs dengan prompt "soft/smooth" | 34, 36 |
| `sfx_vet.py files… [--famili id]` | periksa file SFX sebelum dipasang: awal sunyi/puncak, serangan menyentak, desis berkelanjutan, clipping terekam, ekor terpotong, isi 300 Hz–3 kHz (HP), rentang famili | `guide/sfx/FAMILI.md` §3 |
| `sfx_potong.py file --sampai dtk` (modul: `potong_akhir`, `gerbang`) | potong ujung SFX di batas objeknya: jeda sunyi setelah serangan, atau fade kosinus 150–300 ms yang selesai di batas; gerbang FAIL bila hilang saat masih keras | `guide/sfx/GUIDE.md` Cara 9 |
| `sfx_cari.py --famili id --out dir` | cari kandidat per famili di Freesound CC0 + Mixkit, catat lisensi di `SOURCES.md`, periksa `sfx_vet`, dengar `earshot rank` | `guide/sfx/FAMILI.md` §2 |
| `sfx_comfort.py [--min-comfort N] files…` (dengan flag: keluar 1 bila ada file di bawah ambang) | skor kenyamanan SFX: desis > 6 kHz, 2–6 kHz, roughness, earshot harsh/soft | 36 |
| `audio_phone.py [--list\|--fix\|--gate]` | **deprecated** (`../../references/audio-editor.md` §5; KEPUTUSAN #10: audio tidak diuji di HP): simulasi speaker HP 20/50/100 %, bukan penentu serah. Pakai `../gerbang/g01_g10_audio.py` | 35 |
| `visual_coverage.py silent.mp4` | setiap event visual punya suara ±5 frame | 35 |
| `sfx_span.py --video silent.mp4 --sfx stems/sfx.wav --cues cues.json` | sampel cue ≥ span `sampai` (HABIS); gerak panjang tanpa SFX (SENYAP) | 35 |
| `sync_cues.py silent.mp4` | geser SFX ke onset objek, buang yang tidak mengikuti apa pun, maks 2 suara/100 ms | 37 |
| `earshot_aman.py <argumen earshot>` | pembungkus earshot yang dipakai semua skrip audio: tolak jalan bila disk bebas < kebutuhan panggilan itu (decode argumen float32 48 kHz stereo + cadangan 1 GB; `MG_MIN_FREE_GB` = ambang tetap), maks 2 earshot bersamaan, pangkas cache decoded ke 3 GB setelah tiap panggilan, atasi `__pycache__` milik user lain di mg-venv | `../../references/revisi-orkestrasi.md` |
| `ears.py file [--json]` | telinga gabungan: suara orang terdeteksi → stem musik demucs → earshot + ukuran (bpm, mayor/minor, onset, level per 10 dtk) → tabel SETUJU/BEDA/BELUM TERUJI + pertanyaan telinga kedua | §14.0B |

Urutan lapisan dijaga `../gate/audio_order.py` (suara → visual → SFX → musik, `audio.md` §14.0C). `lock suara` wajib membawa `--words`, `--source-words`, `--cut-map`, dan `--voice-source` (menjalankan `voice_level.py`); `lock sfx` wajib membawa `--objects`. `check` mengulang gerbang tersebut, dan `juri/render.sh final` menolak render sebelum hasilnya PASS. Alur v18 (lama; alur v3: `../../references/audio-editor.md`): build audio `--nosync` → `sync_cues.py` → build → `audio_phone.py --fix` → build → `../gate/sfx_density.py` + `visual_coverage.py` + `earshot critique`. Berlaku untuk semua video, termasuk klip podcast.
Butuh: numpy, scipy, librosa, soundfile, pyloudnorm, pedalboard, ffmpeg (dengan rubberband), earshot (selalu lewat `earshot_aman.py`; `EARSHOT=/path/to/earshot` hanya untuk uji alat). Kunci ElevenLabs dibaca dari `$MG_ROOT/.el_key` — jangan pernah di-commit.
Contoh lengkap pemakaian: `projects/jadisatu-60s/remotion/tools/audio_build.py`.
- `mix_check.py`: **deprecated** (`../../references/audio-editor.md` §5): gerbang stem lama (musik −12…−6 dB vs VO, lubang musik, lantai bising VO, bed tanpa izin, whoosh); angkanya bukan penentu serah. Diganti G3, G6–G9 di `../gerbang/g01_g10_audio.py`.
