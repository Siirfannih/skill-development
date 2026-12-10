# MIGRASI-LANTAI: ke mana tiap butir Lantai pindah

`LANTAI.md` dan `MOTION-CORE.md` sudah dipindah ke `archive/riwayat/`; pintu aktif adalah `SKILL.md` (gerbang render & engine kini di `references/build-engines.md` + `references/kontrak-wajib.md`). Tidak ada butir yang dihapus: tiap ID di bawah punya rumah baru di arsitektur v2, dan bunyi aslinya masih bisa dibaca di `archive/riwayat/LANTAI.md`. Yang berubah adalah kapan aturan itu sampai ke model (5 fase ringkas + `taste/<slug>/index.html`) dan siapa yang menegakkannya (skrip). `tools/sync_lantai.py` memastikan setiap ID `LANTAI.md` ada di tabel ini dan semua rumahnya nyata.

Pemetaan ini menyambungkan ID historis ke modul v2 (`references/{kontrak-wajib,taste-workflow,audio-workflow,visual-motion,build-engines,revisi-orkestrasi}.md`). Rumah pertama di kolom kedua adalah file yang dibuka; kolom ketiga adalah penegak mekanis (kosong = dinilai dengan mata).

| ID | Rumah baru | Penegak |
|---|---|---|
| A1 | `SKILL.md` (NEGATIF 6) + `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| A2 | `references/visual-motion.md` | `scripts/gate/tabrakan_cek.py`, `scripts/gate/cek_komposisi.py` |
| A3 | `SKILL.md` (NEGATIF 6) + `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| A4 | `SKILL.md` (NEGATIF 6) + `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| A5 | `SKILL.md` (NEGATIF 6) + `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| A6 | `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| A7 | `SKILL.md` (NEGATIF 1); non-huruf di `references/visual-motion.md` | `scripts/gate/permukaan_cek.py` (inventaris huruf, NEGATIF v2) |
| A8 | `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| A9 | `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| A9a | `references/visual-motion.md` | `scripts/lego/kt_check.py` |
| B10 | `references/visual-motion.md`; prinsip di `SKILL.md` (NEGATIF 10) | `scripts/juri/motion_lint.py` |
| B11 | `references/visual-motion.md`; prinsip di `SKILL.md` (NEGATIF 10) | `scripts/juri/motion_lint.py` |
| B12 | `references/visual-motion.md`; prinsip di `SKILL.md` (NEGATIF 10) | `scripts/juri/motion_lint.py` |
| B13 | `references/visual-motion.md`; prinsip di `SKILL.md` (NEGATIF 10) | `scripts/juri/motion_lint.py` |
| B13a | `references/visual-motion.md` | `scripts/juri/motion_lint.py`, `scripts/remotion/curves.ts` |
| B13b | `references/visual-motion.md` | `scripts/juri/motion_lint.py` |
| C14 | `SKILL.md` (NEGATIF 5) | `scripts/gate/tabrakan_cek.py`; lihat L2 |
| C14a | `SKILL.md` (NEGATIF 2) | `scripts/banding.py` + `scripts/gate/permukaan_cek.py` (inventaris, NEGATIF v2) |
| C15 | `SKILL.md` (Alur editor langkah 6) + `references/visual-motion.md` | `scripts/gate/tabrakan_cek.py`, `scripts/gate/cek_komposisi.py` |
| C16 | `SKILL.md` (Alur editor langkah 6) + `references/visual-motion.md` | `scripts/gate/cek_komposisi.py` (tanda `TEPI`) |
| C17 | `SKILL.md` (Fase 2–4) + `references/visual-motion.md` | `scripts/lihat.py` (zoom penuh + crop 100 %) |
| C18 | `SKILL.md` (Alur editor langkah 6) + `references/visual-motion.md` | `scripts/gate/negatif_cek.py`; lihat per lapis |
| C18a | `references/taste-workflow.md` + `references/visual-motion.md` | `scripts/palette_check.py` |
| C18b | `SKILL.md` (NEGATIF 10) | `scripts/juri/motion_lint.py` |
| D19 | `references/visual-motion.md` | lihat per lapis (L1) |
| D19a | `references/visual-motion.md` | `scripts/storyboard/board.py` |
| D19b | `references/visual-motion.md` | `scripts/storyboard/board.py` |
| D19c | `references/visual-motion.md` | `scripts/storyboard/board.py` |
| D20 | `references/visual-motion.md` | lihat L1 |
| D21 | `references/visual-motion.md` | lihat L1 |
| D22 | `SKILL.md` (NEGATIF 4) | `scripts/gate/negatif_cek.py` (heuristik placeholder) |
| D22a | `references/visual-motion.md` | `scripts/storyboard/board.py` |
| D22b | `references/visual-motion.md` | `scripts/storyboard/board.py` |
| D22c | `SKILL.md` (NEGATIF 4) | `scripts/juri/frame_audit.py` |
| E23 | `SKILL.md` (NEGATIF 9) + `references/audio-workflow.md` | `scripts/gate/cut_check.py`, `scripts/gate/voice_level.py` |
| E24 | `references/audio-workflow.md` | `scripts/gate/sfx_density.py` |
| E25 | `references/audio-workflow.md` | `scripts/audio/music_fit.py` |
| E25a | `references/audio-workflow.md` | `scripts/gerbang/g01_g10_audio.py` (G3 terdengar; uji speaker HP dilepas, KEPUTUSAN #10) |
| F26 | `SKILL.md` (Alur editor) + `references/kontrak-wajib.md` | `scripts/juri/tahap.py`, `scripts/juri/render.sh` |
| F26a | `SKILL.md` (Alur editor) + `references/visual-motion.md` | `scripts/lihat.py` |
| F27 | `references/revisi-orkestrasi.md` | `scripts/juri/revisi_cek.py` |
| F28 | `SKILL.md` (Alur editor) | - |
| F28a | `SKILL.md` (Alur editor) | - |
| F28b | `SKILL.md` (Alur editor) | - |
| F28c | `SKILL.md` (Alur editor) | - |
| F29 | `references/kontrak-wajib.md` | `scripts/juri/render.sh` |
