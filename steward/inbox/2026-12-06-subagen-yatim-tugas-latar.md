# Subagen yang menaruh pekerjaan di latar lalu berhenti = yatim; sesi utama ikut menunggu (2 j 14 m menganggur)
Origin: [O] observed (audit transkrip sesi `edacdea7`, worktree `claude/siirfan-edit-ulang-1d53af`, 6 Des 2026; Audit-lab `reports/USULAN_TEMPLATE_LIBRARY.md` §0)
Project: projects/siirfan-claude-edit-ulang
What happened: aturan "tanpa polling `sleep`; pakai notifikasi tugas latar" (brief edit-ulang §4, dan pesan auditor 03:18 UTC tentang `scripts/ops/tunggu.sh` "jalankan di latar dan biarkan notifikasi tugas yang membangunkanmu") dipatuhi juga oleh subagen rough cut (Sonnet, background). Pukul 03:06:48 UTC subagen menjalankan transkripsi ulang stem sebagai Bash latar (`bsx79br8g`), menulis "Menunggu transkripsi ulang stem (putaran kedua)...", lalu mengakhiri giliran. Subagen yang sudah selesai tidak bisa dibangunkan notifikasi tugas latarnya. Sesi utama menerima notifikasi "subagen selesai" berisi "masih menunggu", lalu juga mengakhiri giliran untuk menunggu (03:06:54, lagi 03:19:07). Transkripsi selesai ±03:12 (`edit/asr_stem.json` 11:12 WITA), tetapi tidak ada yang bangun sampai Irfan bertanya pukul 05:33. Dari ±3 j 11 m sesi, kerja nyata < 1 jam.
Evidence:
- transkrip subagen `agent-a09f58e31607b9274.jsonl`: TOOL Bash bg 03:06:48 → TEXT "Menunggu transkripsi ulang..." 03:06:50 → akhir berkas; meta `finished: true`.
- transkrip utama: `stop_hook_summary` 03:06:54 dan 03:19:07, lalu tidak ada record sampai 05:33:37.
- token: subagen rough cut = 30,6 % biaya rentang itu (69 giliran dalam satu giliran panjang, konteks 83 k → 303 k, ±107 k token penalaran ikut terbawa); handoff 150 k di brief tidak berlaku untuk subagen dalam praktik.
Suggested lesson:
1. Subagen tidak boleh mengakhiri giliran selama masih ada pekerjaan latar miliknya: tunggu di depan (perintah blok, timeout ≤ 10 menit, diulang) atau kembalikan pekerjaan panjang ke sesi utama. `tunggu.sh` mode latar hanya untuk sesi utama; dokumentasikan mode depan untuk subagen.
2. Sesi utama yang menerima laporan subagen "masih menunggu X" wajib memeriksa berkas/proses X sendiri sebelum mengakhiri giliran.
3. Batas handoff 150 k juga untuk subagen: brief subagen memuat batas itu dan tugas dipecah lebih kecil (rough cut = susun potong → transkripsi → selaraskan, bukan satu subagen).
4. Rough cut belum menjadi alat jadi: subagen menulis 5 skrip sendiri (`buat_potong.py` 22 KB, `cari_batas.py`, `uji_sampah.py`, `selaraskan_kata.py`, `transkrip_stem.py`) di sekitar `recut.py`/`cut_check.py`. Kandidat: satu perintah rough cut di `scripts/audio/` yang dipakai ulang lintas proyek.
Kelas: A (aturan alur kerja; terbukti di satu kejadian dengan bukti jam, berlaku untuk semua sesi yang memakai subagen latar).
