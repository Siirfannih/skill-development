# Buku editor: cara memutuskan

Buku ini mengajarkan cara berpikir seorang editor. Isinya bukan daftar larangan. Setiap bab punya empat bagian: **prinsip → cara memutuskan → contoh → kesalahan umum**.

Isinya diringkas dari korpus milik skill ini:
- `guide/*/GUIDE.md`, yaitu pelajaran bersyarat dari koreksi Irfan (kode TKS-, VIS-, GRK-, AUD-, SFX-, QC-);
- 60-an referensi terukur di `guide/referensi/`;
- 97 pola di `cookbook/_vault/`;
- `cookbook/contoh-gagal/`;
- RETRO Okt–Nov.

Audit 10 Des (D = spek referensi, E = sound dan transisi, C = hasil R7–R13) dipakai sebagai validasi terbaru. K# merujuk ke KEPUTUSAN-IRFAN 10 Des.

Semua path ditulis relatif terhadap akar skill. Angka adalah titik awal yang **relatif terhadap referensi**, bukan hukum (K#11). Target dan toleransi per proyek ada di `spec/ref-spec/<proyek>.json`. Editor yang memutuskan: nilai di luar target sah bila alasannya ditulis di `DECISIONS.md`. Detail teknis ada di `kamera.md`, `audio-editor.md`, dan `teks.md`. Buku ini menjawab **kapan** dan **kenapa**.

Nama frame `r13_*` dan `ref_*` merujuk ke arsip audit 10 Des (folder frames di laporan audit). Uraian di sini tetap bisa dipahami tanpa membuka gambarnya.

Satu sikap berlaku untuk seluruh buku: **jangan main aman**. Video yang rapi tetapi mati tetap gagal. Kalau ragu antara pilihan yang hidup dan pilihan yang aman, ambil yang hidup, lalu periksa (`guide/README.md`).

---

## 0. Taste dulu, baru kode: cara mengamati dan menurunkan

**Prinsip.** Editorial lahir dari taste, dan taste hanya didapat dengan menonton. Sebelum fase editing dan sebelum satu baris kode, editor (atau orkestrator yang memegang referensi) menonton referensi bila ada, juga bahan sendiri, sampai bisa menjawab *kenapa* tiap pilihan dibuat: kenapa transisi di sini dibawa benda itu, kenapa fisheye muncul hanya di sapuan ini, kenapa satu kata raksasa sementara kata sambungnya kecil, kenapa tulisan tangan bergeser ke kiri saat kamera ke kanan. Angka (jumlah cut, detik, dB, ukuran) bukan isi penilaian; angka adalah bahan pekerja dan pemeriksa.

**Struktur pengamatan.** Strukturnya tetap; mekanismenya berbeda per video (permintaan user, konteks video, kondisi frame). Setiap momen kunci, transisi, efek, perlakuan teks, atau bunyi penonjol ditulis dalam empat langkah:

| Langkah | Pertanyaan | Contoh: fisheye di kiblat editorial |
|---|---|---|
| 1. Apa yang terjadi | benda, arah, urutan, siapa menutupi siapa, kapan kata jatuh, bunyinya | kamera menyapu UI kalender dengan cepat; tepi melengkung, pusat tajam, teks di tepi kabur searah gerak; kamera berhenti, garis lurus lagi |
| 2. Fungsi (kenapa bekerja) | apa yang dirasakan penonton; apa yang dibawa dari adegan sebelumnya | UI datar terasa ruang fisik yang dilihat lewat lensa; rasa cepat dan waktu berlalu; mata ditarik ke kartu tujuan |
| 3. Kenapa cocok di video ini | kondisi footage, cerita, permintaan user, ruang di frame | footage aslinya lensa lebar (meja makan, bajaj): lensa digital menyatukan dunia UI dengan dunia nyata |
| 4. Mekanisme | lapisan, arah, kurva, pemicu, objek pembawa, bunyi; cukup rinci untuk dikodekan tanpa menonton | UI tetap datar; distorsi di keluaran kamera, kekuatan ikut kecepatan sapuan, blur arah gerak; nol saat kamera berhenti (`kamera.md` §2b) |

Efek yang tidak bisa mengisi langkah 2 dan 3 tidak dipakai. Langkah 3 yang menjaga pengamatan tidak berubah menjadi resep: fisheye yang cocok untuk footage action-cam belum tentu cocok untuk talking head studio.

Struktur yang sama dipakai di REF-SPEC §5a (`bedah-referensi.md`), tabel transisi dan tabel efek (`visual-motion.md` §1b, §1d), brief orkestrator (`revisi-orkestrasi.md` §4), kartu cookbook (`cookbook/KARTU-TEMPLATE.md`), dan catatan tonton (§8).

**Empat cara pandang yang lahir dari menonton** (rinciannya di bab dan dokumen terkait):
- **Transisi selalu bermotif.** Motifnya datang dari objek pembawa, makna kalimat yang menjadi tempat, atau jembatan netral. Kamera bergerak searah aksi isinya dan bukan pengganti transisi (§6; tabel di `visual-motion.md` §1b).
- **Setiap efek punya pemicu dan alasan**: fungsi → kenapa cocok → mekanisme (tabel di atas; `visual-motion.md` §1d).
- **Teks besar–kecil–variatif.** Ukuran ikut tekanan bicara, jenis huruf ikut nada, teks besar di belakang subjek, teks mengambil bentuk ruang (§3; `teks.md`).
- **Tulisan menempel pada dunia, bukan pada layar.** Tulisan ikut gerak kamera dengan sedikit parallax, coretan mengikuti subjek, dan satu motif penjahit dipakai dari awal sampai akhir (`teks.md` Posisi; §5 "Nyawa, kedalaman, dan motif penjahit").

**Orkestrator dan pekerja.** Orkestrator (head) menonton lalu menurunkan pengamatannya; pekerja membangun dan mengukur. Pekerja tidak menerima video referensi, jadi brief membawa apa yang terjadi → kenapa → kenapa cocok → mekanisme, bukan hanya berapa. Pekerja boleh fokus ke angka; orkestrator tidak menilai dengan angka.

**Kenapa video menjadi monoton.** Penyebabnya biasanya keputusan orkestrator, bukan pekerja:
- **Brief tambal-keluhan.** Keluhan diperbaiki satu per satu, tetapi ragam transisi, nyawa, dan kedalaman tidak pernah diminta.
- **Satu panggung, satu lapisan kode.** Semua adegan di satu panggung kamera virtual mewarisi "kamera pindah panel" sebagai transisi bawaan. Semua elemen di satu lapisan tidak punya kedalaman.
- **Bias angka saat menilai referensi.** Menilai lewat skrip, atau percaya penuh pada keluaran angka (−12 dB, kecepatan transisi X, jumlah cut), membuat editing mengejar angka dan membuat pekerja melewatkan realitas video yang sedang dibuat.

Periksa ketiganya sebelum menulis brief (`revisi-orkestrasi.md` §4).

**Kesalahan umum.**
- Bedah referensi berupa tabel angka tanpa satu kalimat "kenapa".
- "Kenapa cocok" diisi dari referensi saja, tanpa dibandingkan dengan footage proyek.
- Mekanisme ditulis sebagai nama teknik ("fisheye", "whip") tanpa lapisan, arah, dan pemicu.

---

## 1. Membaca materi

**Prinsip.** Editor membaca naskah sebagai peta rasa, bukan sebagai daftar kata. Unit kerjanya adalah frasa dan beat. Pertanyaan pertamanya: apa yang harus penonton rasakan, dan di detik ke berapa?

**Cara memutuskan.**
- **Rasa per potongan naskah** (saran editor, bukan aturan korpus). Untuk setiap satu–dua frasa VO, tulis satu baris: "penonton merasa ___ karena ___". Baris yang tidak bisa diisi menandai bagian naskah yang lemah, dan visual tidak bisa menutupinya.
- **Engsel, puncak, napas.** Tandai engsel (babak berganti, twist), satu puncak, dan titik napas. Hit terbesar disimpan untuk kata vonis atau kata merek. Janji yang dipasang di awal dibayar di belakang (`cookbook/_vault/06-script-and-story/29-wager-plant-and-payoff-arc.md`, `cookbook/_vault/05-sfx-and-audio-mapping/94-vacuum-before-hit-logo-sting.md`).
- **Peran kalimat menentukan adegan.** Kalimat yang mengumumkan diberi wajah, kalimat yang menjelaskan diberi peragaan, kalimat yang menyebut orang diberi callout tokoh (`guide/referensi/joseph-arthur-brooks.md`; `cookbook/03-documentary-story-narrative/18-sentence-role-scene-matching.md`). Pembicara menjadi poros yang kembali setiap 2–5 dtk di antara sisipan bukti (`cookbook/_vault/01-camera-and-transitions/32-presenter-archive-intercut.md`; kartu dari still, keyakinan sedang).
- **Mode beat.** Putuskan per beat apakah teks bekerja (mode TEKS), visual yang bercerita (mode VISUAL), atau teks menyatu dengan objek (mode MENYATU) (NEGATIF 6, `teks.md`). Kalau visualnya sudah kuat, teks tidak dibutuhkan (Irfan, `projects/pengganti-kita-sendiri/FEEDBACK-2NOV-0605.md` #5).
- **Subjek kalimat, bukan aset yang ada.** Gambarkan subjek kalimatnya, bukan aset yang kebetulan tersedia (RETRO 26 Okt v11). Adegan juga harus lolos logika dunia nyata: orang yang bekerja menghadap pekerjaannya (VIS-02, `guide/visual/GUIDE.md`). Kiasan dijadikan metafora, bukan digambar harfiah. "Ribuan" cukup berupa titik tanpa batas (RETRO 26 Okt v9).
- **Buka di kalimat pertama**, tanpa judul atau logo (`guide/referensi/jefferson-fisher.md`).

**Contoh.** sii punya satu busur: tenang di "little box" (0–10 dtk), naik, lalu puncak "I took THE LEAP" (17,6–22,5 dtk). Di puncak itu flash tipografi, whip, dan BGM terkeras berkumpul. Sebelum penutup ada filter-out (D a2, E §4). R13 tidak punya peta seperti ini. Irfan menilai pembukanya "terlalu boring… skip sebelum detik ke 10" (C §2). Penutup 1:34–1:46 hanya berisi "follow aku".

**Kesalahan umum.**
- Semua kalimat diperlakukan sama berat.
- Keputusan isi yang ambigu tidak dikunci. Akibatnya isi "AI slop" berosilasi: 3D mainan → klip asli → 3D lagi (C §2 pola 7). Kunci sekali di `DECISIONS.md` dengan alasannya.

---

## 2. Memilih dan mengunci gaya

**Prinsip.** Gaya adalah **satu sistem**: material dasar, peran huruf, satu keluarga aksen, cara teks masuk, dan kosakata transisi. Gaya maksimalis tetap terasa rapi kalau semua elemennya sejenis (referensi 02, `guide/visual/GUIDE.md`). Warna proyek yang sudah final tidak diubah (K#3). Yang diperbaiki adalah komposisinya.

**Cara memutuskan.**
- **Brand dulu, referensi kedua.** Palet dan ikon datang dari brand. Dari referensi diambil struktur, gerak, dan komposisi (`guide/visual/GUIDE.md`).
- **Satu aksen per video atau per babak.** Contohnya merah di 01, 04, dan markbrazil (`guide/referensi/README.md`). Perubahan warna mengikuti makna babak: babak masalah memakai desaturasi atau warna gelap, babak solusi memakai warna terang (`cookbook/03-documentary-story-narrative/M13-meaning-driven-color-and-act-lighting.md`).
- **Grafik di atas footage harus memilih:** menyatu dengan cahaya dan warna footage, atau menjadi dunia sendiri di layar penuh. Jangan setengah-setengah (`guide/visual/GUIDE.md`).
- **Tulis lembar sistem** di `taste/<slug>/` (`taste-workflow.md`). Isinya:
  - jangkar dunia yang mengisi ≥ 70 % durasi (NEGATIF 8);
  - token peran (latar, tinta, aksen, peran huruf; `teks.md`);
  - `Feels`, `Rules`, `Swaps`, `Avoid`;
  - kosakata transisi (bawaan tanpa ref-spec: ≥ 4 tipe per 30 dtk, `cookbook/00-core-invariants.md` 4).
  Satu aturan gaya layak ditulis hanya bila model yang disuruh "buat mirip ini" akan salah tanpanya, dan setiap aturan memuat angka. Ini diadaptasi dari *extract-taste* (ibelick/skills, MIT).
- **Variasi tetap di dalam dunia yang sama.** Satu templat yang diulang terasa monoton. Pecah menjadi varian di ruang 2,5D yang sama; untuk satu halaman orbit, `FEEDBACK-2NOV-0016` F1 meminta 8–10 preview berbeda (angka satu adegan, bukan aturan umum).
- **Kapan boleh keluar dari sistem:**
  - hanya di engsel babak, dengan alasan dari naskah (material berganti di pergantian babak, NEGATIF 8);
  - saran editor: dunia baru tetap membawa unsur jangkar (huruf, aksen, atau grain) supaya terasa satu video.
  Isi yang hidup di dalam dunia (UI asli, iklan) memakai gaya aslinya, tetapi dibingkai sistem.
- **Pinjam bahan, bukan warna yang terlihat.** Dari kartu referensi yang dipinjam adalah bahannya (foto asli, UI utuh), bukan warna yang kebetulan tampak (RETRO 15 Nov). Visual tidak boleh turun kelas: shape generik diganti UI nyata atau footage asli (`FEEDBACK-2NOV-0605` #7).

**Cek cepat (`guide/visual/GUIDE.md`):**
- Blur still 10 px. Harus ada satu gumpalan yang menang.
- Ganti logo dengan merek lain. Identitasnya masih terasa?

**Contoh.** edl: 38 dtk dalam satu set lavender. Wajah selalu ditanam di bingkai, panel, atau orbit. Video baru keluar ke footage penuh lewat punch-in hard cut di 26,1 dtk (`ref_edl_sheet_1fps`). R13 punya ±5 dunia (C §3.3, `r13_sheet`):
- a-roll krem;
- UI putih (0:06);
- kartu 3D mainan ungu (0:14);
- kanvas navy-lime (0:46);
- grid putih (1:22).

**Kesalahan umum.**
- Gaya dibangun ulang setiap revisi: font dan warna bergeser dalam satu jam (C §2, 8 Des).
- Kulit referensi disalin tanpa alasan (NEGATIF 7).
- Dunia baru ditambah untuk setiap jenis isi.

---

## 3. Komposisi dan tipografi

**Prinsip.** Teks adalah objek di dalam adegan. Satu momen punya satu fokus, dan dalam setengah detik mata sudah tahu mana yang utama (`guide/visual/GUIDE.md`). Hierarki dibangun dari skala dan value. Warna bukan alatnya.

**Cara memutuskan (per frame berteks).**
1. **Peran footage menentukan peran teks (TKS-05).**
   - Footage pengisi tanpa informasi: teks menjadi pemeran utama dan boleh besar di tengah.
   - Footage informasi (wajah pembicara, arsip, bukti): teks duduk di ruang kosong yang menempel subjek, tanpa menutup wajah.
   - Tekstur ramai: teks display 88–130 px di tengah, latar diredam, atau kilat invert pada 1–2 kata (TKS-17).
2. **Ruang dipilih dari fungsi objek (TKS-04).** Tandai fungsi tiap objek: wajah untuk ekspresi, tangan atau karya sebagai bukti, bidang polos sebagai ruang teks. Teks duduk 4–8 % lebar frame dari subjek, lebih dekat ke subjek daripada ke tepi, dengan rata teks menghadap subjek. Posisi teks berpindah karena **objek pembicaraan** berpindah, bukan demi variasi (RETRO 17 Okt).
   - **Aksen hanya bila ada tempat.** Tulisan tangan atau teks aksen adalah bonus; subtitle bawah adalah lapisan wajib. Bila aksen hanya muat dengan menimpa wajah/bibir, UI yang sedang diperagakan, kursor, thumbnail, teks lain, atau gelombang, pindahkan ke ruang kosong yang masih bermakna atau buang (beserta bunyinya). R15 pembuka 4-5,8 dtk: hook tulisan tangan menimpa timeline CapCut, terbaca sebagai tabrakan. Rinci di `teks.md` Posisi.
3. **Skala ikut tekanan bicara, huruf ikut nada.** Seperti dinamika musik: kata sambung yang diucapkan ringan kecil, kata inti yang ditekan raksasa; jenis huruf dipilih dari nada kalimat (emosional, pernyataan, catatan pribadi, suara batin), bukan diacak per kata (`teks.md` Ukuran). Kata hero berbanding kata pengantar ±5–7:1 di pedro (`guide/referensi/pedro-andradeok.md`). Di sii, kata kinetik 5–14 % H dan tumpukannya sampai ±40 % H (D a3). Kata pengantar kecil menempel di sudut kata hero dengan celah ≤ 0,5 tinggi hero (TKS-16). Teks kecil (2–3 % H) sah bila latarnya polos dan tempo bacanya tenang (referensi 04). Besar atau kecil diputuskan dari latar dan peran, bukan dari kebiasaan.
4. **Lapisan.** Pilihannya:
   - di belakang kepala dengan oklusi (`M03`);
   - mengapit subjek (`M04`);
   - slab penuh layar saat vonis (`M05`);
   - menempel permukaan dalam perspektif, atau mengambil bentuk ruang (melingkar mengikuti meja, masuk ke jendela, menumpuk mengikuti tubuh);
   - di dalam bidang video yang tampil di layar (TKS-07);
   - menempel dunia saat kamera bergerak: ikut transform kamera dengan sedikit parallax, bukan diam di lapisan layar (`teks.md` Posisi).
   Di adegan 3D, teks harus punya bidang (TKS-15). Kata narasi tidak ditaruh di dalam kolom UI (TKS-14).
5. **Urutan baca (TKS-01).** Frasa yang sedang diucapkan punya value tertinggi. Frasa yang sudah lewat turun value atau blur. Hanya satu blok narasi tampil di satu waktu (TKS-11). Bentuk blok seimbang: baris terpendek ≥ 85 % baris terpanjang, dan tidak ada kotak di belakang narasi, karena kotak membuatnya terbaca sebagai lower-third berita (`guide/teks/GUIDE.md`).
6. **Per kata atau per blok.**
   - Bertahap mengikuti ucapan bila VO membawa emosi: kata muncul saat diucapkan, dan di dalam kata hurufnya melayang berurutan (T33, `teks.md` §8b). Keluhan pemilik "perkata bukan perkalimat" (C §2) berarti gerak per huruf di dalam kata, bukan satu blok yang di-pop; tafsir "per kata" sebagai satuan gerak keliru (K#25). Kata tidak telat lebih dari 0,25 dtk dan tampil ≥ 0,2 dtk (TKS-10). Di sii, ±2 f (E9).
   - Per blok untuk daftar dan kutipan, dengan waktu baca ≥ max(0,8; 0,30 + 0,06 × jumlah huruf).
   - Mode tampil berganti; mode dan posisi yang sama paling banyak 2× berturut.
7. **Keterbacaan.**
   - Kontras diukur di frame render: persentil-10 ≥ 4,5:1 terhadap cincin latar di sekitar huruf, di ≥ 3 frame (TKS-03).
   - Uji juga di skala HP (K#10; `scripts/gerbang/keterbacaan_hp.py`). HP hanya untuk visual dan keterbacaan.
   - Setelah satu koreksi posisi, nilai ulang seluruh frame di zoom 25 % dan 100 %. Sisi berat yang hanya berpindah tetap GAGAL (VIS-01).
   - Satu penunjuk per tujuan (VIS-03).
8. **Subtitle (K#4)** adalah lapisan tetap tersendiri: y 86 %, bayangan lembut, gaya alb. Kalau ada tabrakan, yang dipindah elemen lain (turunan dari C §3).

**Contoh.**
- `ref_sii_1_closeup` t=13,2: "freedom explore" putih raksasa, "to" script kobalt, "the" di belakang kepala, doodle kacamata kuning. Semuanya menempel wajah.
- t=25,4: "Amazing" terbaring di lantai dalam perspektif.
- `ref_alb_0_closeup`: "KONSISTEN" di belakang kepala.
- R13: aksen Caveat ±5 % H di pojok (`r13_sheet` 0:10 "jauh lebih", 1:36 "follow aku").
- `r13_t46.5`: kartu kaca bertumpuk, "how to make Better" menabrak "ALBER".
- `strip_r13_35.9`: warna teks sudah final (K#3). Yang salah penempatannya: teks jatuh di area footage yang terangnya mirip, sehingga kontrasnya rendah (TKS-03). Pindahkan teks ke area footage yang memberi kontras; jangan ganti warnanya.

**Kesalahan umum.**
- Teks pojok sebagai posisi bawaan (RETRO 17 Okt; Jadisatu 26 Okt "label kecil di pojok").
- Dua lapis teks yang isinya berbeda: judul besar berkata satu hal, teks di pita bawah berkata lain (`cookbook/contoh-gagal/README.md` 01). Yang salah isinya yang bersaing, bukan keberadaan subtitle K#4.
- Teks ucapan ditaruh di pita bawah padahal di dalam gambar ada ruang (contoh gagal 11; TKS-07). Ini teks ucapan, bukan subtitle K#4.
- Perlakuan sebuah kata dipindah ke kata lain tanpa diputus ulang (TKS-08).

---

## 4. Ritme editing

**Prinsip.** Ritme mengikuti ucapan, bukan grid beat (D c3). Potongan berfungsi seperti tanda baca. Prinsip lintas referensi: **cepat di gambar, tenang di teks** (koreksi 04, `guide/referensi/README.md`).

**Tempo: gerak mengikuti cara bicara (KEPUTUSAN #38).**
- Durasi sebuah aksi = durasi topik yang sedang diucapkan. Aksi selesai bersamaan dengan kalimat atau gagasannya, dan transisi keluar jatuh saat topik berganti. Dengan begitu "selesai"-nya tidak terlihat.
- Kecepatan ikut intonasi: kata yang ditekan mendapat gerak tegas, penjelasan yang mengalir mendapat gerak mengalir. Bukan "dibuat cepat" atau "dibuat pelan".
- Dua kegagalan yang akarnya sama:
  1. Visual cepat selesai lalu diam menunggu, sementara pembicara masih di topik itu. Contoh Tuntunly R17: Claude selesai mengedit timeline di ±3 dtk, padahal VO baru selesai bertanya di ±5,3 dtk.
  2. Kamera atau visual tiba-tiba diam.
  Akarnya: gerak dibuat di lapisannya sendiri dan durasinya tidak dihitung dari VO.
- Mekanisme: setiap blok gerak dijangkarkan ke awal dan akhir frasa VO (`kata.json` t0/t1 + transkrip). Kalau aksinya habis duluan, tambah langkah aksi yang bermakna. Contoh dari R18: pita CapCut terus diedit sementara Google diketik. Jangan memperlambat easing sampai merayap, dan jangan menahan kamera diam.
- Brief orkestrator menyebut jangkar frasa VO per blok.

**Titik awal angka (berbeda per genre; `guide/referensi/README.md`, `guide/referensi/ukuran/`):**

| Genre | Cut/menit | Shot median |
|---|---|---|
| Dokumenter arsip (04) | ±65 | 0,7 dtk |
| Talking head + sisipan | 12–23 | 2,5–3,3 dtk |
| Motion UI (05, 09) | 18–20 | 1,3–2,2 dtk |
| Product film (06) | 5 | 8,5 dtk |
| **sii, kiblat Tuntunly** | ±39 (E1: 6,5 per 10 dtk, toleransi 5–8) | 1,17 dtk |

Untuk sii (D b1), shot > 3 dtk paling banyak satu per 30 dtk. Segmen MG memilih satu mode: **oner** ala edl (hampir tanpa potongan, kamera terus bergerak) atau **burst** ala rel (≥ 10 potongan per 10 dtk). Target Tuntunly relatif terhadap sii: E1 dan E2 di `spec/ref-spec/tuntunly.json` (deteksi scene > 0,3). Bandingkan selalu dengan alat ukur yang sama, karena ambang deteksi mengubah angka: alat C mengukur sii 72,6 cut/mnt dan R13 15,6, jadi R13 memotong ±4,7× lebih jarang dari sii (C §1). Rasio itu yang dipakai, bukan angka mentah dari dua alat berbeda.

**Cara memutuskan.**
- **Potongan menempel ke bunyi.** Di 28, 54, dan 74, 86–94 % potongan berjarak ≤ 100 ms dari onset audio (`guide/referensi/ukuran/28-apple-style-cursor-desktop-ukuran.md`, `guide/referensi/ukuran/54-podcast-cut-ukuran.md`, `guide/referensi/ukuran/74-s-tiercontent-ukuran.md`). Untuk VO, potongan awal frasa **mendahului** kata pertama 4–6 f (sii, D E4). Jangan pernah memotong di tengah kata.
- **Kapan shot boleh panjang:**
  - saat penonton harus membaca atau mencerna;
  - saat menahan napas sebelum puncak.
  Shot panjang tetap harus hidup (bab 5).
- **Variasi.**
  - Pola pendek-pendek-panjang.
  - Rapatkan menuju puncak (`M02`), longgarkan sesudahnya.
  - Setiap potongan mengganti skala atau sudut. Enam shot yang sama panjang terasa seperti slideshow (*filming-software*, ibelick/skills, MIT).
  - Potongan per kata di cerita panjang melelahkan (`cookbook/_vault/02-typography-and-captions/75-single-word-center-beat.md`).
- **Wajah kembali** setiap 3–5 dtk sebagai penekanan, pembuka, atau klimaks (`builder-trap-r2` R-007; vault 32).
- **Beat musik.**
  - Di segmen footage + VO tidak wajib: sii 0,30, hampir sama dengan acak 0,27.
  - Di segmen MG dipakai: rel 0,58 vs acak 0,26 (D a2).
- **Tempo VO** dirapatkan dengan membuang jeda dan isian, bukan dengan mempercepat suara. Titik potong ditaruh di lembah sunyi, lalu ditranskrip ulang supaya suku terakhir kata tidak terpancung (AUD-02, AUD-06, `guide/audio/GUIDE.md`; NEGATIF 9).

**Contoh.** `ref_sii_strip_e_t26.9`: smear cut di 27,2, lalu shot baru di 27,3. "I / was / collecting" masuk kata per kata. R13 membiarkan bingkai yang sama di 0:28–0:36 dan 1:34–1:46 (C §3.5).

**Kesalahan umum.**
- Memotong di setiap beat karena mudah.
- Meratakan panjang shot.
- Memotong ke skala yang sama.
- Kata terpotong: "suaraku terpotong di tengah-tengah" (`builder-trap-r2` R-024; `kegagalan-eps01` K-08).

---

## 5. Kamera dan gerak

**Prinsip.** Kamera adalah alat **fokus** dan **energi**. Frame harus hidup: shot yang lebih dari 2 dtk diberi push, pan, atau drift, dan tidak memakai easing linear (`cookbook/00-core-invariants.md` 4). Keluhan pemilik: "frame itu nggak boleh diam lebih dari 3 detik" (C §2). Di sii, 67 % frame bergerak (D a1).

**Cara memutuskan (pertanyaan sebelum kamera bergerak).**
- **Ada hal baru yang harus dilihat?** Push-in atau punch ke situ. Close-up mengikuti titik yang dibicarakan, lalu patah ke wide di momen pembalikan (RETRO 26 Okt v9). Pada satu UI, kameranya yang zoom, bukan text bar yang membesar (RETRO 15 Nov R-022).
- **Ada kata vonis?** Punch-in atau slam singkat. Di rel, slam selesai dalam 4 f.
- **Kamera mengikuti satu objek** sampai geraknya selesai (RETRO 9 Nov malam, v10). Teks yang terkunci di dunia ikut transform bidangnya dan tidak digeser sendiri (GRK-02).
- **Kamera yang berjalan, bukan permukaannya yang berputar.** Saat menyusuri UI (dari utuh turun ke timeline, lalu zoom), bidang UI tetap datar dengan perspektif seperti di awal; geraknya geser + zoom kamera. Memiringkan bidang (rotasi X/Y, trek diangkat ke z berbeda) membuat penonton merasa layarnya yang berputar. Miring hanya bila cerita butuh kamera berputar (orbit, sudut rendah yang disengaja) dan konsisten dengan sebelum dan sesudahnya (R15 pembuka 3,84-5,6 dtk: timeline CapCut dimiringkan, padahal cukup geser + zoom). Rinci di `kamera.md` §1.
- **Video terasa datar?** Bandingkan still awal, tengah, dan akhir. Kalau framing-nya sama, tambahkan push-in pelan per shot, punch-in di kata kunci, kamera di dalam ilustrasi, atau cutout subjek (`guide/gerak/GUIDE.md`; RETRO 9 Nov v4).
- **Diam juga pilihan.** Di 04, 8 dari 41 shot diam (`guide/referensi/ukuran/04-cognition-story-ukuran.md`). Jefferson memakai kartu tetap. Diam sah bila disengaja dan ditebus oleh perubahan lain (teks, potongan, atau objek) sebelum batas keluhan pemilik 3 dtk (C §2).
- **Segmen UI dan produk** (*filming-software*, ibelick/skills, MIT):
  - Kamera tetap bergerak melewati potongan: ease-in di seperempat awal, lalu laju tetap. Gerak yang berhenti tepat sebelum cut terasa tersendat.
  - Lensa, grade, dan grain konstan.
  - Rack focus paling banyak sekali.
  - Buka dari jarak dekat.
  - Panggung UI memakai kamera virtual yang tidak pernah diam (`cookbook/01-motion-camera-transitions/63-virtual-camera-desktop-stage.md`, `cookbook/01-motion-camera-transitions/65-camera-dive-into-ui.md`).
- **Kata kerja adalah spesifikasi per frame (GRK-01).** "Cut" berarti 0 frame peralihan. "Flash" berarti N frame pada intensitas penuh. "Ditulis" berarti glif terungkap per kata.

Cara teknis (rig 2,5D, preset, kurva) ada di `kamera.md`, `spec/kamera-preset.json`, dan `spec/kurva.json`.

**Koreografi segmen MG** (diadaptasi dari *choreograph* dan *review-animations/STANDARDS*, emilkowalski/skills, MIT; `guide/gerak/GUIDE.md`). Asalnya aturan animasi UI web, diterapkan ke MG; slam dari ukuran berlebih ala sii tetap sah:
- **Bagi peran dulu.**
  - **Lead**: bergerak pertama dan paling jauh.
  - **Support**: gerakannya lebih kecil.
  - **Dekorasi**: hanya fade atau diam.
  - Sisanya **statis**.
  Kalau dua elemen sama-sama ingin jadi lead, masalahnya ada di hierarki, bukan di gerak.
- **Hubungan antargerak.**
  - Bersamaan bila elemen-elemen itu satu objek.
  - Stagger bila urutannya bermakna.
  - Berurutan hanya bila tumpang-tindih akan tampak rusak.
  Stagger yang seragam terasa seperti metronom.
- **Kurva.**
  - Ease-out untuk masuk, ease-in-out untuk elemen yang berpindah di layar, tanpa ease-in.
  - Tidak ada yang muncul dari skala 0.
  - Keluar lebih pendek dan serentak.
  - Gerak sekunder mendarat bersama impact gerakan lead.
  - Pilih kurva dari jenis gerak: dilempar, mendarat berat, ganti keadaan (`guide/gerak/GUIDE.md`, `spec/kurva.json`).
- **Angka video:** elemen masuk dalam 3–8 f, ≥ 40 % energi di 4 f pertama, tanpa bounce (D b3).

**Contoh.**
- `ref_edl_strip_b_t6.5`: amplop terbuka, lalu dolly ke dinding bingkai. Tidak ada cut, tetapi frame tidak pernah diam.
- R13 1:34–1:46: 12,4 dtk berbingkai sama dengan 7 jump-zoom yang tidak punya tujuan dan tidak berbunyi (E §2.5). Hasilnya statis walaupun ada gerak.

**Kesalahan umum.**
- Kamera dipakai sebagai framing statis per adegan (RETRO 26 Okt).
- Zoom preset di setiap shot.
- Dua tween bertabrakan.
- Stagger seragam.

**Nyawa, kedalaman, dan motif penjahit.**
- **Selalu ada aksi di dalam bingkai.** Footage selalu bergerak (drift/genggam), dan di atasnya selalu ada yang sedang
  ditulis, masuk, atau berubah: kursor bekerja, klip ditarik, teks dibangun. Kamera yang menggeser bidang yang sudah
  jadi bukan aksi: penonton melihat gambar diam yang berpindah (R16 4-6 dtk: timeline selesai dibangun di 4 dtk, lalu
  kamera hanya menggesernya). Bangun bertahap mengikuti VO; diam hanya disengaja (jeda baca, punchline, dip) dan
  ditulis di `tahan` peta beat.
- **Kedalaman tiga lapis** bila adegannya memungkinkan: latar (paling lambat), subjek/UI, lapisan depan (teks,
  coretan, elemen kabur) paling cepat, sehingga gerak kamera menghasilkan parallax (`kamera.md` §2 lapis 3D). Di
  a-roll: teks besar di belakang subjek bila ada matte, di sampingnya bila tidak; tidak menutup wajah.
- **Motif penjahit.** Pilih satu motif dan pakai dari awal sampai akhir: warna coretan (mis. biru + kuning), campuran
  huruf yang tetap perannya, gaya kartu, dan satu bentuk transisi khas yang muncul lagi di titik penting. Motif inilah
  yang membuat adegan berbeda terasa satu dunia. Bila sebagian video sudah dinilai paling hidup oleh pemilik, ambil
  motifnya dari bagian itu.
- **Lensa sebagai identitas.** Sapuan cepat di atas UI memakai lensa fisheye yang sama setiap kali (`kamera.md` §2b);
  lensa digital yang sama dengan lensa footage membuat dunia UI dan dunia nyata terasa satu.

---

## 6. Transisi

**Prinsip.** Transisi adalah kata sambung. Jenisnya dipilih dari hubungan antara dua shot, bukan sebagai dekorasi. Bawaannya hard cut, tanpa crossfade. Micro-blend ≤ 4 f hanya sah di puncak match-cut atau zoom-through (`cookbook/00-core-invariants.md` 4). Efek kuat kehilangan daya bila sering muncul: stop-down di R13 muncul 7,8/mnt, di referensi 1,7/mnt (C §3.8).

**Cara memutuskan.** Tulis dulu hubungan kedua shot, lalu pilih jenisnya. Logika ruangnya (`guide/gerak/GUIDE.md`, `M01`): masuk ke dalam berarti push-through, mundur berarti pull-back, ganti topik berarti whip.

| Hubungan | Transisi | Bukti |
|---|---|---|
| Lanjut | hard cut sambil bergerak, ganti skala | mayoritas sii, pedro, jefferson |
| Masuk detail / keluar konteks | push-through / pull-back | edl 26,1 punch-in keluar set |
| Benda berima | object-match, zoom tembus benda | `cookbook/_vault/01-camera-and-transitions/` 20, 34, 35 |
| Kontras, vonis | flash tipografi 1 f, type swap, slam | sii 19,1 "THE LEAP"; rel 3,7 |
| Lompat tempat atau waktu | whip searah kamera 4–6 f, smear | sii 19,5–19,9; 27,2 |
| Lahir dari gerak subjek | wipe matte siluet 2–3 f, flicker siluet 2/2 f | sii 9,9–10,2; vault 66 |
| Masuk dunia lain | reveal dalam huruf atau jendela, portal | sii 9,2 dan 10,3 |
| B-roll berenergi | tile grid 5–7 f | vault 14 |
| Makna "kelabu" atau babak gelap | desaturasi 9–11 f di kata pemicunya, pivot gelap→terang | `cookbook/_vault/04-tactile-textures-and-grading/76-meaning-triggered-desaturation.md`, `cookbook/_vault/04-tactile-textures-and-grading/58-single-hue-act-lighting.md` |

**Dari mana motifnya.** Di kiblat editorial (siirfannih Dgq7) tidak ada transisi bawaan; tiap sambungan punya motif
dari salah satu dari tiga sumber:
- **Objek pembawa.** Benda terakhir di adegan A bergerak searah dan menutup bingkai; adegan B muncul dari balik benda
  yang sama atau serupa (match on action): tangan meraih lalu menjadi tangan di pegangan kereta; orang lewat menutup
  lensa menjadi wipe ke kota berikut. Di UI produk, pembawanya kartu adegan, klip di timeline, playhead, kursor,
  panel, tombol, jendela app (M01; vault 20).
- **Makna kalimat menjadi tempat.** "Di awal tahun ini" → kartu adegan mengecil masuk ke UI kalender, kamera menyapu
  hari (waktu berlalu), berhenti di kartu berikut lalu masuk. Kata vonis sendiri bisa menjadi transisi: kata raksasa +
  kilat menyapu layar ("THE LEAP", `transisi-flash`). Di Tuntunly: "3 bulan" → kalender/timeline waktu; "produksi
  massal" → grid flash/mosaic; "bekerja proper" → cut-in punch; kembali ke pembicara → kartu UI mengecil/terbuka ke
  a-roll (match zoom), bukan geser kamera lagi.
- **Jembatan netral.** Tilt ke langit lalu turun ke tempat baru (`transisi-whip`, kartu 25), dip hitam saat suasana
  berubah, sapuan kuas berwarna motif. Dipakai saat tidak ada benda atau makna yang bisa membawa.
Cara memilihnya per kalimat dan tabelnya: `visual-motion.md` §1b. Kamera boleh bergerak, searah aksi isinya, tetapi
tidak menggantikan pilihan ini (`kamera.md` §1).

Lalu periksa empat hal:
1. Dari mana transisi lahir: gerak tangan, arah kamera, atau kata?
2. **Apakah seluruh frame ikut?** Satu footage hanya boleh punya satu lapisan. Matte yang transform-nya tidak identik dengan klip dasar menghasilkan "2 orang" (`FEEDBACK-2NOV-0605` #2).
3. Setiap adegan selesai di dunianya, lalu dipotong keras, tanpa morf antardunia (`kegagalan-eps01` K-21). Larangan ini untuk morf; reveal atau portal yang lahir dari huruf atau jendela tetap boleh.
4. Apa bunyinya (bab 7)?

Kalau transisi tidak bisa dijelaskan dalam satu kalimat, ganti dengan hard cut.

**Contoh.** `ref_sii_strip_c_t19.0`:
- 19,0: "I took";
- 19,1: footage negatif dengan "EA" kuning raksasa;
- 19,2: "HE L" kobalt;
- 19,5–19,9: whip ke langit.

Flash ini jatuh di puncak cerita dan disertai hit (E §2.3). Sebaliknya, R13 di 36,21 dtk (`strip_r13_35.9` frame ke-8) menginversi footage 1 frame pada kalimat biasa, tanpa bunyi. Di R11 efek itu hanya mengenai latar. Bug "cut-out hanya latar" berasal dari lapisan duplikat berlensa cembung (`#a-fish`) yang di-crossfade di atas a-roll. Bug itu diperbaiki per timestamp, lalu kembali di 18–19, 22–23, 27–28, dan 35–36 dtk (E §3.5). Mekanisme yang sama sudah tercatat 2 Nov sebagai "matte dobel".

**Kesalahan umum.**
- Negative atau flash ditabur. Seharusnya hanya di satu momen bermakna (RETRO 26 Okt v8).
- Kilatan putih 4 f karena kartu opak sejak frame 0 (`steward/inbox`, 6 Des; satu kasus, contoh, bukan aturan).
- Cahaya bertepi kotak kasar (`FEEDBACK-2NOV-0605` #1).
- Zoom, glitch, atau light leak generik.
- Kamera virtual sebagai transisi bawaan. Adegan yang dibangun di satu panggung kamera (kartu 63) mewarisi "kamera
  pindah panel" di setiap sambungan; tiap sambungan tampak rapi, deretnya monoton (R16 Tuntunly: 23 geser kamera + 12
  cut dari 38 transisi). Bacalah tabel transisi sebagai satu kalimat sebelum membangun.

---

## 7. Sound design

**Prinsip.** **VO adalah raja.** VO tidak dipercepat, tidak diturunkan levelnya, dan tidak diberi denoise kalau sumbernya bersih (NEGATIF 9; AUD-04, AUD-05; RETRO 16 Nov). **SFX adalah bunyi dari perubahan gambar.** **BGM adalah busur emosi.** Bunyi yang sama selalu berarti hal yang sama (`guide/sfx/GUIDE.md`).

**Cara memutuskan SFX.**
- **Aturan per segmen (K#1, K#1b).**
  - Motion graphic: setiap gerak berbunyi.
  - Footage dan talking head: SFX **wajib** saat (a) teks muncul, satu tick per blok atau per kata kunci, bukan per kata; (b) transisi; (c) kamera bergerak.
  - Di semua segmen: tidak ada SFX tanpa event visual, dan tidak ada event wajib yang sunyi.
  - Saat ada ucapan, yang berubah adalah **jenis dan level** bunyi (tick lebih halus, aksen lebih ringan, jarak antarbunyi lebih lega), bukan keputusan untuk melewatkan event wajib (`cookbook/_vault/05-sfx-and-audio-mapping/93-change-marked-sound-hierarchy.md` dibaca bersama K#1b).
- **Event dulu, bunyi kemudian.** Susun daftar objek dan event, lalu turunkan cue darinya (`scripts/audio/turunkan_cue.py`, `spec/sfx-kelas.json`). Jangan menulis cue tangan per kata.
- **Bentuk bunyi mengikuti bentuk gerak** (`guide/sfx/FAMILI.md`, vault 24 dan 93; tabel kelas di E §6.3):
  - cut keras atau flash: 1 hit, puncaknya di frame potong;
  - whip atau slide: whoosh, puncaknya di titik kecepatan tertinggi;
  - zoom-through: riser yang berakhir di potongan, lalu hit;
  - punch kamera: whoosh pendek atau thump mid;
  - push atau zoom halus: swell udara (wajib di talking head, K#1b);
  - drift: hanya drift lambat yang benar-benar halus (> 0,6 dtk, kurva sine) boleh tanpa SFX, karena `spec/sfx-kelas.json` (`kamera.drift`) menyatakannya. Begitu gerak kamera terasa sebagai event (push, punch, whip), ia berbunyi;
  - teks blok yang di-pop/geser/mask: tick/klik halus, per blok atau kata kunci; tick per kata hanya bila event ditandai `kt_tick: per-word` (`teks.blok_muncul`, `teks.kata_kinetik`);
  - teks yang benar-benar ditulis kiri→kanan: goresan sepanjang tulisan muncul (`teks.tulis`); goresan di atas teks yang di-pop terdengar seperti tempelan (R14);
  - teks melayang per huruf: satu swell/udara halus untuk seluruh kata (`teks.huruf_melayang`);
  - objek MG: pop (grid = rangkaian bernada naik);
  - batas babak: dentum.
- **Pakai fungsi yang sudah Irfan tetapkan** (`guide/sfx/SFXIRFAN.md`):
  - `Cutcontrastransision` untuk cut terang ↔ gelap;
  - `Woosh` untuk gerak kamera;
  - `basmenyebar` untuk judul atau puncak;
  - `Katapertama` untuk kata pembuka;
  - `Kinetictypography` dipakai sesekali, bukan per kata.
  Satu peran memakai satu bunyi sepanjang video. Palet terlarang tetap ditolak.
- **Waktu dan durasi.**
  - Puncak bunyi jatuh di frame visual, tidak pernah mendahului objek.
  - Bunyi menutup seluruh durasi gerak pemicunya (SFX-01).
  - Ekor dipotong di peluruhan alami dengan fade 150–400 ms.
- **Level.**
  - SFX dibiarkan di volume alaminya dan hanya diturunkan bila menutup VO.
  - Peran menentukan level. Bunyi penonjol (transisi, kata hero) boleh setara VO, dan sesaat sedikit di atasnya, karena perannya jelas; bunyi gerak kecil menjadi lapisan bawah yang pelan sebagai tekstur (K#34). Riser atau whoosh panjang hanya bila ada bangunan visual dan pukulan di ujungnya (`audio-editor.md` §2b).
  - Level ditulis relatif terhadap VO dan dibandingkan dengan referensi (K#11). Rentang awal per kelas ada di `spec/sfx-kelas.json` (`level_db_vs_vo`); `cookbook/00-core-invariants.md` 6 memberi patokan kasar (whoosh di bawah puncak VO, tick paling pelan). Keluar dari rentang sah bila alasannya ditulis.
  - Keterdengaran diukur per cue terhadap VO dan musik di frame event, bukan dari puncak file.
- **Kepadatan adalah informasi, bukan batas** (K#9, K#23 "one frame, one shot", K#27, K#28; `spec/sfx-kelas.json` `kepadatan`). Angka yang dicetak sebagai PERINGATAN supaya kamu mendengar bagian itu: maks 2 bunyi per 100 ms; berkas yang sama berjarak ±1 dtk; whoosh ±1 per detik; cue per 2 dtk talking head dan footage ±4, motion graphic ±8. Sebagai acuan, kiblat 55 memakai ±0,65 SFX/dtk, sedangkan editlobby dan siirfannih Dgq7 menaruh 7–8 transien dalam satu detik gerak dan tetap rapi. Satu-satunya batas fisik: berkas yang sama dua kali di frame yang sama.
- **Kenapa bunyi terasa spam** (cara editor, rinci di `audio-editor.md` §2b "Memahami bunyi"): bukan jumlahnya, tetapi posisi sama, volume sama, dan tanpa masuk/keluar. Editor mendengar ekor bunyi saat bunyi berikut masuk: pita sama → ekor diturunkan cepat; pita beda → ekor boleh menumpuk lebih lama; hit/klik masuk utuh. Satu bunyi memimpin (aksen), yang lain mengiringi, dan bunyi mengikuti jenis gerak (goresan hanya untuk teks yang ditulis). Jangan pernah mengurangi gerak demi angka (R14: kartu workflow menjadi sunyi).

**Contoh SFX.** sii: cut keras membawa satu hit (56 % menonjol), whoosh dipakai hanya untuk whip, dan teks kinetik nyaris tak berbunyi (E §2.4). K#1b sengaja melampaui sii di talking head, karena itu tick-nya paling halus.

R13 (E §1):
- 245 cue/107 dtk, 60 di antaranya per kata;
- puncak SFX terlambat +168 ms;
- SFX −14 dB di bawah VO di frame potong;
- 15/53 transisi bisu, hanya 20/53 terdengar.

Jadi spam dan sunyi terjadi bersamaan. Riwayat proyek lain menunjukkan pola serupa: 0,15/dtk dinilai "minim" (RETRO 8 Nov), 3,41/dtk dinilai "sangat berisik" (RETRO 13 Nov). Jawabannya keterikatan ke event dan sambungan antarbunyi, bukan angka kepadatan.

**Cara memutuskan BGM** (`guide/audio/GUIDE.md`, `audio-workflow.md`):
- **Petakan niat per beat**, lalu tentukan hit point di engsel dan puncak dari bab 1. Musik berganti di twist atau babak (`builder-trap-r2` R-015). Pilih bagian lagu yang naik dan turun **di engsel itu**. Otomasi volume saja tidak cukup.
- **Bed musik kontinu** (bukan bed ambien atau room tone, yang opsional). Bed musik penuh sejak frame 0 dan punya ekor outro (`kegagalan-eps01` K-14). Tidak ada jendela 100 ms di bawah −45 dBFS kecuali hening yang memang dirancang (AUD-03).
- **Hening dipakai hemat.** Satu kantong senyap ±0,2 dtk atau vakum 0,3–0,45 dtk sebelum punchline, lalu hit (pedro, markbrazil; vault 94; `M22`). Stop-down tidak pernah hening total (RETRO 26 Okt v11).
- **Level relatif terhadap referensi (K#11).** Imbang VO/BGM diukur A/B terhadap referensi proyek. Untuk Tuntunly, sii memberi BGM ±4,7 LU di bawah VO, toleransi 4–6 LU (`spec/ref-spec/tuntunly.json` E19). Angka absolut lain di dokumen lama (mis. "8–10 dB di bawah bicara") memakai satuan dan alat berbeda; jangan dicampur dan jangan dijadikan hukum. Yang tetap dijaga adalah lantai relatif AUD-01: setelah semua tahap gain, musik tidak boleh tenggelam sampai terdengar hilang. Editor memutuskan; keluar dari toleransi sah dengan alasan tertulis (mis. VO tenggelam). Ducking dilakukan per kata, bukan global, dan low end serta stereo dipulihkan di jeda.
- **Tempo searah video.** Video cepat memakai musik cepat (100–140 bpm di referensi). Backsound yang terdengar melankolis tanpa diminta brief harus diganti.
- **BGM berani, instrumental.** BGM tanpa vokal atau chop vokal di seluruh video, karena vokal di midrange bersaing dengan VO. BGM boleh sedikit lebih keras; ruang VO dibuat dengan EQ dip lebar −2…−3 dB di 1–3 kHz dan duck halus per frasa, bukan carve per kata atau bass yang dipotong (K#26, K#32; `audio-editor.md` §2).
- Teknis mix: `audio-editor.md`.

**Contoh BGM.** sii:
- intro −31 dB;
- naik;
- puncak 17,6–22,5 dtk dengan pita rendah +5 dB;
- turun;
- filter-out 32,5–33 dtk sebelum kalimat penutup.

R13: satu lagu rata −20 ±1 dB sampai 35 dtk. Ducking aktif 99 % waktu dan mix nyaris mono (E §4). Keluhan pemilik: "gak ada naik turunnya" (C §2). Pelajaran yang sama sudah tercatat di Jadisatu 26 Okt: "musik piano yang sama dari awal sampai akhir".

**Kesalahan umum.**
- Tick per kata ditambah room tone di jeda, sehingga hasilnya "sangat berisik" (R-017).
- Whoosh di setiap ganti frame (RETRO 9 Nov).
- Gain SFX dihitung dari puncak dialog, sehingga SFX tidak terdengar (RETRO 2 Nov).
- Koreksi satu gejala menghapus aturan yang lebih luas (RETRO 16 Nov).

---

## 8. Loop review editor

**Prinsip.** Editor menonton seperti orang asing, dan setiap putaran punya pertanyaannya sendiri. Gerbang yang baik mengukur kegagalan **seperti yang dialami penonton**: lokal, per frame atau per jendela ≤ 1 dtk, dan di file kiriman (QC-01, `guide/hindari/GUIDE.md`). Angka agregat yang lulus bisa menghentikan pencarian tepat sebelum cacat yang akan dilihat Irfan. Contohnya, alat lama pengukur speaker HP (deprecated, `audio-editor.md` §5) menulis LULUS walaupun 92/205 SFX tidak terdengar (C §3.8, §4). Irfan sengaja tidak selalu menyebut bagian yang salah, jadi evaluasi mandiri wajib (R-018).

**Indera yang tepat untuk tiap bahan (K#11).**
- **Visual dinilai dengan mata.** Model melihat frame langsung: still, strip frame rapat, contact sheet di skala HP. Putusannya ditulis dari apa yang terlihat.
- **Audio dinilai dari telinga owner, lalu dilihat lewat spektrogram (KEPUTUSAN #36, `audio-editor.md` §3b).** Model tidak bisa mendengar.
  - Keluhan pendengar adalah kebenaran.
  - Orkestrator membaca gambar spektrogram per stem dan mix, dibandingkan dengan referensi: instrumen di mana, ada groove atau tidak, tabrakan dengan VO di mana.
  - Angka A/B (level, waktu puncak, keterdengaran per cue) dipakai pekerja untuk mengeksekusi dan memverifikasi. Angka bukan putusan.
  - earshot pernah menilai R13 "launch-grade 94 %", padahal video itu ditolak (C §3.8).
- **Efek dinilai dari frame render, bukan dari kode.** Kode filter yang ada tidak membuktikan efeknya terlihat.
  - Untuk setiap efek, lihat frame penuh efek-mati vs efek-hidup berdampingan.
  - Untuk lensa/fisheye: garis lurus (bilah, tepi tombol, baseline) harus tampak melengkung.
  - Jangan menilai efek halus dari thumbnail kecil.
  - Contoh Tuntunly R18: fisheye panel Google ada di kode (scale −48) tetapi bilah cari tetap lurus di render. Agen dan supervisor sama-sama meloloskannya karena memeriksa kode dan strip kecil.
- **Mekanisme referensi yang menjadi isi tidak boleh hilang di brief.** Pada R18, halaman Google putih yang berganti ke hasil gelap ("tidak ada hasil") tercatat sebagai pengamatan, tetapi tidak masuk ke mekanisme brief, sehingga tidak dibuat. Setiap langkah yang membawa makna di referensi masuk ke mekanisme, atau dicoret dengan alasan.
- Selera akhir tetap milik Irfan.

**Rough cut: cerita dan ritme.**
- Tonton sekali tanpa suara: apakah gambarnya bercerita?
- Dengar sekali tanpa gambar: apakah VO dan jedanya rapat?
- Periksa:
  - Apakah setiap potongan naskah memberi rasa yang ditulis di bab 1?
  - Adakah bagian diam > 3 dtk?
  - Apakah potongan menempel bunyi?
  - Apakah ada kata yang terpancung?

**Fine cut: komposisi dan gerak.**
- Still di 25 dan 100 % (VIS-01, `Q02`) dan contact sheet di skala HP untuk keterbacaan (K#10; `scripts/gerbang/keterbacaan_hp.py`).
- Putar 0,5×. Cari lompatan, frame kosong, atau benda yang berhenti mendadak (`guide/gerak/GUIDE.md`).
- Lihat frame rapat (setiap 1–2 f) di setiap pergantian kata dan setiap potongan. Efek 1–5 f lolos dari contact sheet per detik (RETRO 3 Nov; `Q03`).
- Periksa tepi cutout di still 100 %.

**Rasa keseluruhan (setiap putaran, sebelum menambal keluhan).** Tonton utuh dan jawab tiga pertanyaan dengan kata,
bukan angka: **ragam** (apakah deret transisinya berbicara, atau satu jenis berulang?), **nyawa** (apakah selalu ada
sesuatu yang terjadi di dalam bingkai, atau kamera hanya menggeser gambar yang sudah jadi?), **kedalaman** (latar,
subjek, depan; apakah ada motif yang menjahit adegan?). Bandingkan dengan bagian video yang pemilik nilai paling hidup.
Keluhan yang ditambal satu per satu tanpa pertanyaan ini menghasilkan video yang tiap titiknya lolos tetapi rasanya
tetap sama.

**Final.**
- Tonton MP4 final penuh dari md5 render yang diserahkan.
- Bandingkan A/B 10 dtk terpadat dengan potongan referensi yang setara: adakah lapisan klik yang terus-menerus, bunyi yang terlambat dari frame-nya, atau musik yang hilang?
- Setiap event wajib punya bunyi, setiap bunyi punya event (meteran G1–G10).
- Satu audit frame dan satu putaran mata luar oleh penilai segar yang terpisah dari implementer (K#8). Tidak ada loop kritik yang mengejar skor.

**Menulis catatan tonton.** Gunakan struktur §0 per baris: `mm:ss.f | apa yang terjadi (terlihat/terdengar) | fungsinya bagi rasa/pesan (atau kenapa gagal) | kenapa (tidak) cocok di video ini | mekanisme | putusan`.
- Baik: `00:36.2 | 1 f negatif, kalimat biasa, sunyi | efek kuat tanpa makna, terbaca bug | bukan kata vonis, tidak ada puncak cerita | flash di kalimat non-vonis | hapus; flash hanya di puncak`.
- Buruk: "transisi kurang smooth".
- Tulis apa yang terlihat, bukan apa yang dimaksud kode. Output diukur dari render, bukan dari rencana (`steward/inbox`, 6 Des).

**Menguji ulang keluhan lama.**
- Setiap keluhan masuk `keluhan.json`. Setiap render baru dibuatkan strip di timestamp ±1 dtk dan dinilai terhadap acuan atributnya; render sebelumnya hanya menunjukkan apa yang berubah.
- Perbaiki **mekanismenya**: cari semua kemunculan mekanisme itu, tidak hanya timestamp yang dikeluhkan (`#a-fish`, E §3.5).
- Area yang dikeluhkan 2×: tanya lagi acuannya (`revisi-orkestrasi.md` §3), baru ganti pendekatan; susun ulang dari prinsip di sesi segar (RETRO 2 Nov).
- R12→R13 hanya mengubah 14 % frame (C §3.1). Itu tanda revisi berputar di tempat.
- Diff terarah: `revisi-orkestrasi.md`, `Q05`.

**Kesalahan umum.**
- Serah dengan VERDICT 11/11 "belum diperiksa" (C §4).
- Contact sheet 240 px (RETRO 2 Nov).
- Koordinat ditambal 4× tanpa devil's advocate.
- Masukan reviewer ditelan mentah (RETRO 26 Okt v9).

---

## 9. Tanda AI slop vs editorial pro

Semua tanda di bawah bisa dikenali dengan mata. Satu tanda yang punya alasan tertulis masih boleh. Beberapa tanda sekaligus membuat video terasa murah atau "AI" (`guide/hindari/GUIDE.md`).

| # | AI slop (R13 dan korpus) | Editorial pro (referensi) | Bab |
|---|---|---|---|
| 1 | Teks kecil ditempel di pojok, jauh dari subjek: `r13_sheet` 0:10, 1:36 | Teks hidup di adegan, di belakang kepala atau di lantai: `ref_sii_1_closeup` 13,2 / 25,4 | 3 |
| 2 | Skala seragam, tanpa hero; kotak di belakang narasi (lower-third berita) | Kontras skala 5–7:1: `ref_Dgq7_sheet` 0:18 "I took THE LEAP" | 3 |
| 3 | Lima dunia visual: `r13_sheet` 0:06, 0:14, 0:46, 1:22 | Satu set, wajah ditanam di desain: `ref_edl_sheet_1fps` 0:00–0:25 | 2 |
| 4 | Bingkai sama 12 dtk, zoom tanpa tujuan: `r13_sheet` 1:34–1:46 | Frame selalu hidup: `ref_edl_strip_b_t6.5` | 5 |
| 5 | Efek kuat tanpa motivasi dan tanpa bunyi: `strip_r13_35.9` (36,2) | Flash di puncak cerita, berbunyi: `ref_sii_strip_c_t19.0` (19,1) | 6 |
| 6 | Kartu kaca bertumpuk, teks saling menabrak, glow di belakang objek: `r13_t46.5` | Satu objek atau kata penuh layar per ketukan: `ref_rel_sheet_1fps` 0:12 | 3 |
| 7 | Subtitle menimpa teks UI: `r13_t84` (1:24) | Subtitle di pita bersih, judul di belakang kepala: `ref_alb_0_closeup` | 3 |
| 8 | Kolom timpang, kolom hitam blur kosong: `r13_t59` (0:59) | Triptych seimbang dengan satu pusat: `ref_edl_strip_b_t6.5` 7,0 | 3 |
| 9 | Teks ditaruh di area footage yang terangnya mirip, sehingga sulit dibaca: `strip_r13_35.9` (warna final, K#3; yang salah penempatannya) | Teks diletakkan di area footage yang memberi kontras: `ref_sii_1_closeup` 13,2 | 3 |
| 10 | Grafik vivid melayang di atas footage blur; grid > 4 kartu identik | Grafik menyatu atau jadi dunia sendiri; 3–4 elemen organik (`cookbook/00-core-invariants.md` 5) | 2 |
| 11 | Bunyi tulis identik di setiap kata; transisi dan kamera bisu; whoosh terlambat (E §1) | Satu tick per blok atau kata kunci saat teks muncul, hit di cut keras, whoosh di whip, swell di push (K#1b) | 7 |
| 12 | BGM rata, mix nyaris mono | Satu busur, puncak di "THE LEAP" | 7 |
| 13 | Gerak linear atau fade polos, stagger seragam, bounce | Doodle tangan 12 fps (`ref_sii_strip_e_t26.9`), ease-out snappy | 5 |
| 14 | Cut di setiap beat, whoosh di setiap cut | Potongan mendahului frasa; musik yang membawa (D c3) | 4 |
| 15 | Isi berganti arah antar-revisi; visual dari aset yang tersedia | Keputusan isi dikunci; visual = subjek kalimat | 1 |

Ujian terakhir: tonton 10 detik pertama di skala HP seperti orang yang sedang scroll. Kalau kamu sendiri akan skip, penonton juga.
