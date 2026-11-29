# AUDIT devil's advocate · Tuntunly Vox ep01

Penilai: agen pembuat sendiri (tidak ada penilai independen; dicatat jujur). Bahan: contact sheet 2 fps tiap draft, 21 still beat ukuran penuh, `qc/frame_audit/*/tahan` (1 frame tenang per detik, 57 detik), strip 30 frame/detik di setiap tanda LOMPAT, sanding dengan sheet referensi (`qc/sanding.jpg`).

## 0. Arah (devil's advocate atas brief)
- **Inti:** Tuntunly memakai gaya explainer vektor datar ala Vox dengan formula Soalnya Gini.
- **Steelman:** referensi Irfan memang Vox-like (0 potongan keras, medan warna, grain, benda merakit diri); gaya ini murah dibuat ulang dari kode dan konsisten per episode.
- **Penonton awam:** paham di detik pertama? Ya bila tiap beat punya satu benda yang bergerak sesuai kalimat. Risiko: diagram 1 km di 9:16 jadi pita tipis → kecil di HP (diperbaiki dengan potong-zoom).
- **Skeptis pintar:** "ini cuma slide berwarna". Jawaban: kamera diam memang ciri referensi; yang membuatnya bukan slide adalah benda yang bekerja (batas wilayah dihitung dari posisi gerobak, bukan animasi hias).
- **Fakta:** Hotelling 1929 ("Stability in Competition") benar; naskah tidak diubah.
- **Pre-mortem:** gagal bila terasa template (layout sama berulang) atau benda tidak masuk akal (gerobak jatuh dari langit). Keduanya ditemukan dan diperbaiki di bawah.
- **Putusan:** pakai dengan perbaikan (potong-zoom, logika dunia).

## 1. Putaran 1 — draft v1 (contact sheet 2 fps + still) → perbaikan
| # | Dimensi | Temuan (bukti) | Sebelum | Sesudah |
|---|---|---|---|---|
| 1 | Teks kinetik | Semua kata frasa ikut berwarna aktif (still a, 2,5 dtk "saingan kamu" dua-duanya bakar) | jendela aktif = s..e+0,12 (tumpang tindih) | satu kata aktif: dari onset sampai onset kata berikut |
| 2 | Tipografi | Label ¼ ¾ JetBrains Mono jatuh ke glyph fallback kecil | "¼" "¾" | "1/4" "3/4" |
| 3 | Komposisi | Benda kecil di medan besar (pembuka: gerobak ±21 % lebar; Hotelling, peta, rumah kecil) | gerobak 230 px, tokoh 250 px | gerobak 310 px, tokoh 330 px; peta ×1,35; rumah/pin ×1,5 |
| 4 | Warna | Payung pink hilang di medan pink (close-up) | medan pink | medan kuning merek (D-010) |
| 5 | Logika dunia | Gerobak B jatuh dari langit (f72–102) dan jalurnya menembus teks | jatuh gravitasi 1100 px | didorong masuk dari kanan oleh penjualnya (jalan + dorong), berhenti di "persis"; di diagram A/B masuk dari tepi (D-008) |
| 6 | Kamera/ritme | Diagram lebar yang sama 8–30 dtk (audit inversi 2 & 5) | 1 bingkai 22 dtk | 6 potong-zoom C20 pada kata ganti ide (D-009); bingkai terpanjang kini 9,5 dtk dengan peristiwa ±1/dtk |
| 7 | Placeholder | Kertas Hotelling kosong 36,0–37,9 dtk (NEGATIF 4) | kertas kosong, garis baru di "nulis" | kertas mendarat sudah berisi model; "nulis pola" = panah ke tengah |
| 8 | Teks | Frasa sisa satu kata di tengah kalimat ("plus sebagian orang di" / "tengah.") | potong tiap 4 kata | frasa boleh 5 kata bila kata ke-5 menutup kalimat |
| 9 | Peta | Jeda kosong 41,5–42,5 dtk (pin saja) | jalan di 42,8 | jalan menggambar di 41,95 |
| 10 | Penutup | Rumah tampak atas ambigu (kotak coklat); 1,7 dtk akhir diam | RumahAtas | RumahIkon (bahasa ikon sama dengan pin), pin melonjak di "juga?" |
| 11 | Audio | 12 pasang SFX < 100 ms (sfx_density) | 77 cue | 70 cue, 0 tumpang (pasangan digeser/dibuang; "Nempel" satu bunyi) |
| 12 | Audio | True peak −0,6 dBFS; VO sempat dipangkas 0,22 dB | SFX/musik mengalah ke −1,2 | SFX dan musik mengalah ke −1,8 dBFS; VO 0 dB pangkas; TP −1,0 |

## 2. Putaran 2 — semua frame (`qc/frame_audit`, 1689 frame) → perbaikan
| # | Temuan (detik) | Perbaikan |
|---|---|---|
| 13 | Kepala penjual tertutup kanopi di close-up (15,7–19,3) | penjual x 390 → 215, gerobak 600 → 650 |
| 14 | Pin toko jatuh menembus teks "Nah, di dekat rumahmu" (53,3–54,4) — tabrakan, NEGATIF 5 [mutlak] | pin muncul di tempat dengan pegas |
| 15 | Pin menggantung di udara 41,5–47,3 | pin menunggu di tepi jalan (menapak peta) |
| 16 | Detik mati (frame-diff) 38, 39, 56 | tangan menulis ±16°, pose menunjuk kertas 39,25; cincin titik ramai berdenyut di penutup. Sisa: 38–39 tetap di bawah ambang heuristik (benda kecil), 56 = ekor 0,3 dtk |

## 3. Per dimensi (keadaan akhir)
- **Tipografi:** satu keluarga Geist (700 isi, 800 hero, 300 italic kunci) + JetBrains Mono hanya label angka. Teks 84 px @1080, hero 168, "Nempel." 260. 0/1611 frame berteks keluar area aman (atas 210, bawah 400, sisi 72).
- **Warna:** medan krem 67 % durasi (38,0 dari 56,3 dtk), bakar, kuning, hijau tua bergantian per ide. Kontras semua blok teks lulus (Lc terendah 58,9 = teks besar di bakar). Gerbang warna menandai pasir/pink/kuning sebagai "nyasar" karena palet.json alat hanya menyimpan 5 peran; semuanya token kit.
- **Layout/komposisi:** satu pemimpin per beat; diagram lebar diselingi bingkai dekat; tidak ada 3 frame berurutan dengan tata letak sama di sheet 1 fps.
- **Transisi:** wipe 4, iris 3, kolaps 2, potong-zoom 6; setiap transisi pada ganti ide; LOMPAT otomatis hanya di puncak transisi.
- **Kamera:** diam di dalam bingkai (REF-SPEC); guncang 7 px hanya di "Nempel" dan 5 px saat B menempel lagi.
- **Logika dunia:** gerobak/orang menapak pasir dengan bayangan kontak; gerobak bergerak hanya didorong penjual (roda berputar sesuai jarak); laut/pasir/penggaris diam.
- **Selera minimal / referensi:** tanpa gradien, tanpa outline, tanpa glow; grain kertas diam. Selisih dari referensi: referensi punya lebih banyak "benda pahlawan" besar di tengah; diagram kita lebih horizontal (konsekuensi 9:16 + naskah posisi).

## 4. Kelemahan yang tersisa (tidak diperbaiki)
- Gerbang suara audio_order gagal ("tuh" ×3 sebagai sampah, 16 jeda 0,15–0,20 dtk): VO tidak boleh diubah (brief), sama dengan ep01 (ADDENDUM-2).
- Musik bed terdengar "dreamy/ambient, agak melankolis" (earshot), bukan lo-fi seperti referensi; lisensi belum diverifikasi.
- Pembeli di bingkai dekat berdiri di antara gerobak (ramai). Rumah penutup memantul (pegas lentur) agak kartun.
- Penilai = pembuat; tidak ada mata kedua.

---

# AUDIT v2 · devil's advocate frame-per-frame (28 Nov 2026, task 20261128-tuntunly-vox-ep01-v2)

Penilai: agen pembuat (satu penilai, tidak ada mata kedua; dicatat jujur). Bahan: 21 still beat per putaran, draft penuh (sheet 2 fps), `qc/frame_audit` v2 (57 frame tahan + strip 30 f di setiap LOMPAT), `out/banding-v1-v2.jpg`, `qc/sanding.jpg`.

## 0. Arah (devil's advocate atas brief koordinator)
- **Inti:** satu gaya Tuntunly yang dipakai terus = tokoh/benda dari pustaka skill, bukan gambar per episode.
- **Steelman:** pustaka sudah 6 putaran kritik (VX01-VX13); memakainya membuat episode berikut murah dan konsisten.
- **Skeptis:** tokoh yang lebih detail membuat diagram 1 km makin ramai. Jawaban: pembeli 11 -> 7, orang lebih besar, satu potong-zoom tambahan; kerumunan tetap ≤ 7.
- **Pre-mortem:** gagal bila (a) tiang payung menembus kepala / payung menutup wajah, (b) peta tetap ikon kecil, (c) teks bertabrakan dengan benda yang kini lebih besar. Ketiganya ditemukan di putaran 1 dan diperbaiki.

## 1. Putaran v2-1 (still pertama + draft) -> perbaikan
| # | Dimensi | Temuan (bukti) | Sebelum | Sesudah |
|---|---|---|---|---|
| 1 | Logika dunia | Kanopi payung menutup kepala pembeli di bingkai dekat (still uji t22/t29) | kanopi di 596 satuan | kanopi di 700 satuan, kepala terlihat |
| 2 | Komposisi | Diagram lebar masih pita bawah; laut naik ke pita teks di zoom 2,4 | laut 840, zoom 2,4 | dunia naik 80 px, zoom maks 2,1, titik dunia 1170 -> layar 1520 (laut ≥ 659 px) |
| 3 | Logika dunia | Tiang payung menembus kepala penjual A (b02); penjual B hanya tangan di tepi frame | penjual di belakang tiang; B tampak samping terpotong | dua penjual tampak depan di belakang gerobak, 130 px dari tiang; B melangkah (pinggul berayun) saat mendorong |
| 4 | Warna | Cincin titik ramai multiply jadi coklat keruh di atas sekolah kuning (b17) | multiply 0,28 | campuran solid `mix()` di belakang bangunan |
| 5 | Layout | Ikon tampak atas rumah terbaca kotak (b17), sekolah blok kuning | RumahAtas/SekolahAtas | ikon tampak depan `Rumah` 160 px x3, `Sekolah` 440 px |
| 6 | Skala | Minimarket 420 px, separuh atas kosong (b16) | 420 | 470 px (pasangan selebar frame) |
| 7 | Kamera/ritme | Bingkai lebar 6,2-15,7 dtk tanpa ganti skala | 1 bingkai | potong-zoom s 1,6 di 13,55 dtk ("jalan ke yang paling dekat"): dua gerobak + pita wilayah tetap terbaca; iris mikir dihitung ulang di bingkai itu |
| 8 | Tokoh | Pose "loh" = tangan di kepala, terbaca peregangan (b07) | target tangan (±190, −330) | tangan terbuka setinggi dada (±250, −190) |
| 9 | Skala | Penjual di diagram (250) tampak lebih kecil dari pembeli padahal lebih dekat kamera | 250 | 290 |

## 2. Putaran v2-2 (semua frame `qc/frame_audit`, 1689 frame) -> perbaikan
| # | Temuan (detik) | Perbaikan |
|---|---|---|
| 10 | 41,6-41,8: toko menyusut sampai hilang lalu pin muncul (4 f kosong), terbaca hilang-muncul, bukan berubah | pin muncul saat toko masih 75 % (susut > 0,25, pegas +3/+4 f) |
| 11 | Pin menunggu di x 150/930 terlalu ke tepi, peta kosong di tengah | 190/890 |
| 12 | `motion_lint`: seed idle `i * 0,7` terbaca stagger rata | ditandai `motion-ok` (biji idle, bukan jeda) |

## 3. Per dimensi (keadaan akhir v2)
- **Tipografi:** Geist 700 96 px (dari 84), hero 168, raksasa 260, aksen 300 italic, mono 48. Semua kalimat di y 430; teks_cek 21 still: tidak ada tanda; 0/1614 frame berteks keluar AMAN.
- **Warna:** medan krem/bakar/kuning/hijau tua sama dengan v1. Kontras 36 blok teks lulus (Lc 59,1-; WCAG min 3,95 = teks besar). "Warna nyasar" cek-warna = pasir/pink/kuning token (palet.json alat hanya 5 peran), sama dengan v1.
- **Layout/komposisi:** satu benda fokus besar di pembuka (gerobak 330 px), mikir (penjual 880 px), hotelling (papan 760 px + ekonom 860 px), minimarket (toko 470 px), penutup (rumah 430 px); diagram mengisi 760-1450 px.
- **Transisi:** sama dengan v1 (wipe 4, iris 3, kolaps 2) + 7 potong-zoom; 16 LOMPAT otomatis semuanya puncak transisi / toko -> pin.
- **Kamera:** diam di dalam bingkai; guncang hanya di "Nempel" dan B menempel lagi.
- **Teks kinetik:** sama mekaniknya; satu kata aktif; tidak ada teks menabrak benda (benda di bawah y 600 di semua bingkai).
- **Logika dunia:** penjual memegang pegangan gerobak (IK `handPositions`), kaki melangkah saat mendorong/menarik, papan tumbuh dari paku (tidak jatuh), semua menapak dengan bayangan kontak.
- **Detik mati:** dengan teks hanya dtk 56 (ekor 0,3 dtk); tanpa teks beberapa detik hanya idle napas (<3°) karena idle pustaka lebih halus dari Puppet (qc/detik_mati.txt).

## 4. Kelemahan yang tersisa
- Bingkai lebar pantai (6-13,5; 19,3-21,4; 25,5-28,5; 30,3-34) masih lebih kecil daripada "satu benda besar" referensi: orang 260 px. Memperbesar lagi membuat 7 orang bersentuhan.
- 41,7-43,8 dtk peta masih berisi jalan + dua pin saja (benda berikut terikat kata "sekolah").
- Bingkai dekat pantai tetap ramai (pembeli di belakang gerobak).
- Pose "loh" terbaca agak seperti mengangkat bahu; pustaka tidak punya ekspresi wajah selain mata titik/senyum.
- Audio sama persis dengan v1 (md5 aliran audio identik): gerbang audio_order tetap GAGAL karena alasan v1 (VO tidak boleh diubah); musik belum diverifikasi lisensinya.
- Penilai = pembuat.

---

# AUDIT v3 (29 Nov 2026, task 20261128-tuntunly-vox-ep01-v3, claude2/Opus)
Dasar: v2 (`6e678ccf`) + pustaka vox-vector-draw r9. Bukti: `qc/cek/v3-*` (cek geometri per beat), `qc/stills`, `qc/draft.mp4`, `qc/frame_audit/*/VERDICT.md`, `out/banding-v2-v3.jpg`.

## Putaran revisi sebelum final (dari cek geometri + still + draft)
| Putaran | Temuan (bukti) | Perbaikan |
|---|---|---|
| v3-0 | tokoh 500 px di penggaris 960 px: penjual di sisi luar gerobak keluar frame (EDGE); tiang payung menembus kepala | penggaris 740 px, penjual 420, pembeli 380, gerobak 210 |
| v3-1 | kepala pembeli0 tertutup penjual A (HEAD); pejalan "rugi" tersembunyi di belakang penjual; tangan "loh" keluar tepi kiri; label 1929 terpotong; label 3/4 menabrak "1 km" | kaki pembeli 130 px lebih tinggi; pejalan di baris depan; tangan loh 0,24-0,25 H; label di v 0,8; label 1/4 3/4 di atas penggaris |
| v3-2 | Mikir: pose tunjuk hanya 5 frame (tertimpa pose pegang); jari menyentuh tiang; peta 42,8 dtk kosong di bawah jalan | tunjuk mulai 5 f lebih awal, pegang di fGeser; target jari 50 px sebelum tiang; jalan 290 px di 1500, rumah ke atas jalan |
| v3-3 | B "mundur" hanya sampai 0,75 (tidak terbaca "ke ujung"); kepalan "pegang" tidak sampai pegangan (pegangan 0,33 H) | B ke 0,86, penjual B boleh terpotong tepi kanan di beat itu; dorong tampak samping + handAt, pegangan close-up 360 satuan (`tinggiPegangan`) |

## Devil's advocate per dimensi (v3)
| Dimensi | Steelman v3 | Serangan terkuat | Putusan |
|---|---|---|---|
| Tipografi | tidak disentuh (96 px, y 430, aksen Geist italic) | - | tetap |
| Warna | laut diredam 38 % ke medan (bidang jauh), papan bingkai tinta = kontras tertinggi di beat Hotelling; kontras 38 blok teks 0 gagal (Lc min 59,1, WCAG min 3,95) | laut redam di krem jadi lavender, bisa dibaca "senja" (VX23 untuk langit) | diterima; laut bukan langit, medan krem tetap; dicatat |
| Layout | horizon 900 (0,47 H), dua baris kedalaman, satu fokus per beat | pita 600-850 di bingkai lebar hanya latar (lolos kosong.py dengan zona teks 600) | lulus |
| Komposisi | pembeli 7 x 260 -> 5 x 380, penjual 290 -> 420; peta: lebih sedikit (2 rumah), lebih besar | lebar 9:16 tetap memaksa tokoh < 0,25 H di bingkai lebar; tiang payung melintas di depan badan pembeli di zoom | dicatat sebagai kelemahan; alternatif (pembeli di luar penggaris) merusak logika "tersebar rata" |
| Transisi | tidak disentuh (wipe/iris/kolaps); iris dihitung ulang dari bingkai baru | - | tetap |
| Kamera | zoom maks 2,1 -> 1,6 karena tokoh sudah besar; satu titik dunia (y 700) selalu di layar y 600 | 1,4 di 13,55 dtk lebih lemah dari v2 1,6 | diterima: dua gerobak harus masuk bingkai |
| Teks kinetik | tidak disentuh | - | tetap |
| Logika dunia | pembeli di tengah persis = belum memilih (netral); penjual mendorong lewat pegangan; pejalan berhenti di depan gerobak; skuter ada pengendaranya | papan tulis muncul "membesar" (rakit), bukan dipasang | diterima (bahasa rakit kit) |

## Cek geometri (`kit/alat/cek-vox.mjs`, padanan `render.mjs --check` + kosong.py zona teks 600), 19 still
LULUS 11: pembuka, zoom 1,4, empat pose Mikir + dua geser, dua Hotelling, peta ramai, peta incar, rumahmu.
GAGAL 8, dengan alasan (bukan diabaikan diam-diam):
- TOUCH (54 baris, semua di diagram pantai): lengan penjual baris depan menimpa pembeli baris belakang / pejalan. Ini tumpang tindih kedalaman, bukan sentuhan; check.js tidak mengenal baris kedalaman. Dilihat di still: terbaca di depan-belakang.
- SCALE pembeli2/3 48-56 %: tinggi kepala diukur dari piksel; pembanding terbesar = kepala berhijab (pembeli0). Semua pembeli tinggi 380 px yang sama. Positif palsu.
- KOSONG peta 42,8 dtk (pita 0-1024): sepertiga atas kosong sampai "sekolah" (43,87). Kelemahan yang tersisa, lebih kecil dari v2 (skuter 760 px mengisi tengah).
- b13 EDGE penjual B: sudah ditandai `cropOk` hanya saat B di ujung (x > 760), disengaja.

# AUDIT v4 · devil's advocate (kamera + teks kinetik) — penilai = pembuat
**Putaran revisi sebelum final: 1** (D-036) + 1 perbaikan metrik (hotelling pusat-y) + 1 perbaikan teks whip.

1. **Inti masukan:** kamera harus terasa hidup dan berkedalaman, teks lebih berani. **Steelman:** v3 memakai potong-zoom keras di bingkai diam; penonton merasakan "slide". Lapis + PCHIP memberi gerak tanpa mengorbankan dunia yang diam.
2. **Penonton awam:** apakah gerak mengganggu baca? Teks ikut kamera hanya k 0,15 (geser ≤ ±18 px pada pan terbesar, membesar ≤ 7,7 % pada zoom 1,64), zoom maks 1,64. Risiko: dorong pantai2 21,25-22,2 bersamaan dengan kata baru — gerak 0,95 dtk, mendarat di "tengah".
3. **Skeptis pintar:** "parallax di diagram datar itu palsu." Benar sebagian: di pantai hanya laut (k 0,45) dan bibir pasir (k 1,3) yang beda lapis; tokoh, pasir, penggaris satu bidang (kaki tidak meluncur). Kedalaman terasa di dorong/tarik pembuka, pantai, hotelling (papan 0,95), rumahmu (seberang jalan 0,85). Peta tampak atas = satu bidang, tanpa parallax (jujur: zoom saja).
4. **Kamera bolak-balik (pelajaran Soalnya Gini):** 10 balik arah, semuanya setelah tahan ≥ 0,3 dtk dan bermotif (tarik mundur "Terus, terus", ikut gerobak, ikut pejalan). Yang paling dekat batas: pembuka 3,93 (tahan 0,33) dan rugi 52,1 (tahan 0,3) — drift arah sebaliknya sangat kecil; bila Irfan merasakannya, ratakan drift (ubah 1 waypoint).
5. **Pre-mortem:** (a) tarik mundur 25,25-26,1 dtk cepat (0,81 ln/dtk) dan bisa terasa sentak; (b) whip tunggal mungkin terasa asing di video yang semua transisinya bidang warna; (c) serif aksen bisa dianggap "keluar merek" (Geist) — itu sebabnya D-031 berstatus usul; (d) penjual tetap terpotong separuh di tepi saat dorong 1,35-1,64 (badan masuk, tidak lagi hanya tangan).
6. **Teks kinetik:** pop kunci 1,28 → 1 tanpa overshoot (land); mask vertikal saja supaya pop tidak terpotong samping; maks 2 baris di semua still; "Nempel." dan "Yang rugi?" 260 px muat di 936 px (2 baris untuk "Yang / rugi?"). Kekurangan: kata kunci masih dipilih manual (`KUNCI`), beberapa frasa punya 0 kata kunci.
7. **Pantai ramai (butir 3):** 7 → 5 (v3) → 3 pembeli, laut 52 %, satu baris belakang bersih; pembeli tengah = hero saat dorong. Templat r11 tidak dipakai (D-037).
**Putusan sendiri:** layak diserahkan sebagai "siap ditinjau"; kreatif PASS hanya dari Irfan. Yang tidak dicek di v4: frame_audit, sanding, cek-warna serif, telinga (audio tidak didengar agen).
