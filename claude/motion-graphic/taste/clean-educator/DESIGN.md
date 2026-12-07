---
version: alpha
name: CLEAN_EDUCATOR
description: Preset opsional, panduan, bukan aturan. Pendidik di depan kamera dengan UI putih sebagai bukti dan rel progres di bawah talking-head; aksen selalu dari BRAND proyek.
colors:
  neutral: "#ffffff"
  neutral-dark: "#0d0d0e"
  ink: "#2b2b2b"
  panel: "#faf8f4"
typography:
  display:
    fontFamily: Inter
    fontSize: 117px
  body:
    fontFamily: Inter
  label:
    fontFamily: Inter
    fontSize: 30px
  caption:
    fontFamily: Inter
    fontSize: 37px
  accent:
    fontFamily: Source Serif 4
  mono:
    fontFamily: JetBrains Mono
rounded:
  card: 16px
  button: 10px
omitted:
  - section: spacing
    reason: "Ruang aman memakai bawaan tema.ts (rasio frame), tidak diukur dari referensi."
---

## Overview

Preset opsional, panduan, bukan aturan. Dipilih lewat `buatTema(brand, { preset: "CLEAN_EDUCATOR" })` untuk talking-head edukasi dengan layar UI sebagai bukti. Nilai berasal dari `PRESETS.CLEAN_EDUCATOR` di `pabrik/tema.ts`. Satu proyek memilih satu preset.

## Colors

Preset ini tidak membawa aksen: warna tombol, sorot baris, dan wash datang dari aksen BRAND proyek, dan warna dingin kedua hanya bila brand punya `aksen_2`. Netral di atas dipakai bila `netral: "preset"` diminta. Kanvas UI putih dengan kisi titik samar; jendela aplikasi memakai panel krem; kartu roadmap gelap memakai netral gelap.

## Typography

Neo-grotesk semibold untuk judul bab dan UI; ukuran display di atas = judul bab 10,8 persen tinggi frame pada tinggi 1080. Label rel progres sekitar 2,8 persen tinggi dan lower-third 3,4 persen tinggi (nilai label dan caption di atas pada tinggi 1080). Serif hanya untuk judul jendela aplikasi, mono untuk timestamp dan kode kecil. Tidak ada penekanan italic: penekanan lewat bobot atau warna aksen brand.

## Layout

Talking-head: `FullStageCutaway` utama untuk potongan ke UI, `FloatingCard` untuk kartu mini berisi konten nyata, `FaceAwareSplit` hanya sesekali. Rel progres `TalkingHeadProgressTrack` di bawah talking-head, sekitar 75 persen tinggi frame, bukan pil di atas.

## Elevation & Depth

Kartu bergaris tepi 1px tanpa bayangan, grain sekitar 2 persen, kisi titik sekitar 6 persen.

## Shapes

Jendela dan kartu radius 16, PiP dan tombol 10. Nilai perkiraan dari mata; timpa per proyek lewat `penimpa`.

## Components

Gerak default: kurva `land` untuk kartu masuk (sekitar 15 frame @30 fps), baris isi berurutan sekitar 6 frame, kamera `heavy`. Drift halus hanya pada adegan UI; sorot baris dan kursor menghidupkan hold.

## Do's and Don'ts

- Jangan mencampur preset ini dengan preset lain dalam satu tema.
- Jangan membawa warna aksen, logo, atau teks referensi ke proyek.
