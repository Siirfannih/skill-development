# Peta beat: kapan UI dibuat, kapan bergerak, kapan diam, kapan musik naik atau turun

Satu `peta_beat.json` per video (templat `templates/peta_beat.json`) melayani visual dan musik. Ditulis dari transkrip **sebelum** storyboard, disetujui bersama storyboard, dan diperiksa gerbang final (`compose.py --gerbang`, cek 4a–4d). Halaman ini metode, bukan menu: angka di contoh adalah contoh kerja dari satu proyek, bukan target. Gerbang hanya memeriksa bahwa peta ditepati dalam toleransi yang ditulis; ia tidak menilai pilihan bentuk, kurva, atau lagu.

## 1. Beat dari transkrip
Baca transkrip per kalimat. Beat baru dimulai saat isi berpindah: topik baru, aksi baru, angka/nama baru, perubahan nada (masalah → solusi, cerita → ajakan). Tiap beat = `{t, sebab}`; `sebab` = kata atau aksi persis di VO ("kata 'Finder'", "klik Run"). Tanpa sebab di VO, bukan beat.

## 2. Bentuk per beat: tanyakan apa yang dikatakan
- **Aksi di produk** (buka, klik, ketik, hasil muncul)? → UI asli layar penuh dengan state yang hidup: kursor yang mengklik, isi nyata yang berubah. Aset dari `assets/ui/` (`direction.md` §Arah butir 12).
- **Navigasi atau struktur** (bagian ke-2, langkahnya tiga, berikutnya)? → chapter card, progress pill, roadmap kartu: penunjuk posisi, bukan isi.
- **Opini atau cerita** (saya pikir, dulu saya, intinya)? → talking-head bersih. Overlay hanya lower-third kecil; tidak ada kartu besar di atas wajah. Bila harus menunjuk sesuatu, split-screen.
- Tidak jelas masuk yang mana → tanyakan "kalau visual ini dihapus, apakah penonton kehilangan informasi?" Tidak = biarkan wajah.

## 3. Narasi kurang lengkap → visual melengkapi
Bila VO menyebut sesuatu tanpa rinciannya ("hasilnya jauh lebih cepat", "datanya rapi"), visual menunjukkan rinciannya: angka, layar, berkas, hasil yang sebenarnya dari produk atau data proyek. "Nyata" = bermakna bagi penonton: tulis rincian dalam bahasa penonton (nama fitur, contoh isi), bukan identitas internal produksi. Nama file kerja, hash, path, kode shot, catatan spek, dan perintah render tidak pernah tampil di layar (gerbang sanitizer W1a, `scripts/gate/dosa.py`). Placeholder (kotak kosong, lorem, ikon generik, jendela tanpa isi) tidak pernah menggantikan rincian; gerbang cek 6 menolak kotak yang kosong.

## 4. Gerak = perpindahan fokus
Untuk tiap elemen tanyakan: **kapan mata harus pindah ke sini, dan kenapa?** Jawabannya baris `visual.fokus`:
- `masuk` / `bergerak` di beat yang menyebutnya (kata atau aksi), bukan sebelumnya;
- `diam` / `tahan` selama elemen itu sedang dibaca: teks yang dibaca tidak bergoyang, melayang, atau berdenyut; kamera tetap mendorong/menggeser ke bagian yang dibaca (`kamera-gerak.md` §Living frame);
- baris yang tidak aktif diredupkan, yang aktif disorot (highlight per baris mengikuti ucapan);
- `keluar` saat beat-nya selesai, bukan dibiarkan menumpuk.
Gerak yang tidak punya baris sebab di peta = slop, sekecil apa pun (ikon berdenyut, latar melayang). Ikon yang tidak disebut tidak bergerak; ikon yang disebut bergerak tepat di kata itu.

## 5. Transisi dari jenis beat
Variasi datang dari perpindahan jenis beat, bukan dari satu kurva untuk semua: wajah → UI (aksi dimulai) beda dengan UI → UI (langkah berikutnya), beda lagi dengan bagian → bagian (chapter card). Tulis jenis perpindahannya di `beat[].niat`, lalu pilih transisi yang mengatakan hal itu (kartu cookbook = katalog, bukan resep).

## 6. Musik dari peta yang sama
Niat emosi tiap beat menentukan cue musik: naik, turun, tahan, atau diam (metode underscoring `audio.md` §14.2). Hit point musik = `beat[].t` yang paling penting, bukan semua beat.

## 7. Menentukan angka di peta (ditulis sesi, dengan dasar)
- `musik.kejernihan_min_db`: ukur VO proyek (`python3 scripts/lego/peta_beat.py ukur-vo stem_vo.wav`). Selisih p10 terhadap median = seberapa dalam suku kata pelan turun. Titik awal batas = besar selisih itu: saat suku kata paling pelan, musik masih sejauh rentang dinamika VO di bawahnya. Naikkan untuk VO pelan atau tontonan HP; turunkan hanya dengan alasan tertulis. Kiblat boleh diukur sebagai pembanding (`--stem-musik`), tapi stem demucs membawa sisa suara ke stem musik sehingga angkanya lebih rendah dari mix aslinya. Tulis ukurannya di `kejernihan_dasar`. Contoh kerja Zeel: VO p10 −7,3 dB → batas 7,3; mix terukur 9,8 → lulus.
- `musik.toleransi_dtk` / `toleransi_db`: seberapa dekat peristiwa musik (batas bagian, drop-out, swell; `scripts/audio/music_map.py`) harus jatuh dari titik peta, dan seberapa besar naik/turun yang masih terdengar sebagai niat. Turunkan dari grid tempo musik yang dipilih (setengah ketukan) dan dari perubahan level terkecil yang terdengar di mix itu; tulis dasarnya.
- `visual.toleransi_dtk`: selisih yang masih terasa "di kata itu" untuk tempo bicara proyek; mulai dari durasi satu suku kata VO (`words.json`).
