# Tuntunly Vox · resep gaya (pakai ulang tiap episode)

Explainer vektor datar 9:16 ala Vox dengan formula Soalnya Gini: **kamera berlapis yang bergerak satu arah per beat (v4, §5), medan warna solid bergantian, grain kertas, benda merakit diri, kata VO muncul tepat di onset, SFX di setiap gerak.** Contoh hidup: `../remotion/src/ep01/`. Tokoh dan benda dari pustaka skill `claude/vox-vector-draw` (v2). Angka dan alasannya: `../REF-SPEC.md`.

## 1. Isi kit
| Berkas | Isi | Aturan |
|---|---|---|
| `tokens.ts` | `MEREK`, `TURUNAN` (medan bakar/hijau tua, pasir, kulit), `MEDAN` (latar + tinta + warna kata aktif yang lolos kontras), `HURUF`, `AMAN` (safe area 9:16), `SKALA`, `WAKTU`, `GRAIN` | satu-satunya tempat hex/ukuran |
| `gerak.ts` | `pegas` (snappy/normal/berat/lentur), `rakit`, `jatuh`/`jatuhKe`, `squash`, `geser`, `langkah` (rangkaian posisi), `orbit`, `gambarGaris` (dashoffset), `duplikasi` (1→banyak, jeda `react` tidak rata), `napas`, `guncang`, `f()` | murni dari frame; kurva dari `curves.ts` (toolkit) |
| `vox.ts` | **satu pintu ke pustaka skill** `claude/vox-vector-draw/lib` (re-export semua) + `TEMA` (tema tuntunly pustaka, `green` = hijau merek penuh) | episode tidak mengimpor pustaka langsung |
| `Orang.tsx` | tokoh = `Character` pustaka: `Orang` (Character + `idle`, seed per orang), `POSE` (pustaka: stand point wave think read meditate sitType sitRead walk + kit: kaget lesu dorongDepan menulis sorak), `dorong(fase)`/`pegang` (tampak samping di pegangan), `poseDi()` (blendPose + spring), `PEMERAN` (penjualA pink, penjualB hijau, ekonom, 7 pembeli beda build/kulit/rambut/baju) | asal = telapak kaki; ganti front↔side hanya tertutup gerak cepat/potongan |
| `Benda.tsx` | benda dengan resep objek pustaka (asal tengah-bawah, satu bayangan datar, satu sorot, detail tipis): `Gerobak` (+`peganganGerobak`), `Toko` (= `Shop` pustaka), `Rumah`, `Sekolah`, `PinToko`, `Papan`, `RumahAtas`, `SekolahAtas`, `Batu` | warna hanya lewat `useTheme()`; tanpa hex |
| `Puppet.tsx` | **USANG (v2, D-012)**: tokoh boneka v1, hanya untuk membaca ulang v1 | jangan dipakai |
| `KineticText.tsx` | `potongFrasa()` (≤ 4 kata, +1 bila menutup kalimat), `KineticText` (naik dari mask vertikal, satu kata aktif, kunci = serif italic 1,16x + pop 1,28→1 (v4), keluar naik), `Label` (mono, diketik 2 f/huruf) | teks = naskah, bukan kata ASR |
| `Transisi.tsx` | `Adegan` + `klipMasuk` (wipe 4 arah, iris = dorong ke titik), `klipKeluar` (kolaps: medan → bentuk), `dorongKe` | transisi hanya pada ganti ide; potongan = klik, wipe/iris = whoosh |
| `Kamera.tsx` (v4) | `jalur()` PCHIP per adegan (zoom di ruang log), `Panggung` + `Lapis k`, `K` (faktor lapis baku), `keLayar`/`cssLapis`, `whipPan` (C07), `balikArah`/`overshoot` (metrik) | lihat §5; Grain TIDAK lewat kamera |
| `alat/metrik-kamera.mjs` (v4) | balik arah zoom/pusat per adegan + lama tahan + overshoot + kecepatan maks | 0 GAGAL sebelum render final |
| `Grain.tsx`, `Huruf.tsx` | lapis kertas (tile `public/kit/kertas.png`, multiply 0,15, diam); pemuat Geist + JetBrains Mono | Grain paling atas |
| `sfx-peta.json` | peristiwa → file + level (dB dari median ucapan) + jangkar (onset/puncak); musik bed | satu peristiwa = satu file |
| `alat/mix.py` | VO + SFX (dari cue) + musik → `mix.wav` + stem; SFX & musik mengalah ke −1,8 dBFS, VO tidak disentuh | |
| `alat/render-ep.sh` | pembungkus `render.sh` (bundle dibuat ulang bila kit berubah) | |
| `alat/buat_grain.py` | membuat tile kertas seamless | sekali per proyek |

## 2. Episode baru (urutan)
1. **Bahan:** `naskah.md` + VO final (`audio/vo.wav`) + words json. Jangan TTS ulang.
2. **Kata:** selaraskan naskah ↔ timing (difflib, seperti `ep01/kata.json`): teks layar memakai ejaan naskah.
3. **Director pass:** tulis `GAP.md` (garis abstrak → mekanisme yang digambar, celah referensi, 2 titik buta) sebelum menggambar.
4. **Beat:** `epNN/waktu.json` = daftar adegan (`mulai`, `medan`, `masuk`, `keluar`) + kamus peristiwa `t` (detik = onset kata). Satu medan per ide; krem ≥ ±60 % durasi; ganti medan/bingkai ≤ ±4 dtk; satu pemimpin per beat.
5. **Tokoh & benda (v2):** bungkus isi SVG adegan dengan `<VoxTheme theme={TEMA}>`; orang = `<Orang {...PEMERAN.x} pose={poseDi(fr, …)} frame={fr} seed={…} />`, benda = `kit/Benda.tsx` atau objek pustaka lewat `kit/vox.ts`. Benda baru: tambahkan ke `kit/Benda.tsx` dengan resep pustaka (SKILL.md §4), render, lihat 100 %, cek VX01–VX13. Grain: hanya `kit/Grain.tsx` (jangan tambah `Grain` pustaka; satu grain per frame). Ukuran: satu benda fokus 40–60 % lebar frame; orang di diagram lebar ≥ 260 px, di close-up 800–900 px; ≤ 7 orang per kerumunan.
6. **Adegan:** komponen per adegan, semua posisi = fungsi frame global dari `waktu.json` (dunia kontinu lintas adegan). Benda menapak, bergerak karena ada yang mendorong/berjalan; yang diam tetap diam. Diagram lebar 9:16 → potong-zoom (bingkai dekat) pada kata ganti ide.
7. **Teks:** `FRASA` dari `potongFrasa`; kalimat 96 px di SATU posisi y (430, sepertiga atas, dalam `AMAN`) untuk semua adegan; hero (168) di tengah hanya penanda babak; maks 2 baris; benda tidak naik ke pita teks (y < 600) di bingkai mana pun. `kunci` = kata isi.
8. **SFX:** `epNN/sfx.json` cue `["@kunci", jenis, objek]` → `python kit/alat/mix.py --peta kit/sfx-peta.json --cue … --waktu … --vo audio/vo.wav --keluar audio` → salin `audio/mix.wav` ke `remotion/public/audio/`. Cek tumpang < 100 ms = 0.
9. **Render & QC:** `kit/alat/render-ep.sh . still EpNN b01:45 …` → lihat → `draft` → `frames` + `frame_audit.py` → `teks_cek`, `cek-warna keluar`, `sfx_density`, detik mati, area aman → `final EpNN out/<nama>.mp4`.

## 3. Jangan
Gradien, outline (kecuali garis yang memang benda), glow, bayangan selain kontak dan satu bayangan datar per bahan; `opacity`/`multiply` untuk memudarkan (pakai `mix()` warna solid); tokoh Puppet; maskot hewan; logo/nama merek asli; benda jatuh dari langit tanpa sebab; teks menabrak benda; pelat subtitle; dua bunyi untuk satu peristiwa; crossfade.

## 4. Menunggu keputusan Irfan
Palet turunan (bakar/hijau tua/pasir/kulit), serif untuk kata aksen (v4 default: Instrument Serif italic, D-031; balik dengan `HURUF.aksen.serif = false`), lisensi musik bed (default: belum diverifikasi, jangan publikasi).

> **v3 (29 Nov, pustaka r9):** (a) adegan luar ruangan ikut `references/outdoor.md` pustaka: horizon 0,47-0,55 H, bidang jauh diredam ke medan dengan `mix(warna, medan, 0,38)`, dua baris kedalaman (belakang lebih kecil, kaki ≥ 100 px lebih tinggi). (b) Aksi tangan = `handAt`/`pointAt` dari `kit/vox.ts`, tidak menebak sudut; benda yang dipegang menyesuaikan tangan (mis. `Gerobak tinggiPegangan`). (c) Papan = `Whiteboard` pustaka + `whiteboardSlot().at()` untuk isi. (d) Cek geometri per beat: tulis `qc/cek/adegan.tsx` (SHEETS = adegan pada frame tertentu) lalu `node kit/alat/cek-vox.mjs qc/cek/adegan.tsx qc/cek/<putaran>` (check.js + ramai.py + kosong.py pustaka). TOUCH antar baris kedalaman dan SCALE kepala berhijab = positif palsu yang diketahui; lihat PNG.

## 5. Kamera berlapis dan teks kinetik (v4, pakai ulang tiap episode)
**Bangun per lapis, bukan satu gambar datar.** Tiap adegan: `<VoxTheme><Panggung kam={kamera(id, fr/30)}>` berisi `<Lapis k={K.jauh}>` (laut, gunung, langit berbentuk) → `K.mid` (lantai/pasir yang tepi belakangnya terlihat, seberang jalan) → `K.tokoh` (orang, benda, tanah tempat kaki menapak, label diagram) → `K.dekat` (satu bentuk tenang dekat lensa, opsional). Medan warna = latar `AbsoluteFill` (k 0). Grain di root Video, tidak pernah di dalam Panggung.
- Bidang yang tumpang (laut di balik pasir) diperpanjang ke bawah/samping ±300-400 px supaya parallax tidak membuka celah; semua yang kakinya di tanah satu lapis dengan tanahnya (kaki tidak meluncur).
- Benda yang disentuh tangan (papan + tunjuk) beda k ≤ 0,05.
**Jalur kamera** = `epNN/kamera.ts`: per adegan `{ax, ay, titik: [{t, s, x, y}]}` dalam detik; (x, y) dunia muncul di jangkar layar (ax, ay). Jangkar = tepat di bawah pita teks (y 600) untuk diagram, tengah benda untuk close-up.
1. Satu gerak per beat, mendarat di onset kata yang dimaksud: dorong (≥ 10 %), tarik mundur (reveal), pan ke subjek berikut, drift 2-3 % saat tahan > 1 dtk. Gerak dalam beat 0,9-2 dtk; jangan dua dorong identik berurutan.
2. Balik arah zoom/pan hanya setelah tahan (dua waypoint sama, ≥ 0,25 dtk) dan ada alasan cerita. Tidak ada "hit zoom" naik-turun di batas beat.
3. Tahan kamera selama transisi yang menghitung titik layar (kolaps, iris); titik layarnya dihitung lewat `keLayar(kamera(id, t), 1, x, y)`.
4. Tokoh di tepi saat dorong: badan harus tetap masuk bingkai, bukan hanya tangan (putaran 1 v4: zoom pantai ≤ 1,4 dengan dua penjual di sisi luar).
5. Whip (`masuk: {jenis: "whip", arah: 1}`) hanya untuk ganti topik; frasa adegan lama selesai sebelum pita bergerak; satu cue `whip` di detik potongan.
6. Cek: `node kit/alat/metrik-kamera.mjs remotion/src/epNN/kamera.ts` = 0 GAGAL, overshoot 0; lalu draft + contact sheet 6 fps di tiap gerak besar (lihat sendiri: tanpa tarik balik, tanpa sentak).
**Teks kinetik:** kalimat tetap y 430, maks 2 baris, lapis teks ikut kamera k 0,15 (tipografi hero k 1). Kata kunci (kata isi, ±1 per frasa) = serif italic 1,16x + pop. Satu-dua beat tipografi layar penuh per video pada pertanyaan/puncak (`peran: "raksasa"`, y 900, medan kosong). Teks terjangkar (`jangkar: {x, y}` dunia) untuk kata yang menamai benda di bingkai ("Nempel." di atas dua payung); angka di benda = `Label` besar di dalam benda + pop.
