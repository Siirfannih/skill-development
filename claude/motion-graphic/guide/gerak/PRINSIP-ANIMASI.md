# Prinsip animasi: cara pandang untuk gerak, kamera, dan visual

> Sumber ajaran: reel earn.edits "13 Animation Principles" (Instagram DgxHQ25I-ZE, 75 dtk, diunduh dan ditranskrip 11 Des 2026). Isi reel = 13 prinsip animasi klasik versi motion design. Dokumen ini mengambil **materinya**, bukan gaya visual reel.
> Sifat: cara pandang editor (KEPUTUSAN #28), bukan aturan atau ambang. Angka di sini titik awal yang disesuaikan dengan video. Bila bertentangan dengan NEGATIF di `../../SKILL.md`, NEGATIF menang.
> Latihan: `../../toolkit/gerak/latihan-13-prinsip.html` (panel A tanpa prinsip, panel B dengan prinsip, satu prinsip per layar).

## Kenapa ini ada

Video yang lolos meteran bisa tetap terasa kaku dan mati (R16). Penyebabnya jarang soal efek yang kurang. Penyebab yang lebih sering: gerak tidak punya bobot, tidak punya persiapan, tidak punya susulan, dan tidak punya pusat perhatian. Tiga belas prinsip ini adalah kosakata untuk menamai apa yang kurang. Pakai saat merancang beat, saat menulis brief untuk pekerja, dan saat menonton strip hasil sendiri.

Tiga wilayah yang sama-sama memakai prinsip ini:
- **Gerak elemen**: teks, kartu, ikon, UI, cutout.
- **Kamera**: push, pull, pan, orbit, whip, dan kamera 2,5D (`../../toolkit/kamera/camera25d.js`).
- **Visual dan komposisi**: hierarki, fokus, ruang, kedalaman.

## Cara memakai saat merancang satu beat

Sebelum menulis kode untuk satu beat, jawab tiga pertanyaan:
1. **Apa gerak utamanya, dan seberapa berat bendanya?** Jawabannya menentukan timing, kurva, squash, dan exaggeration.
2. **Apa yang terjadi sebelum dan sesudah gerak utama?** Jawabannya menentukan anticipation, follow through, dan secondary action.
3. **Ke mana mata harus melihat, dan lewat jalur apa?** Jawabannya menentukan staging, arcs, dan solid form.

Tulis jawabannya di brief per blok bersama jangkar frasa VO-nya. Gerak mengikuti cara bicara: durasi aksi sama dengan durasi topik yang diucapkan.

---

## 1. Timing & spacing

**Arti.** Timing mengatur berapa lama sebuah gerak berlangsung. Spacing mengatur bagaimana kecepatannya berubah, yaitu jarak posisi dari frame ke frame.
**Kenapa terasa hidup.** Durasi memberi tahu penonton berat sebuah benda. Benda ringan tiba cepat, benda berat butuh waktu. Kalau semua benda memakai 0,5 dtk, semuanya terasa punya berat yang sama, yaitu tidak punya berat.
- **Gerak elemen:** hitung durasi dari jarak dan bobot dengan `dur(jarakPx, fps, bobot)`. Bobot 0,7 untuk ikon dan chip, 1 untuk kartu, 1,35 untuk panel penuh dan judul besar.
- **Kamera:** kamera adalah benda paling berat di layar. Push dan pan lebih lambat daripada elemen di dalamnya. Kamera yang secepat teks terasa seperti layar ditarik.
- **Visual:** dalam satu frame, elemen dengan durasi berbeda menciptakan lapisan. Durasi seragam meratakan hierarki.
**Tanda gagal di strip:** jejak posisi berjarak rata (linear), atau semua elemen tiba di frame yang sama.

## 2. Anticipation

**Arti.** Siapkan penonton sebelum gerak utama terjadi.
**Kenapa terasa hidup.** Mata butuh isyarat sebelum aksi besar. Tanpa isyarat, gerak besar terbaca mengejutkan atau seperti glitch. Gerak balik kecil memberi isyarat itu.
- **Gerak elemen:** mundur sedikit atau mengkerut dengan kurva `wind`, lalu melesat. Takarannya kecil: sekitar 5–10 % dari jarak gerak utama, sekitar seperempat durasinya.
- **Kamera:** sebelum whip atau push besar, tahan sebentar atau tarik sedikit ke arah berlawanan. Kurva `whip` (tahan, sentak, tahan) sudah membawa antisipasi di awalnya.
- **Audio:** prinsip yang sama sudah tertulis di `../../references/audio-workflow.md`. Whoosh dan hit dipasang sebelum cut (−35 s/d −5 ms), bukan sesudahnya.
- **Visual:** cahaya, bayangan, atau benda kecil yang muncul lebih dulu menyiapkan datangnya benda utama.
**Tanda gagal di strip:** frame sebelum gerak besar identik dengan frame diam, lalu objek langsung berada jauh di frame berikutnya.

## 3. Ease in & ease out

**Arti.** Buat gerak berakselerasi dan melambat secara alami.
**Kenapa terasa hidup.** Benda nyata butuh waktu untuk mulai bergerak dan untuk berhenti. Gerak linear terbaca seperti mesin atau seperti rel.
- **Gerak elemen:** pilih kurva menurut jenis geraknya (Lantai B13a). `land` untuk benda yang masuk dan mendarat, `heavy` untuk benda besar, `reveal` untuk teks yang keluar dari mask, `leave` untuk benda yang keluar.
- **Kamera:** gerak kamera memakai `heavy` atau `drift`. Linear hanya untuk drift sangat pelan dan loop.
- **Visual:** overlay dan gradien juga punya ease. Overlay yang muncul mendadak melanggar prinsip ini (Lantai B13).
**Tanda gagal di strip:** jejak berjarak rata dari awal sampai akhir, atau objek berhenti di frame yang sama tempat kecepatannya masih penuh.

## 4. Squash & stretch

**Arti.** Tambahkan kelenturan dan dampak dengan mengubah bentuk objek.
**Kenapa terasa hidup.** Benda yang memanjang searah laju terasa cepat. Benda yang gepeng saat membentur terasa punya massa. Volume dijaga tetap (`sx = 1 / sy`) supaya benda terasa lentur, bukan membesar.
- **Gerak elemen:** chip, tombol, stiker, dan kata yang mendarat boleh gepeng sedikit saat tiba. Teks panjang yang harus dibaca jangan diubah bentuknya; pakai prinsip ini di wadahnya, misalnya kartu atau pill.
- **Kamera:** padanannya adalah punch-in singkat saat benturan, misalnya skala 1,03–1,06 yang segera kembali. Kamera tidak diubah bentuknya.
- **Visual:** motion blur searah gerak adalah stretch versi fotografi.
**Tanda gagal di strip:** bola memantul tanpa satu frame pun yang gepeng, atau bentuk membesar tanpa menipis di sumbu lainnya.

## 5. Follow through

**Arti.** Bagian sekunder tetap bergerak setelah objek utama berhenti.
**Kenapa terasa hidup.** Bagian yang lentur atau longgar tidak berhenti bersamaan dengan badannya. Bagian itu menyusul, melampaui posisinya, lalu mengendap. Inilah yang membedakan benda dari gambar yang ditempel.
- **Gerak elemen:** pada kartu dengan isi, isinya tiba 2–4 frame sesudah kartunya. Label, tag, dan bayangan mengendap sesudah benda utamanya. Pakai `react(i, fps)`.
- **Kamera:** kamera berhenti dengan sedikit settle, bukan berhenti mati. Sesudah kamera berhenti, lapisan depan dan belakang di `camera25d` boleh mengendap sedikit berbeda.
- **Visual:** teks dunia tetap mengikuti bidangnya (GRK-02). Follow through berlaku pada bagian yang lentur, bukan pada teks yang terkunci di bidang dunia.
**Tanda gagal di strip:** semua bagian berhenti tepat di frame yang sama, dan frame-frame sesudahnya beku total.

## 6. Arcs

**Arti.** Pakai lintasan melengkung supaya gerak terasa lebih alami.
**Kenapa terasa hidup.** Lengan, lemparan, dan benda jatuh bergerak dalam busur. Garis lurus diagonal terasa seperti benda digeser di rel.
- **Gerak elemen:** elemen yang terbang masuk dan kata yang dilempar mengikuti busur.
- **Kamera:** pan yang digabung dengan sedikit tilt, atau orbit, memberi busur pada gerak kamera. Pan lurus horizontal cocok untuk truck yang memang disengaja.
- **Visual:** arah busur menuntun mata ke titik fokus berikutnya.
- **Temuan dari latihan (11 Des 2026):** `arc()` di `curves.js` memakai kurva `land` untuk x dan `heavy` untuk y. Kalau beda tingginya besar, hasilnya **siku berbentuk L**: benda ke kanan dulu, baru naik. Itu bukan busur. Untuk lemparan, pakai garis lurus ditambah angkatan parabola `−lift·4p(1−p)`. Contohnya ada di fungsi `lempar()` di halaman latihan. `arc()` tetap cocok untuk jarak pendek dengan beda tinggi kecil.
**Tanda gagal di strip:** jejak posisi membentuk garis lurus atau sudut siku.

## 7. Staging

**Arti.** Arahkan perhatian penonton ke hal yang penting.
**Kenapa terasa hidup.** Satu hal utama per momen. Mata tahu harus melihat ke mana dalam setengah detik. Pendukung dibuat lebih kecil, lebih redup, atau diam.
- **Gerak elemen:** hanya satu elemen yang bergerak besar dalam satu momen. Elemen lain diam atau hanya bernapas (`drift`).
- **Kamera:** kamera yang memilih. Push ke subjek, depth of field (`focusZ`, `focusBlur` di `camera25d`), dan framing ulang termasuk staging.
- **Visual:** lihat `../visual/GUIDE.md`, bagian satu fokus per momen. Kontras skala, warna aksen tunggal, dan ruang kosong adalah alat staging.
**Tanda gagal di strip:** dalam satu still, dua atau lebih elemen sama besar, sama terang, dan sama-sama sedang bergerak.

## 8. Straight ahead & pose to pose

**Arti.** Bangun gerak secara berurutan frame demi frame, atau tentukan posisi kunci lebih dulu.
**Kenapa penting untuk model.** Gerak yang dibangun frame demi frame (simulasi, noise, partikel) terasa organik tetapi melantur, dan bisa keluar frame. Pose to pose terkendali: tentukan pose kunci, lalu isi antaranya dengan kurva. Untuk video yang terikat VO, **pose to pose adalah bawaan**: setiap pose kunci dijangkarkan ke kata VO.
- **Gerak elemen:** tulis pose kunci per blok dulu (posisi, skala, rotasi pada frame jangkar), baru isi dengan `move()`.
- **Kamera:** `cameraAt(keys, frame)` sudah bekerja pose to pose. Satu key adalah satu pose kamera dengan kurvanya sendiri.
- **Straight ahead** dipakai sengaja untuk partikel, asap, tulisan tangan, dan drift latar, yaitu hal yang memang harus organik.
**Tanda gagal di strip:** objek pose-to-pose tidak tiba tepat di pose kuncinya, atau gerak organik keluar frame tanpa disengaja.

## 9. Secondary action

**Arti.** Tambahkan gerak pendukung kecil supaya animasi terasa lebih lengkap.
**Kenapa terasa hidup.** Aksi utama terasa utuh bila ada gerak kecil yang mendukungnya, misalnya kepala yang tertinggal atau tangan yang terangkat. Gerak pendukung tidak boleh merebut fokus.
- **Gerak elemen:** kursor yang mengklik diikuti ripple pada tombol. Angka yang naik diikuti bar kecil. Kartu yang mendarat diikuti bayangan yang memadat.
- **Kamera:** handheld halus atau drift saat hold menjaga frame tetap hidup tanpa menjadi gerak utama. Jaga amplitudonya kecil.
- **Audio:** SFX kecil untuk aksi pendukung, lebih pelan daripada aksi utama (SFX ≤ VO).
**Tanda gagal di strip:** gerak pendukung sama besar dengan gerak utama, atau gerak utama berjalan sendirian tanpa pendukung.

## 10. Slow in & slow out

**Arti.** Beri awal dan akhir yang bertahap pada **transformasi**, bukan hanya pada perpindahan.
**Kenapa terasa hidup.** Ease sering hanya dipasang pada posisi. Skala, rotasi, radius sudut, blur, opacity, dan morf juga butuh awal dan akhir yang bertahap. Rotasi linear dan blur linear terasa murah.
- **Gerak elemen:** blur→tajam pada teks, morf kotak menjadi lingkaran, dan skala kartu memakai kurva yang sama ketatnya dengan posisinya.
- **Kamera:** zoom, rotate, dan orbit kamera memakai kurva juga. Push yang dimulai dan diakhiri mendadak terasa seperti potongan rusak.
- **Visual:** perubahan warna dan grade di dalam satu shot juga diberi ease.
- **Temuan dari uji R20 Tuntunly (11 Des 2026):** zoom besar (1× ke 3,2×) yang diinterpolasi linear pada skala terasa seperti potongan, walau memakai ease. Mata membaca zoom sebagai rasio, jadi 1→2× terasa sama besar dengan 2→4×. Zoom linear menghabiskan hampir seluruh perubahan di awal tween, lalu seperti berhenti. Interpolasikan di ruang log, `skala = k^E(p)`, supaya rasa zoom rata, lalu beri slow in/out di atasnya.
**Tanda gagal di strip:** posisi memakai ease, tetapi skala atau rotasinya berubah dengan langkah rata.

## 11. Exaggeration

**Arti.** Buat gerak penting lebih mudah terlihat.
**Kenapa terasa hidup.** Video kita ditonton di layar ponsel dan sering sekilas. Gerak yang realistis sering terbaca datar. Lebihkan gerak yang membawa makna saja, yaitu kata kunci dan momen klimaks, dengan squash lebih dalam, overshoot lebih tinggi, atau skala lebih besar.
- **Gerak elemen:** kata vonis dan kata kunci mendapat gerak yang paling dilebihkan dalam blok itu. Kata lain tetap normal. Kontras inilah yang membuat kata kunci terbaca.
- **Kamera:** punch-in di kata kunci, atau whip yang lebih keras di pergantian babak.
- **Visual:** ukuran kata kunci beberapa kali lipat ukuran kata lain (scale ladder).
- **Batasnya:** kalau semua gerak dilebihkan, tidak ada yang terasa dilebihkan. Pembesaran tunduk pada staging.
**Tanda gagal di strip:** momen kunci tidak terlihat beda dari momen biasa di strip 8 fps.

## 12. Solid form

**Arti.** Jaga geometri, perspektif, dan hubungan ruang tetap konsisten.
**Kenapa terasa hidup.** Kalau perspektif, bayangan, atau arah cahaya berubah tanpa alasan, objek terasa seperti kertas yang dilipat.
- **Gerak elemen:** satu titik hilang dan satu arah cahaya per adegan. Elemen yang berputar 3D mendapat bayangan yang ikut berubah.
- **Kamera:** parallax harus konsisten dengan kedalaman. Lapis dekat bergerak lebih jauh daripada lapis jauh (`depthFactor`). Teks dunia ikut transform bidangnya (GRK-02).
- **Visual:** satu sistem: satu keluarga hue, satu arah cahaya, satu peran huruf. Ini sejalan dengan banner NEGATIF v2 di referensi.
**Tanda gagal di strip:** bayangan berpindah sisi, lapis jauh bergerak lebih cepat daripada lapis dekat, atau teks bergeser terhadap bidangnya.

## 13. Appeal

**Arti.** Buat setiap animasi enak dilihat dan memuaskan untuk ditonton.
**Kenapa terasa hidup.** Appeal adalah hasil dari 12 prinsip lain ditambah ritme. Gunakan hierarki yang jelas, jeda reaksi yang tidak rata (`react()`, bukan `i × konstanta`), satu aksen, dan bentuk yang jelas. Gerak yang seragam memang benar, tetapi membosankan.
- **Gerak elemen:** stagger tidak rata, satu pahlawan per blok, dan keluar lebih cepat daripada masuk (`exitDur`).
- **Kamera:** gerak kamera punya alasan cerita: masuk ke dalam berarti push-through, mundur berarti pull-back, ganti topik berarti whip.
- **Visual:** ruang kosong adalah struktur. Palet dan huruf mengikuti satu sistem.
**Tanda gagal di strip:** urutan muncul berjeda rata seperti metronom, semua elemen setara, atau tidak ada momen yang terasa sebagai puncak.

---

## Menilai hasil sendiri dengan 13 prinsip

Model tidak bisa merasakan gerak dari kode. Bukti harus dilihat. Buat strip 8 fps di momen kunci, termasuk ±3 frame di sekitar tiap gerak besar, lalu tanyakan:

| Prinsip | Pertanyaan saat menonton strip |
|---|---|
| Timing & spacing | Apakah benda berat butuh lebih lama daripada benda ringan? Apakah jejaknya rapat di ujung? |
| Anticipation | Apakah ada isyarat sebelum gerak besar dan sebelum cut? |
| Ease | Adakah gerak atau overlay yang mulai atau berhenti mendadak? |
| Squash & stretch | Apakah benturan terasa punya massa? |
| Follow through | Apakah semua bagian berhenti di frame yang sama? |
| Arcs | Apakah lintasannya lurus atau siku padahal seharusnya melengkung? |
| Staging | Dalam setiap still, apakah hanya ada satu hal utama? |
| Pose to pose | Apakah tiap pose kunci tiba di kata VO-nya? |
| Secondary action | Apakah gerak pendukung ada dan lebih kecil daripada gerak utama? |
| Slow in/out | Apakah skala, rotasi, dan blur ikut diberi ease? |
| Exaggeration | Apakah kata kunci terlihat beda dari kata biasa? |
| Solid form | Apakah cahaya, perspektif, dan parallax konsisten? |
| Appeal | Apakah ada ritme dan puncak, atau semuanya metronom? |

Pertanyaan ini adalah indera untuk menilai, bukan gerbang lulus/gagal. Jawabannya ditulis di catatan revisi sebagai alasan, misalnya "tambah follow through di kartu 3 karena isinya berhenti bersamaan dengan bingkai".

## Contoh dari proyek nyata: R19 → R20 Tuntunly (11 Des 2026)

Dua blok R19 yang terasa kaku dibaca ulang dengan prinsip di atas. Waktu cue dan audio tidak diubah. Hanya pose dan kurvanya yang berubah.
- **Kertas catatan (30–35 dtk).** R19: tiga punch 0,35 dtk, lalu diam. Kamera menghentak lalu mati, dan tidak peduli baris mana yang sedang ditulis. R20: pose to pose ke baris yang sedang ditulis (§8). Tiap pose tiba di coretan stabilo dan lingkarannya (staging, §7). Segmen bersambung dengan `heavy`/`drift` tanpa hold mati (§3, §10). Ada antisipasi kecil ke kanan sebelum kertas dilempar ke kiri (§2). Profil gerak: frame diam turun dari 26 ke 7 dari 105, dan lonjakan antarframe terbesar turun.
- **Zoom ke "head start" (87,7 dtk).** R19: 1→3,2× dalam 0,3 dtk `power3.out` linear. Hampir seluruh zoom terjadi dalam 2 frame, lalu gerak jatuh ke nol, sehingga terbaca seperti jump cut. R20: zoom di ruang log selama 0,66 dtk, dimulai 0,12 dtk sebelum kata (antisipasi, §2 dan §10). Hasilnya satu tanjakan tanpa lubang.
Pelajarannya: kekakuan sering bukan soal kurangnya gerak, tetapi gerak yang tidak punya tujuan (pose) dan tidak bersambung. Mulai dari pertanyaan "ke mana mata harus pergi di kata ini?", baru pilih kurvanya.

## Latihan

`../../toolkit/gerak/latihan-13-prinsip.html` menampilkan satu prinsip per layar. Panel A memperlihatkan gerak tanpa prinsip itu, panel B dengan prinsip itu. Jejak abu-abu (onion skin, 1/12 dtk) membuat spacing terlihat di still.

1. Dari `toolkit/gerak/`, jalankan `python3 -m http.server 8765`, lalu buka `http://localhost:8765/latihan-13-prinsip.html`. Pakai ←/→ untuk ganti prinsip, spasi untuk jeda, O untuk jejak.
2. Untuk tiap prinsip, tonton A dan B, lalu jelaskan dengan kata sendiri **kenapa** B terasa lebih hidup.
3. Ubah satu angka di B, misalnya bobot di `dur()` atau takaran `wind`, lalu lihat kapan prinsip itu mulai berlebihan. Batas itu adalah rasa, bukan angka tetap.
4. Untuk tangkap frame, pakai `?d=N&t=detik&still=1` atau `window.__seek(d, t)`. Fungsinya deterministik.

Strip render latihan (11 Des 2026) sudah ditonton: semua panel B memperlihatkan prinsipnya, dan panel A memperlihatkan kegagalannya. Temuan siku pada `arc()` berasal dari tontonan itu.
