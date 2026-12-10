# Kamera: panduan editor

Kamera adalah mata penonton. Setiap gerak menjawab satu pertanyaan: **ke mana penonton harus melihat sekarang, dan
seberapa kuat?** Dokumen ini dimulai dari keputusan editor (kapan dan kenapa kamera bergerak), baru kemudian cara
memakai rig. Angka gerak ada di `spec/kamera-preset.json`, bukan di sini.

## 1. Kapan kamera bergerak

| Alasan | Tanda di naskah/VO | Gerak yang cocok |
|---|---|---|
| **Menunjuk** | kata kunci, angka, nama fitur | C01 zoom mikro di kata itu; C09 punch untuk "kamu" |
| **Membangun tegangan** | kalimat menanjak, jeda sebelum jawaban | C02 push-in pelan 1-2 dtk |
| **Masuk ke dalam** | "lihat di sini", membuka UI/kartu | C03 push-through layar, C05 zoom-through objek |
| **Memberi konteks** | detail lalu gambaran besar | C06 reveal-out |
| **Ganti topik / energi naik** | "tapi", "nah", ketukan musik | C07 whip-pan, C04 jahitan kecepatan puncak |
| **Mengurutkan** | daftar 4 butir atau lebih | C08 truk lateral mengikuti butir |
| **Mendarat** | adegan baru mulai | C10 jatuh mengendap |
| **Ruang dan kedalaman** | memperkenalkan objek/UI sebagai benda | L01 orbit, L02 rack focus, L03 rack zoom |
| **Bernapas** | tahan yang memang disengaja (penonton membaca) | C19 drift napas |

Aturan praktis:

- **Gerak tegas atau tidak sama sekali.** Shot yang lebih dari 2 dtk butuh gerak yang disengaja. Titik awalnya push
  ±10 %, pan ±½ frame, atau zoom ±2x (V1 kamera-gerak B10, dikutip di `scripts/gerbang/frame_statis.py`), disesuaikan
  dengan referensi dan isi shot. Gerak 2-3 % yang tidak punya alasan terbaca sebagai goyang, bukan arahan.
- **Satu pertanyaan, satu gerak.** Dua gerak boleh bertumpuk hanya bila menjawab hal yang sama: orbit sambil dolly
  pelan ke subjek, atau rack focus saat orbit memindahkan perhatian. Rig menolak dua gerak yang memakai saluran yang
  sama di waktu yang sama.
- **Yang dibaca diam, kamera yang bergerak.** Teks dan UI yang sedang dibaca tetap di tempat dalam dunianya. Hidupnya
  datang dari kamera (parallax), bukan dari teks yang ikut melayang.
- **Yang bergerak adalah kamera, bukan permukaannya.** Saat kamera bergeser, turun, lalu zoom ke satu bagian UI (mis. dari
  UI utuh turun fokus ke timeline), bidang UI tetap datar dengan perspektif yang sama seperti di awal: gerakkan kamera
  dengan truck/pedestal (`x`, `y`) dan dolly/zoom saja. Begitu bidangnya dimiringkan (rotasi X/Y lapis) atau lapisannya
  diangkat ke `z` berbeda, penonton membaca layarnya yang berputar, bukan kameranya yang berjalan. Kemiringan dan
  perspektif kuat dipakai hanya bila cerita memang butuh kamera berputar (L01 orbit, sudut rendah yang disengaja dan
  dipertahankan), dan keadaannya sama dengan sebelum dan sesudahnya: bidang yang miring sejak awal tetap miring dengan
  sudut yang sama, tidak berubah sudut di tengah gerak "turun". Contoh gagal: pembuka R15 Tuntunly 3,84-5,6 dtk,
  timeline CapCut dimiringkan dengan trek terangkat; yang diminta cukup kamera geser + zoom, UI tetap datar.
- **Jeda baca boleh, kamera tetap hidup.** Di antara dua gerak, penonton sering butuh setengah detik untuk membaca
  panel yang baru didatangi. Jeda itu sah; yang patah adalah kamera yang MATI: gerak besar berhenti mendadak, bingkai
  beku total (hanya kursor kecil bergerak), lalu gerak berikutnya mulai dari nol. Penonton membacanya sebagai render
  tersendat, bukan napas. Editor menjaga jeda tetap hidup dengan dua cara: ease-out gerak pertama mendarat ke drift
  kecil (1-3 %, C19), bukan ke nol, dan drift itu berlanjut sampai gerak berikutnya mengambil alih dengan ease-in yang
  menyambung; atau dua gerak dijadikan satu kurva yang melambat di panel lalu jalan lagi (zoom out → pan ke panel →
  push in ke timeline sebagai satu napas). Contoh gagal: pembuka R15 Tuntunly, kamera berhenti total 1,42-1,79 dtk
  (beda frame < 1 level luma) di antara zoom out dan pan, lalu lagi 2,21-2,46 dtk. Bagian "jeda mati" di laporan
  `scripts/gerbang/frame_statis.py` menunjukkan rentang seperti itu dari MP4 (indera); bila beku itu memang beat, tulis
  di peta beat `tahan` beralasan.
- **Kamera bergerak searah aksi, bukan pengganti transisi.** Kamera virtual di satu panggung UI membuat setiap
  sambungan mudah menjadi "kamera pindah ke panel berikut"; hasilnya rapi per sambungan tetapi monoton sebagai deret
  (R16 Tuntunly: 23 dari 38 transisi adalah geser kamera). Kamera mengikuti dan menegaskan aksi isi (kartu dilempar ke
  kanan, kamera ikut ke kanan); sambungan antar-adegan tetap dipilih dari makna kalimat (`visual-motion.md` §1b,
  `buku-editor.md` §6). Menggeser bidang yang sudah selesai dibangun juga bukan aksi: bingkai perlu sesuatu yang
  sedang terjadi di dalamnya (`buku-editor.md` §5 "Nyawa, kedalaman, dan motif penjahit").
- **Tahan perlu alasan.** Frame yang sama lebih dari 2 dtk tanpa alasan di `tahan` peta beat
  (`references/peta-beat.md`) adalah titik bosan. `scripts/gerbang/frame_statis.py` mengukurnya dari MP4 dan memberi
  saran gerak per rentang.
- **Ukuran di HP menentukan zoom.** Kalau UI terlalu kecil di layar HP (`scripts/gerbang/keterbacaan_hp.py`), jawaban
  pertama biasanya kamera: push-in ke bagian yang sedang dibicarakan supaya UI ikut membesar.

## 2. Cara berpikir seperti kamera After Effects

Rig ini meniru kamera 3D After Effects supaya editor yang terbiasa AE bisa langsung berpikir dengan istilah yang sama.

- **Kamera dua simpul.** Kamera punya posisi dan *Point of Interest* (POI). Kamera selalu memandang POI (auto-orient).
  Orbit memutar kamera *mengelilingi* POI, jadi subjek tetap di tengah sementara depan dan latar bergeser berlawanan
  arah: inilah yang membuat layar terasa sebagai ruang, bukan satu lapis datar.
- **Gerak dasar** (saluran di spec):

  | Saluran | Arti |
  |---|---|
  | `rotY`, `rotX` | orbit kiri-kanan, atas-bawah (derajat) |
  | `zoom` | dolly maju-mundur (kali, 1 = jarak dasar) |
  | `x`, `y` | truck dan pedestal (kamera dan POI bergeser bersama) |
  | `pan`, `tilt` | kamera tetap di tempat, arah pandang berputar (POI bergerak) |
  | `roll` | memutar horizon |
- **Lensa.** `lensa` dalam mm dengan film 36 mm horizontal (bawaan AE). Sudut pandang AoV = 2·atan(18/lensa); 50 mm
  memberi 39,6°. Perspektif CSS = zoom px = lebar/2 / tan(AoV/2) (2666,7 px untuk 50 mm di 1920 px). Lensa lebar
  (15-24 mm) melebih-lebihkan kedalaman dan cocok untuk orbit dramatis. Lensa panjang (80-135 mm) memipihkan lapis dan
  cocok untuk detail tenang. Preset: 15, 20, 24, 35, 50, 80, 135 mm.
- **Rack zoom (L03)** mengubah lensa tanpa memindah kamera, sehingga ukuran subjek berubah tetapi parallax tidak.
  Dipasangkan dengan dolly berlawanan, hasilnya efek vertigo.
- **Depth of field.** `fokus` adalah jarak bidang tajam (px dari kamera), `bukaan` adalah Aperture (px; F-stop = zoom /
  bukaan), dan `blur` adalah Blur Level (%). Kaburnya lapis sebanding dengan |jarak − fokus| / jarak, dan dibatasi
  `rig.dof.blur_maks_px` (asumsi 20 px, lihat spec). **Rack focus (L02)** memindahkan perhatian antar lapis tanpa
  memotong. Contohnya teks dunia, lalu subjek, lalu latar.
- **Lapis 3D.** Setiap lapis punya `z` (koordinat AE: + = menjauh), posisi, rotasi X/Y/Z, skala, dan anchor point.
  `kompensasi` membuat lapis jauh/dekat tampil 100 % di kamera bawaan (mudah disusun, parallax tetap benar). `penuh`
  dipakai untuk latar penutup frame, ditambah overscan supaya tepi tidak terlihat saat orbit.

## 2b. Lensa fisheye sebagai identitas (sapuan cepat di atas UI)

Contoh lengkap logika efek (`buku-editor.md` §0: apa yang terjadi → fungsi → kenapa cocok → mekanisme):
- **Apa yang terjadi.** Di kiblat editorial (siirfannih Dgq7) fisheye muncul hanya saat kamera menyapu UI kalender
  dengan cepat: tepi UI melengkung (barrel), pusat tetap tajam dan besar, teks di tepi kabur searah gerak; saat kamera
  berhenti, lengkungnya hilang.
- **Fungsi.** Bidang UI yang datar terasa seperti ruang fisik yang dilihat lewat lensa, rasa cepat dan waktu berlalu
  bertambah, dan mata ditarik ke kartu di tengah.
- **Kenapa cocok.** Footage kiblat itu sendiri wide/action-cam (meja makan, bajaj), jadi lensa digital yang sama
  menyatukan dunia UI dan dunia nyata. Di proyek lain, tanyakan lagi: footage studio berlensa normal tidak membawa alasan
  yang sama. Bila cocok, pakai sebagai identitas: setiap sapuan cepat di UI memakai lensa yang sama, bukan efek sekali;
  tidak dipakai di a-roll.
- **Mekanisme** (di bawah).

Mekanisme (HyperFrames):
- UI tetap datar (§1); distorsi diterapkan pada KELUARAN kamera, yaitu pembungkus `.mg-kamera` adegan UI, bukan pada
  lapis satu per satu. Lapis yang dilengkungkan sendiri-sendiri tidak sejajar lagi dan terbaca sebagai layar rusak.
- Filter SVG `feDisplacementMap` dengan peta perpindahan radial (merah = x, hijau = y, 128 = diam, simpangan naik
  dengan kuadrat jarak dari pusat; proyek Tuntunly menyimpannya sebagai `hf/assets/fisheye_map.png`), dipasang
  `filter: url(#lensa)` di pembungkus.
- Kekuatan (`scale` filter) mengikuti kecepatan kamera, bukan ditween sendiri: di tween proksi kamera hitung
  kecepatan dari `kam.jalur.keadaan(t)` dan `keadaan(t - 1/fps)`, petakan ke 0 saat diam sampai maksimum di puncak
  sapuan. Dengan begitu lengkung naik-turun bersama gerak dan hilang saat kamera mendarat. Tambahkan motion blur arah
  gerak pada fase yang sama.
- Footage `<video>` tidak diberi filter CSS (lihat "Footage dan filter CSS" di bawah); karena itu lensa ini untuk
  adegan UI. Periksa di render (strip 10 fps di sapuan), bukan di pratinjau.

Footage dan filter CSS: `<video>` dan pembungkus langsungnya tidak diberi `filter`/`backdrop-filter` CSS.
- Asal: aturan masuk di commit ed27d882 (10 Des 2026, v3 indera) sebagai "kontrak HyperFrames: tanpa CSS filter pada
  footage", dengan rujukan "kontrak §3 butir 4" yang rusak: `kontrak-wajib.md` §3 membahas revisi dan sesi, dan riwayat
  git berkas itu tidak pernah memuat aturan filter. Alasan aslinya tidak tertulis di repo. Alasan di bawah adalah
  rekonstruksi, BELUM DIVERIFIKASI terhadap dokumentasi HyperFrames.
- Warna footage diputuskan di satu tempat: pre-grade FFmpeg (`build-engines.md` §1) atau shader runtime Three.js
  (`build-engines.md` §4). Filter CSS (`brightness`, `contrast`, `saturate`) meng-grade ulang di browser tanpa jejak di
  pipeline warna, sehingga dua adegan dari footage yang sama bisa berbeda warna tanpa ada yang memutuskannya.
- Tepi: `blur()` pada video atau pembungkusnya tidak punya piksel di luar bingkai, jadi tepi frame ikut memudar ke gelap
  atau transparan.
- Biaya render (dugaan): filter pada video layar penuh dihitung ulang tiap frame oleh Chrome headless; render melambat
  dan hasilnya bisa berbeda dari pratinjau.
- Kapan boleh: blur DOF lewat rig kamera (`data-dof="paksa"` pada lapis berisi video), dipilih sadar dan diperiksa di
  render. Laporan sumber: `adaptor/hyperframes/lint/g11_lapisan_duplikat.py` mencetak `FILTER-FOOTAGE` (tidak memblokir).

## 3. Memakai rig

Satu rig untuk HyperFrames dan Remotion. Keduanya membaca spec yang sama (`spec/kamera-preset.json`, `spec/kurva.json`,
skema `spec/schema/kamera.schema.json`) dan matematika yang sama (`adaptor/inti/kamera_inti.js`). Gerak bernama sama
menghasilkan gambar yang sama di kedua engine.

**HyperFrames** (`adaptor/hyperframes/kamera.js`, contoh lengkap `adaptor/hyperframes/contoh-kamera.html`):

1. Salin pustaka ke proyek: `adaptor/hyperframes/pasang.sh <proyek>`. Skrip ini memeriksa `spec.gen.js` masih sama
   dengan `spec/*.json` (`bundel_spec.py --cek`, tidak menulis repo skill), lalu menyalin `lib/mg/*` (HyperFrames tidak
   boleh mengambil berkas saat render). Bundel basi -> keluar 1; bundel ulang hanya oleh pemelihara skill (`--bundel`).
2. Markup: `.mg-kamera > .mg-dunia > .mg-lapis[data-z]`. Atribut lapis: `data-z`, `data-x`, `data-y`, `data-rx`,
   `data-ry`, `data-rz`, `data-skala`, `data-jangkar`, `data-kompensasi`, `data-penuh`, `data-dof="mati"`.
3. Skrip:
   ```js
   const kam = MGKamera.rig("#kam", { lensa: 35, awal: { rotY: -18, bukaan: 45 } });
   kam.kunci([{ t: 0, fokus: kam.kedalaman("#l-teks", 0) }])
      .gerak("L01", 0.2, { durasi: 5.6, param: { sudut: 36 } })
      .gerak("L02", 1.6, { durasi: 1.2, param: { fokus: kam.kedalaman("#l-subjek", 2.8) } });
   kam.pasang(tl, DURASI);
   ```
   `pasang` memasang satu tween proksi sepanjang komposisi. Keadaan kamera adalah fungsi murni waktu, jadi seek acak
   tetap deterministik. Jangan men-tween dunia atau lapis dengan GSAP lain; animasikan anak di dalam lapis.
4. Lapis berisi `<video>` tidak diberi blur DOF (tanpa CSS filter pada footage, alasan di §2b "Footage dan filter CSS")
   kecuali `data-dof="paksa"`.

**Remotion** (`adaptor/remotion/Kamera.tsx`): `<Kamera lensa={35} awal={...} gerak={[{ kode: "L01", mulai: 0.2, ... }]}>`
berisi `<Lapis z={...} kompensasi>`. Propertinya sama dengan atribut HyperFrames.

**Suara mengikuti kamera.** `adaptor/hyperframes/events_export.js` (atau `jalurKamera(...).events(fps)` di Remotion)
mengekspor setiap gerak sebagai event netral dengan frame kecepatan puncak (`v_max_frame`). Whoosh dan hit ditaruh di
frame itu, bukan di awal gerak. Orbit, drift, dan rack focus berkelas `kamera.drift` (tidak wajib berbunyi). Push
berkelas `kamera.push_halus`.

## 4. Memeriksa hasil

Kamera dinilai dari video, bukan dari kode:

- Tonton render-nya, lalu buat strip 10 fps untuk melihat parallax dan rack focus frame demi frame.
- `scripts/gerbang/frame_statis.py <mp4>`: rentang frame yang sama lebih dari 2 dtk, plus saran gerak per rentang; bagian
  "jeda mati" di laporan yang sama menunjukkan kamera yang berhenti total 0,15-1 dtk di antara dua gerak.
- `scripts/gerbang/keterbacaan_hp.py <mp4>`: ukuran teks di skala HP. Push-in sering menjadi jawabannya.
- Angka alat ukur dilampirkan ke penyerahan. Yang memutuskan tetap editor yang sudah menonton dan mendengar
  (`scripts/gerbang/serah_gate.py`).

`toolkit/kamera/` adalah rig 2,5D lama yang dibekukan untuk kompatibilitas (lihat README-nya). Pekerjaan baru memakai
rig di `adaptor/`.
