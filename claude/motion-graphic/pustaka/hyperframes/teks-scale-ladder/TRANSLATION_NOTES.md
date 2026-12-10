# TRANSLATION_NOTES · teks-scale-ladder

Sumber: `pabrik/kandidat/ScaleLadder/` (`ScaleLadder.tsx` + `Demo.tsx` DemoA, spec 46-T1; `toolkit/gerak/curves.ts` move/land/reveal, `scripts/remotion/timing.ts` stagger).
Level r2h: **Native**. Lint sumber: folder 1 blocker (`r2hf/use-effect-deps` di `entry.tsx:44`, yaitu harness probe oklusi buatan `pabrik/uji.py`, bukan komponen); `ScaleLadder.tsx` dan `Demo.tsx` sendiri 0 blocker, 0 peringatan. Entry tidak ikut diport.

## Cara terjemah
- Tata letak dihitung dalam fraksi W/H persis seperti sumber (`fs = lebarRel·W / (n·(lebarHurufEm + tracking))`, kata kecil `kecilRel·H`, `translate(-50%,-64%)` / `(-50%,-80%)` lewat xPercent/yPercent). Sumber 1280x720 → HF 1920x1080 = skala 1,5.
- `move(frame, s, d, "land"|"reveal")` → tween GSAP dengan ease = fungsi `Easing.bezier` yang sama (bukan pendekatan power*). Waktu = frame@30 / 30 dtk; awal dibulatkan ke grid frame `fps`. `stagger(i, n, {gap, start})` (from "first") = `start + i·gap`. Jadwal kata kecil = `mulaiKecil + round(i/(n−1) · 2·durMasuk)` seperti sumber.
- Footage Demo (gedung berjendela → lorong, cut 58/30 dtk, geser kamera linear −0,5 / −0,15 unit per frame@30, sosok pindah di cut) dibangun ulang dalam SVG yang sama; geser = tween `attr.transform` linear. Variabel `media` mengganti footage dengan gambar.
- Props → variabel: `kata`, `kecil` (string dipisah `|`, slot posisi tetap dari Demo; parameters.md: array tidak dikodekan sebagai JSON), `huruf`, `berat_besar/kecil`, `lebar_rel`, `pusat_y`, `lebar_huruf_em`, `tracking`, `kecil_rel`, `jeda_huruf`, `geser`, `mulai`, `mulai_kecil`, `dur_masuk`, token warna (`tinta`, `latar`, `permukaan`, `aksen`, `aksen2`), `fps`. `seed` sumber tidak dipakai komponen → dibuang.
- Event: penanda `.mg-penanda` kelas `teks.blok_muncul` + `data-mg-kata-kunci` + `data-mg-teks` = kata; 1 tween mulai di huruf pertama (`power3.out`, acuan onset). Diekspor default (24 fps): frame 5 (0,208 dtk), kata_kunci true, teks "Lompat". Kata kecil tidak mengeluarkan event (spec: 1 tick per blok/kata kunci, bukan per kata).

## Yang tidak terterjemah bersih / aproksimasi
- **Huruf**: Demo memakai `"Helvetica, Arial, sans-serif"`. Chrome di PC me-resolve itu ke **Arimo** (terukur dari garis dasar; fc-match Helvetica = Nimbus Sans tetapi metriknya tidak cocok), sedangkan HyperFrames menukar Helvetica/Arial ke font bundel. Default preset memakai `Inter` (bundel HF, aman di render awan). Untuk diff, salinan stage saja diberi `@font-face "Diff Arimo"` dari berkas Arimo PC + `huruf="Diff Arimo"` (`.bukti/I5/r2h-hook-scale-ladder.sh`); preset tidak berubah.
  Percobaan yang gagal, dicatat jujur: tanpa font sama (Nimbus Sans via berkas / `local()`) mean 0,9307 (gagal T2; kata raksasa ±63 px lebih tinggi karena metrik ascent/descent); `local("Arimo")` tidak ditemukan Chrome → serif, mean 0,9334.
- Lebar kata raksasa masih perkiraan `lebarHurufEm` (sama dengan sumber), bukan diukur; font lain (Inter) sedikit mengubah lebar nyata.
- `data-fps="24"` di akar hanya pratinjau; diff memakai salinan stage dengan `data-fps="30"` + `--fps 30` + variabel `fps=30` (Demo 30 fps).
- Lint HyperFrames: 0 error, 1 peringatan `nested_structure_needs_subcomposition` (pembungkus `data-mg-segmen` wajib menurut kontrak adaptor).

## Diff frame per frame (PC, HyperFrames CLI 0.9.99)
Pembanding: `ScaleLadderA` = `DemoA` apa adanya, 1280x720, 30 fps, 96 frame; PNG, bt709, muted. HF: `--fps 30 --variables {"fps":30,"huruf":"Diff Arimo"}`. Gerbang: `--min-mean 0.95` (tier T2 korpus r2h) + `--min-p05 0.85 --min-cell 0.75`.

| Varian | mean | p05 | min | cell_p05 | potong | lulus |
|---|---|---|---|---|---|---|
| DemoA, font sama (Arimo) | 0,9904 | 0,9876 | 0,9872 | 0,9655 | sama (1,933) | ya (T2) |

`diff --at` (12 waktu, tanpa render): mean 0,9908, `pass=false` hanya karena peringatan CLI "yours ends early: 11 of 12 frames compared". Bukti: `final-v3/.bukti/I5/r2h-teks-scale-ladder/demoA/`, demo default (Inter, 24 fps) `demo-default/lembar.jpg`.

## Versi CLI
Diff di atas memakai HyperFrames CLI 0.9.99. Versi CLI skill sekarang dipin ke 0.10.31 (`adaptor/hyperframes/VERSI`);
adaptor ini **belum diuji ulang di 0.10.31**.
