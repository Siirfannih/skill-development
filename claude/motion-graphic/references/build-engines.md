# Langkah 4 · Engine build (satu sumber spesifikasi, tangan berganti)

Otak (taste, alur, spesifikasi) dan meteran bersifat netral; engine hanya tangan yang menggambar. Pengetahuan kamera, kurva, kelas SFX, dan ref-spec hidup di `spec/` sebagai data, bukan di kode satu engine. Kode engine hanya di `adaptor/<engine>/`.

## 1. Memilih jalur engine
- **HyperFrames (HTML/CSS/GSAP):** talking head editorial, kinetic typography, kamera 2,5D lewat `adaptor/hyperframes/kamera.js` (keyframe dari `spec/kamera-preset.json`). Templat siap pakai: `pabrik/hyperframes/` (cta, hook, motion-camera-drift, motion-punch-in, split-panel, text-anchored-words, text-highlighter, text-word-pop, text-word-rise, transition-mosaic, transition-whip, ui-showcase). Preset terpadu (semua engine) dicari di `pustaka/INDEX.json`. Lint sumber pra-render `adaptor/hyperframes/lint/` (`tween_tabrakan.py`, `latar_lint.py`) hanya memeriksa kode HTML/GSAP, bukan meteran dan bukan pengganti menonton MP4. Boil 12 fps hanya untuk lapisan doodle; elemen lain mengikuti fps proyek.
- **Remotion:** UI produk kompleks, motion berlapis berbasis komponen, video panjang dengan render selektif. `toolkit/` (`curves.ts`, `Camera25D.tsx`, `LightWaveBg.tsx`, `Grain.tsx`), `pabrik/registry.json`, blok UI di `projects/tuntunly-canvas-remake/remotion/src/blok/`.
- **HTML/SVG dengan `seek(t)`:** ilustrasi khusus dan UI asli yang bercampur dalam satu film. `adaptor/html-seek/render_cepat.mjs` hanya memotret frame yang berubah sejak render terakhir; jalankan `--uji` dulu supaya sisa adegan lain tidak ikut tergambar.
- **FFmpeg:** pre-grading, matte/cutout, pembersihan fps sumber, perakitan akhir V+A.
- Melanjutkan proyek wajib mengedit engine yang dipakai proyek itu, kecuali pemilik meminta migrasi. Pindah engine tidak membuang spesifikasi: ekspor `events.json` dan keyframe dari adaptor.

## 2. Dependensi dan storage
- Tidak ada symlink berantai `node_modules` antar-proyek.
- Cek `df -h` sebelum render berat; di Mac dengan disk di bawah 10 GiB jangan mulai render atau build besar. Render video, Blender, demucs, whisper dijalankan di server render (`pcrun`); `tools/doctor.sh --pc` memeriksa alatnya.
- macOS: `tools/mac-guard/mac_guard.py` untuk konkurensi dan toolchain GNU.

## 3. Paket kerja pekerja (±15-20k token)
Setiap subagen pembangun menerima: (1) `taste/<slug>/index.html`, (2) `references/kontrak-wajib.md`, (3) kutipan `DECISIONS.md` + `spec/ref-spec/<proyek>.json` + daftar beat/file tugasnya. **Pekerja tidak menerima video referensi** (juga saat uji skill); gaya datang dari ref-spec.

## 4. Kapan Three.js
Three.js adalah fondasi runtime WebGL di kedua engine: untuk register 3D (kartun, karakter, objek berpencahayaan seperti Brandgini) dan sebagai host shader finishing di atas footage (LUT, blur latar, lensa, transisi). Memilih peran (runtime tak terlihat atau register 3D yang diputuskan di brief): `guide/visual/GUIDE.md` §Three.js. Kontrak teknisnya sama untuk kedua peran:
- **Satu versi `three` bersama** per proyek (Remotion lewat `@remotion/three`; HyperFrames lewat canvas yang di-seek per frame). Tidak ada salinan kedua dari CDN atau versi lain di adaptor yang sama: dua instance three memecah kelas (`instanceof` gagal) dan perilaku colorspace berbeda antarversi.
- **Waktu = nomor frame.** Semua gerak dihitung dari `useCurrentFrame()` (Remotion) atau waktu seek (HyperFrames). `useFrame`, `THREE.Clock`, dan `requestAnimationFrame` tidak dipakai: render mengambil frame acak/paralel, jadi jam dinding memberi gambar berbeda per render (uji determinisme di `Brandgini/bang-motion-analisis/ANALISIS.md` §3).
- **Warna dikunci.** `renderer.toneMapping = THREE.NoToneMapping` bawaan untuk footage dan warna merek: ACES/AgX menggeser hex merek dan meng-grade footage tanpa terlihat di kode. `renderer.outputColorSpace` ditulis eksplisit (`SRGBColorSpace`), tekstur footage diberi `colorSpace` yang sesuai. Alpha premultiplied ditulis eksplisit (canvas `premultipliedAlpha` dan blending material sepasang) supaya tepi transparan di atas footage tidak bergaris gelap atau terang. Tone mapping lain hanya bila register 3D sengaja memakai look itu, dan hex merek diperiksa di frame render (`scripts/palette_check.py`).
- Memindai impor: `scripts/gate/permukaan_cek.py` mencatat impor `three`/`@react-three`/`@remotion/three` sebagai pengingat register, tidak memblokir.
