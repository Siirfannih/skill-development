---
name: script-workshop
description: "Menulis konten Irfan dari ide sampai naskah siap take: script reels/video, carousel, caption, thread, ideasi, dan hook, untuk Jadisatu maupun akun pribadinya. Pakai setiap kali Irfan minta ide konten, hook, naskah, carousel, caption, atau merevisi tulisan, walau permintaannya singkat (\"bikinin script reels soal UMKM\", \"hook-nya kurang nendang\")."
---

# Script workshop (Irfan)

Untuk teknik lintas merek yang belum jelas, pilih satu bagian di `../../curriculum/SKILL.md`. Jika sudah jelas, lewati materi belajar. Segmentasi, 5W1H, Trojan Horse, demo satu hal dan uji hipotesis dapat dipakai lintas proyek. Suara, pengalaman dan penawaran di bawah khusus konteks merek terkait.

Satu skill untuk semua tulisan konten Irfan. File ini alur kerja + aturan mutlak. Rasa dan contoh ada di `guide/` (buka folder urusan yang sedang dikerjakan saja). Naskah video yang sudah final diteruskan ke `motion-graphic`.

Menggantikan `irfan-content-engine`. Pola kesalahan yang dihindari ada di `guide/hindari/`.

## 1. Aturan mutlak (sedikit, karena pernah merusak)

1. **Jangan mengarang pengalaman, data, atau fitur.** Yang tidak Irfan alami ditulis sebagai hipotesis/pertanyaan, bukan "ternyata…". Fitur & penawaran hanya dari `guide/produk/FAKTA.md`, repo produk yang ditunjuk di sana, atau kata Irfan di sesi. Cari di sana dulu; tidak ketemu → tanya, jangan menebak.
2. **Riset dulu, baru tanya.** Hipotesis Irfan divalidasi lewat web search sebelum menulis (tanpa akses web: tandai klaim `[perlu data]`, jangan dikarang); setiap klaim angka/fakta punya sumber yang bisa diklik. Tanya Irfan hanya yang tidak bisa diriset (pengalaman pribadinya, keputusan).
3. **Evaluasi diri sebelum menunjukkan draft.** Jalankan cek di §4 dan tulis temuan + perbaikannya. Jangan menutup dengan meminta pujian ("udah dapet banget kan?") atau bagian "kenapa skrip ini bagus".
4. **Kalau Irfan bilang ada yang kurang tanpa merinci, cari sendiri dulu**: sebut apa yang kurang + cara memperbaikinya, baru tanya bila masih ragu.

Selebihnya di `guide/` adalah arah, bukan aturan: pilih bebas asal bisa jelaskan alasannya satu kalimat. Ragu antara hook berani vs aman → ambil yang berani, lalu uji.

## 2. Alur

| # | Langkah | Buka | Selesai jika |
|---|---|---|---|
| 0 | Muat konteks | `guide/produk/FAKTA.md`, `content-ops/lanes/<jalur>.md` (jalur Jadisatu / Siirfan / affiliate); merek lain yang punya `projects/<slug>/KONTEKS.md` di ops-report (mis. Tuntunly) memakai KONTEKS itu sebagai pengganti FAKTA dan lane: fakta, larangan, voice, dan audiens. Semua merek Irfan memakai `funnel-konten` (`~/.ops-report/agents/skills/marketing/funnel-konten/`) | Jalur (Jadisatu / Siirfan / affiliate), format, durasi, CTA jelas; tahap funnel dari baris `TAHAP FUNNEL` dan `CTA DIIZINKAN` di brief. Brief tanpa baris itu: tulis `tahap: tidak disebut` di draf dan pakai aturan TOFU |
| 1 | Riset & validasi | `guide/riset/` | Hipotesis diuji: data mendukung / membantah / campur, dengan link |
| 2 | Gali cerita Irfan | `guide/suara/` | Hanya hal yang tidak bisa diriset; maks 3 pertanyaan berpilihan + rekomendasi |
| 3 | Sudut & hook | `guide/audiens/`, `guide/hook/` | kandidat secukupnya (bawaan ≥ 5), digugurkan dengan alasan satu baris, 2–3 terbaik + rekomendasi |
| 4 | Draft | `guide/struktur/` + pola naskah dari video referensi: `../motion-graphic/cookbook/INDEX.md` kategori `script` (kerangka beat dipinjam, kalimat ditulis baru dari cerita Irfan; cara memakai referensi: `guide/struktur/` §Memakai video referensi) | Carousel atau reels; tiap bagian punya jembatan ke bagian berikut |
| 5 | Evaluasi diri | §4 di bawah + `guide/hindari/` | Semua cek dijawab; perbaikan sudah diterapkan |
| 6 | Kirim | — | Draft + catatan evaluasi singkat + sumber + maks 2 pertanyaan yang mengubah langkah berikutnya |

Proyek video panjang: simpan di `projects/<proyek>/` (DECISIONS, INSIGHTS, HOOKS, SCRIPT). Konten harian: cukup `content-ops/pieces/`.

## 3. Bertanya

- Maks 3 pertanyaan per ronde, pilihan berhuruf + rekomendasi + alasan satu kalimat. Irfan cukup jawab "1A 2C".
- Jawaban Irfan dicatat verbatim sebelum dikembangkan. Insight yang muncul saat ia menolak opsi juga dicatat.
- Devil's advocate (`working-with-irfan` §2a) untuk masukan yang mengubah arah.

## 4. Evaluasi diri (wajib sebelum kirim)

- [ ] Ada kalimat yang mengaku pengalaman/temuan yang tidak Irfan miliki? → ubah jadi hipotesis/pertanyaan.
- [ ] Setiap fakta/angka punya sumber? Yang tidak → hapus atau tandai `[perlu data]`.
- [ ] Hook: sudah berapa banyak konten membuka dengan kalimat serupa? Kalau "banyak" → cari sudut lain (`guide/hook/`).
- [ ] Hook menyentuh semua audiens target (follower & non-follower; di jalur Jadisatu juga pemilik & pembangun bisnis kecil; merek lain: persona/sel di brief dan KONTEKS)? (`guide/audiens/`)
- [ ] Baca keras berurutan: ada perpindahan bagian yang putus/tiba-tiba? Tambah jembatan.
- [ ] Fitur & penawaran sesuai `FAKTA.md` (merek lain: KONTEKS), termasuk penawaran gratis yang relevan? Tahap yang belum boleh menyebut produk: nol sebutan produk.
- [ ] Kata haram & pola AI dari `guide/suara/` dan lane terkait?
- [ ] Baca tiap kalimat atau slide sebagai penonton awam: kata kunci milik topik (bukan kata universal), tanpa aforisme bertitik atau titik dua di kalimat lisan, tiap kesimpulan punya sebab, penutup sesuai tujuan konten? (E23–E26)
- [ ] Mengalir seperti Irfan ngobrol, bukan fragmen bertitik? Storytelling jadi satu cerita utuh?
- [ ] Durasi: 2,5–3 kata/dtk VO Indonesia; durasi per bagian tertulis.
- [ ] Kartu 5W1H terisi, dan dari hook saja pembaca tahu siapa yang disasar + value-nya? (E16)
- [ ] CTA dan sebutan produk sesuai tahap: CTA ada di `CTA DIIZINKAN` brief dan aset gratis yang dijanjikan benar-benar ada; daftar CTA per tahap dan syarat followers di `funnel.yaml` adalah default yang boleh ditinggal dengan alasan. Akun baru: value dulu, CTA save/follow/kirim, bukan meminta cerita atau komentar. Tipe CTA dari funnel; kalimatnya tetap mengikuti `guide/suara/` (sebut value berikutnya secara spesifik, bukan "follow untuk tips"). (E18)
- [ ] Draf membawa front matter (`---`) dengan medan `tahap`, `merek`, `cta` (dan `cell` + `masalah_sel` bila sel bernama), lalu `python3 ~/.ops-report/agents/skills/marketing/funnel-konten/scripts/funnel_cek.py <draf.md> --merek <slug>` tanpa GAGAL; TANDA diperbaiki atau dijawab di medan `menyimpang` dengan alasan. Hasilnya ditulis di catatan evaluasi.
- [ ] Set ide: ≥ 7 jenis konten, ≤ 3 per jenis, ≤ 20 % penawaran, maks 1 angka per konten? (E17, E19, E20)

## 5. Struktur

```
script-workshop/
├── SKILL.md          alur + aturan mutlak (file ini)
└── guide/
    ├── riset/        validasi hipotesis, sumber, cara membingkai bila data tipis
    ├── audiens/      lapisan penonton, follower vs non-follower, pemilik vs pembangun kecil
    ├── hook/         rumus hook, pola yang ditolak Irfan, cara memberi skor
    ├── suara/        suara Irfan, kata & pola haram
    ├── struktur/     reels, carousel, caption; jembatan antar bagian; durasi
    ├── produk/       FAKTA.md: fitur & penawaran Jadisatu yang boleh diklaim
    └── hindari/      pola kesalahan berulang
```
Bedah video referensi untuk editing: `motion-graphic` (`references/taste-workflow.md`, `guide/referensi/`), bukan skill ini.
