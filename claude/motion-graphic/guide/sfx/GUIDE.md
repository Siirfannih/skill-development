# SFX: pilar sound design, satu cue untuk setiap objek/visual penting

**Tujuan.** Setiap objek atau visual yang muncul/bergerak punya satu bunyi dari pilarnya: transisi kamera & split, tick KT & UI (mode per proyek, bervariasi), foley taktil, aksen & riser (Lantai E24, `FAMILI.md` §0). Bunyi yang sama selalu berarti hal yang sama, dan jaraknya dijaga supaya tidak menjadi lapisan klik yang melelahkan.

## Bagus itu seperti apa
- Kiblat 55 (Storytelling with footage): ±30 SFX berlabel dalam 46 dtk (±0,65/dtk). Hantaman di frame 0, pop saat foto muncul, whoosh di gerak kamera besar, snare + glitch di judul bab, riser menuju jawaban, sub drop di punchline.
- 02: shutter saat cut ke close-up, paper rip saat scrapbook muncul.
- 05: klik/tap hanya di UI asli yang benar-benar diklik.
- Contoh gagal: 324 cue dalam 95 dtk, 220 di antaranya klik per kata dari satu file yang sama di level momen, dengan bunyi UI (mouse click, notif, pin, glass pop) untuk cerita sinematik: berisik dan salah palet. Tick per kata yang benar berbeda di tiga hal: klik impuls tunggal, varian/rate berputar, dan level detail −14…−20 dB.

## Cara
1. **Kosakata dari kiblat sebagai famili, jumlah dari objek.** Kolom SFX kartu kiblat dan `FAMILI.md` memberi **famili** bunyi (karakter, bukan nama file); jumlah SFX mengikuti jumlah objek/visual penting di render, bukan angka per detik kiblat.
2. **Daftar objek (`objects.json`) dan cue.** Dari render terkunci tulis setiap objek/visual yang muncul atau bergerak: `{t, objek, peran, famili}` (`famili` = id di `FAMILI.json`); tiap cue membawa `pilar` (`bed`, `transisi`, `tick`, `taktil`, `aksen`), dan bed membawa `dur` sepanjang video; yang sengaja senyap diberi `senyap: true` + `alasan` (garis tergambar, subtitle, hover). Item barisan yang masuk terpisah (> 2 frame) = satu objek masing-masing; yang serentak (≤ 2 frame) = satu event.
3. **Cari per famili, tiga tingkat, sampai ada yang lolos dengar.** Folder adalah kumpulan kandidat, bukan allowlist; palet terlarang tetap ditolak (`FAMILI.md` §Sumber):
   1. **Lokal, bila ada** (tanpa folder lokal mulai dari tingkat 2): `~/sfx/SFXIrfan` (nama file = fungsi yang Irfan tetapkan; katalog + famili: `SFXIRFAN.md`), lalu `~/sfx/Epidemic` (famili yang tipis di SFXIrfan, sudah diperiksa; katalog + putusan: `EPIDEMIC.md`), lalu `~/sfx/Kenyset`, lalu set SFX proyek lain dengan alasan tertulis. File lokal dipakai bila `earshot rank "<deskripsi famili>"` (bila earshot ada) memberi strong/plausible **dan** `scripts/audio/sfx_vet.py --famili <id>` tidak GAGAL.
   2. **Gratis berlisensi**, bila tidak ada file lokal yang lolos atau peran butuh variasi: `python3 scripts/audio/sfx_cari.py --famili <id> --out projects/<proyek>/sfx/kandidat` (Freesound CC0 + Mixkit; unduh, lisensi ke `SOURCES.md`, periksa, dengar). Tidak berbayar, jadi dijalankan tanpa menunggu.
   3. **Berbayar atau berakun**: ElevenLabs SFX (biaya disebut dulu, Lantai F28c); Epidemic Sound hanya bila MCP `Epidemic_Sound` ada di daftar tool sesi atau `~/.config/epidemic/key` tidak kosong.
   Objek penting diberi `senyap` hanya karena ceritanya butuh diam, bukan karena stok lokal kosong.
4. **Dengar dan ukur sebelum pakai.** `sfx_vet.py --famili <id>` (wajib) dan label dengar dari `earshot describe <file>` (atau `rank` terhadap deskripsi famili) bila earshot ada, selain itu dari spektrum + judul sumber dan laporan kirim menulis "belum didengar alat"; tulis label di kolom `dengar` cue dan sumber + lisensi di `sumber`. Lolos ukuran belum berarti karakternya cocok. File yang terdengar seperti UI tidak dipakai untuk momen cerita sinematik.
5. **Satu peran = satu bunyi yang sama** sepanjang video; tiap cue `peran` + `alasan` + `dengar`.
6. **Tick per kata KT: keputusan proyek, bervariasi dan pelan.** Tick per kata KT adalah keputusan proyek (`kt_tick` di `EDITING.md`/`RESEP.md`: `per-word` atau `accent-only`, bawaan dari REF-SPEC); tanpa keputusan, bunyi hanya di kata penekanan dan event visual. Bila `per-word`: tiap kata KT yang muncul mendapat satu klik impuls (cue `pilar: tick`), 2–4 varian file berputar dan/atau `rate` 0,95–1,05, gain −14…−20 dB, tidak pernah rentetan ketikan untuk satu kata. Kata slam/penekanan memakai bunyi aksen, bukan tick. Subtitle bawah yang hanya berganti tidak berbunyi. Jarak: dua bunyi ≥ 100 ms, whoosh ≥ 1 dtk, maksimal 5 event non-tick dan 8 tick dalam 2 dtk.
7. **Waktu**: puncak bunyi jatuh di frame visual; whoosh memuncak di kecepatan tertinggi gerak; jarak antarwhoosh ≥ 1 dtk; tidak pernah mendahului objek.
8. **Level alami SFX & posisi musik**: setelah dinormalisasi puncak, **biarkan SFX di volume alaminya (`0 dB` dasar)** dan hanya turunkan (−2…−6 dB) bila SFX itu mengalahkan/menutup VO; whoosh/swoosh/whip selalu ≤ puncak VO −6 dB (ukur: `scripts/gerbang/g01_g10_audio.py` G3; angka per kelas di `spec/sfx-kelas.json`). Jangan melemahkan semua SFX ke −14…−27 dB sementara musik dibiarkan keras; musik mengikuti peta beat di bawah VO (`references/audio-workflow.md`; batas kejernihan peta, gerbang final cek 4a). Tick detail berputar cukup −12…−18 dB agar renyah tanpa menutup bicara.
9. **Ekor**: bila memotong file SFX, pilih titik potong di peluruhan alaminya (cek selubung) dan beri fade-out kurva S/cosinus 150–400 ms; jangan fade linear puluhan ms di tengah bunyi, karena bunyi terdengar hilang mendadak. Whoosh gerak kamera dipilih yang serangannya ≥ 150 ms; serangan mendadak terdengar kasar (`sfx_vet.py --famili air` menolak lonjakan ≥ 20 dB/50 ms). Bunyi transien (klik, pop, hit, shutter) tidak diberi fade-in, karena fade-in yang lebih dari beberapa milidetik mematikan serangannya; fade-in hanya untuk bed, ambien, dan whoosh yang dipotong di tengah.
   **Cakupan**: bunyi hidup selama objek/visual yang memicunya hidup; cue diberi `sampai` (detik objek selesai) dan bunyi yang lebih panjang dipotong di sana. Bunyi berulang (loop, ketikan, beep) tidak diperpanjang melewati objeknya; bunyi transisi boleh menyeberangi potongan adegan paling lama 0,15 dtk. Potongnya lewat `scripts/audio/sfx_potong.py`: mundur ke jeda sunyi sungguhan terakhir (≥ 25 ms di bawah −24 dB dari puncak, setelah bunyi terdengar kuat, dalam 0,35 dtk sebelum batas) dengan fade di dalam jeda, jadi bunyi berhenti setelah satu ketukan utuh; bila tidak ada jeda (whoosh, pad, arp), fade kosinus 150–300 ms yang selesai di batas. Jangan memotong di celah 10 ms di dalam satu beep atau di sunyi sebelum serangan, karena yang terdengar adalah bunyi hilang saat sedang keras atau bunyinya tidak muncul sama sekali.

## Cara memutuskan (alasan dari koreksi Irfan; rujukan menimbang, bukan aturan)
- **[SFX-01] Bunyi menutup seluruh durasi gerak pemicunya** · kelas P · cek: setelah mix SFX, sebelum mux
  - Pemicu: gerak yang berlangsung (geser, putar, isi, scan, tumbuh bergelombang, whip/blur antar-adegan) diberi atau perlu diberi SFX.
  - Anti-pola: sampel pendek yang habis sebelum geraknya selesai; atau audit yang hanya mencari onset sehingga gerak tanpa onset tajam lolos tanpa bunyi.
  - Invarian: panjang sampel / rate ≥ (akhir gerak − awal) untuk tiap cue ber-`sampai`; gerak lebih panjang dari sampel diberi bunyi menerus (loop, scan, dengung) yang dipotong di akhir gerak; audit dua arah: awal event dan lama gerak.
  - Karena: bunyi yang berhenti sementara gambar masih bergerak terdengar sebagai SFX kehabisan.
  - Boleh: drift kecil, potong balik ke wajah, dan gerak yang sengaja senyap dengan alasan tertulis.
  - Gerbang: `scripts/audio/sfx_span.py --cues` 0 HABIS; tiap SENYAP dari `--video --sfx` dilihat di lembar kontak lalu diberi bunyi atau alasan senyap.

## Cek cepat
- `scripts/audio/sfx_span.py --video silent.mp4 --sfx stems/sfx.wav --cues cues.json`: tidak ada HABIS; tiap SENYAP sudah dilihat di lembar kontak dan diberi bunyi atau alasan senyap.
- `scripts/gate/sfx_density.py render.mp4 cues.json --objects objects.json`: bed ambien hanya dengan izin pemilik (`--bed` mewajibkan dan mengukurnya; tanpa `--bed`, cue `pilar: bed` dicatat), FAIL bila objek/visual penting tanpa SFX (kecuali `senyap` + `alasan`), tick tanpa variasi atau `rate` di luar 0,95–1,05, bunyi per kata yang tidak berlabel `pilar: tick`, satu peran non-tick > 1 file atau satu file > 1 peran, dua bunyi < 100 ms, > 5 event non-tick atau > 8 tick dalam 2 dtk, cue tanpa `dengar`, atau palet terlarang (kayu/thock/felt, koin/logam, kartun/langkah kaki, 8-bit, noise/sinus sintetis, rope-creak); palet terlarang adalah bawaan, dan REF-SPEC/kiblat yang memakai famili itu membukanya (`--izinkan-palet <label,...>`). Kepadatan kiblat hanya dilaporkan (Lantai E24).
- Dengar 10 detik paling padat dengan mata tertutup: ada lapisan klik yang terus-menerus? Hapus.
- Dengar hasil mix (perangkat apa pun; audio sama di semua perangkat, KEPUTUSAN #10): tiap bunyi momen terdengar di atas VO/BGM, tidak ada yang tajam. Meteran: `scripts/gerbang/g01_g10_audio.py` (G3), `sfx_comfort.py`.
- Jeda bicara bersih: `scripts/gate/pause_clean.py` (Lantai E23).
- Ujung SFX yang dipotong: `gerbang()` di `scripts/audio/sfx_potong.py` atas laporan tiap potongan; FAIL bila level di awal fade > −20 dB dari puncak dan fade < 150 ms. Dengar juga 1 dtk di sekitar 3 potongan paling keras.

## Bebas diputuskan
File mana dari kosakata itu, karakter (lebih lembut/keras), momen hening yang disengaja, bunyi tambahan di momen yang memang penting bagi cerita.

## Detail lanjut
`FAMILI.md` · `SFXIRFAN.md` · `../../references/audio-workflow.md` · `scripts/audio/README.md`
