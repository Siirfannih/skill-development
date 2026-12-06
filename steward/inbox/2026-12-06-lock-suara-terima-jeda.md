# lock suara tanpa jalan untuk jeda yang diterima sutradara
Origin: [S] session finding (siirfan-claude-edit-ulang, 6 Des 2026)
Project: projects/siirfan-claude-edit-ulang
What happened: `audio_order.py lock suara` menjalankan `cut_check.py` tanpa parameter (diam ≥ 0,15 dtk = FAIL). Jeda alami Irfan (114 diam_kal 0,16–0,35 dtk) diterima di D-05 karena `recut.py` menolak 129/139 usulan cut_check (menyentuh rentang kata) — dua alat skill saling bertentangan. Akibatnya `audio_order check` tidak bisa PASS dan `render.sh lego` terblokir; render final lewat `compose.py lego.json` (tetap gerbang final).
Evidence: `projects/siirfan-claude-edit-ulang/DECISIONS.md` D-05; LAPORAN_UJI_SKILL.md §menghalangi; keluaran cut_check "FAIL: sampah 1, diam_kata 18, diam_kal 114, antar_kal 6".
Suggested lesson: `lock suara --terima-jeda "<butir DECISIONS>"` (tercatat di ORDER.json seperti `--terima-pelan`), atau cut_check memakai `--max-inner` dari REF-SPEC; dan recut harus bisa menerapkan usulan cut_check (re-align kata) atau cut_check tidak mengusulkan rentang yang menembus kata.
