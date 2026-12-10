# Audio untuk editor: SFX, mix, dan meterannya

Panduan ini untuk editor. Isinya kapan memakai SFX apa dan alasannya, lalu cara mengukur hasilnya. Alat di sini berperan sebagai meteran, mirip loudness meter: angkanya jujur, dan keputusan tetap di tangan editor. Pemblokir serah hanya satu, yaitu serah_gate (paket I2).

Angka diambil dari audit E (`E-sound-transisi.md` §6.3/§6.4) dan KEPUTUSAN-IRFAN 10 Des #1/#1b. Sumber tiap angka tercatat di `../spec/sfx-kelas.json`.

## 1. Prinsip: bunyi mengikuti gambar

1. **Bunyi hanya karena event visual** (cut, gerak, kamera, teks, objek). Tidak ada SFX per kata ucapan, tidak ada waktu literal.
2. **Satu event, satu bunyi.** Tumpukan 3–7 file per event (R13) membuat tiap lapis kecil lalu tenggelam; pilih satu file yang tepat. Pengecualian: zoom-through (riser + hit).
3. **Yang disinkronkan adalah puncak, bukan awal file:** `t_mulai = t_puncak − puncak_ms`. R13 menaruh awal file di frame, puncaknya meleset median +168 ms (E §3.2).
4. **Level relatif VO saat event, di pita 300–2500 Hz.** R13 men-carve pita ini 14 dB selama 99 % durasi, jadi SFX ada tetapi tidak terdengar (E §3.3).
5. **Per segmen.** Talking head/footage: teks muncul, transisi, gerak kamera wajib berbunyi (#1b; tanpa itu terasa sunyi seperti R13 1:34–1:46). Motion graphic: padat, setiap gerak bermakna berbunyi (#1), termasuk gerak di dalam klip pra-render (`events_klip.py`, §3).
6. **Bunyi mengikuti jenis gerak, dan bunyinya suara asli.** Goresan pensil hanya untuk teks yang benar-benar ditulis; teks yang di-pop atau digeser memakai tick/klik/pluck. SFX diputar apa adanya (pitch 1,0, tanpa EQ); yang diatur editor hanya gain, pan, dan sambungan. Alasannya di §2b.

## 2. Kapan memakai SFX apa

Tabel di bawah adalah titik awal per kelas. Bunyi penonjol (transisi, kata hero, riser) dijawab seperti efek visual (`buku-editor.md` §0): apa yang terjadi di gambar, fungsi bunyinya, kenapa cocok di video ini, dan mekanismenya (kelas, puncak, level, sambungan).

| Event | Segmen wajib | SFX | Puncak/onset jatuh di | Level vs VO (300–2500 Hz) | Durasi | Anti-monoton |
|---|---|---|---|---|---|---|
| Cut keras / flash / negatif | semua | 1 hit atau klik, **bukan** whoosh | puncak 0…+1 f setelah frame potong | −3…0 dB (aksen) | 0,2–0,6 dtk (ekor ≤ 0,9) | 3–4 varian, tidak sama berturut-turut, level berselang |
| Whip / slide / push / swing / iris / wipe | semua | 1 whoosh | puncak di kecepatan maksimum gerak ±60 ms | −8…−4 | durasi gerak + 0,1 | 1 keluarga whoosh per video, panjang mengikuti durasi gerak |
| Zoom-through | semua | riser + hit | ujung riser = frame potong | riser −12…−8, hit −4…0 | riser = durasi zoom | 2 varian |
| Punch / jump-zoom | semua | whoosh pendek atau thump mid (bukan sub murni) | puncak di frame lompat ±60 ms | −8…−3 (pengiring) | 0,15–0,35 | ≥ 3 varian bergilir; punch lebih besar = varian lebih berat (variasi pitch hanya pilihan editor) |
| Push/zoom kamera halus (≥ 0,4 dtk) | semua | swell udara | puncak di kecepatan maksimum | −14…−10 | = durasi gerak | 2 varian |
| Drift lambat (> 0,6 dtk) | – | **tidak berbunyi** | – | – | – | – |
| Teks blok/kalimat muncul (pop, geser, mask) | semua | 1 tick/klik per gerak blok; **bukan goresan** | onset +1…+2 f setelah frame pertama terlihat | −8…−3 (kata kunci: aksen) | ≤ 0,25 | 4 varian bergilir, level berselang; kata kunci memakai pluck |
| Teks ditulis (`teks.tulis`, write-on kiri→kanan) | semua | goresan pensil/pena selama tulisan ditulis | onset di frame goresan pertama | −8…−3 | = durasi menulis | 3 varian |
| Teks melayang per huruf (`teks.huruf_melayang`) | semua | 1 swell/whoosh halus untuk seluruh kata | puncak di kecepatan maksimum ±60 ms | −8…−3 | = durasi stagger | 2 varian |
| Subtitle (lapisan teks berjalan) | – | **tidak berbunyi** (kelas `teks.subtitle`) | – | – | – | – |
| Kata kinetik penuh layar | hanya bila `kt_tick: per-word` | tick per kata | onset +1 f | −16…−12 | ≤ 0,12 | maks 1 per 0,25 dtk |
| Objek / kartu / UI | motion graphic | 1 pop per objek | onset +1…+2 f | −14…−8 | ≤ 0,3 | grid = satu rangkaian bernada naik |

**Subtitle tidak berbunyi** (KEPUTUSAN #16, default yang menunggu konfirmasi Irfan). Subtitle tampil ±84 % durasi dan berganti tiap ~3 kata, sehingga satu bunyi per potongan menjadi spam dan melampaui batas kepadatan talking head. Di events.json, potongan subtitle tidak diekspor sebagai `teks.blok_muncul`; bila diekspor, pakai kelas `teks.subtitle` dengan `wajib_bunyi:false`. Teks blok/kalimat yang muncul sebagai aksen di talking head tetap wajib berbunyi (#1b a).

**Kepadatan adalah informasi, bukan batas** (KEPUTUSAN #23, #27, #28). Angka di `spec/sfx-kelas.json` `kepadatan` (2 bunyi per 100 ms; talking head ±4, motion graphic ±8 cue per 2 dtk; berkas sama berjarak ±1 dtk; whoosh ±1 per detik) dicetak `turunkan_cue.py` sebagai PERINGATAN agar editor mendengar bagian itu. Tidak ada cue yang ditolak karena jumlahnya; yang ditolak hanya batas fisik, yaitu berkas yang sama dua kali pada frame yang sama. Jangan kurangi gerak demi angka (R14: log "kurangi geraknya demi batas kepadatan" menghasilkan kartu workflow yang sunyi). Bila bagian padat terdengar spam, perbaiki sambungannya (§2b), bukan jumlahnya.

Kelas teks melampaui referensi (siirfannih hanya membunyikan 18 % teks, E §2.5), sehingga levelnya paling halus.

**Cara mix** (KEPUTUSAN #26, #32, #34; titik awal, bukan aturan tetap):
- **SFX suara asli**: tanpa EQ dan tanpa pitch; atur gain saja. Level ikut peran: pengiring −8…−3 dB di bawah VO sebagai tekstur; aksen −3…0 dB; **penonjol** (transisi, kata hero) boleh setara VO dan sesaat sedikit di atasnya karena perannya jelas (#34). Mixer membatasi di 0 dB vs VO (`--sfx-maks-vs-vo`) sebagai titik awal; penonjol yang memang harus di atas VO ditulis editor sebagai `gain_db` di cue (dipakai apa adanya) beserta alasannya.
- **BGM instrumental, berani**: tanpa vokal atau chop vokal di seluruh video (vokal di midrange bersaing dengan VO, review R15), sedikit lebih keras. Ruang VO dibuat dengan **EQ dip lebar −2…−3 dB di 1–3 kHz** pada berkas BGM sebelum mix (mis. `ffmpeg -af "equalizer=f=1800:t=h:w=2000:g=-2.5"`), ditambah **duck halus per frasa**: pita lebar ±6 dB selama frasa VO (jeda antarkata < 300 ms tidak dilepas), release ≤ 250 ms, pulih di jeda. #32 mengganti larangan carve #26 hanya untuk dip lebar yang dangkal ini; carve per kata yang dalam dan bass yang dipotong tetap bukan bawaan. Carve E §6.3 (pita 300–2500 Hz −6 dB per kata, bass 80–200 Hz −6 dB) tetap ada sebagai pilihan editor (`--ducking`). R14: carve per kata + bass dipotong membuat musik "mendem".
- **VO**: denoise ringan (jangan sampai bunyi berair), kurangi boom 120–300 Hz hanya bila terukur menonjol (bandingkan pita itu dengan VO referensi), kompresi ringan (rasio ±2:1, reduksi 2–4 dB). Level asli VO tetap (NEGATIF 9).
- Pan SFX dan lebarkan musik (side ≥ −14 dB). VO tetap di tengah.

## 2b. Memahami bunyi: cara editor mendengar sambungan

Bagian ini cara pandang, bukan ambang. Angka di dalamnya adalah titik awal dari referensi; sesuaikan dengan telinga.

**Kenapa SFX terasa spam.** Bukan karena jumlahnya. Referensi yang terasa rapi justru padat: editlobby 19,0–20,8 dtk (bingkai tablet ungu berputar dan membuka seperti buku di sekeliling talking head) membawa tujuh transien berjarak ±0,2 dtk, dan siirfannih Dgq7 19,6–20,5 dtk (blok "HELLO" lalu whip ke langit berawan) membawa delapan dalam 0,85 dtk. Yang membuatnya rapi: bunyi berurutan tidak di posisi yang sama, tidak di level yang sama, dan tiap bunyi punya cara masuk dan keluar. Spam terjadi ketika tiga hal itu sama: posisi sama (pan, pita frekuensi), volume sama, tanpa masuk/keluar, sehingga telinga mendengar ketukan mesin, bukan gerak.

**Mendengar sambungan.** Saat bunyi B masuk, dengarkan ekor bunyi A:
- Ekor A dan kepala B di **pita yang sama** (dua hit bas, dua klik tengah): keduanya saling menutupi dan terdengar sebagai gumpalan. Turunkan ekor A cepat dan dalam (ease-out ±10 ms sesudah onset B, sampai sunyi).
- **Pita beda** (ekor hit rendah, kepala tick tengah): keduanya bisa hidup bersama. Turunkan ekor A lebih pelan (±30 ms) ke sekitar −12 dB; sisa ekor menjadi lantai yang menyambung gerak.
- **Kepala B** di-ease-in ±10 ms supaya masuknya tidak menabrak, kecuali hit/klik/tick/pop: transiennya justru gerak itu sendiri, jadi masuk utuh (≤ 3–5 ms).
- Ini otomasi gain saja; data pita kepala/ekor ada di katalog (`katalog_sfx.py`), dan `mix_cues.py` menyambung otomatis lalu mencatat setiap pasangan. Keputusan per pasangan tetap milik editor: tulis `sambung` di cue (mis. `{"fade_out_ms": 25}`, atau `{"mati": true}` bila gumpalan itu disengaja sebagai aksen).

**Hierarki: aksen dan pengiring.** Dalam satu deret gerak, satu bunyi memimpin (cut, kata kunci, hit di engsel) dan yang lain mengiringi. Di referensi, aksen ±5 dB (editlobby) sampai ±8 dB (Dgq7) di atas pengiring. Titik awal mixer: aksen −3…0 dB vs VO, pengiring −8…−3 dB, dan gerak beruntun sekelas berselang-seling level (−2 dB tiap bunyi kedua). Pengiring tidak melampaui VO; penonjol transisi atau kata hero boleh setara, sesaat di atasnya (#34).

**Bunyi mengikuti jenis gerak.** Telinga percaya bunyi bila sumbernya masuk akal. Goresan pensil di atas teks yang di-pop (R14: tulisan tangan dianimasikan scale 0,84→1 + rotasi dalam 0,17 dtk, diberi d_pensil/h_pen) terdengar seperti tempelan, karena yang terlihat tidak ditulis. Teks yang ditulis kiri→kanan (`teks.tulis`) diberi goresan sepanjang tulisan itu muncul; teks yang di-pop diberi tick/klik; teks yang melayang per huruf diberi satu swell/udara untuk seluruh kata. `turunkan_cue.py --periksa` memberi PERINGATAN bila goresan jatuh di event yang tidak menulis.

**Riser dan whoosh panjang butuh bangunan dan pukulan.** Bunyi yang naik selama 1-3 dtk menjanjikan sesuatu: telinga
menunggu puncak. Janji itu ditepati hanya bila dua hal ada bersamanya: **bangunan visual** selama bunyinya terdengar
(kamera atau isi bergerak makin cepat, elemen menumpuk, cahaya naik) dan **pukulan** di ujungnya (cut, kata hero,
hit/impact yang berbobot, tepat di puncak gerak visual, bukan di awal gerak). Tanpa keduanya riser menjadi bunyi
yatim: desis yang naik di atas gambar diam lalu berhenti, dan terdengar sebagai "nging". Contoh R16 Tuntunly: riser
2,9 dtk (6,13 → 9,0) ke zoom-through, bagian yang terdengar (±8,0-9,0) jatuh di atas bingkai yang sudah berhenti
bergerak, ujungnya klik aplikasi di awal zoom-through sementara puncak gerak visual baru 0,46 dtk kemudian. Bila
gambarnya tidak membangun, jangan pakai riser: satu whoosh pendek di puncak gerak, atau sunyi lalu pukulan (cookbook
M22 "vacuum before hit"). Riser dipakai jarang, di puncak cerita, bersama bangunan visual yang memang ada.

**Kenapa melayang per huruf terasa hidup.** Huruf yang naik berurutan (stagger ±0,02–0,035 dtk, geser kecil + opacity, tanpa scale) memberi mata gerak kecil yang terus berjalan; satu blok yang di-pop sekaligus terasa dipaksa, apalagi bila dibunyikan dengan goresan. Preset: `pustaka/preset/teks-huruf-melayang.json`, `teks-tulis-tangan.json`; bab gerak teks di `teks.md`.

**Contoh kegagalan R14** (keluhan pemilik pada review R14):
- 39–41, 47–52, 70–77 dtk: kartu produksi, workflow, dan dinding bergerak di dalam klip MP4 pra-render, nol event, nol cue. Gerak bisu bukan keputusan editor, tetapi pipeline yang tidak melihat isi klip. Sekarang: `events_klip.py` (event dari gerak klip) dan `gerak_sfx.py` (detik bergerak tanpa cue di render).
- Log build menulis "kurangi geraknya demi batas kepadatan": editor mengorbankan gambar demi angka. Kepadatan sekarang informasi.
- Tulisan tangan dipop + goresan pensil; pitch 0,95–1,12 bergantian membuat bunyi yang sama terasa berbeda tanpa alasan; musik di-carve per kata dan bass dipotong.

**Angka referensi** (demucs `htdemucs` non-vokal, deteksi transien ≥ 12 dB di atas lantai musik persentil 20 selama 1,5 dtk; skrip di laporan review R14):

| | editlobby (38 dtk) | siirfannih Dgq7 (35 dtk) | dipakai sebagai |
|---|---|---|---|
| jarak onset SFX berdekatan (< 0,5 dtk), median (p10–p90) | 0,205 dtk (0,17–0,38) | 0,155 dtk (0,075–0,37) | `jarak_beruntun_dtk` 0,5 (deret gerak) |
| pasangan yang ekornya masih berbunyi saat bunyi berikut masuk | 1 % | 16 % | sambungan hanya bila ekor masih terdengar |
| level ekor A saat B masuk (dari puncak A), median | −6,8 dB | −5,9 dB | ekor masih terasa: perlu ease-out, bukan potong |
| aksen (kuartil atas puncak) − pengiring | +5,1 dB | +8,4 dB | aksen −3…0, pengiring −8…−3 dB |

Bentuk dan durasi fade ekor tidak bisa dibaca dari campuran (ekor dan kepala bertumpuk, demucs menyisakan perkusi musik), jadi 10/30 ms dan −12 dB adalah ASUMSI dari arahan pemilik (review R14); dengarkan dan timpa per pasangan.

## 2c. Pilih bunyi dari sifatnya, bukan dari nama berkasnya

Nama berkas adalah kata, bukan bunyi. "glass", "whoosh", "swell" di nama tidak menjamin bunyinya cocok untuk video
editorial bertutur. Editor memilih dari **sifat** yang terdengar: di mana energinya (low-mid yang hangat atau desis di
atas 6 kHz), bagaimana ia masuk (mengembang atau meledak), berapa lama ia berdering. Di video seperti Tuntunly (VO
dekat, speaker HP, UI dan kartu), bunyi yang terasa profesional umumnya halus: tap, klik lembut, pop, kertas, whoosh
mekanis low-mid. Bunyi sinematik (riser cymbal, boom, whoosh besar) dipakai jarang, di puncak cerita.

Contoh R15: "swell" di 2,0 dan 3,46 dtk memakai riser cymbal terbalik (50 % energi di atas 6 kHz, berdering) dan
terdengar sebagai nging di pembuka; berkas `cymbal.wav` dan `c-pb-ev-004.wav` sama isinya. Dinding fisheye 69-76 dtk
memutar 2-3 berkas berulang di bawah VO; yang dibutuhkan satu low swoosh saat dinding masuk, lalu VO dan BGM.

Alat sebagai indera:
- `katalog_sfx.py` mengukur `sifat` (pusat spektrum, porsi > 6 kHz, serangan, lama terdengar) dan memberi tag `gaya`
  (`editorial_halus`, `terang_tajam`, `kasar`, `sinematik`; definisi dan titik awal angka di `guide/sfx/FAMILI.json`
  `gaya`). `turunkan_cue.py --gaya editorial_halus` mendahulukan berkas bergaya itu; `--periksa --gaya ...` mencetak
  PERINGATAN untuk cue bergaya lain. Tag ini bukan vonis: dengar dulu, lalu putuskan.
- Larangan pemilik dibaca mesin dari `FAMILI.json` `larangan` (sumber manusia: `guide/sfx/SFXIRFAN.md` Dilarang);
  berkas itu tidak dipilih `turunkan_cue.py`, di katalog ditandai `dilarang`.
- Pustaka kurasi lebih dulu. SFXIrfan ikut repo di `Asset/musik`; Kenyset/Epidemic lewat env `MG_SFX_PUSTAKA`
  (`scripts/audio/katalog_sfx.py --status-pustaka`). Katalog proyek mencatat `asal` tiap berkas (pustaka, turunan, proyek);
  berkas yang tidak terlacak ke pustaka dicetak PERINGATAN KERAS. R15: 0 dari 72 berkas katalog ber-md5 pustaka;
  sebagian salinan/potongan pustaka (isi cocok), sisanya tidak terlacak.
- **Katalog berisi bunyi sumber, bukan potongan per-cue.** Fade/ease yang dipanggang ke berkas (karena mixer belum punya
  otomasi gain) dibuat untuk satu gerak. Begitu potongan itu masuk katalog, pemilih memakainya lagi di gerak lain dengan
  fade yang salah. R15: 27 potongan pembuka `c-pb-ev-*.wav` menutup 84 dari 163 cue. Potongan bernama id cue
  (atau sidecar `{"olahan": true, "cue": ...}`) ditandai `olahan`; `turunkan_cue.py` tidak memilihnya dan `--periksa`
  menolak potongan yang dipakai cue selain pemiliknya (batas integritas).

**Banyak yang muncul, sedikit bunyi.** Meteran per detik bisa lolos padahal puluhan kartu muncul (R15 38-41 dtk: grid
produksi, 5 cue). `gerak_sfx.py` juga menghitung kemunculan lokal per objek dan mencetak rasio kemunculan : cue di
rentang RAPAT. Kartu yang muncul beruntun cocok diberi pop/pluk beruntun pelan yang mengikuti kemunculannya
(`events_klip.py --beruntun <id klip>` untuk klip pra-render); permukaan yang bergeser (pan, dinding) cukup satu bunyi.

## 3. Alur kerja

```
timeline engine ──► events.json ──► turunkan_cue.py ──► cues.json ──► mix_cues.py ──► MP4 + stem
                         ▲                 ▲                                         │
                 (ekspor adaptor)   sfx_katalog.json ◄── katalog_sfx.py              ▼
                                                                         g01_g10_audio.py (meteran)
```

1. **events.json** diekspor dari timeline lewat adaptor engine (paket I2). Formatnya `../spec/schema/events.schema.json`, berisi segmen, event, `wajib_bunyi`, `v_max_frame`, serta `struktur.babak_batas`/`engsel` untuk busur BGM. Kalau kelas wajib diberi `wajib_bunyi:false`, berkas akan ditolak.
2. **Katalog SFX** diukur sekali per pustaka:
   `python ../scripts/audio/katalog_sfx.py --keluar sfx_katalog.json audio/sfx/hit:hit audio/sfx/whoosh_kamera:whoosh_pendek …`
   Hasilnya `puncak_ms`, `onset_ms`, LUFS, dan isi pita 300–2500 Hz (`../spec/schema/sfx_katalog.schema.json`). Ukur berkas yang benar-benar diputar mixer. File panjang dipotong dulu dengan `../scripts/audio/sfx_potong.py`; contohnya Pergantianfoto.mp3 yang panjangnya 13 dtk.
3. **cues.json** diturunkan, tidak ditulis tangan:
   `python ../scripts/audio/turunkan_cue.py --events events.json --katalog sfx_katalog.json --keluar cues.json`
   Alat ini menolak (exit 1, cues tidak ditulis) bila menemukan cue tanpa event, dua cue untuk satu event, event wajib tanpa bunyi, drift yang diberi bunyi, atau berkas yang sama dua kali di satu frame. Kepadatan, varian yang kurang, dan goresan pada event yang tidak menulis dicetak sebagai PERINGATAN (indera untuk editor, §2b).
   cues.json yang disunting tangan dicek dengan `--periksa cues.json`. Pitch bawaan 1,0 (suara asli); `--variasi-pitch` memakai rentang `pitch_variasi` kelas bila editor memilihnya (varispeed, offset dibagi pitch).
   **Gerak di dalam klip pra-render** (MP4 MG yang dipasang sebagai `<video>`) tidak terlihat oleh ekspor timeline. Tandai klipnya `data-mg-klip` (kelas lain: `data-mg-klip-kelas`) lalu tambahkan eventnya sebelum menurunkan cue:
   `python ../adaptor/hyperframes/events_klip.py index.html --events events.json` (waktu komposisi = data-start + waktu klip − data-media-start; `--semua-video --kecuali a-roll` untuk membaca semua klip).
4. **Mixer resmi** memutar cues.json, bukan angka waktu yang ditulis tangan:
   `python ../scripts/audio/mix_cues.py cues.json --vo vo.wav --bgm bgm.wav --out mix.wav --stem-dir audio/mix --events events.json --ref-angka ref.json --ref-spec ../spec/ref-spec/<proyek>.json`
   - Sebelum mix, cues.json divalidasi terhadap `../spec/schema/cues.schema.json` dan `turunkan_cue.periksa`. Cue tanpa berkas di katalog atau di disk, cue rusak, atau `t_mulai` yang bukan turunan membuat alat ini **menolak** (exit 1, mix tidak ditulis).
   - Berkas diputar mulai `t_mulai` (melewati `mulai_dalam_berkas`), suara asli, pada `level_target_db_vs_vo` (peran aksen/pengiring) dan tidak di atas VO (`--sfx-maks-vs-vo`, bawaan 0 dB); `gain_db` di cue = keputusan editor dan dipakai apa adanya. Pan bergantian, kecuali cue membawa `pan`.
   - Bunyi yang ekornya masih terdengar saat bunyi berikut masuk disambung (§2b); setiap pasangan dicetak (`sambung a -> b @t: ekor … / kepala …, fade-out …`) dan `--log-sambung sambung.json` menyimpannya untuk meteran. Keputusan global: `--sambung "fade_out_sama_ms=15"`.
   - BGM diatur relatif VO menurut referensi (`nonvokal_vokal_db`). BGM di-duck per frasa: kata diambil dari `kata` di events.json, `--kata`, atau selubung VO. Bawaan: pita lebar −6 dB, tanpa carve dan tanpa potong bass, release 120 ms. Carve E §6.3: `--ducking "duck_db=6,bass_db=6,lebar_db=0,tahan_jeda_ms=0"`.
   - Loudness akhir mengikuti ref-spec (butir "Master loudness"), bisa ditimpa `--lufs`. Limiter memakai satu kurva gain untuk semua stem, sehingga `stem_vo + stem_music + stem_sfx = mix` dan meteran bisa membaca stem.
   - Hasilnya deterministik: masukan sama menghasilkan berkas yang sama.
   - **Dilarang** menulis literal waktu cue di skrip mix proyek atau menambal `abs(t − X) < …`. Perubahan waktu dilakukan di timeline, lalu ekspor ulang events.json dan turunkan ulang cues.json.
   - Sample rate keluaran mengikuti berkas `--vo` (ditimpa `--sr`).
   - Aturan bawaan ini dalam target G6: duck pita lebar 6 dB juga menurunkan pita 300–2500 Hz yang diukur G6 (definisi G6 tidak diubah, menunggu keputusan Irfan); 5 dB hanya pulih +4,1 dB, jadi 6 dB dipilih sebagai titik awal.
5. **Meteran** dijalankan pada MP4 final:
   `python ../scripts/gerbang/g01_g10_audio.py semua --video final.mp4 --events events.json --stems-dir audio/mix --ref-angka ref.json`
   FPS dibaca dari ffprobe; md5 MP4 dicetak dan ditulis ke `--json` sebagai `render_md5` (serah_gate mengikat laporan audio ke render lewat kunci ini). Stem lengkap (vo+musik+sfx) harus berkorelasi ≥ 0,98 dengan audio MP4. Meteran tunggal boleh diberi stem parsial, mis. `g7 --stem-vo vo.wav`; korelasinya hanya dicetak karena tidak bisa diverifikasi tanpa stem lengkap. `--ref-angka` berisi `sub_db`, `badan_db`, `nonvokal_vokal_db` referensi segenre (Dgq7: −8,9, −5,8, −2,4; E §3.4) dan blok `bgm_busur` untuk G10. Blok ini dibuat sekali per referensi:
   `python ../scripts/gerbang/g01_g10_audio.py g10-ref --ref-bgm <ref utama> --ref-engsel <dtk> --ref-segenre <ref2> <ref3> --ref-angka ref.json --keluar ref.json`
   Ref boleh berupa folder demucs, WAV BGM, atau MP4. MP4 dipisah dulu dengan demucs. Bila demucs tidak ada atau gagal, meteran berhenti dengan "PASANG DULU" (exit 2); pemisahan sederhana REPET-SIM hanya dipakai dengan `--izinkan-repet`, dan angkanya ditandai kurang andal. Parameter G10 dibaca dari `../spec/sfx-kelas.json` (`ukur.g10_busur`); blok `bgm_busur` yang dibuat dengan parameter lain ditolak (exit 2). Contoh Dgq7: `../scripts/tests/data/ref_bgm_busur_dgq7.json` (engsel 17,6 dtk, E §4). Output "UKUR: dalam target / di luar target" plus baris `saran:` berwaktu; exit 1 bila di luar target, 2 bila alat/masukan belum ada.

## 3b. Menilai audio tanpa telinga (KEPUTUSAN #36)

Model tidak bisa mendengar, jadi urutan menilai audio adalah:
1. **Laporan telinga owner adalah kebenaran.** Contoh: "BGM kecil sampai jadi noise".
2. **Orkestrator MELIHAT gambar spektrogram per stem dan mix** (ffmpeg `showspectrumpic`, skala log), lalu membacanya seperti editor: instrumen apa ada di mana, ada groove (garis kick/bass) atau tidak, dan di mana bertabrakan dengan pita suara VO.
3. Keputusan editor diambil dari situ, misalnya mengganti sumber, menata ulang, atau menaikkan level.
4. Angka (dB, LUFS, persen pita) dipakai pekerja untuk mengeksekusi dan memverifikasi. Angka bukan patokan utama penilaian.

Kasus Tuntunly R17:
- Hitungan pita menyimpulkan "energi BGM di sub-bass". Spektrogram menunjukkan kebalikannya.
- Instrumental hasil pemisahan vokal kehilangan bass/kick dan hanya menyisakan dengung ±400–900 Hz di zona suara, ditambah tik hi-hat.
- Menaikkan gain tidak menolong. Yang perlu diganti adalah sumbernya.
- Pelajarannya: BGM hasil pemisahan vokal diperiksa dulu lewat spektrogram, dibandingkan dengan lagu aslinya, sebelum dipakai.

## 4. Membaca meteran

| Meteran | Yang diukur dari MP4/stem | Target | Saran bila di luar target |
|---|---|---|---|
| G1 cakupan | event wajib ↔ bunyi stem SFX (satu-satu); event tampak di render ±1 f. Wajib = `wajib_bunyi` **atau** kelas×segmen di spec, jadi `wajib_bunyi:false` pada kelas wajib tetap dihitung (dan dicatat di luar target); 0 event wajib = tidak terukur (exit 2), juga untuk G3 | transisi & kamera 100 %, teks/objek ≥ 95 % | tambahkan SFX kelas yang sesuai di rentang waktu yang disebut |
| G2 offset | puncak (onset untuk teks/objek) vs frame/v_max | 100 % dalam jendela kelas (resolusi 5 ms) | turunkan ulang t_mulai dari katalog, buang fade-in |
| G3 terdengar | puncak SFX ±80 ms, pita 300–2500 Hz: SFX−VO ≥ −15, SFX−BGM ≥ −6 dB | transisi/kamera ≥ 95 %, teks/objek ≥ 90 % | naikkan ke rentang kelas, hapus carve pita tengah |
| G4 menonjol | kekuatan onset non-vokal di cut keras vs p70 titik acak | ≥ acak + 20 poin (≥ 50 %) | satu hit tegas, kosongkan bunyi lain di sekitarnya |
| G5 yatim/spam | bunyi SFX tanpa event; bunyi kedua per event; kepadatan per segmen (informasi) | yatim ≤ 5 %, lapis berlebih 0 | hapus bunyi yatim atau tambah event-nya di timeline; bagian padat: dengar sambungannya (§2b) |
| gerak_sfx | detik render yang bergerak (piksel berubah, persentil 60 per detik) tanpa satu cue pun | 0 detik, kecuali tertulis di peta_beat `sunyi` beralasan | `events_klip.py` untuk klip pra-render, atau tulis `sunyi` bila disengaja |
| gerak_sfx onset | kemunculan lokal per objek (petak diam lalu isinya berganti) per detik; rasio kemunculan : cue di rentang RAPAT (≥ 30/dtk) | informasi (tidak mengubah putusan) | kartu beruntun: `events_klip.py --beruntun`; permukaan bergeser: satu bunyi cukup |
| sambung_sfx | pasangan bunyi bertumpuk: pita ekor/kepala, tumpang, fade yang dipakai; deret seragam (posisi & level sama) | 0 tabrakan (pita sama, tumpang ≥ 30 ms, tanpa fade) | biarkan mixer menyambung atau tulis `sambung` di cue; selang level/pan |
| G6 ducking | di pita 300–2500 Hz (pita duck): duck > 3 dB vs kata aktif; musik pulih di tiap jeda ≥ 300 ms | duck ≤ kata aktif + 10 poin; pulih ≥ 4 dB dalam 400 ms | release ≤ 250 ms; stop-down yang disengaja dicatat sebagai keputusan |
| G7 sub & badan | 20–60 / 60–150 Hz relatif total | total & jeda ≥ ref − 3 dB, saat kata ≤ ref + 2 dB | cabut low-shelf/HPF global |
| G8 stereo | side − mid mix dan non-vokal | mix ≥ −16 dB, non-vokal ≥ −12 dB | pan SFX, lebarkan musik |
| G9 bed:VO | non-vokal − VO saat bicara | ref ± 4 dB | naikkan/turunkan bed |
| G10 busur BGM | kontur energi BGM (median per bar 2,5 dtk, rata-rata makro 8 dtk) dibandingkan dengan kontur ref yang dilengkungkan ke engsel; porsi gerak makro; rentang makro p90−p10; build ke engsel. Novelty spektral di batas babak/engsel dicetak sebagai angka saja | korelasi bentuk, porsi makro, rentang, dan build ≥ nilai terendah di antara ref utama dan ref segenre (Dgq7 + rel/edl/alb: ≥ 0,25 / ≥ 0,47 / ≥ 3,7 dB / ≥ 2,2 dB) | susun lagu/lapisan yang memuncak di engsel lalu mereda; kurangi lompatan level per blok |

Angka kepadatan yang tidak bisa dibaca dari stem (2 bunyi/100 ms, berkas sama dalam 1 dtk, whoosh per detik) dicetak `turunkan_cue.py` sebagai PERINGATAN; batas fisik berkas sama di frame sama ditolak.
`python ../scripts/gerbang/gerak_sfx.py final.mp4 --cues cues.json [--peta-beat peta_beat.json] --json ukur_gerak_sfx.json` dan `python ../scripts/gerbang/sambung_sfx.py cues.json --log-sambung sambung.json --json ukur_sambung_sfx.json` menulis lampiran `ukur_*.json` untuk serah_gate (dilampirkan, tidak memblokir). Visual: `python ../scripts/gerbang/frame_statis.py final.mp4 --json ukur_frame_statis.json` (bingkai sama dan jeda mati: kamera beku di tengah gerak, `kamera.md` §1). Ambang "event tampak di render" di G1 masih kalibrasi implementer dan menunggu keputusan.

Hasil pada R13 (diuji ulang oleh `../scripts/tests/test_audio_v3.py` kelas `NegatifR13`): di luar target di G1, G2, G3, G5, G6, G7, G8, dan G9; G4 dalam target. G4 terbukti bisa di luar target pada kasus sintetis cut tanpa hit di atas bed padat (`../scripts/tests/test_audio_temuan_a.py` kelas `F004G4Negatif`).

G10 versi I1 (build antar-bar + novelty kroma di atas p80 lagu itu sendiri) menyatakan R13 dalam target, padahal BGM R13 datar. Versi I8 mengukurnya di luar target (diuji ulang oleh `../scripts/tests/test_audio_v3b.py` kelas `G10Busur`):
- korelasi bentuk +0,00, target ≥ 0,25;
- porsi gerak makro 0,28, target ≥ 0,47. Naik-turunnya berupa lompatan level per blok, bukan busur.

Ref Dgq7 terhadap dirinya sendiri dalam target (tes yang sama).

## 5. Alat lama yang tidak dipakai lagi sebagai penentu serah (deprecated)

Berkasnya dibiarkan; angkanya jangan dipakai untuk menyatakan audio siap.
- `../scripts/audio/audio_phone.py --gate`: audibilitas SFX tidak masuk syarat lulus dan diukur di awal file; R11 "lulus" dengan 113/205 SFX (E §5). Diganti G2/G3.
- `../scripts/audio/mix_check.py`: whoosh vs puncak VO global, buta pita/sub/stereo, melonggar ke −18 dB bila ada `peta_beat.json`. Diganti G3, G6–G9.
- `../scripts/gate/sfx_density.py`: selalu keluar 0. Diganti G5 + `turunkan_cue.py`.
- `../scripts/audio/sync_cues.py`, `../scripts/audio/visual_coverage.py`: FPS 30 di-hardcode. Diganti G1/G2 + events.json.

Tidak ada berkas (peta beat, catatan proyek) yang boleh melonggarkan target `../spec/sfx-kelas.json`; pengecualian dicatat sebagai keputusan editor/pemilik.
