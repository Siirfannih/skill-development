# TRANSLATION_NOTES · transisi-whip

Sumber: `scripts/remotion/ae-primitives/transisi/WhipPanTransition.tsx` (+ `inti/DirectionalBlur.tsx`, `inti/gerak.ts`, `presets.ts` WHIP/DURASI, `toolkit/gerak/curves.ts`).
Bootstrap: `pabrik/hyperframes/transition-whip/index.html` (port lama, belum pernah diverifikasi). Level r2h: **Native** (HTML + GSAP, semua elemen bisa disunting di Studio).
Lint sumber (`lint_source.py`): 0 blocker, 0 peringatan.

## Cara terjemah
- `whipOffset`, `puncak`, `blurDariKecepatan`, `chromaDariKecepatan`, stretch dan `fr()` disalin apa adanya ke JS; pose dihitung per frame dari indeks frame bulat lalu ditulis dengan `tl.set` per frame (waktu = frame/fps − 1 ms). GSAP tidak meng-ease gerak ini: Remotion menghitung pose diskret per frame, jadi `tl.set` per frame adalah terjemahan paling setia (bukan tween `ease`).
- `CURVE.whip` / `CURVE.land` = `Easing.bezier` Remotion, diimplementasi ulang (Newton + bisection) di halaman.
- `DirectionalBlur` = filter SVG yang sama: lapis keluar "opaque" (bantalan feOffset ±pad, feMerge, blur, potong ke SourceAlpha); lapis masuk tanpa bantalan dan tanpa potong; rantai geser RGB (feColorMatrix + feOffset + feBlend screen) hanya bila chroma ≥ 0,05; filter dilepas bila blur dan chroma < 0,05 (sama dengan `MIN`). Dua filter per lapis (tanpa/dengan chroma) diganti per frame lewat `filter: url(#…)`.
- Struktur sama: transform (translate + scale searah gerak) di div luar, filter di div dalam (filter di ruang lokal, lalu ditransform).
- Props → `data-composition-variables`: `direction`→`arah`, `intensity`→`kekuatan`, `gaya`, `noChroma`→`chroma` (dibalik), `durationInFrames`→`frames` (frame @30, diskalakan `fr()` seperti DURASI.whip), `at`→`mulai` (dtk). Tambahan: `fps`, teks/latar/media adegan.

## Yang tidak terterjemah bersih / aproksimasi
- Port lama (`pabrik/hyperframes/transition-whip`) salah di empat hal dan dibetulkan: blur `edgeMode=duplicate` tanpa bantalan/potong (tepi lapis keluar berbeda), tanpa geser RGB, tanpa gaya tumpang, FPS dikunci 30.
- `data-fps="24"` di akar hanya laju pratinjau/diff proyek; render memakai `--fps` dan variabel `fps` (keduanya harus sama). Variabel tidak bisa mengubah `data-duration` akar (2 dtk), jadi `mulai` + panjang whip harus muat di 2 dtk.
- Lint HyperFrames: 0 error, 1 peringatan `nested_structure_needs_subcomposition` untuk pembungkus `data-mg-segmen` (kontrak adaptor mewajibkan pembungkus di index.html; tidak dipecah ke sub-komposisi).
- Huruf: sisi HF memakai Inter bundel HyperFrames (900), sisi Remotion Inter variabel terpasang di PC. Selisih rasterisasi huruf terlihat sebagai sel terburuk r1c2 (judul) ≈ 0,979 di SEMUA frame, termasuk frame diam; bukan selisih gerak.
- Tidak ada `TransitionSeries`/presentation Remotion di sumber (komponen kustom), jadi tidak memakai shader-transition HF.
- Event SFX tidak ada di sumber Remotion; ditambahkan penanda `.mg-penanda` kelas `transisi.whip` (1 tween, `power2.inOut` untuk strip = puncak kecepatan di tengah, `power4.out` untuk tumpang = puncak di awal karena CURVE.land). Diekspor: strip frame 18, v_max_frame 21 (= 18 + 6/2), durasi_gerak 0,25 dtk.

## Diff frame per frame (PC, HyperFrames CLI 0.9.99)
Pembanding: komposisi Remotion 1920x1080, 24 fps, 48 frame, `WhipPanTransition at=18 direction=left intensity=normal`, adegan sintetis identik (blok warna, teks besar, pola garis vertikal + horizontal). Render Remotion: PNG, bt709, muted. Gerbang: `--min-mean 0.95` (tier T2 korpus r2h, `expected.json` ssim_threshold 0,95) + `--min-p05 0.85 --min-cell 0.75` (bawaan CLI).

| Varian | Variabel HF | mean | p05 | min | cell_p05 | potong | lulus |
|---|---|---|---|---|---|---|---|
| strip (default) | — | 0,9965 | 0,9951 | 0,9950 | 0,9791 | 0,792 = 0,792 | ya |
| tumpang | `{"gaya":"tumpang"}` | 0,9965 | 0,9951 | 0,9949 | 0,9790 | 0,792 = 0,792 | ya |

Frame whip (18–23) SSIM 0,9950–0,9955; frame diam 0,9966. Bukti: `final-v3/.bukti/I5/r2h-transisi-whip/<varian>/` (summary.json, worst.jpg, frames.tsv, log.txt, at/summary.json, events-*.json).

## Versi CLI
Diff di atas memakai HyperFrames CLI 0.9.99. Versi CLI skill sekarang dipin ke 0.10.31 (`adaptor/hyperframes/VERSI`);
adaptor ini **belum diuji ulang di 0.10.31**.
