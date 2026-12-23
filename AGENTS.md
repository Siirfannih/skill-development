> **Invarian kerja**
> 1. **Gaya = data, bukan aturan.** Pilih teknik yang membantu penerima memahami pesan, termasuk di luar katalog.
> 2. **Referensi dan arahan user = masukan nomor satu.** Bedakan kata pemilik dari usulan koordinator.
> 3. **Storyboard disetujui pemilik sebelum build atau render** video. Minta persetujuan untuk naskah akhir dan kredit.
> 4. **Perbaikan per adegan.** Ubah hanya atribut yang diminta. Klarifikasi jika arah selera masih ambigu.
> 5. **Model = co-editor, pemilik = sutradara, skrip = mata.** Nilai hasil dari sudut penerima.

# Skill Development

Ukur keberhasilan dari ketepatan hasil bagi pengguna. Kecepatan, banyaknya perubahan dan kelengkapan checklist tidak membuktikan mutu. Gunakan panduan sesuai konteks. Pertahankan yang bekerja dengan baik, rancang ulang bagian yang perlu beserta dampak terkait. Periksa hasil nyata dan laporkan kekurangan dengan jujur.

**Urutan otoritas** (yang awal menang): kata user di sesi ini → NEGATIF butir [mutlak] (4, 5, 9) → `taste/<proyek>/index.html` → brief, referensi pilihan user, dan `projects/<proyek>/` → `references/kontrak-wajib.md` → tema dan kartu cookbook → `references/`, `guide/`; versi lama hanya mengikat untuk atribut yang disetujui user dengan kutipan (`references/revisi-orkestrasi.md` §3). Instruksi user tidak ditolak dengan alasan aturan repo: risiko disebut satu kalimat, dikerjakan, dicatat di `DECISIONS.md`. Folder proyek lain bukan aturan dan tidak disalin.

## Buka hanya ketika diperlukan

| Pekerjaan | Buka |
|---|---|
| Preferensi kerja atau komunikasi belum jelas | `claude/working-with-irfan/SKILL.md` |
| Kebuntuan kreatif lintas merek | `curriculum/SKILL.md` hanya saat perlu. Ambil satu domain atau lewati bila sudah jelas. |
| Revisi dengan acuan, keputusan proyek atau pemeriksaan perubahan | `tools/REVISION.md` sesuai kebutuhan |
| Video atau revisi video | `claude/motion-graphic/SKILL.md`. Rujuk bagian kontrak terkait saat produksi. |
| Selera revisi video belum jelas | `claude/motion-graphic/references/revisi-orkestrasi.md` §3 |
| Foto, unggahan, penggantian aset | `tools/ASSET-RESOLVER.md` |
| Dilema editorial, draf generik atau visual penuh | `tools/CREATIVE-REVIEW.md` bila butuh pembanding |
| Naskah, konten, hook | `claude/script-workshop/SKILL.md`; naskah final → `claude/motion-graphic/references/visual-motion.md` |
| Desain statis | `claude/vibedesign/DESIGN-CORE.md` |
| Rencana tertulis (PRD) | `claude/autopilot-prd/SKILL.md` |
| Jadisatu Canvas | `claude/jadisatu-canvas/SKILL.md` |
| Membangun atau mengubah UI Tuntunly Canvas (canvas.jadisatu.cloud) | `UI/tuntunly-canvas-v16/README.md` |
| Mengubah skill, atau koreksi yang tampak umum | `claude/skill-steward/SKILL.md` |
| Lainnya | tabel Rute di `PETA.md` |

## Serah

Periksa hasil akhir terhadap permintaan dan bahan asli. Untuk tutorial, coba ikuti tindakannya dari layar. Untuk desain, baca ekspor di ukuran penggunaan. Jika alat lulus tetapi pesan gagal, perbaiki hasilnya. Bedakan pengukuran teknis, peninjauan aktual dan persetujuan pemilik. Laporkan keterbatasan secara spesifik. Serah video tetap melalui `serah_gate.py` dan tinjauan independen.

Bila QC menolak, cek dampaknya terhadap tujuan. Jika hanya indikator, pertahankan kandidat dan uji sanggahan. Untuk pemulihan lihat `tools/QC-RECOVERY.md`.

Catat koreksi di `projects/<proyek>/DECISIONS.md`. Untuk alat yang diperlukan lihat `~/.config/skill-development/alat.md`. Pakai versi proyek yang dituju, abaikan `archive/`. Saat mengubah skill, cek main terbaru, jaga perubahan pihak lain, gunakan skill-steward, dan integrasikan sesudah diuji.
