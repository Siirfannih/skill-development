# compose: klip dasar wajib kelipatan frame
Origin: [S] session finding (siirfan-claude-edit-ulang, 6 Des 2026)
Project: projects/siirfan-claude-edit-ulang
What happened: lego.json dasar dibentuk dari batas beat (waktu kata, bukan grid frame). ffmpeg `-ss in -t dur` + fps membulatkan tiap klip ke atas: 47 klip = 11318 frame, bukan 11299; footage tergeser sampai 0,63 dtk terhadap lapisan dan audio. `--rentang` menyembunyikannya (dipotong `-to`); hanya render penuh yang gagal "durasi tidak cocok".
Evidence: ffprobe final 11318 frame; setelah batas dibulatkan ke frame, framemd5 tiap klip = rencana (11299).
Suggested lesson: `compose.validate` menolak `in`/`dur` dasar yang bukan kelipatan 1/fps (atau membulatkannya sendiri dan mencetaknya).

## Lanjutan (gerbang ronde 3): lapisan telat 1 frame di batas klip dasar — SUDAH DIPERBAIKI di branch ini
What happened: cek_master gagal di 34 lapisan: lapisan yang mulai tepat di batas klip dasar baru tampil 1 frame kemudian (dan kehilangan 1 frame). Dua sebab di `compose.build_cmd`:
1. `setpts=PTS-STARTPTS+{t}/TB` dengan t desimal 6 angka (4.166667 = 125,00001 frame) → arah pembulatan menentukan frame.
2. Sesudah `concat`, PTS frame pertama klip berikutnya sedikit di bawah grid; overlay baru mengambil lapisan di frame sesudahnya.
Evidence: uji sintetis (`w5.mov` putih 5 frame di t=4,166667 di atas 3 klip dasar nyata): sebelum = frame 126–129 (4 frame); sesudah = 125–129. cek_master penuh: 34 lapisan PASS.
Fix (claude/motion-graphic/scripts/lego/compose.py): offset lapisan `+{round(t*fps)}` (TB = 1/fps sesudah `fps`), dan dasar `concat=…,settb=1/{fps},setpts=N`. Pertimbangkan tes regresi kecil di scripts/tests dengan penanda di batas klip.
