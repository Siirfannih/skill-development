# Survei: menggambar karakter gaya Vox dengan kode

Tujuan: model mana pun bisa menggambar orang dan benda datar on-style lewat kode, bisa dianimasikan di Remotion, tanpa aset berbayar.

## Yang sudah ada di repo
| Tempat | Isi | Dipakai? |
|---|---|---|
| `projects/tuntunly-vox/kit/Puppet.tsx` | Rig boneka 300 px: segmen kapsul lurus, sendi bahu/siku/pinggul/lutut, 8 pose, siklus jalan, idle napas | Dibaca sebagai titik awal konvensi (sendi rotasi, idle sinus, kontak tanah). Tidak dipakai langsung: segmen kapsul seragam dan tangan bulat = tampilan piktogram yang justru ditemukan sebagai cacat besar di putaran 1. Milik proyek lain, tidak diubah. |
| `projects/tuntunly-vox/kit/tokens.ts` | Token merek `MEREK` + `TURUNAN` | Nilainya disalin dengan nama yang sama ke `lib/themes/tuntunly.ts` (satu-satunya file ber-hex). |
| `projects/tuntunly-vox/kit/Grain.tsx` | Tile PNG grain, multiply | Pustaka ini memakai feTurbulence statis agar mandiri tanpa file aset; keduanya bisa dipertukarkan. |
| `claude/motion-graphic/cookbook`, `engines/` | Tidak ada kartu karakter/rig; hanya dataviz dan talking head | Tidak relevan. |
| `claude/vibedesign/cookbook/04-karakter-interaksi/04-figur-reaksi-panah-tangan.md` | Pola komposisi: satu figur berpose emosional + panah tangan menuju judul | Bukan rig/gambar; melengkapi skill ini di tahap komposisi (figurnya bisa dibuat dengan `Character`). |

## Opsi publik
Lisensi di bawah ditulis dari pengetahuan model, **belum dicek ulang hari ini**; cek halaman repo sebelum memakai aset mereka.

| Opsi | Apa | Lisensi (perlu cek) | Putusan |
|---|---|---|---|
| Humaaans (Pablo Stanley) | Potongan orang vektor mix-and-match (Figma/SVG) | CC0 / bebas komersial | Gaya Corporate Memphis bertungkai karet, bukan rig; tidak bisa dianimasikan per sendi tanpa membedah SVG. Tidak dipakai. |
| Open Peeps | Kepala/badan tangan-gambar dengan outline | CC0 | Bergaris luar (outline) = bertentangan dengan gaya ini. Tidak dipakai. |
| Blush / generator Corporate Memphis | Generator ilustrasi web | Sebagian berbayar / lisensi per koleksi | Hasil PNG/SVG statis, bukan kode; kesan generik. Tidak dipakai. |
| rough.js | Gaya sketsa tangan | MIT | Garis kasar = kebalikan dari vektor bersih. Tidak dipakai. |
| paper.js / svg.js | Pustaka gambar vektor imperatif | MIT | Tidak menambah apa-apa di atas JSX SVG; Remotion sudah merender SVG React. Tidak dipakai. |
| Lottie (lottie-web / bodymovin) | Pemutar animasi dari After Effects | MIT | Butuh AE untuk membuat; model tidak bisa menulis JSON Lottie yang rapi dari nol. Cocok bila Irfan menggambar di AE, bukan untuk "model menggambar dengan kode". |
| Rive | Editor + runtime rig 2D | Runtime MIT, editor SaaS | Rig dibuat di editor (bukan kode) dan editornya layanan berbayar untuk fitur tim. Tidak dipakai. |
| three.js | Render 3D WebGL | MIT | Gaya ini 2D datar: tanpa perspektif, tanpa cahaya, tanpa kedalaman. three.js hanya menambah kamera/pencahayaan yang harus dimatikan lagi, plus WebGL di render headless lebih rapuh. Tidak dipakai. |

## Putusan
Bangun sendiri: **komponen React SVG murni** (`lib/`), tanpa dependensi runtime selain React. Alasannya:
1. SVG React langsung bisa diimpor ke Remotion; animasi = props yang dihitung dari `frame`.
2. Setiap bagian tubuh adalah `<g>` dengan pivot di sendinya, jadi animasi = rotasi, bukan morph.
3. Model bisa membaca dan mengubah bentuk sebagai path pendek dengan angka yang bisa diukur (proporsi tertulis di `lib/rig.ts`).
4. Warna lewat tema per peran, sehingga merek lain cukup menukar satu file tema.
