# Langkah 4 · Engine build (satu sumber spesifikasi, tangan berganti)

Otak (taste, alur, spesifikasi) dan meteran bersifat netral; engine hanya tangan yang menggambar. Pengetahuan kamera, kurva, kelas SFX, dan ref-spec hidup di `spec/` sebagai data, bukan di kode satu engine. Kode engine hanya di `adaptor/<engine>/`.

## 1. Memilih jalur engine
- **HyperFrames (HTML/CSS/GSAP):** talking head editorial, kinetic typography, kamera 2,5D lewat `adaptor/hyperframes/kamera.js` (keyframe dari `spec/kamera-preset.json`). Templat siap pakai: `pabrik/hyperframes/` (cta, hook, motion-camera-drift, motion-punch-in, split-panel, text-anchored-words, text-highlighter, text-word-pop, text-word-rise, transition-mosaic, transition-whip, ui-showcase). Preset terpadu (semua engine) dicari di `pustaka/INDEX.json`. Lint sumber pra-render `adaptor/hyperframes/lint/` (`tween_tabrakan.py`, `latar_lint.py`) hanya memeriksa kode HTML/GSAP, bukan meteran dan bukan pengganti menonton MP4. Boil 12 fps hanya untuk lapisan doodle; elemen lain mengikuti fps proyek.
- **Remotion:** UI produk kompleks, motion berlapis berbasis komponen, video panjang dengan render selektif. `toolkit/` (`curves.ts`, `Camera25D.tsx`, `LightWaveBg.tsx`, `Grain.tsx`), `pabrik/registry.json`, blok UI di `projects/tuntunly-canvas-remake/remotion/src/blok/`.
- **FFmpeg:** pre-grading, matte/cutout, pembersihan fps sumber, perakitan akhir V+A.
- Melanjutkan proyek wajib mengedit engine yang dipakai proyek itu, kecuali pemilik meminta migrasi. Pindah engine tidak membuang spesifikasi: ekspor `events.json` dan keyframe dari adaptor.

## 2. Dependensi dan storage
- Tidak ada symlink berantai `node_modules` antar-proyek.
- Cek `df -h` sebelum render berat; di Mac dengan disk di bawah 10 GiB jangan mulai render atau build besar. Render video, Blender, demucs, whisper dijalankan di server render (`pcrun`); `tools/doctor.sh --pc` memeriksa alatnya.
- macOS: `tools/mac-guard/mac_guard.py` untuk konkurensi dan toolchain GNU.

## 3. Paket kerja pekerja (±15-20k token)
Setiap subagen pembangun menerima: (1) `taste/<slug>/index.html`, (2) `references/kontrak-wajib.md`, (3) kutipan `DECISIONS.md` + `spec/ref-spec/<proyek>.json` + daftar beat/file tugasnya. **Pekerja tidak menerima video referensi** (juga saat uji skill); gaya datang dari ref-spec.
