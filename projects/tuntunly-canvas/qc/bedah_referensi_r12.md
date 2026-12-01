# Bedah Ulang 3 Video Referensi vs `tuntunly_canvas_r11` (R12)

Video pembanding yang dibedah ulang & didengar/dilihat langsung:
1. `faisalintech.mp4` (`35.8s`, `25 fps`, `-14.5 LUFS`, `LRA 2.6 LU`, talk-vs-pause BGM diff `5.3 dB`)
2. `invideo.mp4` (`24.7s`, `30 fps`, `-14.3 LUFS`, `LRA 3.9 LU`, UI `claude.ai` + Invideo Editor)
3. `addxstudio.mp4` (`123.1s`, `30 fps`, `-14.2 LUFS`, `LRA 1.9 LU`, talk-vs-pause BGM diff `3.8 dB`)
4. Rujukan bedahan lama di repo: `claude/motion-graphic/cookbook/_vault/01-camera-and-transitions/63-virtual-camera-desktop-stage.md`

---

## Bagian A · Bedah Audio oleh Gemini Hydrogen (`gemini-4-hydrogen-high`) & Verifikasi Langsung

Sedang menyelesaikan pengukuran window RMS di beberapa segmen jeda referensi untuk melengkapi hasil pendengaran langsung.
Berikut hasil bedah pendengaran langsung dan pengukuran teknis terhadap ketiga audio referensi, render R11, dan opsi BGM tambahan.

---

### 1. Bedah BGM & Ducking di 3 Video Referensi

Ketiga referensi terdengar "penuh dan hidup" bukan karena volumenya dibesarkan membabi buta, melainkan karena **pemilihan spektrum instrumen**, **kontras low-end yang dipertahankan**, dan **selisih BGM terhadap VO yang dijaga ketat (tidak ditenggelamkan)**.

* **[faisalintech_audio.mp3](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/faisalintech_audio.mp3) (35.7s)**
  * **Instrumen & ritme:** Beat elektronik modern dengan kick punchy, rim/snare rapat, hi-hat cepat, warm synth bass, dan chord pluck ringan.
  * **Kehadiran saat VO vs jeda:** Beat dan sub-bass tetap berjalan rapat di belakang VO (low-end during talk `-22.2 dBFS`). Begitu ada celah napas/antar-kalimat 0.2–0.5 detik (mis. menjelang *"It's a workflow"* atau sekitar `12.0s`, `19.0s`, `23.0s`), BGM langsung naik mengisi ruang ke kisaran **-23.5 sampai -25.5 dBFS** (hanya berselisih **~5.3 dB** dari VO), menghasilkan LRA sangat rapat (`2.6 LU`).
* **[invideo_audio.mp3](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/invideo_audio.mp3) (24.6s)**
  * **Instrumen & ritme:** Beat trap/hip-hop-tech minimal yang sangat perkusif—808 sub-bass hangat (`-20.7 dBFS` during talk), hi-hat 16th-note tajam, dan clap/snare kering di atas pad gelap.
  * **Kehadiran saat VO vs jeda:** Tidak memakai vinyl noise sama sekali sehingga noise floor bersih. Saat VO rapat, ducking menahan area mid musik tapi tetap meloloskan ketukan kick dan hi-hat. Di jeda transisi (`~2.5–4s` setelah *"created with Claude"*) dan break menjelang CTA (`19–21.5s`, di mana terdapat drop sesaat ke `-40.1` / `-44.4 dBFS` sebelum sub-impact dan beat penuh masuk untuk *"Comment invideo..."*), dinamikanya sengaja dibuat kontras (`LRA 3.9 LU`).
* **[addxstudio_audio.mp3](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/addxstudio_audio.mp3) (123.0s)**
  * **Instrumen & ritme:** Pop-elektronik corporate yang *bouncy*—bassline plucked aktif, drum kit elektronik stabil, dan marimba/synth pluck ritmis.
  * **Kehadiran saat VO vs jeda:** Paling agresif menjaga energi konstan di durasi panjang (`LRA 1.9 LU`). Selisih BGM di jeda vs talk hanya **3.8 dB** (`-23.8 dBFS`, mis. di sekitar `33.0s` `-24.6 dBFS`). VO tetap jernih karena area vokal (`1.5–4 kHz`) di BGM diberi ruang (EQ/dynamic ducking), sementara bass (`60–200 Hz`, `-20.8 dBFS`) dan transient perkusi (`>6 kHz`) dibiarkan utuh menopang VO.

**Target selisih BGM terhadap VO untuk R12:**
* **Saat VO bicara:** Targetkan BGM di kisaran **-9 sampai -12 dB di bawah VO** (sekitar **-24 sampai -27 LUFS** terhadap VO `-14.9 LUFS`), dengan EQ carve/dynamic ducking **-3 sampai -5 dB hanya di pita 1–4 kHz** agar low-end dan ritme tetap hidup.
* **Saat jeda VO (>0.25s):** Lepas ducking cepat (release `150–250 ms`) sehingga BGM naik ke **-4 sampai -6 dB di bawah VO** (sekitar **-19 sampai -21 dBFS** / minimal `-24 dBFS` seperti *faisalintech* dan *addxstudio*).

---

### 2. Evaluasi `r11_audio.mp3` & Kelayakan `irfan_orchestral_bgm.mp3`

#### Kenapa `r11_audio.mp3` terdengar "tanpa BGM, hanya bising radio + SFX"
1. **Gap BGM terlalu dalam (16.4–17.5 dB di bawah VO):** Dengan `stem_vo -14.9 LUFS` dan `stem_music -31.3 LUFS` (`RMS -32.4 dBFS`), BGM berada jauh di bawah ambang masking saat VO bicara. Di jeda seperti `27.0s` (`-32.3 dBFS` pada 0.5s window) dan `45.0s` (`-31.9 dBFS`), level musik tetap datar dan tidak naik menyambut ruang kosong.
2. **Bed vinyl (`-38.5 dBFS`) terlalu dekat dengan level musik (`-32.4 dBFS`):** Selisihnya hanya **6.1 dB**. Karakter BGM R11 sendiri sangat ambient/lembut tanpa transient kick/hi-hat yang jelas (`low-end p50 -24.7 dBFS`, tertinggal 2.5–4 dB dari referensi), sedangkan energi kresek/desis vinyl menumpuk di area sensitif telinga (`2–8 kHz`). Akibatnya di speaker biasa, desis vinyl yang paling terdengar jelas dan dipersepsikan sebagai "bising radio kecil".
3. **SFX (`-27.0 LUFS`) mengambang tanpa alas ritme:** Karena musiknya hampir tidak terdengar, setiap SFX yang muncul di `-27.0 LUFS` terdengar terisolasi dan kering.

#### Evaluasi [irfan_orchestral_bgm.mp3](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/irfan_orchestral_bgm.mp3) (251.3s)
Dari pendengaran langsung, file ini **bukan instrumental orchestral bersih**, melainkan trek **80s darkwave / synthwave bervokal penuh**:
* `0:00–0:27`: Arpeggio synth bass + drum elektronik retro.
* `0:27–0:44`: Masuk pad choir *"Ooooh"* tebal.
* `0:44–3:30+`: Masuk **vokal utama wanita bernyanyi penuh lirik** (*"I never walk about after dark..."*, chorus *"See you in the dark night..."* / *"la la la"*) dengan reverb besar dan lead synth ramai di `300 Hz–5 kHz`.

**Rekomendasi:** **Jangan pakai atau padukan `irfan_orchestral_bgm.mp3`**. Vokal nyanyiannya akan bertabrakan langsung dengan VO explainer Tuntunly, dan nuansa retro darkwave-nya tidak cocok untuk branding SaaS/creative canvas modern.

**Keputusan terbaik untuk R12 (track Epidemic R11 vs ganti track):**
* **Matikan total `bed vinyl` (`-38.5 dBFS` -> buang)** karena itulah sumber kesan "radio kecil".
* Jika tetap memakai track Epidemic R11: **naikkan stem musik minimal +8 sampai +10 dB** (dari `-31.3` ke sekitar **-22 sampai -24 LUFS** saat talk, dan **-19 sampai -20 LUFS** di jeda), tambah *low-shelf* halus (`+2 s.d. +3 dB` di `70–140 Hz`), serta pakai ducking *multiband/sidechain* khusus area vocal (`1–4 kHz`), bukan *full-band volume drop*.
* Namun secara aransemen, karena track R11 terlalu datar/ambient tanpa ketukan perkusif yang menggerakkan UI, jika masih boleh mengganti atau melapis track Epidemic, pilih **track modern tech/percussive-groove instrumental (105–120 BPM, ada kick/rim/pluck bersih seperti gaya *faisalintech* atau *addxstudio*)** agar sinkron dengan ritme transisi UI.

---

### 3. Bedah SFX Garis Sorot/Underline & UI Transitions

#### Karakter SFX di 3 Referensi
* **Transisi UI & klik (24–25s analog):** Di *invideo* dan *addxstudio*, klik UI terdengar **pendek (<80 ms), crisp, clean, tanpa ekor desis**: seperti *tight tactile mouse click*, *soft glassy pop*, atau *wooden/marimba micro-tap* yang punya inti nada jelas (tidak mendem).
* **Garis sorot / underline & swipe teks (33.6s analog):** Referensi tidak memakai suara gesekan kertas kasar. Yang dipakai adalah kombinasi **soft airy swoosh** (band-passed air movement yang lembut, `cut high-shelf` di atas `7–8 kHz` supaya tidak tajam) atau **silky marker/brush slide pendek (150–250 ms)** yang sering ditemani **micro tonal chime / soft UI swell** bernada hangat untuk menandai kata kunci penting.

#### Masalah Spesifik di [r11_audio.mp3](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/r11_audio.mp3)
* **Detik ~24–25s (`+ Add a note` / sekitar *"It takes you from first note..."*):** Terdengar klik digital yang **terlalu mendem/pelan dan tumpul di low-mid**, langsung tenggelam di atas suara vinyl hiss sehingga terasa tidak responsif saat tombol ditekan.
* **Detik ~33.6s (`plug in the AI you already pay for` / garis oranye):** Terdengar **gesekan papery/brush yang kering, tajam di high-mid (`3–7 kHz`), dan agak abrasive/kasar** (terdengar seperti gesekan amplas/kertas cepat daripada animasi garis digital yang mulus), dan terasa mencuat karena tidak punya ekor musikal maupun BGM di bawahnya.

#### Rekomendasi SFX Spesifik untuk R12
1. **Untuk klik `+ Add a note` (~24–25s):**
   * Ganti dengan **Clean Tactile UI Pop / Soft Mechanical Click** (`durasi 40–70 ms`, body di `800 Hz–2 kHz`, transient tajam bersih tanpa reverb).
   * Level sekitar **-22 sampai -24 LUFS** (cukup menembus di sela VO tanpa kaget), bisa ditambah micro *pitch-up pop* halus (`+2` atau `+3 semitone` untuk konfirmasi aksi tambah/sukses).
2. **Untuk garis oranye `plug in the AI you already pay for` (~33.6s):**
   * Hapus SFX gesekan kertas/marker kasar tersebut.
   * Ganti dengan **Smooth Silk Swoosh + Subtle Tonal Underline Accent** (`durasi 180–280 ms`): lapis *soft filtered whoosh* (fokus `400 Hz–2.5 kHz`, *roll-off* lembut di atas `5–6 kHz` agar tidak pedas di telinga) dengan **harmonic chime / warm marimba shimmer sangat pelan** (`-6 dB` di bawah swoosh) yang menyapu searah panjang garis oranye.
3. **Aturan mixing SFX R12:**
   * Jaga `stem_sfx` di kisaran **-21 sampai -24 LUFS** (terasa menyatu di atas BGM yang sudah naik ke `-22/-24 LUFS`, bukan mengambang di atas ruang kosong). Pastikan semua SFX non-VO di-HPF di `80–100 Hz` (kecuali sub-drop transisi besar) agar tidak membuat mix keruh.


---

## Bagian B · Bedah Visual oleh Gemini Neon (`gemini-4-neon-high`) & Verifikasi Langsung

Berikut hasil bedah visual komparatif antara referensi ([faisalintech_sheet_01.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/faisalintech_sheet_01.jpg), [invideo_sheet_01.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/invideo_sheet_01.jpg), [invideo_ui_seq.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/key_strips/invideo_ui_seq.jpg), [addxstudio_sheet_01.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/addxstudio_sheet_01.jpg), [addxstudio_ui_seq.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/key_strips/addxstudio_ui_seq.jpg), [63-virtual-camera-desktop-stage.md](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/63-virtual-camera-desktop-stage.md)) dan frame bermasalah R11 untuk **Kesalahan #3, #4, #5, dan #6**.

---

### Kesalahan #3 · Transisi `+ Add a note` -> Halaman/Kartu Baru (`f724`, `f764`, `f770`)

**Temuan cacat di R11:**
- Pada [f724.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f724.jpg), layar *empty state* `Start from one sketch` dan kursor di atas `+ Add a note` masih tajam.
- Begitu diklik, [f764.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f764.jpg) melakukan *dolly-zoom* disertai *Gaussian blur* ekstrem sampai seluruh teks dan tombol hancur menjadi gumpalan kabut. Lalu [f770.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f770.jpg) memunculkan kartu `Sketch · F01 Tools Opener` masih dalam keadaan buram pekat (*heavy blur + crossfade*).
- Efeknya memutus orientasi ruang: penonton tidak merasa sebuah kartu baru terbuka di atas kanvas yang sama, melainkan seperti transisi *slide* yang kehilangan fokus lensa.

**Cara referensi memotong/membuka tampilan UI baru tanpa kehilangan orientasi:**
1. **State Swap instan di dalam frame/kanvas yang sama** — Lihat [addxstudio_ui_seq.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/key_strips/addxstudio_ui_seq.jpg) **Baris 3 Kolom 2 -> 3** (klik `Start a project` pada popup -> layar langsung membuka state baru `Open Project`) dan **Baris 4 Kolom 5 -> Baris 5 Kolom 1** (klik `Reports` di sidebar -> isi utama langsung berganti ke `Quarterly Report - Q2 2026` sementara kerangka aplikasi & sidebar tetap diam di posisinya). Tidak ada *dolly blur* atau *white fade*.
2. **Hard cut / crisp punch tanpa kabut blur** — Lihat [invideo_ui_seq.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/key_strips/invideo_ui_seq.jpg) **Baris 3 Kolom 2 -> 3** dan pola `T2`/`T5` di [63-virtual-camera-desktop-stage.md](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/63-virtual-camera-desktop-stage.md): perpindahan sudut/tampilan memakai potongan tajam (*hard cut*) atau respons klik 2–3 frame, sehingga UI tetap terbaca seperti perangkat lunak yang sigap.
3. **Perbaikan spesifik untuk `+ Add a note`:**
   - Pertahankan kanvas *dot-grid* tetap diam dan tajam sebagai jangkar ruang.
   - Beri *press feedback* singkat pada tombol `+ Add a note` (`scale 1 -> 0.96 -> 1` selama 2–3 frame).
   - Hilangkan blok *empty state* secara cepat (`opacity 1 -> 0` + `scale 1 -> 0.97` dalam 4 frame, **nol Gaussian blur**), lalu langsung munculkan kartu `Sketch · F01 Tools Opener` dari titik pusat dengan *spring/land* tajam (`scale 0.92 -> 1.0`, `opacity 0 -> 1` dalam 6–8 frame, `CURVE.land`) — atau langsung **hard cut** di frame tepat setelah klik (*match-on-click*) menuju kartu `F01` yang sudah tajam 100%.

---

### Kesalahan #4 · Garis Bawah Kaku yang Menabrak Descender (`f1015`)

**Temuan cacat di [f1015.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f1015.jpg):**
1. **Bentuk persegi panjang kaku:** Garis kuning-oranye di bawah `Plug in the AI you already pay for` berupa balok horizontal datar (`border-bottom` / `rect` bersudut kaku, ketebalan seragam ~4–5 px), tidak memiliki kualitas goresan organik.
2. **Menabrak descender huruf `g` dan `y`:** Garis diletakkan terlalu dekat dengan *baseline* (celah vertikal hampir 0 px) dan berada satu bidang dengan tinta huruf, sehingga ekor bawah `g` (*Plug*) serta kedua `y` (*you*, *already*) terpotong kasar oleh balok warna.
3. **Salah rentang kata:** Garisnya malah menggarisbawahi `Plug in the AI you already` dan berhenti sebelum `pay for`, sehingga frasa kunci `already pay for` / `you already pay for` terputus tanggung.

**Ciri visual SVG underline / highlight yang halus & bebas tabrakan descender:**
- **Kunci rentang ke target kata saja:** Bungkus khusus frasa target (`already pay for` atau `you already pay for`) dalam `<span style={{ position: "relative", display: "inline-block" }}>` agar panjang SVG otomatis presisi dari huruf pertama sampai huruf terakhir frasa.
- **Geometri kurva SVG organik (bukan kotak datar):**
  - Gunakan `<path>` kurva Bezier kuadratik/kubik tipis dengan lengkungan halus `1.5–2.5 px` (mis. `M 2,6 Q 90,2 180,5`), `fill="none"`, `strokeLinecap="round"`, `strokeLinejoin="round"`, ketebalan `2.5–3.2 px` (atau dua goresan *tapered* ringan).
  - Animasi masuk memakai `strokeDashoffset` (panjang path -> `0`, 10–14 frame, `easeOutCubic`) agar terbaca seperti coretan pena cepat, bukan balok yang melebar dengan `scaleX`.
- **Jarak aman descender (*descender clearance*) — wajib pilih salah satu mekanisme:**
  - *Cara 1 (Clearance bawah):* Tempatkan SVG `6–8 px` di bawah *baseline* (`bottom: -6px` relatif terhadap *inline-block* teks) sehingga ada celah udara bersih `2–3 px` di bawah ekor `y`, `g`, `p`, `q`, `j`.
  - *Cara 2 (Skip-ink / Halo belakang teks):* Jika ingin garis dekat *baseline*, taruh SVG di `z-index: 0`, teks di `z-index: 1`, lalu beri *knockout outline* sewarna kartu (`#FFFFFF`) selebar `2–3 px` (`paint-order: stroke` atau `text-shadow` halus di sisi kiri/kanan huruf) agar huruf descender tetap memutus garis kuning dengan bersih, bukan garis yang memotong huruf.
  - *Alternatif Highlight Stabilo:* Jika memakai blok *highlight*, ubah jadi warna lembut transparan (`rgba(255, 196, 60, 0.28)`), tinggi `~45–50%` *x-height* di bagian bawah kata, `border-radius: 4px`, dan wajib `z-index: -1` di belakang teks.

---

### Kesalahan #5 · Transisi `Copy as prompt` -> Sidebar Claude Harus Pan Horizontal di Satu Kanvas (`f1186`, `f1232`)

**Temuan cacat di R11:**
- Pada [f1186.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f1186.jpg), kursor mengklik `Copy as prompt` di atas kartu `Storyboard · Frame 01` (dengan `Video · Frame 02` di kanannya).
- Pada [f1232.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f1232.jpg), terjadi *zoom-in* brutal yang melebur menjadi **kabut putih (*white blur crossfade*)**: sisa bayangan pill `Frame 01` di kiri atas bercampur kabur dengan teks ungu samar di kiri bawah. Ini membuktikan kanvas storyboard dan sidebar Claude dibangun sebagai dua adegan terpisah, bukan satu panggung desktop.

**Ciri tata letak satu kanvas desktop utuh di referensi:**
- **Bandingkan [invideo_sheet_01.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/invideo_sheet_01.jpg) (Baris 1 Kolom 6 -> Baris 2 Kolom 1–2):**
  - Seluruh jendela aplikasi dirender sebagai **satu bidang desktop utuh**: panel chat AI ada di sisi kiri, kanvas preview di tengah-kanan, timeline di bawah, inspector di kanan.
  - Saat fokus berpindah ke interaksi chat & preview (Baris 2 Kolom 1) lalu ke timeline (Kolom 2), **hanya kamera virtual yang zoom & pan** di atas pohon DOM yang sama. Sisi kiri panel chat tetap bersebelahan secara fisik dengan kanvas `Think Globally / Innovate Locally`.
- **Bandingkan [addxstudio_ui_seq.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/key_strips/addxstudio_ui_seq.jpg) (Baris 4 Kolom 4 -> Kolom 5 -> Baris 5 Kolom 1–2):**
  - `Admin Dashboard` dibangun sebagai satu kanvas utuh dengan sidebar permanen di kiri (`Dashboard`, `Projects`, `Publication Registry`, `Users`, `Reports`). Kamera cukup zoom & pan ke kiri atas untuk klik `Reports`, lalu pan ke tombol `Download PDF` di kanan atas tanpa pernah memakai *white crossfade*.
- **Selaras dengan [faisalintech_sheet_01.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/faisalintech_sheet_01.jpg) (Baris 3 Kolom 4–6 & Baris 4) dan [63-virtual-camera-desktop-stage.md](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/63-virtual-camera-desktop-stage.md) (`T1`):** semua elemen berada di satu *world stage* (`Papan.tsx`), kamera hanya menggeser `x / y / scale`.

**Arsitektur tata letak yang benar untuk R11:**
1. Bangun **satu panggung workspace utuh** sejak awal babak ini:
   - **Zona Kiri (`x: 0` s.d. `~34%` lebar panggung):** Sidebar Chat Claude sudah ter-mount sejak awal dengan garis pemisah vertikal tipis (`1px solid #E6E3DB`).
   - **Zona Kanan (`x: 34%` s.d. `100%` lebar panggung):** Kanvas *dot-grid* berisi `Storyboard · Frame 01` + penghubung ungu ke `Video · Frame 02`.
2. **Saat klik `Copy as prompt`:** Kamera sedang *punch-in* (`scale ~1.35–1.5×`) terpusat pada `Frame 01` (sidebar kiri berada tepat di luar tepi kiri layar, atau mengintip ~4–6% di sisi kiri untuk memberi sinyal spasial).
3. **Setelah klik:** Tombol berubah instan ke `✓ Copied` (2–3 frame), lalu kamera cukup melakukan **pan horizontal ke kiri** (geser `x` positif, opsional *pull-out* halus `1.45× -> 1.2×`, durasi `14–18 frame`, `CURVE.heavy`, *directional motion blur* tipis atau tanpa blur kabut).
4. **Kunci kontinuitas:** Saat berhenti di sidebar Claude, **tepi kiri kartu `Storyboard · Frame 01` di kanvas kanan HARUS tetap terlihat mengisi ~30–35% sisi kanan layar** — bukan latar abu-abu kosong mati seperti kanan [f1265.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f1265.jpg). Ketika Claude selesai mengedit, kamera tinggal **pan balik ke kanan** ke kartu yang sama.

---

### Kesalahan #6 · Chat Ilustrasi Palsu & Badge Marketing (`f1265`, `f1315`) + Cetak Biru UI Claude Autentik

**Kesalahan visual & UI pada [f1265.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f1265.jpg) dan [f1315.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/audit_r11/frames_r11/f1315.jpg) dibanding UI Claude asli di [invideo_sheet_01.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/invideo_sheet_01.jpg) & [invideo_ui_seq.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/key_strips/invideo_ui_seq.jpg):**

1. **Pil iklan ditanam paksa ke dalam jendela chat:**
   - Dua kapsul berborder hijau (`✓ Your Claude plan · no extra AI subscription` dan `✓ 0% token markup · you pay your provider`, yang di `f1315.jpg` bahkan terpotong tepi atas frame) langsung menghancurkan kredibilitas demo. UI Claude asli (lihat `invideo_sheet_01.jpg` Baris 1 Kolom 3–4) tidak pernah menaruh *sales badge* di atas utas percakapan.
2. **Bubble user dan respon Claude berbentuk kartu wireframe palsu:**
   - Di R11, pesan user dibungkus kartu putih berborder dengan header kapital ungu `YOU · PASTED FROM COPY AS PROMPT`, sementara respon Claude dibungkus kotak kartu putih besar berbayangan dengan pil `MCP WRITE` dan 4 kotak radio-button abu-abu raksasa (`BUILT-IN DESIGN RULES`: *One type family*, *Brand palette only*, dll.). Itu terbaca seperti *infographic slide*, bukan chat AI.
   - Di **Claude asli** (`invideo_sheet_01.jpg` Baris 1 Kolom 3–4):
     - Respon Claude **tidak memakai kartu berborder** — teks duduk langsung di atas latar krem-hangat (`#FAF9F5`).
     - Langkah kerja / *tool call* tampil datar, ringkas, dan padat informasi (seperti blok `Build workflow` -> `Review the reference` + sub-baris abu-abu kecil `1920 × 1080 · 30 fps`, lalu kartu artifact/preview mungil di bawahnya).
3. **Hilangnya jangkar visual paling ikonik: Composer Claude:**
   - Di `f1265`/`f1315`, kotak input chat tidak ada sama sekali, sehingga aksi `Copy as prompt` -> *paste* terasa putus dan tidak terjadi.
   - Bandingkan dengan [invideo_ui_seq.jpg](file:///Users/igedeirfankusumaputra/.gemini/antigravity/brain/7f6881fa-498f-45ce-96c6-8896dff83124/scratch/ref_dissect/key_strips/invideo_ui_seq.jpg) **Baris 2 Kolom 4 & Baris 3 Kolom 1–4**: kotak composer putih bersudut bulat (`16–20px`), bayangan sangat halus, ikon `+` tipis di kiri bawah, selector model (`Sonnet` / `Opus`) + ikon mikrofon di kanan bawah, serta **tombol kirim kotak-rounded warna terracotta khas Claude (`#C16248` / `#C96442`) dengan panah putih `↑`**. Satu elemen ini saja langsung memberi sinyal "ini benar-benar Claude" dalam 0,2 detik.
4. **Skala font terlalu raksasa & sisi kanan kosong mati:**
   - Elemen di `f1265`/`f1315` diperbesar paksa seperti UI ponsel yang ditarik ke desktop, sementara separuh kanan layar hanya menampilkan sudut kotak krem kosong tanpa isi. Di `invideo_sheet_01.jpg` (Baris 1 Kolom 3–4 & Baris 2 Kolom 1), sisi kanan selalu menampilkan **kanvas kerja langsung** yang bereaksi terhadap chat di kiri.

---

#### Cetak Biru Visual Autentik: Alur `Copy as prompt` -> Paste ke Composer -> Tool Call & Balasan -> Frame 01 Teredit

1. **Panggung Tetap (Satu Workspace Split 35% : 65%):**
   - **Kiri (Claude Sidebar, latar `#FAF9F5`):** Header super tipis berisi nama thread + indikator koneksi MCP halus (`● tuntunly MCP`, 11–12 px, abu-abu tenang — **tanpa banner marketing**). Pesan *"Your Claude plan / 0% token markup"* dipindah keluar UI (ke VO, kartu judul terpisah, atau *callout* di beat sebelum/sesudah demo).
   - **Kanan (Kanvas Storyboard Dot-Grid):** Kartu `Storyboard · Frame 01` + jalur koneksi ungu ke `Video · Frame 02` tetap hidup di kanvas.

2. **Tahap 1 — Anotasi Perbaikan UI & Klik `Copy as prompt` (Kamera di kanan, `scale ~1.35×`):**
   - Di atas `Storyboard · Frame 01`, tampilkan pin/komentar anotasi konkret pada elemen yang mau diperbaiki (mis. pin kecil di area tipografi/doodle: *"Tighten word spacing, align doodles to edges, lead eye into 'idea'"*).
   - Kursor klik `Copy as prompt` -> tombol berubah tajam menjadi `✓ Copied` (tanpa blur).

3. **Tahap 2 — Pan Horizontal ke Kiri & Paste ke Composer Claude (`14–16 frame`, `CURVE.heavy`):**
   - Kamera pan ke kiri (sisi kiri kartu `Frame 01` tetap tampak di 30–35% kanan layar) dan sedikit mendekat ke **Composer Claude** di bagian bawah sidebar:
     - Kotak putih `#FFFFFF`, `border: 1px solid #E4E1D8`, `border-radius: 16px`, shadow lembut.
     - Baris kontrol bawah: kiri `+` + chip konektor kecil `tuntunly`; kanan label model `Claude Sonnet` + **tombol kirim terracotta `#C16248` berpanah `↑`**.
   - Kursor klik di dalam composer -> *paste* (`⌘V`) memunculkan prompt hasil salinan secara instan (2–3 baris ringkas + tag referensi `@Frame 01`) -> kursor menekan tombol `↑` (`scale 0.94`, 2 frame).

4. **Tahap 3 — User Bubble + MCP Tool Call + Balasan Ringkas Claude:**
   - Teks prompt naik menjadi **user bubble khas Claude** (latar `#EFECE4`, sudut `14px`, tanpa border tebal, tanpa label `YOU · PASTED...`).
   - Di bawahnya muncul ikon *sparkle* terracotta Claude diikuti **blok MCP Tool Call yang otentik** (gaya *collapsible step* seperti `invideo_sheet_01.jpg` Baris 1 Kolom 3–4):
     - Header ringkas: ikon terminal/MCP kecil + `tuntunly · update_frame` + pill monospace abu-abu `Frame 01` + indikator *running* -> berubah `✓` hijau halus.
     - 2–3 baris sub-detail kecil redup di bawah garis vertikal tipis (contoh: `Read 2 UI annotations on Frame 01` -> `Update typography spacing & edge doodles` -> `Write Frame 01 layout`).
   - Tepat di bawah blok tool call, **balasan teks singkat natural dari Claude** langsung di latar `#FAF9F5` (tanpa kotak kartu): *"Updated Frame 01 — tightened spacing and anchored the edge doodles around 'idea'."*

5. **Tahap 4 — Efek Live di Kanvas & Pan Balik ke Kanan:**
   - Tepat saat *tool call* bercentang `✓`, pinggiran kartu `Storyboard · Frame 01` yang mengintip di sisi kanan layar langsung memancarkan *border pulse* / transisi *update* halus sehingga penonton melihat hasil kerjanya secara *real-time*.
   - Kamera **pan horizontal kembali ke kanan** (dan *pull-out* sedikit) menampilkan **`Storyboard · Frame 01` versi teredit** secara penuh dan tajam — membuktikan alur *anotasi -> Claude MCP -> kanvas teredit* dalam satu dunia desktop yang utuh.


---

## Bagian C · Ringkasan Keputusan Teknis R12 dari Bedah Referensi
1. **Kesalahan #1 (BGM):** Buang total `bed` vinyl crackle (`-38.5 LUFS`) penyebab kesan "radio kecil"; naikkan BGM instrumental penuh mid-presence (bukan `ep-radar-focus` yang `83%` energinya `< 150 Hz`) ke kisaran `-22.5..-24.5 LUFS` (`-7.5..-9.5 dB` rel VO `-14.9 LUFS`), EQ cukup satu notch lembut di pita vokal `2.4 kHz`, duck `-3.5 dB` (ramp `>= 250 ms`), tanpa Pass-1 pocket `-10 dB`, serta `stem_sfx` dijaga `>= 3 LU` di bawah `stem_music`. Opsi `irfan_orchestral_bgm.mp3` ditolak berdasarkan pendengaran langsung karena berisi vokal nyanyian penuh 80s darkwave.
2. **Kesalahan #3 (`Add a note`):** Ganti dolly-zoom + Gaussian blur (`seamT` / `seamInBlur`) menjadi press feedback singkat + switch halaman langsung tanpa fade/blur (`0 frame crossfade`).
3. **Kesalahan #4 (Garis oranye `"you already pay for"`):** Ganti `<div>` kaku dengan `<svg>` kurva highlighter organik (`strokeDashoffset`, clearance aman di bawah descender `'y'`) tepat di bawah `"you already pay for"`, dipasangkan satu file SFX bersih `projects/jadisatu-60s/remotion/sfx-el/v17_glide_2.mp3` (sesuai `audio.md:297`).
4. **Kesalahan #5 & #6 (`Copy as a prompt` & Chat Claude):** Satukan panel Claude kiri & papan node kanan dalam satu `<SpatialAnchorCamera>` sejak frame 0; pan horizontal mulus ke kiri setelah klik `Copy as prompt` tanpa zoom-blur/crossfade; hapus chip harga dari dalam chat (`No extra AI subscription / No token markup` dipindah ke elemen Tuntunly di luar chat), dan bangun chat sesuai UI `claude.ai` asli (composer `+`, `Sonnet`, tombol `↑` terracotta, user bubble polos berisi instruksi perbaikan UI yang ditandai user, MCP tool call + balasan ringkas + update live Frame 01).
