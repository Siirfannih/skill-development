# Sumber: emilkowalski/skills (subset)

| | |
|---|---|
| Repo | https://github.com/emilkowalski/skills |
| Commit terkunci | `cdc447ac47ade70daa931b5134a56f9ba0b26e95` (2026-11-29, "Package skills as a Claude Code plugin (#56)") |
| Lisensi | MIT, Copyright (c) 2026 Emil Kowalski, salinan utuh di [`LICENSE`](LICENSE) |
| Diambil | 2026-12-01, `git clone --depth 1`; tidak ada skrip instalasi, `npx`, atau plugin yang dijalankan |

Berbeda dari folder lain di `external/`, ini **salinan subset**, bukan submodule. Alasannya: Tuntunly Canvas menyuntikkan unit per fitur ke AI milik pengguna, jadi hanya file yang dipakai fitur `board` yang boleh ikut, dan tiap file harus bisa diukur tokennya (lihat [`UNITS.md`](UNITS.md)). Submodule akan membawa seluruh repo (20 skill, ±74 ribu token).

## Yang disimpan dan alasannya

| File | Alasan |
|---|---|
| `ui-cheatsheet.md` | Tabel 11 masalah UI dengan solusinya (tipografi, angka, avatar, popover). Pas untuk desain layar, 217 token. |
| `performance-cheatsheet.md` | Versi pendek `animation-performance`; dirujuk oleh patch di `apple-design`. 139 token. |
| `skills/animate/` | Urutan keputusan membuat animasi UI: perlu animasi atau tidak, tujuan, alat, properti, easing/durasi, interupsi, reduced motion. Inti fitur gerak di board. `skills/animate/RECIPES.md` disimpan untuk komponen umum (tombol, dropdown, modal, toast). |
| `skills/animation-vocabulary/` | Glosarium nama efek gerak. Membantu pengguna menyebut gerak yang ia mau di brief board atau storyboard. Tidak menulis kode. |
| `skills/review-animations/` | Rubrik review gerak (10 standar, format temuan). `skills/review-animations/STANDARDS.md` wajib ikut karena SKILL.md menyuruh membacanya sebelum memberi vonis. |
| `skills/choreograph/` | Mengatur banyak elemen yang bergerak bersama (peran lead/support, stagger, urutan). Relevan untuk layar yang isinya masuk bersamaan. |
| `skills/apple-design/` | Fondasi desain antarmuka: respons, interupsi, spring, material, tipografi, 8 prinsip desain. Satu-satunya unit yang juga mencakup desain layar statis (tipografi, hierarki, wayfinding). |

## Yang dibuang dan alasannya

| Skill / file | Alasan |
|---|---|
| `README.md` | Pemasaran, tautan newsletter, dan perintah `npx skills add` (instalasi). Tidak ada isi aturan. |
| `.claude-plugin/` | Manifest plugin dan ikon; bukan isi skill. |
| `emil-design-eng` | 5.397 token; sebagian besar isinya sudah ada di `skills/animate/SKILL.md` + `skills/review-animations/STANDARDS.md` dengan nilai yang sama. |
| `improve-animations` | Alur audit codebase: grep repo, subagen, menulis `plans/`, eksekutor di worktree. Board tidak punya codebase. |
| `find-animation-opportunities`, `remove-animations` | Berburu dan menyunting animasi di codebase yang sudah ada. |
| `animation-performance` | Debugging frame drop di browser (DevTools, profiling). Diwakili `performance-cheatsheet.md`. |
| `gestures` | Implementasi drag/sheet dan rekomendasi library drawer; prinsipnya sudah ada di `apple-design` §2–§10. |
| `animate-expo`, `write-swift`, `mobile-native` | Khusus platform (React Native/Expo, Swift, web di ponsel); `animate-expo` berisi `npx expo install`. |
| `pick-ui-library`, `ask-sonner` | Memilih dan memasang library pihak ketiga; bukan desain. |
| `ask-emil` | Router ke seluruh skill di repo asal, termasuk yang dibuang. |
| `break-ui`, `prototype`, `learn-taste` | Menulis ke codebase (toggle data uji, picker varian, DESIGN.md atau aturan lint). |

## Perubahan dari upstream

Semua file disalin byte-per-byte, kecuali dua kalimat yang menunjuk skill yang tidak disalin (agar agen tidak mencari file yang tidak ada). Path di kutipan relatif terhadap folder skill masing-masing; "asal" sengaja menunjuk file yang tidak ada di sini:

1. `skills/animate/SKILL.md` baris 81  
   asal: ``stop and read `../pick-ui-library/SKILL.md` to pick one.``  
   jadi: ``stop and pick an established, maintained library for it (upstream skill `pick-ui-library`, not vendored here; see `../../SOURCE.md`).``
2. `skills/apple-design/SKILL.md` baris 175  
   asal: ``(see `../animation-performance/SKILL.md`)``  
   jadi: ``(upstream skill `animation-performance`, not vendored here; short version in `../../performance-cheatsheet.md`)``

## Tautan keluar yang tersisa

`skills/animate/SKILL.md` baris 120 dan `skills/review-animations/STANDARDS.md` baris 37 menyebut `easing.dev` dan `easings.co` sebagai katalog kurva. Keduanya situs untuk dibuka manusia, bukan API: tidak ada instruksi memasang, login, atau memanggil layanan. Kurva yang dibutuhkan sudah tertulis di file yang sama, jadi agen tidak perlu membukanya. Tidak ada `npx`, `npm install`, kunci API, atau webhook di file yang disalin.

## Memperbarui

```bash
git clone --depth 1 https://github.com/emilkowalski/skills.git /tmp/emil   # di folder scratch
git -C /tmp/emil log -1 --format=%H                                         # commit baru
diff -r /tmp/emil/skills/animate external/emilkowalski-skills/skills/animate  # dst. per skill yang disimpan
```
Terapkan ulang dua patch di atas, ukur ulang token, lalu perbarui commit di file ini dan angka di `UNITS.md`.
