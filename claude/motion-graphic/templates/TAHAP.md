# TAHAP · <proyek>

Disalin ke `projects/<proyek>/TAHAP.md` di awal video. Judul `## Tahap N` dibaca `tahap.py`; padanannya di Alur `SKILL.md`: Brief = Baca bahan sampai Arah gaya, Storyboard/block out = Storyboard, Animate + Effects & grade = Build, Mix = Audio. Kerjakan berurutan. Di tiap langkah, baca **hanya** file/bagian yang disebut langkah itu, saat itu juga. Langkah selesai = `- [x]` + bukti setelah `→` (perintah dan keluarannya, path file, atau ID baris `DECISIONS.md`); langkah yang tidak berlaku (tanpa VO, tanpa footage, tanpa subagen) dicentang dengan `→ n/a: <alasan>`. Lihat langkah berikutnya: `python3 claude/motion-graphic/scripts/juri/tahap.py projects/<proyek>`. `render.sh final` mencatat tahap sebelum Deliver yang belum berbukti sebagai UKUR di luar target (berhenti hanya bila `KETAT=1`); yang memutuskan serah adalah `scripts/gerbang/serah_gate.py`. Butir "baca:" untuk orkestrator; pekerja adegan membaca REF-SPEC + `tema.ts` + brief saja.

## Tahap 1 · Brief
- [ ] Profil merek ada (atau drafnya diajukan bersama keyframe pertama) dan lulus · baca: `templates/merek/README.md` (bagian Memastikan profil ada) · bukti: keluaran `profil_cek.py` LULUS →
- [ ] Brief user disalin verbatim ke `RESEP.md`; bahan user dibedah; kiblat/taste dipilih (tanpa referensi user: `taste/<proyek>/index.html` dari profil merek + tema) · baca: `SKILL.md`, `references/taste-workflow.md`, `cookbook/INDEX.md` §2, `cookbook/RESEP-TEMPLATE.md` · bukti: `resep_check.py` LULUS →

## Tahap 2 · Naskah
- [ ] Naskah final disetujui pemilik (lolos uji storyteller) · baca: `SKILL.md`, `references/visual-motion.md` · bukti: ID baris `DECISIONS.md` yang mencatat persetujuan pemilik →

## Tahap 3 · Storyboard/block out
- [ ] Storyboard + tabel racikan cookbook (beat → pola → remix → SFX) + peta beat (`peta_beat.json`: bentuk, fokus, cue musik per beat) disetujui pemilik · baca: `references/visual-motion.md`, `cookbook/README.md` §2 · bukti: ID baris `DECISIONS.md` yang mencatat persetujuan pemilik + path storyboard + `peta_beat.py validasi` LULUS →
- [ ] Suara dipotong dan dikunci · baca: `references/audio-workflow.md` · bukti: `audio_order.py lock suara` PASS →
- [ ] Preview dikirim di percakapan: still per beat di atas footage asli + klip draft untuk gerak kamera/transisi · baca: `references/visual-motion.md`, `templates/merek/README.md` (bagian Editing guideline + preview) · bukti: path still/klip yang dikirim →
- [ ] Masukan user atas preview dicatat dan disetujui · baca: `references/revisi-orkestrasi.md` · bukti: ID baris `DECISIONS.md` →
- [ ] Lembar kondisi footage per jenis shot; tiap teknik kartu dicocokkan dengan syaratnya dan penyesuaiannya ditulis di `RESEP.md` · baca: `cookbook/README.md` §6 butir 1, bagian "Kondisi footage asli" + blok teknik kartu yang dipakai · bukti: `qc/kondisi/KONDISI.md` →
- [ ] Spine gaya dikunci: satu still per peran teks di atas footage asli, dinilai berdampingan dengan frame kunci · baca: `cookbook/README.md` §6 butir 2, `references/visual-motion.md` · bukti: `qc/spine/SPINE.md` →

## Tahap 4 · Animate
- [ ] Sistem desain video: `tema.ts` (token berkategori) / `taste/<proyek>/index.html` ditulis lebih dulu, lalu komponen bersama dari token itu (satu model boleh mengerjakan keduanya; pekerja lain bila ada), papan acuan disetujui · baca: `templates/sistem-desain/README.md`, `references/revisi-orkestrasi.md` · bukti: `tema_cek.py` LULUS + path papan acuan →
- [ ] Visual dibangun per adegan, hanya dari token + komponen bersama (satu Editor baru per TASK bila mendelegasikan); lembar sanding semua adegan dicek sekeluarga · baca: `references/revisi-orkestrasi.md`, `references/build-engines.md` · bukti: lembar still per adegan (REPORT tiap TASK bila mendelegasikan) →

## Tahap 5 · Effects & grade
- [ ] Tiap efek berfungsi (NEGATIF 10) dan grade terukur, sebelum visual dikunci · baca: NEGATIF 10 di `SKILL.md`, `references/visual-motion.md`, `references/kontrak-wajib.md` · bukti: daftar efek + fungsinya di `RESEP.md` + keluaran `grade_ukur.py` →
- [ ] Visual dikunci (penilai frame wajib; `PUTUSAN` hanya dari pemeriksa yang tidak ikut membangun) · baca: `templates/roles/pemeriksa-frame.md` · bukti: `VERDICT.md` penilai frame `PUTUSAN: LULUS` + `audio_order.py lock visual` →

## Tahap 6 · Mix
- [ ] SFX lalu musik dikunci · baca: `guide/sfx/GUIDE.md`, `references/audio-workflow.md` (musik per cue dari peta beat) · bukti: `audio_order.py lock sfx` + `lock musik` PASS →
- [ ] Mix dikunci: stem, `mix.wav`, dan `cues.json` final; meteran `scripts/gerbang/g01_g10_audio.py` dibaca dan angka merah dibereskan atau diberi alasan (cek HP hanya visual: `scripts/gerbang/keterbacaan_hp.py`, KEPUTUSAN #10) · baca: `references/audio-workflow.md`, `references/audio-editor.md` · bukti: `VERDICT.md` penilai audio (`templates/roles/pemeriksa-audio.md`) `PUTUSAN: LULUS` + path `mix.wav` →
- [ ] Mata luar: Devil's Advocate dari subagen/model lain bila ada; bila tidak, satu putaran kritik sendiri dari brief steril (brief user verbatim + frame tahan + kiblat + contoh gagal) **sebelum** membaca catatan desainmu; usulnya diputus · baca: `templates/roles/devils-advocate.md` · bukti: `qc/da/USUL.md` + putusan di `qc/JURI.md` →

## Tahap 7 · Deliver
- [ ] Render 1 utuh dikirim ke user · baca: `references/kontrak-wajib.md`, `references/build-engines.md` · bukti: path MP4 + keluaran `scripts/gerbang/serah_gate.py` `SERAH: DITERIMA (bukti teknis saja)` + hasil tinjauan ekspor →
- [ ] Semua masukan user dikumpulkan jadi satu ronde · baca: `references/revisi-orkestrasi.md` · bukti: ID baris `DECISIONS.md` →
- [ ] Masukan dikerjakan, hanya atribut yang diminta · baca: `references/revisi-orkestrasi.md` · bukti: `revisi_cek.py cek` LULUS →
- [ ] Render 2 dikirim · bukti: path MP4 →
- [ ] Hasil dikirim lewat saluran yang tersedia (Google Drive bila remote `gdrive:` ada; selain itu path/link yang bisa dibuka user) + caption + daftar penyimpangan · baca: `references/build-engines.md` · bukti: link atau path + caption →
