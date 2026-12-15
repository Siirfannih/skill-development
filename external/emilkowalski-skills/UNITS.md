# Unit untuk router Canvas (bibit `units.yaml`)

Tuntunly Canvas menyuntikkan unit per fitur ke AI milik pengguna. Satu unit = satu file. `requires` = unit yang **wajib** ikut disuntikkan bersamanya; tanpa itu aturan hilang diam-diam (insiden R11: worker hanya membaca 2 file yang diwajibkan). `opsional` = muat hanya bila permintaannya cocok.

Fitur: `design` = desain statis (`vibedesign`), `storyboard` = unit storyboard, `board` = desain bebas / UI di papan Canvas.

Token = kata × 1,35 (diukur 2026-12-01 dengan `wc -w`, setelah patch di [`SOURCE.md`](SOURCE.md)).

| Unit | File | Fitur | Kata | Token | `requires` | Token + `requires` | `opsional` |
|---|---|---|---:|---:|---|---:|---|
| `bersama.penguat-brief` | [`claude/_bersama/penguat-brief.md`](../../claude/_bersama/penguat-brief.md) | design, storyboard, board | 398 | 537 | — | 537 | — |
| `emil.ui-cheatsheet` | [`ui-cheatsheet.md`](ui-cheatsheet.md) | board | 161 | 217 | — | 217 | — |
| `emil.performance-cheatsheet` | [`performance-cheatsheet.md`](performance-cheatsheet.md) | board | 103 | 139 | — | 139 | — |
| `emil.animate` | [`skills/animate/SKILL.md`](skills/animate/SKILL.md) | board | 1.867 | 2.520 | — | 2.520 | `emil.animate-recipes`, `emil.choreograph` |
| `emil.animate-recipes` | [`skills/animate/RECIPES.md`](skills/animate/RECIPES.md) | board | 1.151 | 1.554 | `emil.animate` | 4.074 | — |
| `emil.animation-vocabulary` | [`skills/animation-vocabulary/SKILL.md`](skills/animation-vocabulary/SKILL.md) | board, storyboard | 2.073 | 2.799 | — | 2.799 | — |
| `emil.review-animations` | [`skills/review-animations/SKILL.md`](skills/review-animations/SKILL.md) | board | 1.125 | 1.519 | `emil.review-standards` | 3.445 | `emil.choreograph` |
| `emil.review-standards` | [`skills/review-animations/STANDARDS.md`](skills/review-animations/STANDARDS.md) | board | 1.427 | 1.926 | — | 1.926 | `emil.choreograph` |
| `emil.choreograph` | [`skills/choreograph/SKILL.md`](skills/choreograph/SKILL.md) | board | 2.605 | 3.517 | — | 3.517 | `emil.choreograph-recipes` |
| `emil.choreograph-recipes` | [`skills/choreograph/RECIPES.md`](skills/choreograph/RECIPES.md) | board | 1.460 | 1.971 | `emil.choreograph` | 5.488 | — |
| `emil.apple-design` | [`skills/apple-design/SKILL.md`](skills/apple-design/SKILL.md) | board | 3.386 | 4.571 | — | 4.571 | `emil.performance-cheatsheet` |

## Paket usulan untuk `board`

| Kapan | Unit | Token |
|---|---|---:|
| Desain layar UI, tanpa gerak | `bersama.penguat-brief` + `emil.ui-cheatsheet` | 754 |
| Desain layar UI, fondasi lengkap | + `emil.apple-design` | 5.325 |
| Menambah gerak ke layar | `bersama.penguat-brief` + `emil.ui-cheatsheet` + `emil.animate` | 3.274 |
| Banyak elemen bergerak bersama | `emil.animate` + `emil.choreograph` | 6.037 |
| Mereview gerak yang sudah ada | `emil.review-animations` + `emil.review-standards` | 3.445 |
| Pengguna tidak tahu nama efek yang ia mau | `emil.animation-vocabulary` | 2.799 |

## Catatan untuk router

- **Bagian "Initial Response".** Tiap SKILL.md Emil membuka dengan perintah "jika dipanggil tanpa pertanyaan, jawab hanya dengan satu kalimat sapaan". Suntikkan unit bersama permintaan pengguna, bukan sendirian, agar AI pengguna tidak membalas dengan sapaan saja.
- **`disable-model-invocation: true`** ada di frontmatter `review-animations`. Di Claude Code artinya skill hanya jalan bila dipanggil pengguna; di Canvas router yang memutuskan, jadi baris ini tidak berpengaruh.
- **Rujukan antar-unit.** `animate` dan `review-standards` menyebut [`skills/choreograph/SKILL.md`](skills/choreograph/SKILL.md) untuk entrance berkelompok; `apple-design` menyebut [`performance-cheatsheet.md`](performance-cheatsheet.md). Itu sebabnya keduanya tercatat di `opsional`.
- **Bahasa.** Unit Emil berbahasa Inggris, `penguat-brief` berbahasa Indonesia. Keduanya aman digabung dalam satu suntikan.
