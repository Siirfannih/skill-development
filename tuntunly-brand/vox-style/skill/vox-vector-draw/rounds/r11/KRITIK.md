# KRITIK r11 (SKILL §12): uji buta 5 diulang lewat templat + pemecah

Alur: `shot()` → slot → `exchange/use/touch/holdIt/carryIt/rest` → `mood` → `render.mjs --kritik`.
Lembar: `kritik/sceneN-draf1.jpg` (render pertama setelah adegan tersusun) dan `kritik/sceneN-final.jpg`
(jangkar `anchors/own/`; versi dengan frame referensi ada di `kritik/local/`, tidak di-commit).
Cek akhir: `cek.txt` (3 adegan LULUS), `cek-templat.txt` (7 templat LULUS), `cek-kontak-gagal.txt` (uji negatif: benda
digeser 240 px setelah dipecahkan → CONTACT GAGAL, rc 1).

## Sebelum draf1 (iterasi tata letak, dicatat karena mengubah templat)
- Exchange tampak depan: dua tokoh 0,36 H tidak muat 1080 px (TOUCH, EDGE) → templat Exchange pindah ke tampak samping.
- Mangkuk di bawah meja gerobak (`at` dihitung dari bahu) → slot `prop` Exchange dari `surface` (tepat di atas meja).
- Siku tokoh samping mencuat ke belakang sampai tepi frame (benda terlalu dekat bahu) → `exchange` memendekkan lengan
  bawah 0,75 untuk tampak samping; lengan dekat yang menyilang torso hilang (warna sama) → nada `light` (Character).
- Payung: kanopi setinggi wajah atau tangan menutup wajah → tiang `UMBRELLA` diperpanjang, kanopi dipipihkan.
- Kunci pas 0,21 H sebesar lengan → 0,15 H; papan alat jadi `Pegboard` selebar frame (bukan tempelan kotak).

## Adegan 1 bakso (Exchange + counter, mood day)
- PROP: draf1 panci terpotong tepi kiri dan uap tiga garis menutupi dada penjual → panci 0,12 H di 0,13 W, uap 2 garis.
- TANGAN: draf1 dua tangan bebas istirahat bertumpuk tepat di bawah mangkuk (ramai di titik fokus) → `rest` digeser ke
  depan badan masing-masing (±0,03 H). Empat tangan sekarang punya tugas: 2 di bibir mangkuk, 2 di meja (CONTACT ×4 LULUS).
- KOMPOSISI: tokoh mengisi ±65 % tinggi (kepala di 0,23–0,28), mangkuk di tengah; masih lemah: badan gerobak bawah
  (±27 % frame) datar, langit+gedung di atas tenang tapi kosong cerita.

## Adegan 2 hujan (OutdoorHero, mood rain)
- PROP: tas kedua tersembunyi di balik tas pertama → digeser 0,1 H dan miring −10°; masih hanya sebagian tas hijau
  terlihat (batas yang tersisa).
- TANGAN: lengan payung naik menyilang dagu (FACE 16 %) → tangan ke depan (0,24 H) dan sedikit turun; peringatan FACE
  16 % tetap (ujung hijab tertutup lengan atas), di bawah ambang gagal 25 %.
- KOMPOSISI: langit abu + awan rendah + jalan basah + genangan + gedung diredam: cerita hujan konsisten (dulu: langit biru).
  Teks atas dimatikan (`text: "none"`): payung di atas kepala memakai zona itu.

## Adegan 3 mekanik (HeroAtWork crouch, mood indoor)
- PROP: rantai sepeda terbaca sebagai balok abu besar → rantai ditipiskan; kunci pas terbaca (mulut di poros, cincin di kepalan).
- TANGAN: kanan mengepal gagang kunci (`use`, sudut dari bahu), kiri memegang puncak ban (`touch rimTop`): CONTACT ×2 LULUS.
- KOMPOSISI: draf ulang gagal BUSY 0,82 (papan alat terlalu kontras dengan jari-jari roda) → `Pegboard plane={2}`, BUSY 0,73.
  Masih lemah: roda menutupi lutut, jadi mekanik terbaca sedikit di belakang sepeda.

## Penilaian jujur
Perubahan terbesar ada di skala dan kontak: tiap tokoh utama kini 50–70 % tinggi frame (dulu ±25–45 %), semua tangan
bertugas dan dicek dari geometri, suasana konsisten. Taksiran saya ±7/10 per adegan (bakso 7, hujan 7,5, mekanik 6,5);
penilaian akhir tetap milik koordinator lewat uji buta 6.
