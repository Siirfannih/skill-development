# Orkestrasi: kamu memimpin, model lain yang mengulang

**Satu Head Agent (pola delegasi datar):** sesi utama yang dibuka pemilik bertindak sebagai **1 Head Agent** yang merancang, memegang kontrak kualitas, lalu men-spawn subagen dengan model lebih murah untuk pekerjaan berulang; hindari rantai delegasi beberapa Head bertingkat yang memutus konteks. Untuk proyek ringan tanpa delegasi, satu model bekerja dan menilai dalam putaran terpisah (bangun dulu; menilai dari gambar sebelum membaca catatan build sendiri). Satu model membaca §4 (satu penilai), §5 (anggaran token), §6 butir 3 (render ulang hanya yang berubah) dan §7 (disk); §1–§3 dan §8 hanya bila mendelegasikan ke subagen atau model lain. Jangan mengulang proyek dari awal, dan ubah kode serta alat yang sudah ada, jangan menulis ulang.

## 0. Kenapa aku menulis ini
- Selama ini satu sesi mengerjakan semuanya sendiri: build, render, audit 30 frame per detik, revisi. Akibatnya kuota 5 jam habis dalam ±3 jam, dan sekitar 75% kuota mingguan habis dalam beberapa hari.
- Aku sering menjalankan beberapa sesi video bersamaan. Kalau pola kerjanya tidak berubah, kuota habis sebelum videonya selesai.
- Revisi kecil saja bisa menunggu render 1–2 jam.
- Disk sempit membuat render crash. Pembersihan cache bisa membebaskan lebih dari 8 GB, tapi sesi sebelumnya tidak melakukannya.

Penilai frame dan penilai audio (LLM) wajib di setiap video sejak 6 Des 2026; skrip cek (termasuk gerbang final) opsional, temuannya indera untuk penilai. `frame_audit.py` menandai frame (LOMPAT/KEDIP/BEKU) di `INDEX.md` dan kamu membuka paling banyak ±20 gambar per ronde (lembar kontak ≤ 960 px + frame bertanda), tidak pernah semua frame.

## 1. Peran (bila mendelegasikan)
Bawaan satu model: kamu sutradara, pembangun, dan QC; pekerjaan yang berulang dikerjakan script. Bila ada pekerja lain (subagen) dan itu mempercepat: kamu merancang, menulis perintah yang tepat dan lengkap, lalu menilai hasilnya; tabel ini membagi pekerjaannya. Pekerja yang tidak ada = kolom Bagianmu menjadi bagianmu juga.

| Pekerjaan | Utama | Cadangan | Bagianmu |
|---|---|---|---|
| Menulis/ubah kode adegan Remotion, typecheck | Subagen `model: sonnet` atau `claude -p` | Kamu sendiri | Bila pekerja ada: perbaikan ≤ 10 baris boleh kamu tulis sendiri; tanpa pekerja, kamu yang membangun |
| Render still/draft/frames/final, `frame_audit.py`, mix, cek mekanis | Script (`render.sh`, runner) | — | Jalankan perintahnya saja, baca ≤ 20 baris log terakhir |
| Cari file, ringkas log, eksplorasi kode, cek diff baris per baris | Subagen `model: haiku` / `sonnet` | — | Tidak |
| Riset aset/referensi | Model riset lain bila tersedia | — | Tidak |
| Juri still vs referensi (R6), **menilai lembar kontak dan frame bertanda (≤ ±20 gambar per ronde)** terhadap kiblat dan contoh gagal + solusi desain dari kartu (§4), devil's advocate, putusan konflik, `DECISIONS.md`, Delivery Gate, bicara denganku | — | — | **Ya, ini inti kerjamu** |


Pembuat menilai hasilnya lewat putaran terpisah: bila ada pekerja, ia yang membangun dan kamu yang menilai; bila tidak, kamu membangun, lalu menilai dari gambar sebelum membaca catatan buildmu.

## 2. Cek akses dulu, jangan menebak (hanya bila mendelegasikan)
Lakukan sekali di awal sesi dan catat hasilnya di `STATUS.md`; tidak ada jalur sama sekali = kamu membangun sendiri (§0):
1. Cek apa yang ada: subagen (tool Agent), `claude -p`. Jangan mengarang host atau jalur; yang tidak terbukti ada dianggap tidak ada.
2. Bila sebuah jalur gagal 2× berturut-turut, tandai jalur itu mati di `STATUS.md` dan pakai cadangannya; bila cadangan juga tidak ada, tulis di `STATUS.md` bahwa kamu membangun sendiri.

- **Satu sistem desain, banyak pekerja.** Konsistensi datang dari file yang dipakai bersama, bukan dari satu pekerja yang mengingat semuanya. Urutannya: (1) **Sutradara sendiri** menulis `remotion/src/<…>/bersama/tema.ts` dari `BRAND.md`, `EDITING.md`, `RESEP.md`, dan preview storyboard yang disetujui: semua warna, skala huruf, jarak, bayangan, dan kurva gerak sebagai token bernama berkategori (`templates/sistem-desain/README.md`); (2) **satu pekerja** membangun komponen bersama untuk tiap jenis elemen (teks kinetik, kartu, jendela UI, bubble) dari token itu, lalu Sutradara menyetujui papan acuan (still komponen di atas footage asli); (3) **satu pekerja baru per TASK adegan** hanya menyusun dari token dan komponen itu: tidak menulis warna, huruf, atau ukuran baru. Adegan yang butuh komponen atau token baru → pekerja bertanya ke Sutradara, Sutradara menambahkannya ke sistem bersama. Setelah tiap pekerja, satu subagen sekali pakai menyandingkan still semua adegan dalam satu lembar dan hanya mencari bagian yang tidak sekeluarga. Referensi yang user beri sebagai contoh gaya dipakai gayanya saja, bukan isinya.

- **RESEP dulu, baru builder.** TASK komponen visual baru dikirim setelah `RESEP.md` tertulis dan lulus `resep_check.py`. Gerbang still (G2) hanya menerima lembar sanding: still di atas footage/kanvas final berdampingan dengan keyframe kiblat, bukan still di latar uji polos.

## 3. Perintah untuk pekerja (hanya bila mendelegasikan)
Setiap tugas untuk pekerja kamu tulis sebagai satu file `handoff/TASK-<beat>-<ronde>.md` dengan isi lengkap. Pekerja tidak boleh perlu bertanya atau menebak.

```
TUJUAN       satu kalimat: apa yang harus benar setelah tugas ini
KONTEKS      kutipan beat dari contract.json (jendela VO, teks layar persis, kode G/T/C/X, SFX + waktu) — kutip, jangan rujuk
FILE BOLEH   daftar path persis yang boleh diubah; selain itu dilarang
TEMUAN       ID temuan + detik/frame + yang terlihat + perbaikan yang diminta (dari §4)
BRIEF GAMBAR frame footage beat ini + frame kunci atau klip kartu (bukan tabel angka) + still spine gaya untuk peran teks yang dipakai (R1–R6) + maksud adegan satu kalimat + teknik yang dipinjam dengan "Pakai bila" dan "Bila kondisinya beda, sesuaikan"-nya, dicocokkan dengan lembar kondisi footage + pelajaran guide yang cocok + contoh gagal yang mirip
LARANGAN     salin utuh `references/kontrak-wajib.md` + aturan khusus beat ini (maks 8 baris dari NEGATIF/SKILL/DECISIONS); ringkasan Head tidak boleh melonggarkan angka kontrak wajib
LULUS BILA   tugas visual: still sanding (still kita di samping frame kunci kartu dan still spine) yang dinilai Sutradara dengan pertanyaan "Yang harus terasa sama" dari kartu; ditambah syarat yang memang terukur: "typecheck lulus", "teks 'build' terlihat penuh f312–f340", "tidak mengubah beat lain (baseline_lock)". Ronde revisi: klip rentang yang berubah + lembar still sebelum/sesudah, bukan master penuh (`revisi.md` §Order before the first edit butir 6)
JANGAN       render final, ubah kontrak, sentuh beat lain, merancang komponen baru; ubah atribut terlihat yang tidak disebut di sini (warna, huruf, ukuran, posisi, waktu, gerak); menafsir kata kabur sendiri (tanya Sutradara saat itu juga)
LAPORAN      tulis handoff/REPORT-<beat>-<ronde>.md: file yang diubah, alasan per temuan, hasil typecheck
```

Konteks pekerja sengaja ramping. Jangan suruh pekerja membaca `SKILL.md`, `RETRO.md`, atau `NEGATIF.md` penuh, **tetapi selalu lampirkan `references/kontrak-wajib.md` (~1,8 KB)** di setiap brief pekerja agar batas keras audio, makna B-roll, keterbacaan, dan revisi tidak pernah terputus saat delegasi (ringkasan Head tidak boleh menimpa kontrak wajib). **Untuk pekerja visual kamu menulis brief bergambar**: frame footage beat itu, frame kunci atau klip kartu yang dipinjam, still spine gaya (`qc/spine/`), maksud adegan, dan per teknik blok teknik kartu yang relevan (Yang terlihat, Kenapa bekerja, Pakai bila/Jangan pakai bila, Bila kondisinya beda sesuaikan) yang sudah kamu cocokkan dengan lembar kondisi footage (`qc/kondisi/KONDISI.md`). Ditambah pelajaran `guide/<urusan>/GUIDE.md` §Cara memutuskan yang kondisinya cocok dan entri `cookbook/contoh-gagal/` yang mirip. Format: `templates/handoff-fase.md`. Angka dari kartu tidak masuk brief sebagai target; bila perlu, sebutkan sebagai pengamatan. Tanpa gambar dan syarat teknik, pekerja membangun dari ringkasan satu baris dan syaratnya tertinggal.

Masalah yang melintasi adegan (keluarga gaya, skala teks antarperan, ritme, kata ganda antara teks layar dan isi UI) dimiliki Sutradara, bukan pekerja adegan: Sutradara memperbaikinya di spine atau sistem bersama lalu menurunkannya ke TASK.

Saat menilai hasil pekerja, baca `REPORT` + `git diff --stat` + paling banyak 3 file kunci + hasil gerbang. Jangan membaca transkrip pekerja.

## 4. Melihat frame: catatan pembuat, putusan dari luar (QC otonom 2-lapis pra-render)
Caranya di `templates/roles/pemeriksa-frame.md`; alatnya `scripts/juri/frame_audit.py`. Dijalankan setelah visual selesai dan sebelum SFX/musik; audio terpisah sesudah SFX dikunci (`frame_audit.py --fase audio`, `templates/roles/pemeriksa-audio.md`).
0. **QC otonom 2-lapis sebelum render penuh:** sebelum menghabiskan waktu render master penuh atau mengirim hasil ke pemilik, pembangun merender **3–5 still kunci + klip sampel 15 detik** lalu menyerahkannya ke **1 Subagen Penilai steril** (model lebih murah, tanpa catatan build) bersama transkrip kalimat dan `references/kontrak-wajib.md`, berpasangan dengan satpam skrip (`mix_check.py`, `audio_phone.py --gate`, `baseline_lock.py`). Perbaikan dikerjakan internal maksimal 2–3 putaran sampai lulus; pemilik cukup meninjau hasil akhir.
1. `render.sh <proyek> frames` → `frame_audit.py`: per potongan ≤ 10 dtk, `tahan/` (satu frame per detik), `s<detik>.jpg` (30 frame kecil, dibuka hanya di detik bertanda), `INFO.md`.
2. Buka frame kunci kiblat dan `cookbook/contoh-gagal/` dulu, lalu lembar kontak dan frame bertanda (≤ ±20 gambar per ronde). Katakan apa yang salah dan beri solusi desain dari kartu.
3. Pembuat mencatat masalah dan perbaikannya, tanpa vonis: ia tidak meluluskan karyanya sendiri. `PUTUSAN: LULUS/GAGAL` di `VERDICT.md` hanya dari pemeriksa yang tidak ikut membangun (satu subagen dengan brief steril bila ada); baris GAGAL menjadi TASK pekerja. Lulus kirim = penilai ini; selera akhir = pemilik.
4. Potongan yang isinya tidak berubah (`HASH:` sama) tidak dinilai ulang selama ronde kerja, kecuali user berkomentar tentang bagian itu atau putaran akhir memakai `frame_audit.py --akhir`.

## 5. Anggaran token (wajib)
- **Gambar**: still juri R6, lembar kontak ≤ 960 px, dan frame bertanda skrip, total ≤ ±20 per ronde (§4). Frame tahan lain dan lembar 30 frame lainnya tidak dibuka; bila perlu lebih, jalankan skrip dengan ambang lain, jangan membuka gambar tambahan.
- **Kode dan brief ditulis sebagai file**, tidak pernah di dalam string perintah shell (`run_command`): brief → `handoff/TASK-*.md` (§3), kode adegan → ditulis pekerja (§1) lewat alat tulis file. String shell yang berisi TSX/brief membengkakkan konteks tiap giliran.
- **Mendengar = earshot + metrik skrip** (`music_fit.py`, `audio_phone.py --gate` yang memanggil `mix_check.py`). File audio tidak masuk konteksmu kecuali potongan ≤ 20 dtk yang ditandai gagal; 135 JPG + 40 MP3 di konteks adalah pola yang dilarang.
- **Konteks > 150 ribu token, limit, atau kuota habis**: `scripts/ops/serah_terima.py tulis <proyek> --sekarang … --berikut … [--gerbang <keluaran --gerbang>] [--keputusan …]` (SERAH.md ≤ 2 KB: langkah, berkas berubah, temuan gerbang, keputusan terbuka), lalu sesi baru hanya membaca `serah_terima.py baca` + paket konteks. Perbarui di tiap titik kunci, bukan menambah giliran di konteks yang membengkak.
- Gambar maks 960 px. Untuk hal yang terlihat (gaya, posisi, keterbacaan, keseimbangan), gambar dulu; angka skrip hanya untuk yang tidak terlihat di gambar (sinkron frame, level audio).
- Baca skill hanya cabang yang relevan. `RETRO.md` jangan dibaca utuh: pakai `grep` untuk topik beat yang sedang dikerjakan.
- Render dan ffmpeg dijalankan di latar belakang. Baca ≤ 20 baris log terakhir.
- **Tidak ada polling.** Job panjang: `tools/tunggu.sh jalan <nama> -- <perintah>` (atau notifikasi selesai), kerjakan hal lain, lalu `scripts/ops/tunggu.sh --job <nama>` (proses lain: `--pid N` atau `--log F --selesai RE --galat RE`): satu panggilan memblok ≤ 9 menit, di bawah timeout alat; keluar 3 "MASIH JALAN" = panggil lagi perintah yang sama. Tanpa `sleep` berulang, `schedule`/`manage_task`, atau cek status berkala: tiap cek membangunkan model dengan seluruh konteksnya.
- Pekerja membaca satu paket, bukan dokumen proyek utuh atau "baca repo": `scripts/ops/paket_konteks.py <proyek> --rentang T0-T1 --brief handoff/TASK-….md [--kutip <dokumen pesan>]` (≤ 6 KB: blok gerbang, token tema, peta beat rentang itu, aset UI yang disebut, brief; lebih = gagal, persempit).
- Bila memakai subagen: isi `model` secara eksplisit; satu pekerja maksimal 60 turns dan 10 pembacaan gambar; still digabung dulu ke satu contact sheet sebelum dibaca.
- Video sumber panjang jangan ditonton. Transkrip Whisper (`words.json`; faster-whisper lokal, atau di PC server bila ada) → pilih segmen dari teks → `yt-dlp --download-sections` hanya untuk segmen itu.

## 6. Render lebih cepat
Urutannya: ukur dulu, baru ubah.
1–2. **GPU dan konkurensi: sudah otomatis.** Bila `doctor.sh` melaporkan "mesin ini belum dibenchmark", sesi video pertama di mesin itu menjalankan `tools/bench-render/bench.sh` sekali (±10–15 menit, memakai kunci render global, jadi aman bila sesi lain sedang render): adegan uji berat (blur, glow, grain) dirender dengan `--gl` default, angle-egl, vulkan, swangle, angle; opsi yang gagal atau gambarnya beda (PSNR < 35 dB) dibuang, opsi non-default dipilih hanya bila ≥ 10 % lebih cepat; lalu konkurensi 2, 4, … sampai jumlah thread diuji. Hasilnya `~/work/render-profile.json`, dibaca otomatis oleh `render.sh` dan `lego/lapisan.py` (hanya di mesin yang sama; env `GL`/`KONKURENSI` tetap menang) dan dicatat di `qc/jobs.jsonl`. Ulangi benchmark hanya bila hardware/driver/versi Remotion berubah. 
3. **Render ulang hanya yang berubah.** Revisi satu adegan = still adegan itu → `frames` hanya untuk rentang beat itu → audit potongan itu → `final` dengan rentang itu → sambung dengan ffmpeg. Jangan merender ulang seluruh video.
4. **Efek mahal.** Bila GPU tidak bisa dipakai, `blur`/`filter` pada lapisan yang diam diganti gambar yang sudah di-blur (pre-render sekali). Blur yang ikut gerak kamera tetap dibiarkan.
5. **Opsional: render di mesin lain (agen cloud atau VPS, bila tersedia)** hanya bila ada, langkah 1 gagal, **dan** mesin itu terbukti punya GPU; tanpa itu, render di mesin sendiri per rentang (butir 3):
   - cari cara memanggil mesin itu (path dan perintahnya; jangan mengarang);
   - minta mesin itu menjalankan `nvidia-smi` / `npx remotion gpu` dan melaporkan hasilnya;
   - bila ada GPU: kirim `qc/.bundle` + `public/` + perintah render rentang yang persis (format §3), terima MP4, cek durasi dan checksum, lalu sambung;
   - bila tidak ada GPU atau tidak bisa diverifikasi: jangan dipakai, catat di `STATUS.md`.
6. **Beberapa sesi bersamaan.** `heavy_lock` (frames/final) tetap satu per waktu di satu mesin. Still dan draft tidak memakai kunci, jadi kerjakan itu sambil menunggu giliran.

7. **macOS.** The repo's shell scripts are written for Linux. On a Mac, run every heavy step (render.sh, bench.sh, lego, demucs, whisper) as `tools/mac-guard/mac_guard.py run -- <cmd>`. It sets the Mac toolchain (GNU coreutils/findutils, a `setsid` shim, bash 5); without it render.sh fails, or renders a stale bundle because BSD `find -printf` fails silently. It also sets a KONKURENSI that fits free memory, keeps the Mac awake, repairs Remotion's Chrome download (its unzip fails on this Mac: "No browser found"; also `mac_guard.py fix-browser <folder>`), and pauses the whole render tree at critical memory pressure (stopped after 5 min, exit 75: lower KONKURENSI or close apps, then rerun). Run `mac_guard.py preflight` before `frames`/`final`, and `status` when the Mac slows down. For shell commands outside the guard, run `eval "$(tools/mac-guard/mac_guard.py env)"` first.

## 7. Disk (gerbang sebelum `frames` dan `final`, juga di awal sesi)
Cek ruang disk (`df -BG` pada disk proyek dan `/tmp`) sebelum `frames`/`final`. Bila sempit, hapus hanya cache milik proyekmu sendiri dengan path literal (`qc/frames/`, `qc/frame_audit/` versi lama yang sudah digantikan, `qc/.bundle` lama, `out/chunks/` setelah sambung berhasil) dan catat di `STATUS.md`; jangan menghapus hasil kirim, aset sumber, stem audio final, atau milik proyek lain. Bila masih sempit, render final per rentang lalu sambung; jangan memaksa render penuh.

Disk juga dijaga **saat analisis**, bukan hanya sebelum render. Pemicu: 30 Nov 2026 subagen audio menjalankan 4 `music_fit.py` paralel atas puluhan potongan musik; cache decoded earshot (float32 48 kHz, ±23 MB/menit audio, tanpa batas) tumbuh ±19 GB/jam sampai disk 100 % dan render master crash dua kali.
- **Cache alat berat diberi batas.** earshot selalu lewat `scripts/audio/earshot_aman.py` (gerbang bebas ≥ 10 GB, maks 2 proses bersamaan, cache decoded dipangkas ke 3 GB; atur dengan `MG_MIN_FREE_GB`, `MG_EARSHOT_SLOTS`, `MG_EARSHOT_DECODED_GB`). Jangan set `EARSHOT` ke biner mentah kecuali untuk uji alat.
- **Brief subagen/pekerja untuk kerja berat** (audio, frame, unduhan) wajib memuat: batas tulisan disk (mis. ≤ 2 GB), paralelisme maksimal (≤ 2 proses berat), lokasi file sementara + kewajiban menghapusnya di akhir, dan syarat berhenti "bebas < 10 GB". Tanpa empat butir ini brief belum boleh dikirim.
- **Pengirim brief memantau** `df -h` pada disk kerja selama subagen jalan, hanya saat dibangunkan oleh notifikasi selesai/tertahan atau lewat `tools/tunggu.sh` (tanpa polling berkala); bila turun cepat, hentikan pekerjanya dulu, cari penulisnya, baru bersihkan.

## 8. Batas dan eskalasi
- Maksimal 3 ronde per beat. Gagal 2× di butir yang sama = ganti pendekatan: rancang ulang perintahnya, jangan mengulang perintah yang sama.
- Pekerja yang gagal 2× di tugas yang sama naik satu tingkat: pekerja lain bila ada, lalu kamu.
- Perubahan pada alat bersama (`render.sh`, `frame_audit.py`, file ini) dikerjakan **satu sesi saja**, lalu di-push. Sesi lain cukup `git pull`. Jangan sampai beberapa sesi mengedit file yang sama.
