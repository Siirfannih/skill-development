---
id: "Q04"
pola: Audio Stem Meters
pack: 06-qc-and-verification
kategori: qc
kategori_lain: [sfx]
trigger: verifikasi final seluruh stem VO, SFX, dan musik setelah fase visual lulus dan sebelum MP4 final
fungsi: [qc]
sumber: sintesis gerbang produksi audio & meteran G1–G10 (audio tidak dites di HP: KEPUTUSAN #10)
dilihat_bergerak: ya
diukur: ya
alias: []
vault: [../_vault/05-sfx-and-audio-mapping/93-change-marked-sound-hierarchy.md]
---
### Q04 · Audio Stem Meters
- **Trigger:** verifikasi final seluruh stem VO, SFX, dan musik setelah fase visual lulus dan sebelum MP4 final
- **Anti-Pattern:** Menguji loudness hanya dari rata-rata global (sementara musik hilang di beberapa detik atau ekor SFX terpotong), lupa mengecek hasil sesudah encode AAC (+0,8 dBTP), atau mengirim mix tanpa membaca meteran pada MP4 final. Audio sama di semua perangkat: yang dicek di skala HP hanya visual dan keterbacaan (`keterbacaan_hp.py`).
- **Invariant:** Kunci urutan stem via `audio_order.py`, audit sinkron bunyi-gerak via `frame_audit.py --fase audio`, ukur jendela lokal 100 ms–1 dtk pada file kiriman (meteran `g01_g10_audio.py` G1–G10, `sfx_potong.py`), lalu jalankan `gerbang_produksi.sh`.
- **Primitives/Ref:** `scripts/gate/audio_order.py`, `scripts/gerbang/g01_g10_audio.py`, `sfx_potong.py`, `scripts/juri/gerbang_produksi.sh`. · Vault: `../_vault/05-sfx-and-audio-mapping/93-change-marked-sound-hierarchy.md`
- **Gate:** `audio_order.py` + `sfx_potong.py` + `gerbang_produksi.sh` exit 0; meteran `g01_g10_audio.py` (laporan `--json` terikat md5 render) dilampirkan ke `serah_gate.py`.
