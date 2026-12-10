---
id: "63"
pola: Virtual Camera Desktop Stage
pack: 01-motion-camera-transitions
kategori: camera
kategori_lain: [layout, typography]
trigger: demo fitur produk atau AI tool tanpa pembicara; urutan klik lalu hasil muncul; prompt terbaca
fungsi: [langkah, bukti]
sumber: desktop stage · 30 fps
dilihat_bergerak: ya
diukur: ya
alias: []
vault: [../_vault/01-camera-and-transitions/63-virtual-camera-desktop-stage.md]
---
### 63 · Virtual Camera Desktop Stage
- **Trigger:** demo fitur produk atau AI tool tanpa pembicara; urutan klik lalu hasil muncul; prompt terbaca
- **Anti-Pattern:** Memotong kaku antar tangkapan layar penuh tanpa jangkar ruang, menaruh teks kaca di atas latar terang tanpa kontras, atau memotong huruf ucapan di tepi jendela. Memakai geser kamera virtual sebagai sambungan bawaan antar-adegan: tiap sambungan rapi, deretnya monoton (R16 Tuntunly: 23 dari 38 transisi geser kamera).
- **Invariant:** Susun UI di satu kanvas `Papan.tsx` / `SpatialAnchorCamera.tsx` dan gerakkan kamera virtual mengikuti aksi klik; jendela aktif mengisi fokus utama dengan teks ucapan di dalam margin aman 5% (`role: bleed-display` hanya untuk teks grafis latar). Kamera virtual menyusuri SATU demo searah aksinya; ia bukan kosakata transisi. Sambungan antar-adegan dipilih dari makna kalimat (`../../references/visual-motion.md` §1b: M01, 14, 25, 65, M02, preset `transisi-*`), dan bidang yang sudah selesai dibangun tidak digeser tanpa aksi baru di dalamnya.
- **Primitives/Ref:** `scripts/remotion/ae-primitives/kamera/SpatialAnchorCamera.tsx`, `MotionBlurWrapper.tsx`, `curves.ts`, keyframes `63-k1..k10`. · Vault: `../_vault/01-camera-and-transitions/63-virtual-camera-desktop-stage.md`
- **Gate:** `motion_lint.py` + `teks_cek.py` PASS. Bunyi (`transisi` & `tick`) dibaca dari `gerak_sfx.py` + G1/G5 (`g01_g10_audio.py`): indera, bukan gerbang.
