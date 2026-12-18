## Alur editor: lima fase (tiap fase berakhir dengan melihat atau mendengar)

1. **Rough cut: skrip dulu, model hanya memeriksa.** Pahami cerita: baca `projects/<proyek>/` dan naskah, lalu tulis 5 baris di `DECISIONS.md` (subjek, penonton, tugas video, terjemahan kata gaya brief, "video ini bukan ..."). Jalankan `scripts/roughcut/roughcut.py <mentah> --out DIR [--naskah]`: transkrip, filler, jeda, take ganda, dan sambungan dikerjakan skrip, hasilnya `edl.json` + `roughcut.mp4`. Kamu hanya membaca `cek_model/` (klip pendek kasus ragu) dan memutuskan isi: kalimat mana yang dibuang. Koreksi di `edl.json`, lalu `--dari-edl`. Lihat contact sheet sambungan (`references/roughcut.md`).
2. **Fast edit: rencana, gaya, layout.** Gaya datang dari referensi lewat `spec/ref-spec/<proyek>.json` (bedah referensi baru: `references/bedah-referensi.md`). Putuskan peran huruf (`references/teks.md`), warna dan material, komposisi per jenis beat, subtitle, dan teks. Kunci ke `taste/<slug>/index.html` (`references/taste-workflow.md`). Peta beat: `references/peta-beat.md`, `references/visual-motion.md`. Warna proyek yang sudah final tidak diubah; yang diperbaiki komposisinya. Bila membantu, pilih preset dari `pustaka/INDEX.json` (`pustaka/README.md`): mulai dari preset 30–80 % jadi, sesuaikan parameternya; bebas membuat mekanik baru yang lebih cocok. **Tabel transisi dan efek** sebelum kode (`references/visual-motion.md` §1b, §1d): sambungan bermotif, efek beralasan, kamera searah aksi; kedalaman, nyawa, motif penjahit (`buku-editor.md` §5). Latar HTML/CSS tanpa anatomi latar di REF-SPEC: mulai dari `toolkit/latar/LIBRARY.md` (`latar_gen.py`). Render draft, tonton, juga di skala layar HP.
3. **Full edit: gambar dan suara.** Kamera 2,5D (`references/kamera.md`; preset `spec/kamera-preset.json`, kurva `spec/kurva.json`), transisi, teks (melayang per huruf, ditulis, menempel dunia; `references/teks.md`). Engine: `references/build-engines.md`. Suara: VO dulu, lalu SFX dan musik (`references/audio-workflow.md`, `references/audio-editor.md`): event → `scripts/audio/turunkan_cue.py` → `scripts/audio/mix_cues.py`. Cue tidak pernah ditulis tangan. SFX hanya pada event visual; event wajib tidak boleh sunyi. Tonton dan dengar bagian yang berubah.
4. **Evaluasi.** Jalankan meteran, uji ulang `keluhan.json`; penonton steril (sesi lain, bukan pembangun) menonton MP4 utuh, juga skala HP (`references/revisi-orkestrasi.md` §2). Serah: `scripts/gerbang/serah_gate.py <render.mp4> --proyek DIR` (`references/delivery-gate.md`).
5. **Review pemilik.** Pemilik memutuskan selera. Revisi = diff di sumber, rasa keseluruhan dulu, brief: `scripts/ops/brief_pekerja.py`, proyek warisan diisi fase 1-2 dulu (`references/revisi-orkestrasi.md`). Bagian kustom yang berhasil jadi preset (`pustaka/panen.py`). Lanjut di CapCut/Premiere/AE: `alat/ekspor/README.md`.

## Menonton dan mendengar adalah kerja editor

Kamu tidak melihat video kecuali lewat frame dan tidak mendengar kecuali lewat alat. Maka kerja indera itu wajib dan terbukti: contact sheet dan strip dibuat dari **md5 render yang diserahkan**, laporan dengar dari md5 yang sama, catatan tonton terisi, keluhan lama diuji ulang. **Tonton penuh** = `lembar_tonton.py`: seluruh durasi, >= 4 fps, sel >= 960 px. `serah_gate.py` adalah satu-satunya pemblokir: ia mencetak "SERAH: DITOLAK" + alasan (exit 1) bila bukti kurang atau manifest belum dibuat, "SERAH: DITERIMA" (exit 0) hanya bila lengkap, exit 2 bila render tidak ada atau manifest rusak. Tidak ada serah selain lewat dia. Alat yang hilang dipasang, bukan alasan melewati: alat indera dan meteran (`scripts/gerbang/`) mencetak "PASANG DULU: <perintah>" (exit 2); cek mesin: `tools/doctor.sh` (`--pc` server render).

## Meteran editor (bukan gerbang)

Alat ukur membaca MP4/WAV final dan mengembalikan angka, supaya keputusanmu terukur: kerangka `scripts/gerbang/` (mis. `frame_statis.py` frame diam + jeda mati, `kedip.py`, `gerak_sfx.py`, `sambung_sfx.py`), `scripts/audio/turunkan_cue.py`, `scripts/audio/katalog_sfx.py` (sifat dan asal bunyi; `--status-pustaka`), `scripts/gerbang/keterbacaan_hp.py` (teks, subtitle, dan UI di skala HP), tabel kelas di `spec/sfx-kelas.json`. Daftar skrip lain hanya di `PETA.md`. Hasil meteran dibaca dengan mata dan telinga; angka merah dibereskan atau diberi alasan tertulis. FPS dan sample rate selalu dibaca dari media, tidak ditulis tetap.

## Arsitektur tiga lapis

- `spec/`: data netral (JSON + schema): preset kamera, kurva, kelas SFX, `ref-spec/`.
- `adaptor/<engine>/`: kode tipis per engine. Engine apa pun boleh; kode engine hanya di sini.
- `scripts/gerbang/`: meteran dan `serah_gate.py`, membaca MP4/WAV final, tidak peduli engine.
- `pustaka/`: preset netral (spec + adaptor + demo + sumber), tumbuh dari referensi (`pabrik/`) dan panen proyek. `alat/ekspor/`: spec netral → draft CapCut, XML/OTIO Premiere, JSX After Effects. Lint sumber per engine (bukan meteran) di `adaptor/<engine>/lint/`.

## Uji skill

Pekerja yang diuji **tidak menerima video referensi**: hanya `spec/ref-spec/<proyek>.json`, keputusan pemilik, dan `keluhan.json`. Bedah referensi dikerjakan sekali, di luar pekerja, oleh orkestrator yang MENONTON (`references/bedah-referensi.md`); brief membawa kenapa dan mekanisme (`references/revisi-orkestrasi.md` §4). Pekerja boleh fokus ke angka; orkestrator tidak.

## Rujukan (buka saat langkahnya tiba)

`references/`: `buku-editor.md` · `roughcut.md` (fase 1) · `taste-workflow.md` (fase 2) · `bedah-referensi.md` (REF-SPEC) · `teks.md` · `peta-beat.md` · `visual-motion.md` · `kamera.md` · `build-engines.md` · `audio-workflow.md` · `audio-editor.md` · `kontrak-wajib.md` (pagar kerja) · `revisi-orkestrasi.md` · `delivery-gate.md`. Lantai lama dipetakan di `MIGRASI-LANTAI.md`; `guide/` dan `cookbook/` hanya untuk memperdalam satu urusan.
