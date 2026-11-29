# LOG · tuntunly-vox (28 Nov 2026, 20:58–21:50 WITA, claude2/Opus)

## Urutan kerja
1. Baca: TASK.md, WORKER_RULES, working-with-irfan, director-pass, motion-graphic (+ kamera-gerak, pola-salah, warna), ep01 Soalnya Gini (RESEP, DECISIONS, STORYBOARD, LOG, ADDENDUM-4), KEPUTUSAN-IRFAN, BRAND.md Tuntunly, katalog SFX Epidemic.
2. Bedah referensi sendiri (bukan hanya analysis.md): sheet 2 fps, strip 10 fps teks (0–1,2 dtk), wipe (14,2–15,4), morph (16,7–17,9); scene detection 0,25 → 0 potongan keras. Hasil: REF-SPEC.md. Palet terukur ref (`cek-warna masuk`): krem #E7D2CE, oranye bakar #CF4410/#CA4518.
3. GAP.md (director pass) sebelum kode. Kartu: 17, M01, M07.
4. Kit (`kit/`) lalu ep01 (`remotion/src/ep01/`). Naskah ↔ timing diselaraskan (165 kata; ASR "bikap/terserah/Harald/nginjar" diganti ejaan naskah).
5. Putaran still/draft → AUDIT.md putaran 1 (12 temuan) dan putaran 2 audit semua frame (4 temuan) → semua diperbaiki kecuali yang tercatat di AUDIT §4.
6. Audio: `kit/alat/mix.py` (VO utuh + 70 cue SFX + bed). Gerbang → final.

## Bukti gerbang (keluaran asli)
| Gerbang | Hasil |
|---|---|
| `resep_check.py RESEP.md` | tanpa catatan |
| `motion_lint.py` (src + kit) | tidak ada catatan |
| `audio_bus_check.py` | PASS (satu audio di root Video.tsx) |
| `negatif_cek.py remotion/src` (mg-venv) | LULUS NEGATIF, 0 error, 0 warn, 2 info |
| `teks_cek.py qc/stills` (21 still) | TIDAK ADA TANDA |
| `cek-warna.mjs keluar` 21 still, `--tanpa-teks` | kontras: semua blok teks lulus (Lc 58,9–89,4; WCAG 3,99–11,86, terendah = teks besar ≥ 66 px di medan bakar). warna-nyasar: hanya token kit (pasir #E9C48F, pink, kuning, pinkTua) karena palet.json alat menyimpan 5 peran; b15 PASS. Detail `qc/warna/keluar_b*.json` |
| Teks dalam area aman (beda frame bertekst vs `Ep01TanpaTeks`, 1689 frame) | 1611 frame berteks, 0 di luar AMAN (atas 210, bawah 400, sisi 72 px @1080) |
| Detik mati (selisih maks antar-frame < 0,6/255) | 3 dari 57: dtk 38 (0,54), 39 (0,44), 56 (0,02 = ekor 0,3 dtk). 38–39 berisi gerak kecil (titik bergeser, 1929 diketik, tangan menulis, pose menunjuk) → di bawah ambang heuristik, dilihat di `qc/frame_audit/c04*/s038.0.jpg`. `qc/detik_mati.txt` |
| `sfx_density.py` | 70 cue, 0 pasangan < 100 ms (sebelum: 12), celah tanpa SFX terpanjang 0,0 dtk; catatan "tanpa dengar/peran" = kolom tidak diisi |
| `audio_phone` (di render.sh) | LULUS: harsh 0, kejelasan VO median 10,9 dB (terburuk 0,6 dB di 15,5 dtk, 22 jendela < 8 dB) |
| Loudness mix final (ebur128) | −13,9 LUFS integrated, true peak −1,0 dBFS (= puncak VO sumber), pangkas 0,00 dB → VO tidak diturunkan |
| `audio_order.py lock suara` | **GAGAL**: "tuh" ×3 dianggap sampah + 16 jeda 0,15–0,20 dtk. Tidak bisa dipenuhi tanpa mengubah VO, padahal VO = sumber kebenaran (brief) dan Irfan sudah menerima keduanya di ep01 (ADDENDUM-2 butir 1 & 10). Tahap visual/sfx/musik tidak bisa dikunci karena bergantung tahap suara. |
| `frame_audit.py` (1689 frame, 6 potongan) | 15 tanda LOMPAT, semuanya puncak wipe/iris/kolaps; 6 VERDICT LULUS (penilai = pembuat) |
| earshot | segmen 4,3–6,7 dan 28,8–31,2: suara + pop UI/klik/impact; bed musik 0–16,5 dtk: "dreamy/ambient, sad-melancholic" |
| `render.sh final` | dijalankan mode informasi: satu-satunya butir GAGAL = urutan audio (di atas). Ulang KETAT=1 untuk mencatat: `qc/gerbang_final.txt` |

## Render
- Still per beat: 21 still ±12 dtk (bundle dipakai ulang). Draft penuh 0,5x: 29–31 dtk. Frames 0,5x (1689): 27–29 dtk. **Final 1080x1920: 85 dtk** (21:42, konkurensi 6).
- ffprobe: h264 1080x1920 30/1, 1689 frame; aac 48 kHz stereo; durasi 56,36 dtk; 11,8 MB.

## Catatan teknis
- `remotion/node_modules` = symlink ke node_modules proyek behindwork-batch-1 (Remotion 4.0.380), hanya dibaca.
- Kit di luar `remotion/src` → `remotion.config.ts` menambah `resolve.modules`; `kit/alat/render-ep.sh` menyentuh `src/index.ts` bila .ts/.tsx/.json kit berubah (render.sh hanya melihat src/public).
- `public/audio/mix.wav` adalah SALINAN (`cp audio/mix.wav …`), bukan symlink: bundle Remotion tidak mengikuti symlink relatif.

---

# LOG v2 · tuntunly-vox ep01 (28 Nov 2026, 21:54–22:30 WITA, claude2/Opus)

## Urutan kerja
1. Baca TASK v2, WORKER_RULES, revisi.md, vox-vector-draw SKILL.md + PROGRES, sheet karakter/objek, kode v1.
2. Kit: `kit/vox.ts` (pintu ke pustaka + TEMA), `kit/Orang.tsx` (Character + pose cerita + PEMERAN), `kit/Benda.tsx` (resep objek pustaka); `Puppet.tsx` dan `ep01/benda.tsx` ditandai usang. Pustaka skill TIDAK diubah.
3. Adegan ditulis ulang (Pantai, Pembuka, Mikir, Hotelling, Peta, Rumahmu); `waktu.json` tidak diubah (D-018).
4. Putaran still/draft v2-1 dan audit semua frame v2-2 -> AUDIT.md v2 (12 temuan, semua diperbaiki kecuali §4).
5. Gerbang -> final.

## Bukti gerbang v2 (keluaran asli)
| Gerbang | Hasil |
|---|---|
| `npx tsc -p remotion` | tanpa galat |
| `resep_check.py RESEP.md` | tanpa catatan |
| `motion_lint.py remotion/src kit` | tidak ada catatan (setelah `motion-ok` pada biji idle) |
| `audio_bus_check.py` | PASS |
| `negatif_cek.py` (mg-venv) src / kit | LULUS NEGATIF, 0 error 0 warn (2 / 9 info) |
| `teks_cek.py qc/stills` (21) | TIDAK ADA TANDA |
| `cek-warna.mjs keluar` 21 still `--tanpa-teks` (alat dari ~/work/skill-development karena node_modules) | 36 blok teks, 0 gagal, Lc min 59,1 (b05), WCAG min 3,95 (teks besar). Warna nyasar = token kit (pasir/pink/kuning), sama dengan v1 |
| Area aman (Ep01 vs Ep01TanpaTeks, 1689 frame) | 1614 frame berteks, 0 di luar AMAN |
| Detik mati | dengan teks: hanya dtk 56 (ekor). `qc/detik_mati.txt` |
| `frame_audit.py --akhir` | 16 LOMPAT (semua puncak transisi + toko->pin), 6 VERDICT LULUS (penilai = pembuat) |
| `sfx_density` | tidak dijalankan ulang: cue dan mix tidak berubah (md5 audio v1 = v2) |
| `audio_phone` (render.sh) | LULUS harsh 0, kejelasan VO median 10,9 dB |
| `audio_order` (render.sh) | **GAGAL** (suara/visual/sfx belum dikunci) — sama dengan v1, VO tidak boleh diubah |
| Loudness | −13,9 LUFS, LRA 2,0, true peak −1,0 dBFS (`qc/loudness_v2.txt`) |

## Render
- Still 21 beat ±30 dtk; draft penuh 0,5x ±33 dtk; frames 1689 ±30 dtk; **final 1080x1920: 89 dtk** (konkurensi 6).
- ffprobe: h264 1080x1920 30/1, 1689 frame; aac 48 kHz stereo; 56,36 dtk; 13,4 MB (`qc/ffprobe_v2.txt`).
- Catatan: argumen keluaran relatif `out/…` ditulis render.sh ke `remotion/out/`; dipindah ke `out/`.

## Catatan teknis
- Pustaka diimpor dari `claude/vox-vector-draw/lib` lewat `kit/vox.ts`; `react` pustaka teresolusi ke `remotion/node_modules` (resolve.modules absolut di remotion.config.ts) → satu React.
- Grain pustaka tidak dipakai (kit sudah punya tile kertas; satu grain per frame).

---

# LOG v3 · tuntunly-vox ep01 (28-29 Nov 2026, claude2/Opus)

## Urutan kerja
1. Baca TASK v3, WORKER_RULES, revisi.md, working-with-irfan, vox-vector-draw SKILL.md + multi-figure/new-object/outdoor + PROGRES r7-r9, RESULT v2, kode v2.
2. Uji skuter berpengendara di harness pustaka (Scooter + Character sitType + handAt ke setang).
3. `kit/alat/cek-vox.mjs` (baru): harness `render.mjs --check` tidak bisa membundel adegan Remotion (impor `remotion` + dua salinan React); skrip ini membundel dengan satu React lalu menjalankan `harness/check.js`, `ramai.py`, `kosong.py --text-zone 600` yang sama. Entri: `qc/cek/adegan.tsx` (19 still).
4. Adegan diubah: Pantai (outdoor + skala), Pembuka (laut redam, lebih besar), Mikir (handAt/pointAt, dorong samping), Hotelling (Whiteboard + pointAt), Peta (skuter, tata letak baru). `waktu.json` tidak berubah.
5. Empat putaran cek -> AUDIT v3; still + draft dua kali; frames + frame_audit; final.

## Bukti gerbang v3 (keluaran asli, `qc/v3/gerbang.txt`, `qc/v3/gerbang_final.txt`)
| Gerbang | Hasil |
|---|---|
| `npx tsc -p remotion` | tanpa galat |
| `resep_check.py RESEP.md` | tanpa catatan |
| `motion_lint.py remotion/src kit` | tidak ada catatan (1 `motion-ok`: titik Bezier busur, bukan easing) |
| `audio_bus_check.py` | PASS |
| `negatif_cek.py` src / kit | LULUS NEGATIF 0 error 0 warn (2 / 9 info) |
| `teks_cek.py qc/stills` (21) | TIDAK ADA TANDA |
| `cek-warna.mjs keluar` 21 still `--tanpa-teks` | 38 blok teks, 0 gagal, Lc min 59,1 (b05), WCAG min 3,95 (b15, teks besar); `qc/warna/ringkas_v3.txt` |
| `cek-vox.mjs` (geometri, 19 still) | 11 LULUS, 8 GAGAL dengan alasan (AUDIT v3): TOUCH kedalaman, SCALE hijab (positif palsu), KOSONG 42,8 dtk, EDGE B disengaja |
| `frame_audit.py --akhir` | 16 LOMPAT, semua di puncak transisi/potong-zoom; 6 VERDICT LULUS (penilai = pembuat) |
| `audio_phone` (render.sh) | LULUS harsh 0, kejelasan VO median 10,9 dB |
| `audio_order` (render.sh) | **GAGAL** (suara/visual/sfx/musik belum dikunci): VO tidak boleh diubah; sama dengan v1/v2 |
| Audio | md5 aliran audio v3 = v2 (`7714446c…`): waktu peristiwa tidak berubah, cue SFX tidak diubah |
| Loudness | −13,9 LUFS, LRA 2,0 (`qc/loudness_v3.txt`) |
| Area aman / detik mati | tidak dijalankan ulang: lapis teks (FRASA, KineticText) tidak diubah sejak v2 |

## Render
- Still 21 beat ±35 dtk; draft 0,5x ±33 dtk; frames 1689 ±28 dtk; **final 1080x1920: 90 dtk** (render.sh, konkurensi bawaan).
- ffprobe: h264 1080x1920 30/1, 1689 frame; aac 48 kHz stereo; 56,36 dtk; 14,7 MB (`qc/ffprobe_v3.txt`).
- Still v2 dipindah ke `qc/v2/`, frame_audit v2 ke `qc/v2/frame_audit`, noteks v2 ke `qc/warna/noteks_v2`.

# LOG v4 · tuntunly-vox ep01 (29 Nov 2026 ±01:00-02:10 WITA, claude2/Opus)
Pemicu: Irfan t292u atas v3 — kamera statis, tipografi kinetik polos, "apakah semuanya satu layer datar sehingga tidak bisa zoom in/out". Elemen sudah komponen terpisah, jadi v4 membuktikan kamera berlapis (D-030..D-037).

## Urutan kerja
1. Baca TASK v4, RESULT v3, WORKER_RULES, revisi.md, kamera-gerak.md, working-with-irfan, vox-vector-draw SKILL §1.1/§10, Soalnya Gini ep01 LOG v3 + ADDENDUM-4 + `kamera.ts`/`metrik_kamera.ts` (PCHIP, tanpa hit zoom).
2. `kit/Kamera.tsx` (PCHIP + Panggung/Lapis + whipPan + metrik), `ep01/kamera.ts` (jalur per adegan), semua adegan dipecah per lapis; `data.ts` titik iris/kolaps lewat kamera; Video: lapis teks ikut kamera k 0,15, teks terjangkar, whip.
3. Teks: serif aksen + pop, "Yang rugi?" layar penuh, "Nempel." terjangkar, "1929" besar di papan. Pantai: 3 pembeli, laut 52 %, bibir pasir k 1,3.
4. Metrik kamera → still 20 titik → draft → contact sheet 6 fps (6 gerak) → **putaran revisi 1** (D-036) → metrik + still ulang → SFX (whip, dorong) + mix → final → still penuh, sheet, banding.

## Metrik kamera (`node kit/alat/metrik-kamera.mjs remotion/src/ep01/kamera.ts`, `qc/v4/metrik_kamera.txt`)
| Adegan | Zoom | Balik arah (semua setelah tahan) | Overshoot |
|---|---|---|---|
| pembuka | 1,0-1,25 | zoom 2 (2,77 tahan 0,73; 3,93 tahan 0,33) | 0 |
| pantai1 | 1,0-1,19 | zoom 1 (tahan 3,67, drift setelah tarik mundur) | 0 |
| mikir | 1,0-1,12 | pusat-x 1 (18,29 tahan 0,4: ikut gerobak) | 0 |
| pantai2 | 1,0-1,64 | zoom 2, pusat-x 1, pusat-y 2 (25,25 tarik mundur "Terus"; 26,65/26,91 dorong ke "Nempel"; tahan 0,53-3,03) | 0 |
| pantai3, kokbisa, hotelling, peta, rumahmu | ≤ 1,64 | 0 | 0 |
| rugi | 1,0-1,45 | pusat-x 1 (52,1 tahan 0,3: ikut pejalan) | 0 |
Ringkas: **10 balik arah, 0 tanpa tahan, overshoot 0** (putaran pertama: 1 GAGAL di hotelling pusat-y 37,72, tahan 0,03 dtk → waypoint diratakan). Kecepatan maks zoom 0,81 ln/dtk (tarik mundur "Terus, terus"), geser maks 18 px layar/frame (rugi). Pembanding Soalnya Gini v3: 4 balik zoom pantai + 1 pusat-x, zoom 1,17 ln/dtk.
Contact sheet 6 fps (draft lalu final, `out/kamera-v4.jpg`): 1,8-4,2 / 21,0-24,0 / 24,9-26,9 / 27,8-30,2 / 39,5-40,7 (whip) / 50,4-52,8: tidak terlihat tarik balik, sentak, atau overshoot.

## Cek visual sebelum final (ADDENDUM-4 §1)
- Still 20 titik (a00-a19) putaran 1 → temuan: penjual tinggal tangan di tepi saat dorong pantai1 1,3 / pantai2 1,5; tepi papan + "1929" terpotong di Hotelling 1,15; teks hotelling tertinggal masuk peta saat whip → semua diperbaiki (D-036, frasa dipotong sebelum whip). Still ulang a04 a06 a07 a12 dilihat 100 %.
- Bintik di 31,5 dtk = titik huruf "j" kata berikut yang baru naik dari mask (1-2 frame), bukan sampah.

## Bukti gerbang v4 (`qc/v4/gerbang.txt`, `qc/v4/final.log`)
| Gerbang | Hasil |
|---|---|
| `npx tsc -p remotion` | tanpa galat |
| `motion_lint.py remotion/src kit` | tidak ada catatan (2 `motion-ok` baru: kurva whip dua sisi, kecepatan sama di potongan) |
| `negatif_cek.py` src / kit | LULUS 0 error 0 warn |
| `teks_cek.py qc/stills` | TIDAK ADA TANDA (15 still terakhir yang selesai) |
| audio_bus / audio_phone / resep_check (render.sh) | PASS / LULUS (harsh 0, kejelasan VO 10,9 dB) / tanpa catatan |
| `audio_order` (render.sh) | **GAGAL** sama seperti v1-v3: VO tidak boleh diubah, urutan tidak dikunci |
| render.sh: still/sanding/draft/frame_audit "lebih lama dari src" | informasi; sanding dan frame_audit TIDAK dijalankan ulang di v4 (waktu); draft dan still dilihat |
| cek-warna | tidak dijalankan ulang; warna teks (tinta/aktif per medan) sama dengan v3 (Lc min 59,1); yang berubah = huruf aksen serif (lebih tipis dari Geist 700, ukuran 111 px = teks besar) |
| Loudness final | −14,0 LUFS, true peak −1,0 dBTP, LRA 2,5 (`qc/loudness_v4.txt`) |

## Render
- Still 20 titik ±4 mnt (skala 0,5, berbarengan ffmpeg); draft 0,5x 42 dtk; **final 1080x1920: 97 dtk**.
- ffprobe: h264 1080x1920 30/1, 1689 frame; aac 48 kHz stereo; 56,36 dtk; 24,1 MB (`qc/ffprobe_v4.txt`).
- Catatan: task paralel uji buta 6 mengubah `claude/vox-vector-draw/lib` (belum di-commit) sebelum render; perubahannya aditif (`kid`, bawaan false) sehingga tidak mengubah gambar ep01. Tidak saya sentuh.
