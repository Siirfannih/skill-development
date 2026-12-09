# toolkit/kamera: beku, rig kamera pindah ke `adaptor/`

Untuk pekerjaan baru, pakai SATU rig kamera skill ini:

- spec netral: `spec/kamera-preset.json` (preset C.., L.. + blok `rig`: film, lensa, depth of field) dan `spec/kurva.json`
- matematika: `adaptor/inti/kamera_inti.js` (kamera dua simpul ala After Effects: posisi + Point of Interest, lensa mm,
  depth of field, lapis 3D; plus napas `drift` yang dulu ada di sini)
- HyperFrames: `adaptor/hyperframes/kamera.js` (contoh: `adaptor/hyperframes/contoh-kamera.html`)
- Remotion: `adaptor/remotion/Kamera.tsx` (`<Kamera>` + `<Lapis>`)
- panduan editor: `references/kamera.md`

`camera25d.js`, `camera25d.d.ts`, dan `Camera25D.tsx` di folder ini dibiarkan apa adanya karena masih dirujuk
(`toolkit/starter`, `toolkit/starter-storyboard`, `toolkit/bundel.py`, `toolkit/tests/parity.mjs`, kandidat di `pabrik/`).
Jangan menambah fitur di sini; pindahkan pemakai ke `adaptor/` saat menyentuhnya.

Yang berbeda dari rig baru: `camera25d` memakai sumbu z dekat = positif dan perspektif tetap 1000 px; rig baru memakai
koordinat After Effects (z positif = menjauh) dan perspektif = zoom px dari lensa.
