# Gerbang final diubah selama uji edit ulang siirfan (6 Des 2026)

Sumber: `projects/siirfan-claude-edit-ulang/LAPORAN_UJI_SKILL.md` §"Gerbang diubah selama uji". Satu commit tersendiri di branch `claude/siirfan-edit-ulang-1d53af` (belum di-push/merge).

1. **`compose.py`: lapisan telat 1 frame di batas klip dasar.** Offset lapisan memakai `setpts=PTS-STARTPTS+<frame bulat>`, dan sesudah concat dasar diberi `settb=1/fps,setpts=N`. Bukti: tes penanda sintetis + `cek_master` PASS penuh. Rincian: `2026-12-06-compose-grid-frame.md`.
2. **`compose.frame_mulai(t, fps)` = `ceil(t·fps − 0,51)`**, dipakai compose (render) dan `cek_master` (rencana). Sebelumnya compose memakai `round()`, sehingga t·fps = x,501 tampil 1 frame lebih lambat dari rencana. Kasus nyata dari auditor: `b4_fa` v3, 8907,501. Tes: `test_frame_mulai_setengah_frame_ke_bawah`, `test_cek_master_lulus_pada_setengah_frame`.
3. **`dasar_kamera.py`: kamera diukur terhadap sumber** (ORB + affine parsial) bila latar polos membuat gerak kamera tak terukur. Hasil: tak terukur 54,9 % → 0 % di proyek ini, 7,4 % → 0 % di v3 (2 temuan kamera diam baru di v3). Rincian: `2026-12-06-kamera-acuan-sumber.md`.
4. **Celah yang belum ditutup: cek 1 tidak melihat kedip putih di bawah `seragam_maks_dtk` 1,0.** Contoh: proyek ini 4 frame putih di 334,5 dtk lolos gerbang, dan pemindaian luminansi per frame menemukan 43 frame di 14 potongan. Usul ada di `2026-12-06-kilatan-putih.md`.

Uji auditor (Audit-lab `scripts/tests/test_tindak_lanjut_gerbang.py`, `LEGO_DIR=<scripts/lego>`): main gagal, kode ini 4/4. Gerbang lama vs baru pada render v3: cek 3 32 → 10 temuan, b2k tetap tertangkap.
