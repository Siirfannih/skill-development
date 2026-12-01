# REPORT · TASK-R7-tokoh · D-458 / D-459

Status: **siap ditinjau**. Tujuh override ber-alpha tersedia; `tsc` exit 0. Pengukuran raster menemukan tumpuan pada seluruh 603 frame tokoh yang terlihat; selisih batas piksel -1…2.854 px (ambang alpha, tepi antialias). Tidak ada kaki atau tumpuan hilang.

## Delta

- D-458: bubble putih, radius 22 px, ekor kurva, Poppins 600 hitam #080608, satu kata biru #2E5BFF; pop 0,6 → 1,035 → 1 selama 8 frame. Gemini memakai tiga titik bulat beranimasi.
- D-417 tetap: Claude “Aku yang ngedit loh.”, ChatGPT “Hi! Aku nemenin Claude.”, Gemini “…”.
- D-459: kaki Clawd/ChatGPT mengikuti kontur matte bahu per frame beserta kamera r7. Gemini bertumpu pada puncak kepala ChatGPT. Pada masuk DECISION, Clawd/ChatGPT/Gemini beralih ke mahkota D/O/N dengan squash; tanpa busur terbang. Keluar memakai sapuan slab yang sama.
- K_Clawd0 berada di bahu pada pembuka, dipotong pada masuk dunia repo. K_Clawd muncul langsung bertumpu di bahu pada frame 134.
- `KarakterPixel.tsx` tetap. `ancre` pada KarakterLayer hanya aktif pada props tugas ini; dy/rot reaksi dikompensasi di kaki, pose dan squash tetap berjalan.
- Ukuran Gemini 9u agar dua tokoh yang bertumpuk terbaca tanpa masuk area wajah. Posisi bubble mengikuti tumpuan tokoh, tetap di luar kepala pembicara.

## Rumus visual · D-466

| Pesan | Maksud | Alasan | Bentuk visual |
|---|---|---|---|
| Aku yang ngedit loh. | Claude pengedit utama, sedikit bete | Perannya berbeda dari pendamping | Pop chat kiri, “ngedit” biru, pose bored, kaki di bahu |
| Hi! Aku nemenin Claude. | ChatGPT pendamping yang senang | Perkenalan perlu punya watak sendiri | Pop chat kanan, “Claude.” biru, pose happy yang bertumpu |
| … | Gemini hadir tetapi diam | Diam tetap bisa terbaca sebagai interaksi | Bubble tiga titik berdenyut, duduk di kepala ChatGPT |
| sebuah DECISION | Ketiga tokoh terikat pada keputusan pengeditan | Teks menjadi benda tumpuan sehingga keluarnya masuk akal | Kontak ke mahkota D/O/N, squash di kaki, potongan keluar mengikuti huruf |

## Waktu persis untuk SFX

Frame global berbasis 30000/1001 fps; detik = frame × 1001/30000. Nomor frame dimulai dari 0.

| Event | Frame awal / kontak | Detik | Puncak |
|---|---:|---:|---|
| B_Codex · bubble pop | 258 | 8.608600 | f263 · 8.775433 s |
| B_Clawd · bubble pop | 284 | 9.476133 | f289 · 9.642967 s |
| B_Gemini · bubble pop | 295 | 9.843167 | f300 · 10.010000 s |
| K_Clawd · mendarat DECISION | 364 | 12.145467 | f365 · 12.178833 s (squash) |
| K_Codex · mendarat DECISION | 364 | 12.145467 | f365 · 12.178833 s (squash) |
| K_Gemini · mendarat DECISION | 364 | 12.145467 | f365 · 12.178833 s (squash) |

| Masuk tokoh dengan kaki sudah bertumpu | Frame | Detik |
|---|---:|---:|
| K_Clawd0 | 0 | 0.000000 |
| K_Clawd | 134 | 4.471133 |
| K_Codex | 249 | 8.308300 |
| K_Gemini | 286 | 9.542867 |

Sapuan keluar slab dimulai f406 = 13,546867 s. Clawd ikut potongan D pada f406. ChatGPT masih memiliki kaki kanan di O saat sapuan melewati kaki kirinya pada f409; ChatGPT dan Gemini habis pada f410 = 13,680333 s. Bubble keluar sebelum slab: frame terlihat terakhir f358 = 11,945267 s; ketiganya sudah hilang di f359. Onset f258/f284/f295 diperiksa langsung dari piksel putih di video rakitan ([bukti clock](../qc/r7/tokoh/bubble_clock.json)).

## Bukti

- Rakitan rentang: [rakitan_0-15.mp4](../qc/r7/tokoh/rakitan_0-15.mp4), 1920×1080, 450 frame / 15,015 s.
- Lembar 6 fps (90 gambar): [0–5](../qc/r7/tokoh/lembar_6fps_1.jpg), [5–10](../qc/r7/tokoh/lembar_6fps_2.jpg), [10–15](../qc/r7/tokoh/lembar_6fps_3.jpg).
- [Delapan still](../qc/r7/tokoh/still_sheet.jpg); seluruh frame [pendaratan](../qc/r7/tokoh/mendarat_per_frame.jpg) dan [keluar](../qc/r7/tokoh/keluar_per_frame.jpg) juga dilihat.
- [Kontak piksel seluruh frame](../qc/r7/tokoh/contact_pixels.json) + [skrip pemeriksa](../qc/r7/tokoh/verify_contact.py).
- [Bubble vs kepala](../qc/r7/tokoh/bubble_pixels.json): 243 frame bubble; 0 irisan dengan strip horizontal kepala, jarak minimum alpha opak 78.5 px. Strip meliputi seluruh lebar kepala, termasuk wajah/mulut.
- [Typecheck](../qc/r7/tokoh/typecheck.json), [metadata + hash tujuh movie](../qc/r7/tokoh/assets.json), [provenance kamera/slab](../qc/r7/tokoh/provenance.json).

Koordinat berikut adalah titik kaki pada still penuh hasil rakitan. Kontur ini juga diuji pada frame-frame di antaranya.

| Still | Frame | Clawd | ChatGPT | Gemini |
|---|---:|---|---|---|
| [0.5 s](../qc/r7/tokoh/still_00.5.png) | 15 | bahu kiri: (719.3, 732.0) | belum tampil | belum tampil |
| [4.8 s](../qc/r7/tokoh/still_04.8.png) | 144 | bahu kiri: (621.5, 777.0) | belum tampil | belum tampil |
| [8.9 s](../qc/r7/tokoh/still_08.9.png) | 267 | bahu kiri: (587.1, 788.0) | bahu kanan: (1212.0, 730.0) | belum tampil |
| [9.7 s](../qc/r7/tokoh/still_09.7.png) | 291 | bahu kiri: (625.9, 784.0) | bahu kanan: (1273.5, 747.0) | kepala ChatGPT: (1320.7, 599.0) |
| [10.5 s](../qc/r7/tokoh/still_10.5.png) | 315 | bahu kiri: (659.3, 775.0) | bahu kanan: (1316.0, 763.0) | kepala ChatGPT: (1365.6, 610.0) |
| [12.2 s](../qc/r7/tokoh/still_12.2.png) | 366 | DECISION:D: (651.0, 695.0) | DECISION:O: (1171.0, 648.0) | DECISION:N: (1325.0, 644.0) |
| [12.8 s](../qc/r7/tokoh/still_12.8.png) | 384 | DECISION:D: (651.0, 699.0) | DECISION:O: (1171.0, 639.0) | DECISION:N: (1325.0, 642.0) |
| [13.5 s](../qc/r7/tokoh/still_13.5.png) | 405 | DECISION:D: (651.0, 699.0) | DECISION:O: (1171.0, 656.0) | DECISION:N: (1325.0, 648.0) |

## Integrasi

- [Override](../lego/r7_override_tokoh.json): persis K_Clawd0, K_Clawd, K_Codex, K_Gemini, B_Codex, B_Clawd, B_Gemini; 7 ganti, 0 tambah, 0 buang.
- Cache: `lego/cache/r7_tokoh_<id>.mov`, ProRes 4444 / yuva444p12le (decode), fps 30000/1001; encoder memakai yuva444p10le dan PNG sesuai handoff.
- Reproduksi: `python3 lego/r7_tokoh.py prepare`, `render`, `compose`, `qc`; pemeriksaan: `python3 qc/r7/tokoh/verify_contact.py` dan `verify_bubble.py`.
- Compose memakai `build_cmd` dari helper resmi, dengan pembatas decoder 2 thread, filter 2 thread, encoder 3 thread untuk mesin bersama. Hanya lapisan mulai <15 s disertakan ke QC rentang ini.
- Rakitan bukti terbaru memakai seluruh override r7 yang tersedia saat perakitan, termasuk kamera r7 dan tujuh lapisan tokoh. Penggabungan bersama berhasil. [Log](../qc/r7/tokoh/gabung.log) dan [cakupan rakitan](../qc/r7/tokoh/assembly_scope.json).
- Pembacaan merek/awal sesi mengikuti handoff R7-BERSAMA yang sudah disiapkan Sutradara. Tidak ada commit/push proyek atau edit PETA dari pekerja ini.

Token: pemakaian sesi tidak disediakan alat CLI; tidak diestimasi. Tidak ada kebutuhan keputusan produk baru.


## Ronde 3

Status: **siap ditinjau; QA teknis lolos**. Cakupan hanya temuan **#1 dan #11**, berdasarkan TASK-R7-tokoh-r2, D-473, serta master `out/varian-A_r7.mp4`. Bagian ini memuat hasil terbaru; angka di bagian sebelumnya berasal dari ronde sebelumnya.

### #1 · tumpuan tokoh sebelum DECISION

- K_Clawd0 dan K_Clawd mengikuti **garis atas bahu**, dihitung dari kontur torso yang tersambung ke bagian bawah matte. Kolom yang masih memuat kepala di atas bahu tidak disalahartikan sebagai garis bahu. Bidang yang tegak tidak dipilih sebagai tumpuan.
- Clawd memakai **75% skala sebelumnya selama di bahu**, agar keempat kakinya muat pada bidang tersebut. Posisi, kemiringan bidang dan bayangan kontak lembut mengikuti matte serta kamera r7 per frame. Kemiringan menempatkan kaki sepanjang garis atas bahu; bentuk tubuh/piksel tetap.
- ChatGPT bertumpu di puncak bahu kanan. Gemini bertumpu pada mahkota kepala ChatGPT, mengikuti posisi, squash, dan kemiringan induknya. Tidak ada lintasan terbang.
- Mulai **f364 / 12,145467 s**, posisi, ukuran, squash, potongan dan gerak tokoh di DECISION memakai ulang paket ProRes lama. **147 frame tokoh identik piksel**, masing-masing 49 frame Clawd/ChatGPT/Gemini. Audio dan bentuk `KarakterPixel.tsx` tidak berubah.
- **Sisa di luar kepemilikan tugas:** Clawd pada **f48 / 1,6016 s** sudah tertanam di movie `D_REPO` (`cache/r7_ui_d_repo.mp4`, mulai 1,53821 s), ketika K_Clawd0 telah habis. Tokoh itu masih di depan sisi baju pada awal transisi, lalu pindah ke kepala cutout. ID D_REPO dan kode UI tidak ada dalam FILE BOLEH tugas ini; tidak diubah. Jadi klaim “seluruh 0–8 detik sudah bebas melayang” belum diberikan. Untuk Sutradara/pemilik tugas UI: [sebelum/sesudah 1,6 s yang tetap](../qc/r7/tokoh/r3/sanding_01_repo_1.6.jpg).

### #11 · bubble bergiliran lalu habis sebelum cincin

- Maksimum **satu bubble terlihat per frame**, dibuktikan dari alpha movie hasil render. Tidak ada irisan bubble dengan strip kepala/wajah.
- Keluar melalui **skala pop-out 6 frame, kurva `leave`**, tanpa fade. Frame terakhir yang masih berisi bubble adalah **f312 / 10,410400 s**; **f313 / 10,443767 s** sudah kosong. Ini bertepatan dengan frame pertama cincin “itu”; tidak ada bubble bersamaan dengan cincin.
- Masing-masing bubble tetap terlihat sampai akhir kata nama model. Saat jarak antarnama kurang dari 6 frame, proses mengecil dimulai pada akhir kata; bubble masih terlihat sampai nama selesai dan habis sebelum bubble berikutnya masuk.
- **Default urutan yang dipakai: ChatGPT → Claude → Gemini**, mengikuti audio terkunci di `edit/words.json` (8,506–9,256 / 9,3734–9,7385 / 9,7484–10,3135 s). TASK menuliskan Claude → ChatGPT → Gemini; perbedaan ini sudah ditanyakan di sesi. Urutan ucapan dipakai agar setiap bubble hadir saat nama tokohnya disebut, tanpa mengubah audio. Belum ada jawaban atas pertanyaan opsional tersebut saat laporan ini ditulis.

### Rumus visual · D-466

| Pesan | Maksud | Alasan | Bentuk visual |
|---|---|---|---|
| Tokoh AI hadir bersama pembicara | Tokoh merupakan bagian dari dunia footage | Kaki di depan dinding tidak memiliki tumpuan yang terbaca | Bidang atas bahu, skala yang muat, kemiringan kaki mengikuti bidang dan bayangan kontak |
| ChatGPT, Claude, Gemini | Penonton mengenali model yang sedang disebut | Bubble serentak bersaing dengan narasi | Satu bubble per nama; pop-out 6 frame sebelum fokus berpindah |
| itu bisa ngebuat sebuah | Perhatian kembali ke penjelasan pembicara | Cincin memerlukan ruang visual setelah perkenalan | Semua bubble sudah kosong di f313; tokoh tetap hadir |

### Waktu untuk integrasi SFX

Frame global pada 30000/1001 fps, dihitung dari 0. Isi bubble dan bunyi tidak diubah oleh tugas ini; onset pop berikut perlu dipakai pekerja audio/Sutradara.

| Bubble | Awal pop | Puncak pop | Awal leave (6 f) | Sudah kosong |
|---|---:|---:|---:|---:|
| B_Codex | f254 · 8.475133 s | f259 · 8.641967 s | f274 · 9.142467 s | f280 · 9.342667 s |
| B_Clawd | f280 · 9.342667 s | f285 · 9.509500 s | f286 · 9.542867 s | f292 · 9.743067 s |
| B_Gemini | f292 · 9.743067 s | f297 · 9.909900 s | f307 · 10.243567 s | f313 · 10.443767 s |

Onset tokoh dan pendaratan DECISION tetap seperti ronde sebelumnya. Detail terukur: [events.json](../qc/r7/tokoh/r3/events.json) dan [bubble_clock.json](../qc/r7/tokoh/r3/bubble_clock.json).

### Bukti terbaru

- **#1, still sebelum/sesudah dari master r7 vs rakitan R3:** [0,4 / 0,9 / 5,0 s](../qc/r7/tokoh/r3/sanding_01a.jpg), [6,6 / 7,4 / 8,9 s](../qc/r7/tokoh/r3/sanding_01b.jpg), [9,7 / 10,5 / 12,1 s](../qc/r7/tokoh/r3/sanding_01c.jpg).
- **#11:** [bubble per nama](../qc/r7/tokoh/r3/sanding_11a.jpg), [leave dan cincin tanpa bubble](../qc/r7/tokoh/r3/sanding_11b.jpg).
- [DECISION sebelum/sesudah](../qc/r7/tokoh/r3/sanding_decision.jpg); [hash frame identik](../qc/r7/tokoh/r3/decision_exact.json).
- [Rakitan 0–15 detik](../qc/r7/tokoh/r3/rakitan_0-15.mp4), 1920×1080, 450 frame, 15,015 detik. Lembar **6 fps / 90 gambar**: [0–5](../qc/r7/tokoh/r3/lembar_6fps_1.jpg), [5–10](../qc/r7/tokoh/r3/lembar_6fps_2.jpg), [10–15](../qc/r7/tokoh/r3/lembar_6fps_3.jpg).
- **22 pasangan still resolusi penuh**: [sebelum](../qc/r7/tokoh/r3/before/) dan [sesudah](../qc/r7/tokoh/r3/after/), nama `fNNNN.png`; frame 12, 27, 45, 48, 144, 150, 198, 222, 263, 267, 285, 291, 299, 309, 313, 315, 318, 342, 363, 366, 384, 405.
- `npx tsc --noEmit`: **exit 0**, [rekaman perintah dan hash sumber](../qc/r7/tokoh/r3/typecheck.json), [log](../qc/r7/tokoh/r3/tsc.log). [Verifikasi tujuh aset](../qc/r7/tokoh/r3/assets.json), [hasil pemeriksaan](../qc/r7/tokoh/r3/verification.json), [pemeriksa yang dapat dijalankan ulang](../qc/r7/tokoh/r3/verify_r3.py).
- **1412 titik kaki hasil decode**, seluruh kaki terdeteksi. Jarak tepi raster terhadap bidang tumpu -8.33…13.33 px; ini cek geometri pada bahu yang berkurva, bukan putusan rasa. Tumpuan dinilai dari still dan lembar gerak terbaru. [Angka per kaki/frame](../qc/r7/tokoh/r3/feet_pixels.json).

### Integrasi dan cakupan file

- [Override diperbarui](../lego/r7_override_tokoh.json): **7 ganti, 0 tambah, 0 buang**, hanya K_Clawd0, K_Clawd, K_Codex, K_Gemini, B_Codex, B_Clawd, B_Gemini. Movie baru: `lego/cache/r7_tokoh_r3_<id>.mov`. Movie ronde sebelumnya tetap tersedia.
- Sumber berubah: `lego/r7_tokoh.py`, `remotion/src/video/bersama/BubbleSapa.tsx`, `remotion/src/video/bersama/tokoh/TokohR7.tsx`, override milik tugas ini, bukti di `qc/r7/tokoh/r3/`, serta bagian laporan ini. `keluarFrames` bersifat opsional; pemakai bubble lain tetap memakai nilai sebelumnya.
- Rakit QC memakai resep pribadi dari salinan `lego_r7.json` sebelum pengerjaan, dengan penggantian tujuh ID saja. Tidak menjalankan penggabung bersama atau menimpa master. Handoff R7-BERSAMA menugaskan commit/push dan integrasi master kepada Sutradara.
- Reproduksi: `python3 lego/r7_tokoh.py prepare-r3`, `render-r3`, `seal-r3`, `compose-r3`, lalu `python3 qc/r7/tokoh/r3/verify_r3.py` dan `proof.py`. Pemeriksaan `seal-r3` memastikan bagian DECISION berasal dari frame lama.

Sisa integrasi: tokoh yang tertanam di D_REPO pada catatan #1 dan penyesuaian onset SFX oleh pemiliknya. Perlu keputusan: urutan bubble pada catatan #11; default yang dipakai mengikuti ucapan. Token: antarmuka sesi tidak menyediakan angka penggunaan; tidak diestimasi.
