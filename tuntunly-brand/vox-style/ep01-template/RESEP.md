# RESEP: Tuntunly Vox ep01 (uji gaya, VO Soalnya Gini ep01)

**Prompt Irfan (disalin apa adanya):**
> "pelajari bagaimana cara membuatnya dengan skill-development, karena aku mau tuntunly buat konten seperti ini ... kembangkan dari formula itu (Soalnya Gini) ... jadi bisa buat 1 style ... langsung test dan uji sampai jadi 1 video (voicesnya pakai voices video eps 01)" (28 Nov 20:52, via TASK.md)

**Jenis video:** motion explainer ber-VO, vektor datar ala Vox · **Rasio, durasi target:** 1080x1920, 30 fps, 56,3 dtk (VO 55,24 + ekor)
**Kiblat:** ref.mp4 Irfan (bahan di luar repo), dibedah di REF-SPEC.md · **Kartu:** `cookbook/04-ui-cutout-dataviz-visuals/17-diegetic-tag-explainer` (label diagram diketik + tick), `cookbook/01-motion-camera-transitions/M01-zoom-and-match-transition-chain` (iris/kolaps = object-match), `cookbook/02-typography-talking-head/M07-focus-pull-and-word-beat-relay` (kata per ketukan VO) · **Asal kiblat:** referensi Irfan
**Alasan memilih (satu kalimat):** model Hotelling adalah mekanisme posisi di garis, paling jelas sebagai diagram vektor datar yang benda-bendanya bergerak sendiri di depan kamera diam.

| Bagian | Jenis | Sumber | Catatan |
|---|---|---|---|
| Warna & tekstur | pengikat | REF-SPEC.md | medan krem/bakar/hijau tua/kuning; grain kertas multiply 0,15 diam |
| Teks | pengikat | REF-SPEC.md | Geist 700 84 px, kata naik dari mask di onset VO, kata aktif = aksen medan, kunci = Geist 300 italic; mono untuk label |
| Ritme | pengikat | REF-SPEC.md | peristiwa dari onset kata; ganti medan/bingkai ≤ ±4 dtk |
| B-roll / footage | teknik | tidak ada | semua vektor kode |
| Motion graphic | teknik | kartu 17, kit/gerak.ts | rakit, dorong masuk, duplikasi 1→11, wilayah = penggaris berwarna |
| Kamera & transisi | teknik | kartu M01, kit/Transisi.tsx | kamera diam; wipe / iris / kolaps; potong-zoom C20 |
| SFX | teknik | kit/sfx-peta.json | satu peristiwa satu file; Epidemic (vet) + Kenyset |
| Musik | teknik | kit/sfx-peta.json musik | nightfall 0–16,5 dtk diulang, −16 dB, mengalah ke puncak |

**Penyesuaian karena LANTAI:** referensi 16:9 → 9:16: teks 84 px (bukan ±2,5 % tinggi), diagram + potong-zoom (D-009).
**Kamera diam?** ya di dalam bingkai (REF-SPEC kamera), potong-zoom saja.
**Syarat dari prompt yang harus terpenuhi:** VO ep01 apa adanya, satu video jadi, kit bisa dipakai ulang, tanpa upload/push.
