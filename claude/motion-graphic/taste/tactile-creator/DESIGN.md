---
version: alpha
name: TACTILE_CREATOR
description: Preset opsional, panduan, bukan aturan. Permukaan kertas dan lilin, bingkai berbentuk benda, kamera yang terus bergerak untuk kreator; aksen selalu dari BRAND proyek.
colors:
  neutral: "#ebe8f0"
  neutral-dark: "#cfccd4"
  ink: "#4b3d63"
typography:
  display:
    fontFamily: Inter
  body:
    fontFamily: Inter
rounded:
  card: 6px
  button: 6px
omitted:
  - section: spacing
    reason: "Ruang aman memakai bawaan tema.ts (rasio frame), tidak diukur dari referensi."
---

## Overview

Preset opsional, panduan, bukan aturan. Dipilih lewat `buatTema(brand, { preset: "TACTILE_CREATOR" })` untuk konten kreator yang hangat dan bermain. Nilai berasal dari `PRESETS.TACTILE_CREATOR` di `pabrik/tema.ts`. Satu proyek memilih satu preset.

## Colors

Preset ini tidak membawa aksen: permukaan panel dan chip memakai aksen BRAND proyek, tanpa aksen kedua. Netral di atas dipakai bila `netral: "preset"` diminta. Satu hue (aksen brand) ditambah netral agar cepat dibaca; fase live-action tanpa grafis berwarna sebagai jeda.

## Typography

Sans bold kecil untuk chip label. Kata kunci diberi huruf tulisan tangan; **font tulisan tangan belum ditentukan** karena tidak ada di `fonts/` dan tidak diunduh. Sampai diputuskan, gunakan fallback Instrument Serif italic atau coretan SVG `HandDrawnAccent`. Rasio ukuran aksen belum diukur; mulai dari 1em.

## Layout

Talking-head dibingkai: `FloatingCard` sebagai bingkai utama, `FaceAwareSplit` dan `FullStageCutaway` sebagai cadangan. Tanpa rel progres. Bingkai bergaris bergelombang atau ekstrusi 3D menggantikan kotak tegas; bingkai kosong sebagai slot menunggu isi.

## Elevation & Depth

Grain sekitar 4 persen, halftone 4 persen, kisi kertas 8 persen yang hanya muncul pada satu fase video, wash dari aksen brand. Bingkai 3D punya rim terang dan bayangan lembut.

## Shapes

Sudut kecil pada chip dan bingkai, bukan pil. Nilai perkiraan dari mata; timpa per proyek lewat `penimpa`.

## Components

Gerak default: kurva `land` untuk masuk, kamera `heavy` bergerak kontinu, drift selalu aktif sehingga hampir tidak ada frame mati; potongan keras jarang, sekitar 8 per menit sebagai acuan. Komponen v2 yang cocok: `ContinuousCameraDrift`, `SpeedGraphEase`, `MosaicBlockReveal`.

## Do's and Don'ts

- Jangan mencampur preset ini dengan preset lain dalam satu tema.
- Jangan membawa warna aksen, logo, atau teks referensi ke proyek.
