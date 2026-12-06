# peta beat: sebab peristiwa tanpa kata jangkar
Origin: [S] audit sela (siirfan-claude-edit-ulang, 6 Des 2026)
Project: projects/siirfan-claude-edit-ulang
What happened: generator peta proyek membuang kata jangkar dari `sebab`, sehingga 84/86 peristiwa masuk/bergerak hanya menyebut geraknya ("kartu 1 masuk"); gerak mengikuti kata tapi tidak terbaca di peta/gerbang. Diperbaiki di proyek: `sebab` = "kata '<jangkar>': <gerak>".
Evidence: `storyboard/buat_peta.py`, `peta_beat.json`.
Suggested lesson: references/peta-beat.md: `sebab` peristiwa visual wajib memuat kata/bunyi pemicunya; validator peta_beat.py memberi temuan bila tidak.
