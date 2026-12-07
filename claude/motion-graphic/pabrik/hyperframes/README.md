# pabrik/hyperframes: template library versi HyperFrames

Panduan, bukan aturan. Isi folder ini adalah port komponen `pabrik/` dan `ae-primitives/` yang SAMA ke HTML + GSAP (HyperFrames), supaya satu library melayani tiga saluran: produksi AI di skill-development, katalog template Canvas, dan tool MCP Canvas. Tidak ada template yang dikarang dari nol: tiap entri di `../templates-manifest.json` punya `composition.source` yang menunjuk komponen (dan preset bila nilainya benar-benar dipakai).

Port lewat HyperFrames membuat Canvas tidak perlu menjalankan runtime Remotion. Lisensi Remotion untuk perusahaan 4 orang atau lebih tetap berlaku bagi sisi produksi yang masih memakai `npx remotion still`; itu keputusan terpisah dan belum diputuskan.

## Isi

| id | kategori | sumber library | preset |
|---|---|---|---|
| `hook` | hook | ScaleLadder | tidak ada |
| `ui-showcase` | ui-showcase | FullStageCutaway + ContinuousCameraDrift + ArcCursor | EDITORIAL_SAAS (radius, masuk 18 f, stagger 8 f, drift 1,025) |
| `split-panel` | split-compare | FaceAwareSplit | CLEAN_EDUCATOR (masuk 15 f, stagger 6 f) |
| `cta` | cta | FloatingCard + TeksBlok T01 | TACTILE_CREATOR (radius 6) |
| `text-word-rise` | text-animation | TeksBlok T01 | tidak ada |
| `text-word-pop` | text-animation | TeksBlok T19 | tidak ada |
| `text-highlighter` | text-animation | HighlighterSweep | tidak ada |
| `text-anchored-words` | text-animation | AnchoredCaption | tidak ada |
| `transition-mosaic` | transition | MosaicBlockReveal | tidak ada |
| `transition-whip` | transition | WhipPanTransition (gaya strip) + DirectionalBlurPulse | tidak ada |
| `motion-camera-drift` | motion | ContinuousCameraDrift | tidak ada |
| `motion-punch-in` | motion | TalkingHeadPunchIn | tidak ada |

Belum ada sumber library, sengaja tidak dibuat: `sketch-reveal` (tidak ada komponen sketsa/gambar-tangan; `HandDrawnAccent` hanya disebut di `tema.ts` sebagai fallback, filenya tidak ada) dan komponen CTA khusus (`cta` adalah FloatingCard + teks T01, bukan komponen baru). Catatan jujur: `split-panel` memakai nama kategori `split-compare` karena itu kategori resmi Canvas, tetapi komponen sumbernya adalah split pembicara | panel, bukan perbandingan dua sisi.

## Konvensi

- Satu berkas `index.html` per template (komposisi akar), `assets/` di sebelahnya, `thumb.webp` 640x400 (16:10).
- Params datar. Id param manifest = id variabel HyperFrames (`data-composition-variables`), jadi adaptor render cukup meneruskan `params` sebagai `--variables`. Satu pengecualian: param slot media di manifest berbentuk `{slot, src}`; ke HyperFrames yang dikirim string `params.<id>.src`.
- Warna dan huruf hanya dari param. Bawaan netral (abu), bukan warna merek; param `accent` diisi dari brand proyek. Keluarga huruf terbatas pada yang dibundel HyperFrames (Inter, Poppins, Montserrat, Outfit, Playfair Display, EB Garamond); huruf lain butuh `@font-face` ke `assets/fonts/`.
- Slot media kosong memakai berkas bawaan di `assets/`: `blank*.png` (transparan, tidak tampil) atau `placeholder.png/.mp4` (abu berpetak, hanya untuk pratinjau). Slot yang membuat template tampak kosong tanpa isi (tangkapan layar, video pembicara) memang harus diisi.
- Template bertipe `text-animation`, `transition`, dan `motion` dirancang untuk ditumpuk atau dipasang pada adegan. Latar teks bawaan transparan (`#00000000`); transisi dan motion menerima adegan di sebelahnya lewat slot media (diisi adaptor Canvas, bukan user).
- Gerak memakai kurva persis `toolkit/gerak/curves.ts` (+ `snappyOut`/`inOutStrong` dari SpeedGraphEase) lewat fungsi Bezier di dalam tiap berkas. Efek per-frame (mosaik, whip, drift, punch-in) dipasang dengan `tl.set` per frame @30 fps, tanpa callback, jadi aman di-seek.
- Durasi akar (`data-duration`) tetap; variabel tidak bisa mengubahnya. Adaptor yang memperpanjang adegan menyunting atribut itu.
- GSAP dimuat dari CDN dengan versi dipin (3.15.0) dan Subresource Integrity, sama seperti scaffold HyperFrames. Periksa syarat lisensi GSAP sebelum Canvas mengirimnya ke pengguna akhir (Canvas adalah alat animasi), dan pertimbangkan vendoring setelah itu.

## Memeriksa

```
# di folder proyek HyperFrames (salin index.html + assets/ dari satu template)
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs lint
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs check --json
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs snapshot --at 1.7 --no-end
node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality draft --variables '{"keyword":"Coba"}' -o out.mp4
```

Hasil 8 Des 2026 (CLI 0.9.99): `lint` 0 error 0 warning untuk 12 template; `check` 0 error, satu warning `first_frame_empty` pada template yang masuk dari kosong (disengaja: ini potongan adegan, bukan film utuh). Status semua entri: baru-belum-teruji-visual; belum dilihat Irfan; belum diuji dengan media nyata (video, tangkapan layar) dan belum dirender utuh selain satu uji variabel. Gerbang `scripts/gate/dosa.py warna|bocor|svg` hanya memindai TSX, jadi tidak menjangkau HTML ini; pemeriksaan setara dilakukan terpisah (semua hex abu tanpa kroma, tidak ada nama berkas/kode shot di teks layar).

Manifest: `../templates-manifest.json` (skema Canvas `src/timeline/schema.mjs`). Path di dalamnya relatif terhadap `pabrik/` (`hyperframes/<id>/index.html`); skrip sinkron Canvas memetakan `hyperframes/` ke `templates/`.
