---
id: "A01"
pola: Pilar Suara & Standar Mix Relatif
pack: 05-audio-sfx-pacing
kategori: sfx
kategori_lain: []
trigger: merancang seluruh lapisan audio dari nol dan menyeimbangkan level SFX, musik, dan VO relatif terhadap referensi
fungsi: [audio]
sumber: sintesis standar pilar SFX & level relatif VO
dilihat_bergerak: ya
diukur: ya
alias: []
vault: [../_vault/05-sfx-and-audio-mapping/93-change-marked-sound-hierarchy.md]
---
### A01 · Pilar Suara & Standar Mix Relatif
- **Trigger:** merancang seluruh lapisan audio dari nol dan menyeimbangkan level SFX, musik, dan VO relatif terhadap referensi
- **Anti-Pattern:** Melemahkan seluruh SFX ke −18…−27 dB sebelum mix sementara musik dibiarkan keras, meninggalkan lubang senyap digital (< −45 dBFS per 100 ms) di luar hening dramatis tertulis, atau memakai SFX tajam 2–6 kHz.
- **Invariant:** Terapkan pilar SFX (`transisi`, `tick`, `taktil`, `aksen`; `bed` hanya bila pemilik memintanya untuk proyek itu) dari pustaka SFXIrfan (`Asset/musik`) / Tier-2 berlisensi; mulai SFX di `0 dB` pre-fader dan posisikan di mix akhir `−6…−10 dB` (whoosh/swoosh/whip transisi; batas keras ≤ puncak VO −6 dB) / `−2…−6 dB` (aksen/impact) & `−12…−18 dB` (tick/foley) relatif VO; potong di jeda sunyi atau fade-out kosinus 150–400 ms (nol fade-in di serangan transien).
- **Primitives/Ref:** `guide/sfx/FAMILI.md`, `SFXIRFAN.md`, `EPIDEMIC.md`, `scripts/audio/ears.py`, `sfx_comfort.py`. · Vault: `../_vault/05-sfx-and-audio-mapping/93-change-marked-sound-hierarchy.md`
- **Gate:** `audio_order.py check` + meteran `scripts/gerbang/g01_g10_audio.py` (G3 terdengar, G5 kepadatan, G6–G9 mix) dibaca; angka di luar target dibereskan atau diberi alasan tertulis.
