# Revisi, QC dua lapis, dan pola delegasi

Tujuan: pemilik meninjau hasil yang sudah matang, bukan mengoreksi kesalahan mendasar yang seharusnya tertangkap di sesi produksi.

## 1. Pola 1 Head Agent
- Sesi yang dibuka user memegang taste, urutan cerita, dan `DECISIONS.md`, lalu men-spawn subagen murah per tugas (rough cut, visual beat, sound design, penonton steril). Maksimal 3 subagen berjalan bersamaan di Mac.
- Tidak ada rantai Head bertingkat (Head Mac, Head PC, subagen).
- Setelah satu putaran besar, segarkan sesi dengan hanya `DECISIONS.md`, `taste/<slug>/index.html`, `kontrak-wajib.md`, dan berkas kode/audio terakhir.
- Beban berat (render, Blender, demucs, whisper) dijalankan di server render, bukan di Mac.

## 2. Dua lapis sebelum serah
**Lapis 1 · meteran** (0 token, membaca MP4/WAV/JSON final): meteran di `scripts/gerbang/` dan `scripts/audio/`, `scripts/baseline_lock.py check` pada MP4 (wajib di semua engine). fps dibaca dari media (Tuntunly 24); `frame_audit.py` diberi `--fps` hasil ffprobe karena bawaannya 30. Meteran memberi angka, bukan putusan selera.

**Lapis 2 · penonton steril**: render 3-5 still kunci + klip 15 dtk (revisi: rentang yang berubah + lembar sebelum/sesudah). Satu subagen terpisah, **tanpa catatan build**, menerima gambar/klip, transkrip kalimat itu, `kontrak-wajib.md`, `taste/<slug>/index.html`, dan `DECISIONS.md`. Ia mengembalikan temuan bila ada: teks hero terpotong saat kamera bergerak, teks tertumpuk wajah atau subtitle, blank atau ghosting transisi, kontras tak terbaca, teks terlalu kecil di skala HP, kartu kloning atau B-roll tempelan, isi B-roll tidak nyambung dengan ucapan, keputusan terkunci hilang. Maksimal 2-3 putaran internal.

**Siapa yang menang**: penonton steril dan meteran hanya masukan. Bila keduanya lulus tetapi pemilik menolak, pemilik menang; selera diputus user dan dicatat di `DECISIONS.md`.

## 3. Revisi = diff terarah (toward the middle)
- Catat kata user verbatim + cakupan di `DECISIONS.md`. Bagian yang tidak disebut tetap utuh (`baseline_lock.py approve` untuk adegan yang sudah disetujui).
- Tiap keluhan dengan timestamp masuk `keluhan.json` dan diuji ulang di langkah 6 (strip + catatan tonton); perbaikan per **mekanisme**, bukan per timestamp, supaya bug tidak kembali. Keluhan dibaca sebagai kelas lalu diperiksa di seluruh video dengan meterannya: flash/glitch → `scripts/gerbang/kedip.py`, frame diam → `frame_statis.py`, teks kecil → `keterbacaan_hp.py`. (R14 Tuntunly: K01 dibereskan di 36,2 dtk, dua flash sekelas di 13,1 dan 69,5 dtk tertinggal karena G12 hanya menguji timestamp.)
- Dilarang over-koreksi global atau melompat ke kutub sebaliknya. Contoh R14: keluhan "SFX spam" dijawab dengan mengurangi gerak demi angka kepadatan, hasilnya kartu workflow bisu. Perbaiki mekanismenya (sambungan bunyi, `audio-editor.md` §2b), dan pastikan gerak yang tersisa tetap berbunyi (`gerak_sfx.py`).
- "Selesai" diukur bukti: tulis "siap ditinjau" hanya setelah serah selesai lewat `serah_gate.py`.
