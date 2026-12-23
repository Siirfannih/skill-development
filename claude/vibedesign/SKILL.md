---
name: vibedesign
description: Desain statis untuk carousel Instagram, poster dan cover. Pilih foto, tipografi, ilustrasi atau kombinasinya sesuai pesan. Komposisi HTML/CSS/SVG dan ekspor PNG. Untuk revisi desain statis juga.
---

# Vibedesign

Rancang urutan baca sesuai pesan. Di feed, bayangkan teks kecil luput. Apakah pembaca masih mengenali situasi yang penting baginya dari gambar dan tulisan yang menonjol? Bila perlu, bandingkan kasus `mobile` di `../../tools/CREATIVE-REVIEW.md`.

Gunakan kartu untuk mencari teknik yang membantu. Untuk foto yang bisa diganti tanpa mengubah tata letak, lihat `../../tools/ASSET-RESOLVER.md`.

## Mulai di sini
1. **Produksi desain**. Buka `DESIGN-CORE.md` dan sumber yang relevan. Naskah final pemilik cukup untuk mulai.
2. **Revisi dariku.** Mulai dari acuan. Rancang ulang bagian yang dituju dan elemen yang perlu ikut menyesuaikan. Bandingkan hasil pada ukuran tayang. Untuk keputusan proyek dan pemeriksaan perubahan lihat `../../tools/REVISION.md` bila perlu.
3. **Mendokumentasikan referensi sebagai kartu**. Gunakan `cookbook/BEDAH.md` dan `cookbook/KARTU-TEMPLATE.md` hanya untuk tugas itu.
4. **Mengubah aturan skill:** `../skill-steward/SKILL.md` (§3 langkah kerja, `references/placement.md` §6 promosi, `references/testing.md` uji); asal-usul ke `SUMBER.md`.
5. **Profil merek belum ada:** draf dari logo dan aset, tandai DRAF, ajukan bersama sketsa pertama; jangan menunggu (`templates/merek/README.md`).

## NEGATIF bersama
Batas anti-slop v2 (satu sistem huruf, satu dunia warna/material, objek lengkap, satu fokus; teknik dinilai makna, sistem, takaran, bukan dilarang per nama) ada di `../_bersama/NEGATIF.md`; baca sebelum merancang.
Untuk desain statis berlaku butir 1-5 dan 7; butir 6 dan 8-10 khusus video. Butir [mutlak] (objek lengkap, satu fokus, audio) tidak punya alasan sah; sisanya dinilai terhadap REF-SPEC bila ada referensi.

## Lantai (selalu berlaku; isi lengkap di `LANTAI.md`)
- **TKS-01** Teks terbaca: kontras ≥ 4,5 : 1 (≥ 3 : 1 untuk ≥ 24 px atau ≥ 18,5 px tebal); tidak ada teks terpotong tepi atau menimpa teks lain.
- **KRK-02** Pakai aset sendiri atau berizin. Catat sumber dan izin di `assets/manifest.json`. Jangan meniru maskot atau logo pihak lain.

## Isi folder
| Path | Kapan dibuka |
|---|---|
| `DESIGN-CORE.md` | awal setiap sesi produksi |
| `guide/README.md` → `guide/<urusan>/GUIDE.md` | saat langkahmu menyebut urusan itu (pesan, hierarki, tipografi, komposisi, warna, karakter, hindari) |
| `cookbook/INDEX.md` | saat butuh contoh teknik |
| `cookbook/BEDAH.md` | saat ada referensi baru yang belum jadi kartu |
| `tokens/README.md` | saat butuh ukuran kanvas atau rasio skala |
| `engine/README.md` | saat membangun, preview, atau export |
| `juri/README.md` | saat menjalankan atau membaca gerbang |
| `templates/` | saat membuat proyek baru |
| `evals/README.md` | saat mengubah skill |
| `SUMBER.md` | hanya saat mengubah skill (bukan instruksi) |
