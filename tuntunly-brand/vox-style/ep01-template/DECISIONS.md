# DECISIONS · tuntunly-vox (ep01 uji gaya)

**Lima baris (NEGATIF 3).**
- Subjek: Hukum Hotelling (kenapa Indomaret–Alfamart selalu sebelahan), naskah + VO ep01 Soalnya Gini apa adanya.
- Penonton: orang awam Indonesia, menonton di HP, 9:16.
- Tugas video: uji satu gaya Tuntunly yang bisa dipakai tiap episode (kit) + satu video jadi.
- Terjemahan kata gaya "fox animation / seperti referensi": explainer vektor datar ala Vox: kamera diam, medan warna solid bergantian, grain kertas, benda merakit diri, teks kata-per-kata di onset VO, SFX di setiap gerak (angka di REF-SPEC.md).
- Video ini bukan: maskot rubah/hewan, klon adegan referensi (roket, logo, tokoh meditasi), subtitle berpelat, kamera zoom-in terus-menerus.

| ID | Keputusan | Sumber | Status |
|---|---|---|---|
| D-001 | Persetujuan storyboard dilewati: "langsung test dan uji sampai jadi 1 video". STORYBOARD.md + still per beat tetap dibuat sebelum render final | Irfan 28 Nov 20:52 (via TASK.md) | Aktif |
| D-002 | "fox animation" = gaya explainer Vox; tidak ada hewan di referensi → tanpa maskot | koordinator, dikabarkan ke Irfan | Aktif |
| D-003 | Palet turunan untuk medan penuh: oranye bakar #B9471C (hue 16°, dari oranye merek 34°), hijau tua #0F4A2E (hue 152°, dari hijau 140°), pasir #E9C48F, kulit #C98E66 (benda). **Perlu keputusan Irfan** | kit/tokens.ts `TURUNAN` | Aktif |
| D-004 | Kata aksen tanpa serif: Geist 300 italic vs Geist 700 (kontras bobot). Serif ala referensi (Playfair) tidak dipakai karena BRAND.md "tanpa serif". **Perlu keputusan Irfan** bila ingin serif OFL | BRAND.md, REF-SPEC | Aktif |
| D-005 | Musik bed = satu-satunya bed yang pernah dipakai (Kenyset nightfall-future-bass, 0–16,5 dtk diulang, −16 dB dari median ucapan). Lisensi BELUM diverifikasi. **Perlu keputusan Irfan** sebelum publikasi | TASK.md | Aktif |
| D-006 | Teks layar = naskah (bukan kata ASR); timing dari words json lewat penyelarasan difflib (kata.json) | TASK.md "naskah + VO = sumber kebenaran" | Selesai |
| D-007 | Formula Soalnya Gini: teks kinetik tanpa pelat, satu kata aktif disorot, "?" tampil, tanpa KLIK | v2/KEPUTUSAN-IRFAN.md 01:18 | Aktif |
| D-008 | Logika dunia (ADDENDUM-4): gerobak tidak jatuh dari langit (draft awal) — didorong masuk dari tepi oleh penjualnya; semua benda menapak pasir/lantai, bayangan kontak tepat di bawah | ADDENDUM-4 + still draft 1 | Aktif |
| D-009 | Kamera diam di dalam bingkai (gaya Vox); perubahan skala hanya lewat potong-zoom (C20) pada kata yang mengganti ide, karena diagram 1 km di 9:16 terlalu tipis bila selalu lebar | GAP.md §2, audit inversi 2 | Aktif |
| D-010 | Medan close-up penjual = kuning (bukan pink): payung pink hilang di medan pink (still f476 putaran 1) | still | Selesai |
| D-011 | Toko minimarket generik (kanopi pink/hijau, tanpa logo/nama); warna penjual pink/hijau dipakai konsisten pantai → kota | aturan merek pihak ketiga | Aktif |

## Perlu keputusan Irfan (default sudah dipakai di v1)
1. Palet turunan (D-003): pakai sebagai token resmi Tuntunly Vox? Default: ya, untuk medan saja.
2. Serif untuk kata aksen (D-004)? Default: tidak; Geist 300 italic.
3. Musik (D-005): verifikasi lisensi nightfall atau pilih trek lain? Default: tetap, ditandai belum diverifikasi; jangan dipublikasi sebelum dicek.

## v2 (28 Nov 2026 21:54-, task 20261128-tuntunly-vox-ep01-v2, koordinator atas nama Irfan)
Ledger append-only; baris v1 di atas tidak diubah. Sumber = TASK.md koordinator ("Irfan ingin satu gaya Tuntunly yang konsisten dan dipakai terus, jadi video harus memakai pustaka itu").

| ID | Keputusan | Sumber (kata verbatim) | Cakupan | Status | Menggantikan |
|---|---|---|---|---|---|
| D-012 | Semua orang = `Character` pustaka vox-vector-draw lewat `kit/Orang.tsx` (pose + spring + idle + walk, variasi build/rambut/baju); `kit/Puppet.tsx` usang | TASK: "Ganti semua orang dengan `Character` dari pustaka" | semua adegan | Aktif | Puppet (v1) |
| D-013 | Benda = resep objek pustaka (`kit/Benda.tsx`: Gerobak, Rumah, PinToko, Papan, Sekolah, Batu; toko = `Shop` pustaka); tema = `kit/vox.ts` TEMA (tuntunly + hijau merek penuh untuk penjual B) | TASK: "benda ... pakai/turunkan dari objek pustaka dengan aturan layer datar skill" | semua adegan | Aktif | benda.tsx v1 |
| D-014 | Skala 9:16: diagram pantai mengisi tinggi (laut 760, orang 260 px dari 160, pembeli 11 -> 7), satu potong-zoom baru di 13,55 dtk (s 1,6), zoom maks 2,1 supaya laut tidak naik ke pita teks; pembuka gerobak 330 px, toko 470 px, peta ikon besar | TASK butir 2: "objek fokus besar, crowd dikurangi (lebih sedikit orang tapi lebih besar)" | b01-b21 | Aktif | D-009 (diperluas, tidak dibatalkan) |
| D-015 | Teks kalimat 84 -> 96 px, satu posisi y 430 untuk semua kalimat (hero tetap tengah), "Nempel." raksasa juga di 430; label mono 40 -> 48 | TASK butir 3: "Teks kinetik terlalu kecil ... posisi konsisten per jenis beat" | semua teks | Aktif | |
| D-016 | Peta minimarket: ikon tampak depan (sekolah 440 px, 3 rumah 160 px) menggantikan ikon tampak atas; cincin titik ramai di belakang bangunan, warna campuran solid (bukan multiply/opacity); pin 210 px | TASK butir 4: "buat lebih tegas/besar dan lebih sedikit elemen" | b16-b18 | Aktif | |
| D-017 | Penutup: rumah besar di depan, dua toko di seberang jalan (kedalaman vertikal) | TASK butir 2 (komposisi vertikal) | b21 | Aktif | |
| D-018 | Waktu peristiwa (`waktu.json` t) TIDAK diubah: cue SFX + mix v1 dipakai apa adanya (gerak baru jatuh di detik yang sama) | TASK butir 5: "ubah cue SFX hanya mengikuti perubahan gerak" | audio | Aktif | |
| D-019 | Nama berkas `tuntunly-vox-ep01-v2.mp4` mengikuti TASK (skill revisi.md menyarankan `<proyek>-r<n>`; v2 tetap menghitung naik, tidak bentrok) | TASK SELESAI JIKA | keluaran | Aktif | |

## v3 (28-29 Nov 2026, task 20261128-tuntunly-vox-ep01-v3, koordinator atas nama Irfan)
| ID | Keputusan | Sumber (kata TASK) | Cakupan | Status | Menggantikan |
|---|---|---|---|---|---|
| D-020 | Pantai = adegan luar ruangan (outdoor.md): horizon 900, laut = bidang jauh diredam 38 % ke medan (satu garis ombak), dua baris kedalaman; pembeli 7 x 260 -> 5 x 380, penjual 290 -> 420, gerobak 150 -> 210, penggaris 900 -> 740 px | TASK butir 1 "tidak boleh lagi orang mungil di pita tipis" | pantai1-3, rugi, pembuka (laut) | Aktif | D-014 (skala) |
| D-021 | Medan warna tetap jadi "langit" diagram (bukan `day.sky` biru pustaka): medan bergantian = ciri gaya yang dipertahankan TASK butir 7; outdoor.md soal langit dibaca sebagai praktik, bukan mutlak | TASK butir 7 vs outdoor.md | pantai | Aktif | |
| D-022 | Zoom maks 2,1 -> 1,6 (13,55 dtk: 1,4); titik dunia y 700 di layar y 600 | turunan D-020 | bingkai pantai | Aktif | D-014 (zoom) |
| D-023 | Pembeli tepat di tengah dua gerobak = netral (belum memilih) | logika dunia (audit v3) | b05-b06 | Aktif | |
| D-024 | Mikir: loh = handAt dua telapak terbuka + lompat; tunjuk = pointAt ke tengah (jari berhenti sebelum tiang); geser = dorong tampak samping, kepalan di pegangan (pegangan close-up 360 satuan, `Gerobak tinggiPegangan`) | TASK butir 5 | b07 | Aktif | pose kaget/dorongDepan v2 |
| D-025 | Hotelling: `Whiteboard` pustaka (bingkai tinta) + model 1929 di area tulis; tangan berspidol mengikuti ujung busur, pointAt ke titik temu, menoleh ke kamera | TASK butir 3 | b15 | Aktif | Papan kertas v2 |
| D-026 | Peta: skuter berpengendara (Scooter r9) melintas 41,95-44,0 dtk tanpa cue SFX baru (masuk bersama cue `@jalan_gambar`); sekolah 460 + 2 rumah 240 di atas jalan 290 px, pin 240 | TASK butir 4 | b16-b18 | Aktif | D-016 |
| D-027 | Pejalan "rugi" berjalan di baris depan dan berhenti di depan gerobak A | kelemahan v2 (tersembunyi) | b20 | Aktif | |
| D-028 | Penjual B boleh terpotong tepi kanan saat "mundur ke ujung" (x > 760, `cropOk`) | isi beat | b13 | Aktif | |
| D-029 | Cue SFX dan mix tidak diubah (md5 audio v3 = v2) | TASK butir 7 | audio | Aktif | |
| D-030 | Kamera berlapis: tiap adegan = `Panggung` + `Lapis` (langit k 0 · jauh 0,45 · mid 0,85 · tokoh 1 · dekat 1,3 · teks 0,15); jalur PCHIP per adegan (`ep01/kamera.ts`), balik arah hanya setelah tahan ≥ 0,25 dtk; potong-zoom v3 (BINGKAI) diganti dorong/pan/tarik mundur; Grain tetap terkunci ke layar | Irfan t292u 29 Nov ±01:30: "kamera masih statis", "apakah semuanya satu layer datar sehingga tidak bisa zoom in/out" (lewat TASK v4 butir 1) | semua adegan | Aktif | D-001 (kamera diam, STYLE v1-v3) |
| D-031 | Kata kunci = Instrument Serif italic (OFL) 1,16x + scale-pop 1,28 -> 1 (kurva land, tanpa overshoot); mask hanya vertikal | TASK v4 butir 2 ("Geist italic ATAU serif OFL bila jelas lebih baik — catat keputusannya untuk Irfan") | teks kinetik | usul, menunggu Irfan (balik ke Geist: `HURUF.aksen.serif = false`) | STYLE §4 "serif: tidak" |
| D-032 | Beat tipografi layar penuh "Yang rugi?" (49,6-50,55 dtk, pantai muncul 50,55); "Nempel." terjangkar ke dunia di atas dua payung (ikut kamera); "1929" di papan 2,3x label + pop | TASK v4 butir 2 | b19, b12, b15 | Aktif | |
| D-033 | Pantai lebih tenang: pembeli 5 -> 3, laut diredam 38 -> 52 %, bayangan laut dibuang, bibir pasir dekat lensa (k 1,3) satu warna | TASK v4 butir 3 ("pantai lebar terlalu ramai") | pantai1-3, rugi, pembuka (laut) | Aktif | D-020 |
| D-034 | Whip pan (C07) hotelling -> peta menggantikan wipe dari bawah: pita dua adegan digeser 1080 px, 7 f percepatan + 11 f pendaratan, kecepatan kontinu di potongan, blur arah ≤ 28 px; cue `whip` 40,05 menggantikan `wipe` 40,25 | TASK v4 butir 1 + 4 | b16 | Aktif | |
| D-035 | Cue `potong` 22,88 dan 34,02 (klik potong-zoom yang sudah tidak ada) -> `dorong` (desir pelan −19 dB) di puncak gerak kamera 23,2 dan 34,4 | TASK v4 butir 4 (cue hanya untuk gerak kamera baru) | audio | Aktif | D-029 |
| D-036 | Putaran revisi 1 (dari still): dorong pantai1 1,3 -> 1,16 dan pantai2 1,5 -> 1,35 (penjual tinggal tangan di tepi bingkai), Hotelling 1,15 -> 1,1 (tepi papan terpotong) | audit sendiri | pantai1, pantai2, hotelling | Aktif | |
| D-037 | Templat shot r11 (OutdoorHero/Exchange/Pair) TIDAK dipakai: diagram pantai = kerumunan + penggaris (jalur "free scene" SKILL §1.1), templat tidak memuat penggaris/dua baris; preset suasana r11 bertabrakan dengan medan warna bergantian (D-021) | TASK v4 butir 3 ("di mana cocok") | pantai | Aktif | |
- `claude/vox-vector-draw/` tidak diubah (tidak ada bug nyata). Alat baru proyek: `kit/alat/cek-vox.mjs`.
