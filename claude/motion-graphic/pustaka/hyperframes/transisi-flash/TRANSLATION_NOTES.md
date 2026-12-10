# TRANSLATION_NOTES · transisi-flash

Sumber: `scripts/remotion/ae-primitives/aksen/FlashCut.tsx` (mode `kilat` = solid, `overexpose`; selubung `flashEnvelope` tahan + luruh `CURVE.leave`) dan `aksen/InvertFlash.tsx` (mode `negatif`, bentuk "membungkus isi": `filter: invert(1) [grayscale]`, kedip opsional). Angka: `presets.ts` FLASH.potong (tahan 2 f @30, luruh 0), FLASH.exposure (1/3), DURASI.invert (2 f @30), NETRAL.terang.
Level r2h: **Native**. Lint sumber: FlashCut 0/0, InvertFlash 0/0 (blocker/peringatan).

## Cara terjemah
- Selubung dihitung dari indeks frame bulat dan ditulis `tl.set` per frame (waktu = frame/fps − 1 ms): 1 frame tetap 1 frame di fps berapa pun. `tahan` dan `luruh` dalam frame @30 lalu diskalakan ke fps render (`tahan` = `fr()` min 1 seperti sumber; `luruh` = round, boleh 0).
- `kilat`: bidang warna penuh di atas isi, `opacity = e`. `overexpose`: `filter: brightness(1 + (kecerahan − 1)·e)` pada isi. `negatif`: `filter: invert(1)` (+ `grayscale(abu)`) pada isi selama `tahan`, opsional berkedip tiap `kedip` frame.
- Props → variabel: `at`→`mulai` (dtk), `hold`→`tahan`, `decay`→`luruh`, `color`→`warna`, `mode`, `brightness`→`kecerahan`, InvertFlash `every`→`kedip`, `grayscale`→`abu`. Tambahan kontrak: `motivasi` (wajib), `kata_flash` + `kata_warna` (kata raksasa 1 frame, kobalt #013BA2 / kuning #E7F331), `potong` (A→B di frame kilat pertama), `fps`, teks/latar/media adegan.
- Aturan motivasi: `motivasi` kosong → kilat tidak dipasang dan tidak ada event (diuji: events 0). Teks motivasi ikut ke event lewat `data-mg-teks`.
- Event: penanda `.mg-penanda`, 1 tween `expo.out` (puncak di frame pertama), kelas `transisi.flash` (kilat/overexpose) atau `transisi.flash_negatif` (negatif). Diekspor default: frame 18, durasi_gerak 0,0833 dtk (2 f @24), teks "vonis: bukan lagi".

## Yang tidak terterjemah bersih / aproksimasi
- InvertFlash bentuk "tanpa isi" (lapisan putih `mix-blend-mode: difference`) dan `region` (kotak sebagian) tidak diport; untuk isi buram penuh hasilnya sama dengan bentuk membungkus. `blend` FlashCut tidak diekspos.
- `kata_flash` tidak ada di sumber Remotion (tambahan kontrak); tidak ikut diff (default kosong).
- `data-fps="24"` di akar hanya pratinjau; render pakai `--fps` = variabel `fps`. Variabel tidak bisa mengubah `data-duration` akar (2 dtk).
- Lint HyperFrames: 0 error, 1 peringatan `nested_structure_needs_subcomposition` (pembungkus `data-mg-segmen` wajib menurut kontrak adaptor).
- Huruf: Inter bundel HF vs Inter terpasang di PC → sel terburuk r1c2 (judul) ≈ 0,979 di semua frame, juga frame diam.

## Diff frame per frame (PC, HyperFrames CLI 0.9.99)
Pembanding: komposisi Remotion 1920x1080, 24 fps, 48 frame, potong A→B di frame 18 dengan kilat di frame 18, adegan sintetis identik dengan sisi HF. Render Remotion: PNG, bt709, muted. Gerbang: `--min-mean 0.95` (tier T2 korpus r2h) + `--min-p05 0.85 --min-cell 0.75`.

| Varian | Remotion | Variabel HF | mean | p05 | min | cell_p05 | potong | lulus |
|---|---|---|---|---|---|---|---|---|
| kilat (default) | `<FlashCut at=18/>` | — | 0,9968 | 0,9965 | 0,9965 | 0,9790 | sama | ya |
| exposure | `hold=fr(1) decay=round(3·24/30)` | `{"tahan":1,"luruh":3}` | 0,9968 | 0,9965 | 0,9965 | 0,9790 | sama | ya |
| overexpose | `mode="overexpose"` | `{"mode":"overexpose"}` | 0,9966 | 0,9965 | 0,9963 | 0,9792 | sama | ya |
| negatif | `<InvertFlash at=18>` | `{"mode":"negatif"}` | 0,9966 | 0,9965 | 0,9960 | 0,9791 | sama | ya |

Frame kilat 18–19 (kilat): SSIM 1,000 (putih = putih); exposure frame 19–20 (luruh) 0,9991 / 0,9977. `diff --at` (proyek tanpa render) SSIM 0,996–0,997 tetapi `pass=false` karena peringatan CLI "yours ends early: 8 of 9 frames compared" (9 snapshot diambil, 8 dibandingkan); gerbang memakai diff render penuh. Bukti: `final-v3/.bukti/I5/r2h-transisi-flash/<varian>/`.

## Versi CLI
Diff di atas memakai HyperFrames CLI 0.9.99. Versi CLI skill sekarang dipin ke 0.10.31 (`adaptor/hyperframes/VERSI`);
adaptor ini **belum diuji ulang di 0.10.31**.
