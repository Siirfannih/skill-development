# Library & Batasan Latar Editorial (`toolkit/latar/`)

Katalog titik awal latar HTML/CSS/HyperFrames (Remotion WebGL: `LightWaveBg`, lihat `toolkit/README.md`), dipakai di Fase 2 (Fast edit) saat memutuskan warna dan material per babak. Tujuannya mencegah `radial-gradient` tengah yang kasar, banding 8-bit, atau latar datar tanpa sistem. **REF-SPEC menang:** bila `spec/ref-spec/<proyek>.json` atau palet final proyek menyatakan latar lain, ikuti itu; katalog ini dipakai saat referensi tidak menyatakan anatomi latar, atau sebagai bahan bangun yang lalu disetel ke angka REF-SPEC.

## 1. Frekuensi Latar dari Audit Referensi (85 Referensi Unik · 94 Sheet + 29 Template)

Hasil klasifikasi visual langsung terhadap 94 contact sheet di `guide/referensi/sheets/` (85 video/still unik setelah mengeluarkan 1 duplikat biner `08`/`65` dan 8 duplikat sheet video yang sama) serta 29 aset `Background template`:

| Kategori Latar | Muncul di 85 Ref Unik | Muncul di 29 Template | Pola yang Bekerja | Pola Slop yang Dilarang |
|---|---:|---:|---|---|
| **White / Off-White Editorial** | ~42 (49%) | 4 (14%) | Dasar `#F7F7F5`–`#F2EFE9`, ruang kosong luas, tint tepi tipis `<= 8%` | Putih `#FFFFFF` mati dengan bayangan teks gelap (halo/scrim) |
| **Dark Matte / Noir / Warna Matte** | ~38 (45%) | 8 (28%) | `#050507`–`#161618` atau matte kaya (`#261211`, `#254234`) + lift horizon halus | Abu-abu tanggung atau vignette gelap memotong UI |
| **Smooth Off-Frame Glow / Gradient** | ~20 (24%) | 5 (17%) | Sumber cahaya **di tepi/luar frame**, falloff Gaussian 11-stop + grain `<= 0.025` | `radial-gradient` di tengah `(50% 40%)` 2-stop, banding, atau gradien abu ragu-ragu |
| **Grid / Dot-Grid / Ruled Paper** | ~14 (16%) | 10 (34%) | Titik `1–1.25 px` opacity `0.06–0.14`, garis Swiss `1 px` opacity `0.05–0.12`, atau kertas bergaris | Garis grid tebal/terang `> 0.20` yang berebut perhatian dengan teks |
| **Tactile Paper / Collage** | ~12 (14%) | 4 (14%) | Kertas hangat `#EDE7D9`–`#F2EFE9`, garis tepi buku, tekstur grain halus | Potongan kertas menumpuk tanpa satu fokus utama |
| **Soft Mesh / Scenic UI Backdrop** | ~8 (9%) | 4 (14%) | Sapuan multi-sudut lembut untuk panggung kartu UI putih | Blur warna acak dengan kontras teks `< 4.5:1` |

*Catatan:* Satu video referensi sering menggabungkan dua mode antarbabak (misalnya `White Editorial` di babak solusi dan `Dark Matte` di babak masalah), sehingga total persentase melebihi 100%. Talking-head / footage penuh sebagai bed kamera utama muncul di ~28 dari 85 referensi (33%).

---

## 2. Enam Arketipe (default tanpa REF-SPEC)

Tanpa anatomi latar dari REF-SPEC, mulai dari salah satu **6 arketipe** lewat `latar_gen.py` (HTML/CSS/HyperFrames) atau `LightWaveBg` (Remotion WebGL), bukan menulis `radial-gradient` dari nol. Gradien tulisan tangan tetap sah bila mengikuti REF-SPEC dan lolos lint di bawah (atau diberi izin sadar `latar-lint: izinkan <alasan>`):

1. `smooth-glow` — Gradien atmosferik dengan pusat cahaya **wajib di tepi/luar frame** (`x` atau `y <= 0.12` atau `>= 0.88`), 11 stop Gaussian, + micro-grain anti-banding.
   - Preset: `blue-sweep`, `diagonal-wash`, `horizon-glow`, `editorial-cobalt-glow`.
2. `editorial-light` — Latar terang bersih untuk tipografi bold, UI produk, atau kolase editorial.
   - Preset: `clean-editorial-white`, `warm-paper`.
3. `dark-matte` — Panggung gelap/matte netral atau warna editorial hangat untuk widget, kalender, heatmap data, dan punchline (dikalibrasi agar lift & grain tidak luluh di kompresi H.264 8-bit).
   - Preset: `noir-matte`, `editorial-burgundy`, `editorial-sage`.
4. `dot-grid` — Kanvas titik terkalibrasi (`spacing 24–32px`, `opacity <= 0.14`) + opsional glow tepi.
   - Preset: `workflow-dots`, `light-dot-canvas`.
5. `line-grid` — Grid arsitektural Swiss `1 px` atau kertas catatan bergaris horizontal (`ruled-only`).
   - Preset: `architect-beam-grid`, `swiss-paper-grid`, `ruled-notebook`.
6. `soft-mesh` — Sapuan multi-sudut lembut di belakang kartu UI mengambang.
   - Preset: `pastel-ui-mesh`, `violet-editorial-mesh`.

### Aturan Pemilihan per Babak (Anti-Hitam-Polos Seragam)
- **Dilarang memakai `noir-matte` untuk seluruh adegan B-roll secara seragam** ketika video mengacu pada referensi kanvas terang/mesh atau editorial berlapis. Petakan arketipe per babak di `DECISIONS.md` sebelum menulis kode (misalnya: babak masalah/data = `editorial-cobalt-glow` atau `dot-grid`; babak penjelasan/alur = `soft-mesh` atau `swiss-paper-grid`; babak bukti UI produk = `editorial-light` / `pastel-ui-mesh` dengan bayangan 2,5D lembut).
- **Lint sumber pra-render:** `latar_gen.py audit <berkas>` (pembungkus `adaptor/hyperframes/lint/latar_lint.py`, satu logika aturan) mencetak temuan dengan baris dan saran, exit 1 bila ada. Ini **lint kode, bukan meteran dan bukan pemblokir**: angka ambangnya ASUMSI yang belum diukur dari render. Banding/spotlight yang sebenarnya dilihat di MP4 (Fase 4; satu-satunya pemblokir tetap `scripts/gerbang/serah_gate.py`).

---

## 3. Cara Pakai Cepat (`latar_gen.py`)

```bash
# 1. Lihat semua preset & arketipe
python3 claude/motion-graphic/toolkit/latar/latar_gen.py list

# 2. Bangkitkan CSS siap tempel dari preset
python3 claude/motion-graphic/toolkit/latar/latar_gen.py generate --preset blue-sweep --format css

# 3. Kustomisasi sesuai palet taste/<slug>/index.html
python3 claude/motion-graphic/toolkit/latar/latar_gen.py generate \
  --archetype dot-grid --mode dark --base "#0D0E12" --accent "#584CE8" --corner bottom-center --format html

# 4. Lint sumber sebelum render (radial tengah, radial 2-3 stop, grid/grain terlalu tebal); bukan pemblokir
python3 claude/motion-graphic/toolkit/latar/latar_gen.py audit path/to/build_html.py
```

Untuk eksplorasi visual interaktif ala `getwaves.io`, buka `claude/motion-graphic/toolkit/latar/latar-studio.html` di browser.
