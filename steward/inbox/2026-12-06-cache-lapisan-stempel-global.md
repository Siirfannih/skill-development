# kunci cache lapisan memakai stempel bundle global
Origin: [S] session finding (siirfan-claude-edit-ulang, 6 Des 2026)
Project: projects/siirfan-claude-edit-ulang
What happened: `lapisan.py` mengunci cache dengan mtime `qc/.bundle_stamp`. Satu perubahan komponen (A1, C2) membangun bundle baru sehingga ke-34 lapisan (±4 jam render) menjadi basi. `--hanya X` menulis ulang lock SEMUA id ke kunci baru yang filenya tidak ada, dan mencetak "cache dipakai 33" untuk lapisan yang hanya dilewati. Diakali tiga kali: render `--hanya`, lalu entri lock lain dikembalikan ke berkas cache lama.
Evidence: LAPORAN_UJI_SKILL.md; `lego/lapisan.lock.json` sebelum/sesudah.
Suggested lesson: kunci per lapisan = hash berkas sumber yang diimpor komposisinya (atau hash bundle per entry), bukan stempel global; `--hanya` tidak menyentuh entri lock id lain; laporan membedakan "cache dipakai" dan "dilewati".
