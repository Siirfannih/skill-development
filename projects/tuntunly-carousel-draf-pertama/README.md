# Carousel Tuntunly "draf pertama"

Carousel 6 slide (1080 × 1350) untuk Tuntunly Canvas, didesain di Claude Design (artefak "Tuntunly brand foundation", halaman v6). Folder ini menyimpan hasil final supaya sesi lain bisa belajar dari kodenya, bukan hanya dari aturannya.

| Path | Isi |
|---|---|
| `BRIEF.md` | pesan, copy, urutan baca |
| `DECISIONS.md` | koreksi Irfan D-001…D-010, sebab, dan perubahannya |
| `slides-claude-design/V6SlideN.dc.html` | kode final tiap slide persis seperti di canvas (format artboard Claude Design: `<x-dc>` + `<helmet>`), termasuk edit Irfan sendiri |
| `output/slide-0N.png` | render 1080 × 1350 dari kode final; `lembar-sanding.jpg` = keenam slide berdampingan |
| `src/build7.js` | resep yang membangun ulang slide 1, 2, 4, 5, 6 di D-006 dengan `engine/core/ilustrasi.js` (lengan `tabung`, `lipatSudut`, bayangan dari satu arah cahaya) |
| `src/build8.js` | resep slide 6 versi cahaya layar (D-008): latar arang, `volume`, `pendar`, bayangan dari bawah |
| `src/render.py` | ubah `.dc.html` jadi HTML biasa lalu potret dengan Playwright (font Google dimuat dari jaringan) |

Kode di `slides-claude-design/` adalah sumber kebenaran; `src/` adalah resep yang dipakai untuk sampai ke sana, sebelum Irfan mengedit langsung di canvas (lihat D-009 untuk edit yang tidak ada di resep).

Render ulang: `python3 src/render.py slides-claude-design/V6Slide6.dc.html /tmp/s6.png` (butuh `pip install playwright` + `python -m playwright install chromium`).
