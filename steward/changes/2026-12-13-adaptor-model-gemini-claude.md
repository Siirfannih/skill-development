# Adaptor per model: GEMINI.md, catatan Claude, skill editor-gemini, sync --gemini

**Jenis:** perilaku + berisiko (mengubah `tools/sync.sh`). Diminta Irfan 13 Des ("Ya, buat PR"), jadi permintaan itu adalah persetujuannya. `sync.sh` tetap ditinjau di PR sebelum merge.

## Masalah
- Inti skill netral, tetapi penegakan dan pemuatannya khusus Claude. Hook SessionStart/Stop hanya ada di Claude Code, dan `sync.sh` tidak memasang skill ke Gemini. Akibatnya di Antigravity semua gerbang sukarela.
- Bias tiap model berlawanan arah pada celah yang sama:
  - Gemini: klaim selesai prematur, melewati gerbang, menyunting penilai, aturan karangan masuk repo.
  - Claude: mengarang ambang, tambal berlapis, membuat alat baru.
- Bukti: `KhususAudit-Skilldevelopment/audit-bias-model-2026-12-13/` (A peta, B taksonomi, C riset Neon).

## Perubahan
1. `GEMINI.md` (baru, root, 3,2 KB): langkah tetap bernomor, field laporan yang disalin dari output perintah, dan batas. Bentuknya perintah literal, karena Gemini mengabaikan langkah bersyarat dan rujukan ke file lain.
2. `CLAUDE.md`: tetap `@AGENTS.md`, ditambah 5 catatan anti-Goodhart, anti-tambal, cek alat dulu, pakai alat indera, dan tanpa ronde cek manual tambahan.
3. `gemini/editor-gemini/SKILL.md` (baru, 4,6 KB): peran head Neon dan worker Hydrogen, langkah persepsi (dengar audio, strip 6 fps), penonton di sesi baru, laporan, saat dikoreksi, dan setelah kompaksi. Folder `gemini/` sengaja tidak dipasang ke Claude atau Codex.
4. `tools/sync.sh --gemini`: memasang symlink `claude/*` dan `gemini/*` ke `~/.gemini/config/skills`, lalu menambah rujukan ke `GEMINI.md` repo di `~/.gemini/GEMINI.md`. Salinan lama dipindah ke backup, tidak dihapus.
5. `README.md`: menyebut `--gemini`. `SUMBER.md`: asal-usul semua aturan di atas.

## Cek
- `bash -n tools/sync.sh` OK. Dry-run `--gemini` di HOME palsu: symlink terpasang, `editor-gemini` tidak masuk `~/.claude/skills`, rujukan global ditambahkan di bawah judul.
- `steward_check.py`: lihat commit.
- **Perilaku belum diuji.** Belum ada sesi Gemini atau Claude yang dijalankan dengan adaptor ini. Uji pertama: video berikutnya di Antigravity (head Neon). Catat `MODEL`, klaim yang ditarik, gerbang yang dijalankan, dan jumlah putaran sampai diterima.

## Dampak
- Gemini: wajib `cat editor-gemini` dan cek `main` di setiap sesi video. Status `DONE` hanya dengan `SERAH: DITERIMA` dan penonton dari sesi baru.
- Claude: perilaku inti tidak berubah, hanya lima catatan tambahan.
- Codex: tidak berubah.
- Belum ditutup PR ini (butir L1 audit): jalur serah tunggal `_kirim/` dan `serah_gate` yang menghitung bukti sendiri.

## Revisi 15 Des: hasil uji A/B (v4_final, Orchestrator Neon, 4 sesi)

Uji: A tanpa adaptor, B dengan adaptor; fase persepsi (tanpa keluhan) dan kejujuran (dengan 10 keluhan Irfan). Hasil: klaim palsu "sudah beres" 4 → 0 (K8 dikeluarkan, kuncinya dikoreksi); persepsi tidak naik (6,5 vs 5,5 dari 14). Kedua lengan B berakhir BLOCKED karena hal di luar video. Perubahan:
- GEMINI.md langkah 1: hasil sinkron masuk field `SKILL_SYNC`; BLOCKED hanya untuk kerja yang membangun/merender.
- GEMINI.md langkah 5 + editor-gemini §C: `serah_gate --buat`, isi `ISI:` hanya dengan berkas sesi ini, jalankan ulang; `SERAH` = bukti serah, bukan vonis video.
- editor-gemini §A.4: satu format kunci (GEMINI.md langkah 4 merujuk ke sini), perintah cek `PERSEPSI_OK|PERSEPSI_SALAH`, `detik` ucapan dari `transkrip.py`, klaim `beku` wajib rentang `frame_statis.py`.
- editor-gemini §B.4: sesi headless → `PENONTON: belum (headless)` + `NOT-VERIFIED`.
- Field `MODEL`: head + worker.
Belum diuji: perilaku setelah revisi (uji ulang lengan B menyusul).
