# Asal-usul · desain-dasar

Bukan instruksi. Jangan dibuka saat mengerjakan tugas desain: aturan yang berlaku sudah lengkap di file skill. Dibuka saat mengubah skill ini, menilai cakupan sebuah aturan, atau memeriksa lisensi (`LISENSI-SUMBER.md`).

## Kenapa skill ini ada

Keputusan Irfan, 8 Des 2026: Tuntunly Canvas dipakai banyak user dengan selera, desain, dan alur berbeda, jadi gaya tidak dikunci lewat template atau preset taste. Yang disimpan sebagai "taste" adalah satu sistem desain yang mengajari model aturan dasar (hierarki visual, teori warna, font, grid, layout, basic visual) ditambah cara bertanya yang baik ke user. Bahan sebagian sudah ada di skill-development tetapi hasilnya "hoki-hokian"; sistem ini menggabungkan bahan internal dengan skill teruji dari internet, ditulis ulang dengan kata sendiri.

Struktur tiga lapisan penerapan (Dasar; Desain: statis, UI, slide/dokumen; Video: talking-head dan motion grafis tanpa orang) + Bertanya, serta model video tiga lapisan (belakang latar, tengah orang, atas objek/visual/tipografi, urutan bisa dibalik) berasal dari keputusan Irfan yang sama. Amandemen sebelumnya: angka dan pola dari referensi video adalah panduan, bukan aturan; warna/huruf/logo referensi tidak disalin; preset `EDITORIAL_SAAS`, `CLEAN_EDUCATOR`, `TACTILE_CREATOR` di `claude/motion-graphic/pabrik/tema.ts` hanya contoh penerapan.

Riset pendukung (8 Des 2026, baca-saja):
- `/home/irfan/Audit-lab/reports/20261208/desain-dasar/R1-RISET-INTERNET.md`: sumber internet, lisensi, prinsip per topik, urutan berpikir.
- `/home/irfan/Audit-lab/reports/20261208/desain-dasar/R2-INVENTARIS-INTERNAL.md`: bahan internal dan sebab hoki-hokian (B1 sampai B11).
- `/home/irfan/Audit-lab/reports/20261208/desain-dasar/R3-LAPISAN-KEDALAMAN.md`: bedah lapisan frame enam video referensi + satu video sendiri; bukti frame di `/mnt/storage/scratch-20261208/r3-lapisan/`.
- Ringkasan penulisan: `/home/irfan/Audit-lab/reports/20261208/desain-dasar/R4-PENULISAN.md`.

## Kode sumber

Kode dipakai di bagian "Kode sumber" tiap file skill supaya file instruksi tidak menyebut nama sumber.

### L: sumber luar berlisensi terbuka (ide ditulis ulang; rincian lisensi di `LISENSI-SUMBER.md`)

| Kode | Sumber | Yang dibaca | Dipakai untuk |
|---|---|---|---|
| L01 | emilkowalski/skills, https://github.com/emilkowalski/skills | salinan lokal `~/.claude/skills/{animate,choreograph,apple-design,emil-design-eng,animation-vocabulary}` (byte-identik dengan upstream commit f2a50de, 2 Des 2026, menurut R1) | gerbang frekuensi, nama tujuan gerak, easing dan durasi, peran pemimpin/pendukung/hiasan, satu masuk per wadah, keluar serentak, interupsi, gerak berkurang, materi dan kedalaman (apple-design §12), tipografi optik (§15), delapan prinsip (§16: kerajinan, kesederhanaan, pengelompokan), sinkron multimodal (§13), tonton lambat (§17) |
| L02 | pbakaus/impeccable, https://github.com/pbakaus/impeccable | `~/.claude/skills/impeccable/reference/{shape,layout,colorize,typeset}.md` (v4.12.1); lisensi dari `~/skill-staging/pbakaus_impeccable/LICENSE` (commit 83dc1bb) | mode kunjungan (membujuk/mengerjakan/membaca/mengalami), uji juling, tesis ruang, kelompok lewat jarak, skala berbasis 4, warna sebagai peran, OKLCH dan kroma di ujung terang, mode gelap bukan balikan, panjang baris 45 sampai 75, lantai isi 16 px, kompensasi teks terang di latar gelap, wawancara 2 sampai 3 pertanyaan per ronde, jangan tanya nilai CSS, tulis ulang brief lalu berhenti |
| L03 | anthropics/skills `skills/frontend-design`, https://github.com/anthropics/skills | `~/skill-sources/anthropics_skills/skills/frontend-design/` (commit ca45fc4) | pijak pada subjek, rencana lalu tinjau terhadap brief ("bagian yang sama untuk brief mirip apa pun direvisi"), daftar pilihan bawaan yang harus dipilih sadar, habiskan keberanian di satu tempat, struktur harus membawa informasi |
| L04 | jakubkrehel/skills, https://github.com/jakubkrehel/skills | tidak dibaca langsung di tugas ini; lewat R1 (sha 1029583) dan `claude/motion-graphic/CREDITS.md` (commit 672ae44) | satu aksi berwarna per tampilan, sedikit tepi perataan bersama, primitif vs token semantik, jarak huruf menurut ukuran, angka tabular, konten bleed dan kontrol dalam margin |
| L05 | vercel-labs/web-interface-guidelines dan agent-skills `web-design-guidelines`, https://github.com/vercel-labs/web-interface-guidelines | salinan lokal `~/.claude/skills/web-design-guidelines/` (LICENSE dibaca) dan R1 | aksesibilitas, fokus, gerak berkurang, transform/opacity saja; aturan copy khas Vercel tidak dipakai |
| L07 | iart-ai/kinetic-typography-skills, https://github.com/iart-ai/kinetic-typography-skills | `~/.claude/skills/kinetic-typography/` (commit fccc94b, `SOURCE.txt`) | statis benar dulu, besar pecahan baris/kata/huruf, empat cara muncul, jeda 60-100/40-70/20-40 ms, total sekitar 800 ms, aksesibilitas teks terpecah |
| L08 | obra/superpowers `skills/brainstorming`, https://github.com/obra/superpowers | `~/skill-sources/obra_superpowers/` (commit 22f0b46) | lihat dulu sebelum bertanya, tanyakan "mengapa" dulu dan sebut apa yang diubah jawabannya, jangan mengulang yang sudah diputuskan, tawaran "langsung kerjakan" |
| L09 | mattpocock/skills `grilling`, https://github.com/mattpocock/skills | `~/skill-sources/mattpocock_skills/skills/productivity/grilling/SKILL.md` (commit 4ae2317) | pohon keputusan, ronde berisi pertanyaan yang prasyaratnya beres, rekomendasi dengan "ya = terima", fakta dicari sendiri, keputusan milik user |

L06 (ibelick/skills `extract-taste`, MIT) dibaca lewat R2 tetapi tidak dipakai: metodenya mengekstrak selera satu sumber, kebalikan dari tujuan "prinsip, bukan gaya". Nomornya dibiarkan kosong supaya kode lain tidak bergeser.

### R: hanya dirujuk, tidak disalin (berhak cipta tanpa lisensi terbuka, atau standar)

| Kode | Sumber | Status pengambilan (R1) | Dipakai untuk |
|---|---|---|---|
| R01 | Laws of UX, Jon Yablonski, https://lawsofux.com/ | daftar hukum terambil | kedekatan, kesamaan, wilayah bersama, efek isolasi (Von Restorff), Hick |
| R02 | Refactoring UI, Adam Wathan dan Steve Schoger (buku) | hanya ringkasan pihak ketiga | hierarki dalam abu-abu dulu, mulai lega lalu kurangi, bayangan = kedalaman |
| R03 | Practical Typography, Matthew Butterick, https://practicaltypography.com/ | tidak terambil; lewat parafrase impeccable `typeset.md` | pecah baris di jeda makna, judul seimbang |
| R04 | Apple Human Interface Guidelines dan sesi WWDC (lewat L01 apple-design) | judul HIG saja; isi lewat L01 | jarak huruf dan jarak baris menurut ukuran, arah jalan, umpan balik |
| R05 | Material Design 3, peran warna | halaman tidak terambil; ringkasan hasil pencarian | warna sebagai peran, nada (tone) untuk kontras |
| R06 | IxDF, prinsip Disney untuk UI, https://ixdf.org/literature/article/ui-animation-how-to-apply-disney-s-12-principles-of-animation-to-ui-design | terambil, beserta kritiknya | easing, ikutan, lintasan, penataan; bukan daftar wajib |
| R07 | School of Motion, keputusan tipografi untuk motion graphic | terambil | waktu baca, per kata untuk pesan jelas, uji di latar sebenarnya |
| R08 | StudioBinder, jenis gerak kamera | terambil | makna gerak kamera, kamera butuh alasan cerita |
| R09 | Adobe Animate, kedalaman lapisan dan kamera Z | hasil pencarian saja | lapisan dekat bergerak lebih cepat |
| R10 | Grid Systems in Graphic Design, Josef Müller-Brockmann (1981) | metadata saja | grid modular (konsep, tanpa isi buku) |
| R11 | Emil Kowalski, "Agents with Taste", https://emilkowal.ski/ui/agents-with-taste | terambil | metode menuliskan "mengapa" di setiap aturan |
| R12 | W3C WCAG 2.x, kriteria 1.4.3, 1.4.11 | standar publik | ambang kontras 4,5:1 dan 3:1, definisi teks besar |

### D: bahan internal

| Kode | Path | Dipakai untuk |
|---|---|---|
| D01 | `claude/vibedesign/` : `DESIGN-CORE.md`, `guide/hierarki/GUIDE.md` (HRK-01..03), `guide/komposisi/GUIDE.md` (KMP-01..04), `guide/tipografi/GUIDE.md` (TIP-01..03), `guide/warna/GUIDE.md` (WRN-01), `tokens/skala.tokens.json` | urutan Pesan → Racik → Sketsa → Bangun → Juri (dilebur ke urutan kanonik), uji juling 300 px, ≤ 3 tingkat ukuran, rasio 1 : 0,42 : 0,2, jarak dalam ≤ 1x dan antar ≥ 2x, pendukung di tepi ≥ 16 px, ruang kosong bertugas, objek berpijak, huruf kedua sebagai sistem, penekanan lewat wadah, aksen ≤ ±25 % |
| D02 | `claude/vibedesign/LANTAI.md` | kontras teks dan teks tidak terpotong |
| D03 | `claude/_bersama/NEGATIF.md` | uji makna/sistem/takaran, satu sistem huruf, satu dunia warna dan material, objek lengkap dan bermakna, satu fokus, teks hanya bila bekerja, dari referensi ambil alasannya |
| D04 | `claude/motion-graphic/references/bahan.md` ("Depth through layers"), `claude/motion-graphic/references/dunia-visual.md` (terjemahan kata gaya; ukuran dua kutub; kedalaman dari susunan; teks diam saat latar berlari) | tiga bidang jauh/fokus/dekat dan angka blur, parallax 2 sampai 3x, terjemahan "premium" dan "kedalaman" |
| D05 | `claude/motion-graphic/references/persepsi.md` | teks di belakang kepala lewat matte, cek teks tidak menutup wajah |
| D06 | `claude/motion-graphic/guide/visual/GUIDE.md` (judul "rapi, tersusun", VIS-01), `claude/motion-graphic/references/teks.md` (1 sampai 3 kata, ≤ 2 baris, blok seimbang 85 %, jarak teks ke subjek ≤ 8 %, oklusi huruf), `claude/motion-graphic/references/kamera-gerak.md` (frame hidup, kamera patuh ucapan, isi diam kamera bergerak, transisi sebagai logika ruang, drift 1 sampai 3 %, push-in 100 ke 115 %) | penerapan video |
| D07 | `/home/irfan/work/canvas-tpl-20261208/server/ai/rules/design-rules.md` (versi jadisatu-ai-rules-1.0) | hanya butir umum: R-SCOPE-01/04/07, R-TYPE-01..03/08/09, R-COLOR-02..05, R-LAYOUT-01/02/06/10, R-UI-02/05/06, R-MOBILE-01..03, R-COPY-01, R-STORY-03/04, R-MOTION-01..04/06, R-QC-01/02/04. Butir khusus Jadisatu (Manrope, palet default, radius, panggung, grid titik) sengaja tidak dibawa |
| D08 | `claude/working-with-irfan/SKILL.md` §3 | maks 3 pertanyaan berpilihan + rekomendasi; cari sendiri dulu |
| D09 | `claude/brief-gate/SKILL.md` §4 | meniru = ambil alasan, bukan gaya; kata kerja user diterjemahkan |
| D10 | `R3-LAPISAN-KEDALAMAN.md` (lihat atas) | kosakata L0 sampai L3, 11 pola susunan, 10 prinsip lapisan, temuan "kenapa terlihat seperti stiker" (dua bidang di set, siluet hilang, orang dan grafis tidak berbagi ruang, tanpa parallax, teks tanpa scrim). Nama studio referensi tidak dibawa ke file instruksi |

### K: klasik, tanpa kutipan

Ditulis dari pengetahuan umum desain, tanpa sumber yang disalin:
- teori warna: hue/terang/kroma, relasi monokromatik/analog/komplementer/split/triad, kontras simultan, suhu warna dan perspektif atmosferik, proporsi 60/30/10, prevalensi buta warna merah-hijau pada pria (sekitar 8 %);
- jenis grid (manuskrip, kolom, modular, hierarkis, baseline), 12/8/4 kolom web, margin 5 % sebagai awal;
- pola pindai F dan Z;
- berat visual, keseimbangan simetris/asimetris/radial, prinsip tuas, uji cermin, pusat berat terukur (usulan penulis, belum ada alat di repo);
- koreksi optik pada bentuk bulat dan segitiga;
- klasifikasi huruf (serif, sans, mono, display, script);
- slide: judul berupa kalimat kesimpulan, tata letak induk, ukuran cetak A4 10 sampai 12 pt;
- talking-head: tiga titik cahaya (utama, pengisi, tepi), aturan sepertiga untuk mata, jarak orang ke latar;
- waktu baca teks di layar (sekitar 0,3 detik per kata + 0,5 detik; dari praktik subtitle, diuji dengan membaca keras);
- angka pemisahan siluet "keduanya di bawah sekitar 15 % terang" diturunkan dari ukuran R3 (badan RGB 9,11,12 vs latar 7,18,35).

## Keputusan penulisan (8 Des 2026)

- **Bahasa Indonesia**, walau `claude/skill-steward/SKILL.md` §5 meminta file instruksi baru dalam bahasa Inggris: instruksi tugas dari lead/Irfan meminta bahasa Indonesia (instruksi user menang).
- **Satu urutan keputusan kanonik** (0 Bertanya → 1 Pesan dan brief → 2 Pilih lapisan penerapan → 3 Rencana → 4 Bangun → 5 Juri) menggantikan tiga urutan yang berbeda (R2 B5). Urutan produksi vibedesign dan motion-graphic tetap; mereka menambah gerbang di langkah 3 sampai 5.
- **Kontradiksi "rapi"** (R2 B2) diselesaikan di `desain/konten-statis.md` §Arti rapi: rapi = keteraturan sistem, bukan simetri/keseragaman; jelas tetap tujuan.
- **Urutan bentrok**: user > merek workspace > dasar ini > contoh/preset, dengan catatan bahwa urutan otoritas repo pemakai tetap berlaku.
- **Bertanya** dari lima format berbeda (R2 B10) dilebur: ronde (L09) dibatasi 3 pertanyaan (D08, L02), rekomendasi per pertanyaan, berhenti setelah brief.
- **Angka**: semua berlabel bawaan atau panduan; ambang kontras WCAG satu-satunya angka yang berstatus batas keterbacaan.
- **Oklusi huruf**: D04 menyebut ≤ 20 %, D06 menyebut ≤ 10 %; ditulis sebagai rentang panduan "sekitar ≤ 10 sampai 20 %" di `video/lapisan-kedalaman.md`.
- **"2,5D empat lapisan"** (motion-graphic `RETRO.md`, revisi Irfan 11 Nov) tidak didefinisikan di mana pun; tidak ditebak. Model di sini: tiga lapisan + lapisan depan opsional.
