# Rough cut: fase 1 dari lima fase editing

Keputusan Irfan #14 (10 Des 2026) membagi editing menjadi lima fase: (1) rough cut, (2) fast edit (peta beat, layout, gaya, subtitle, teks), (3) full edit, (4) evaluasi, (5) review Irfan. Fase 1 dikerjakan **skrip**. Model hanya membaca kasus meragukan, supaya token tidak habis untuk rekaman mentah.

## Menjalankan

```
~/work/mg-venv/bin/python scripts/roughcut/roughcut.py mentah.mp4 --out DIR [--naskah naskah.txt]
```

`--transkrip FILE` memakai transkrip yang sudah ada; `--model` (bawaan `medium`) memilih model faster-whisper lokal. Tidak ada data keluar.

## Pembagian kerja skrip dan model

| Dikerjakan skrip (`scripts/roughcut/`) | Diputuskan model (editor) |
|---|---|
| Transkrip per kata (`transkrip.py`, VAD mati, prompt disfluensi id) | Apakah potongan yang ragu benar (cek_model) |
| Filler: kata eee/emm, plus bunyi bersuara tanpa kata (`scripts/audio/filler_scan.py`); bunyi tanpa kata yang sekeras ucapan (≥ p75) tidak dipotong, masuk cek | Apakah "bunyi tanpa kata" itu filler atau kata yang terlewat Whisper |
| Jeda: dipendekkan ke jeda alami (titik 0,43, koma 0,26, frasa 0,17 dtk) | Jeda dramatis yang sengaja dibiarkan panjang |
| Take ganda: frasa berulang, take terakhir dipakai, potong di awal frasa | Take mana yang lebih baik bila keduanya utuh; salah ucap |
| Titik potong di sunyi energi dan batas frame; crossfade equal-power 30 ms | Sambungan yang terdengar atau terlihat kasar |
| Ukur tiap sambungan: lompatan visual, lompatan level, titik tak sunyi, jeda tersisa, frasa terdengar dua kali | Konten yang dibuang karena alasan isi (skrip tidak menilai isi) |

Asal setiap angka (ambang diam dari `scripts/gate/cut_check.py`, batas sunyi dari `scripts/audio/recut.py`, jeda dari gap_rules r7, potongan minimal 0,167 dtk dari `seams_r7.json`) tercatat di docstring `scripts/roughcut/deteksi.py`. Bobot confidence take ganda adalah heuristik awal yang baru diuji pada satu rekaman.

## Keluaran di DIR

- `transkrip.json`: kata, waktu, dan probabilitas Whisper (`p`).
- `kandidat.json`: setiap rentang buang (termasuk kepala dan ekor) dengan `jenis`, `alasan`, dan `confidence`, ditambah kandidat ragu yang **tidak** dipotong.
- `edl.json`: EDL netral sesuai `spec/schema/edl.schema.json`. Klip berisi in/out dalam **detik sumber**. Nilai fps sumber di dalamnya hanya keterangan.
- `roughcut.mp4`, `vo.wav`: hasil potong. Video dipotong per nomor frame sumber, dan panjang audio sama dengan panjang video.
- `peta_waktu.json`: peta lama→baru, kompatibel dengan `recut.py remap`. `transkrip_hasil.json` dibuat lewat peta ini.
- `cek_model.json` + `cek_model/`: **hanya bagian ini yang dibaca model.**
- `sambungan.jpg`: contact sheet frame sebelum dan sesudah setiap sambungan.
- `ringkas.json`: durasi, jumlah frame, metrik per sambungan, validasi `cut_check`, dan waktu proses.

## Cara membaca cek_model

Setiap kasus berisi `t_hasil` (detik di roughcut.mp4), `jenis`, `alasan`, `teks_sebelum`/`teks_sesudah`, `teks_dibuang` bila kasusnya di sambungan, `edl_klip` (id klip kiri dan kanan), `klip` (mp4 ±1,5 dtk), dan `gambar` (frame sebelum | sesudah).

| jenis | Artinya | Yang dilakukan model |
|---|---|---|
| `potong_ragu:*` | potongan dengan confidence < 0,8 | dengar klip; benarkah yang dibuang itu filler atau take lama? |
| `take_ganda_ragu` | frasa berulang yang TIDAK dipotong (pola sejajar?) | putuskan: biarkan, atau buang take lama |
| `kata_terpotong` | bunyi kata ikut terbuang (diukur dari energi) | geser in/out |
| `jeda_tersisa` | sunyi > 0,59 dtk di vo.wav hasil | biasanya Whisper salah waktu; potong manual |
| `loncat_visual` / `loncat_energi` | sambungan pencilan (median + 3×MAD) | lihat gambar; terima jump cut, atau tandai untuk ditutup b-roll/zoom di fase 2 |
| `titik_tidak_sunyi`, `sambungan_sempit` | titik potong tidak berada di sunyi bersih | dengar; geser beberapa frame |
| `kata_diulang` | frasa ≥ 3 kata terdengar dua kali dalam 8 dtk hasil | take ganda yang lolos, atau pola sejajar yang memang disengaja |
| `kata_panjang` | kata Whisper berisi sunyi di tengahnya | transkrip ulang jendela itu (`scripts/selects/rakitan_cek.py sumber`) |
| `bunyi_keras_tanpa_kata` | bunyi tanpa kata Whisper yang sekeras ucapan (≥ persentil 75): mungkin kata yang waktunya digeser Whisper; TIDAK dipotong | dengar; bila memang filler, potong lewat `edl.json` |
| `bunyi_di_jeda`, `sambungan_rapat` | bunyi keras di celah atau kata dibuang tanpa ruang potong; TIDAK dipotong | dengar; potong manual bila perlu |
| `kata_ragu` | probabilitas Whisper < 0,4 di dekat sambungan | salah ucap? dengar |
| `naskah_hilang` / `di_luar_naskah` / `beda_naskah` | hanya bila ada `--naskah` | kalimat tidak lengkap atau ucapan di luar naskah |

Kata ragu yang jauh dari sambungan masuk `catatan_fase2` (untuk subtitle), bukan fase 1.

## Cara mengoreksi

1. Ubah `DIR/edl.json`: geser `in`/`out` (detik sumber), hapus klip, atau pecah klip. Klip harus berurutan dan tidak boleh tumpang tindih.
2. Render ulang: `roughcut.py mentah.mp4 --out DIR --dari-edl DIR/edl.json`. Deteksi dilewati, sedangkan render, peta waktu, ukur sambungan, dan cek_model dibuat ulang. Klip yang kurang dari 1 frame setelah dibulatkan ke frame sumber dibuang dari `edl.json` juga (dicatat di `klip_dibuang_kurang_1_frame`), supaya id klip di `timeline.json` dan `cek_model.json` tetap benar.
3. Catat koreksi di `projects/<proyek>/DECISIONS.md`.

Sebelum dikunci, transkrip ulang hasilnya dengan `scripts/selects/rakitan_cek.py` (kata dua kali, kata terpotong), lalu masuk fase 2. Cue dan subtitle diturunkan dari `transkrip_hasil.json` atau dipetakan dengan `recut.py remap --map DIR/peta_waktu.json`.

## Batas yang diketahui

- Skrip tidak menilai isi. Kalimat yang dibuang karena alasan konten (contoh: r7 membuang 8 dtk "Untuk cara jualan tools…") tetap menjadi keputusan editor atau Irfan.
- Bila waktu Whisper salah (kata ditaruh di atas sunyi), titik potong juga ikut salah. `jeda_tersisa` dan `loncat_energi` menangkap gejalanya, tetapi tidak memperbaikinya.
- Kamera genggam: setiap sambungan adalah jump cut; penanda pencilan hanya menyorot yang ekstrem, jadi tetap buka `sambungan.jpg`.
