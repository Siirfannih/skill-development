# style-frames · uji produksi reference-free (W5, 8 Des 2026)

Tiga still 1920x1080 dari library + preset terkunci + aset terverifikasi, tanpa referensi baru:
`TYPO-HERO` (EDITORIAL_SAAS, tanpa aset luar), `MIXED-MEDIA` (CLEAN_EDUCATOR, talking-head asli + FloatingCard +
TalkingHeadProgressTrack + ContinuousCameraDrift), `UI-PROOF` (EDITORIAL_SAAS, capture asli lewat MediaSlot + ArcCursor).
Brand: `BRAND.md` (Tuntunly Canvas). Logo resmi belum ada di vault: tidak digambar.

## Aset (tidak di repo)
`asset-manifest.json` memakai path `assets/verified/...` (relatif proyek, sesuai skema). `assets` adalah symlink
(gitignored) ke `/mnt/storage/scratch-20261208/w5/public/assets`; di mesin lain buat folder/symlink `assets/verified/`
sendiri. Public-dir render = folder yang memuat `assets/` dan `fonts/` (salinan `fonts/instrument-serif`, `geist`, `inter`).

## Perintah (dari `claude/motion-graphic/`)
```bash
python3 scripts/gate/dosa.py semua pabrik/style-frames            # harus exit 0
npx remotion still pabrik/style-frames/src/entry.tsx TYPO-HERO   OUT/TYPO_HERO.png   --frame=75  --public-dir=PUB
npx remotion still pabrik/style-frames/src/entry.tsx MIXED-MEDIA OUT/MIXED_MEDIA.png --frame=100 --public-dir=PUB
npx remotion still pabrik/style-frames/src/entry.tsx UI-PROOF    OUT/UI_PROOF.png    --frame=72  --public-dir=PUB
```
`stills/` hanya berisi JPG kecil tanpa wajah (TYPO_HERO, UI_PROOF). MIXED_MEDIA memuat wajah: tidak masuk repo.
