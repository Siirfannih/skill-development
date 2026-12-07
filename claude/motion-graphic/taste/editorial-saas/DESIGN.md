---
version: alpha
name: EDITORIAL_SAAS
description: Preset opsional, panduan, bukan aturan. Serif editorial di atas ground hangat untuk produk SaaS/AI yang tenang; aksen selalu dari BRAND proyek.
colors:
  neutral: "#f5f0f2"
  neutral-dark: "#403127"
  ink: "#261d1b"
  panel: "#fcf9fd"
typography:
  display:
    fontFamily: Instrument Serif
    fontSize: 79px
    lineHeight: 1.1
  accent:
    fontFamily: Instrument Serif
  body:
    fontFamily: Inter
rounded:
  card: 14px
  button: 8px
omitted:
  - section: spacing
    reason: "Ruang aman memakai bawaan tema.ts (rasio frame), tidak diukur dari referensi."
---

## Overview

Preset opsional, panduan, bukan aturan. Dipilih lewat `buatTema(brand, { preset: "EDITORIAL_SAAS" })` hanya bila brief membutuhkan nuansa majalah yang tenang. Nilai berasal dari `PRESETS.EDITORIAL_SAAS` di `pabrik/tema.ts`; tanpa preset, tema netral dari brand tetap berlaku. Satu proyek memilih satu preset.

## Colors

Tidak ada warna aksen di preset ini: aksen kata, coretan tangan, dan wash selalu diturunkan dari aksen BRAND proyek. Empat netral di atas hanya dipakai bila `netral: "preset"` diminta; bawaannya ground dan ink diturunkan dari brand. Ground terang untuk pernyataan, ground gelap untuk adegan bukti kolase; pindah ground tegas sebagai ritme, bukan gradasi.

## Typography

Display serif reguler (bukan bold) dengan lineHeight rapat; ukuran sekitar 4,1 persen lebar frame, nilai di atas untuk lebar 1920. Penekanan satu atau dua kata memakai italic dari keluarga yang sama pada ukuran 1,03em (hasil ukur tinggi-x italic terhadap roman); jangan naikkan ke 1,14em atas nama preset ini. Body dan UI mini memakai sans netral semibold untuk judul kartu. Headline dirakit kata demi kata, sekitar 8 frame @30 fps per kata.

## Layout

Garis konstruksi tipis di tepi (inset 2,8 persen) dan kolase kartu UI nyata sebagai bukti. Talking-head: `FullStageCutaway` sebagai tata letak utama, `FloatingCard` sebagai cadangan; tidak ada rel progres.

## Elevation & Depth

Permukaan taktil: grain sekitar 3 persen, halftone/dither 5 persen di pojok, wash pastel dari aksen brand. Kartu di ground terang memakai garis tepi 1px; di ground gelap tepi tegas tanpa bayangan.

## Shapes

Radius kartu sedang dan tombol kecil; keduanya perkiraan dari mata, boleh ditimpa per proyek lewat `penimpa`.

## Components

Gerak default: kurva `reveal` untuk masuk, `leave` untuk keluar, drift kamera halus saat hold (komponen `ContinuousCameraDrift`, kurva lewat `SpeedGraphEase`). Media memuat dari blur ke tajam sekitar 0,75 detik.

## Do's and Don'ts

- Jangan mencampur preset ini dengan preset lain dalam satu tema.
- Jangan membawa warna aksen, logo, atau teks referensi ke proyek.
