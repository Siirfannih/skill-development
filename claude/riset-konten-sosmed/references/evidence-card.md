# R6 evidence card and coverage block
Open at R6, and before saying any idea passed (`SKILL.md` §2 item 5). A filled card and the failing runs an eval rejects: `evals/cases/rks-001-carousel-referensi.json`.

## 1. One card per idea (`R6/<kartu>.yaml`)
Every number is copied from script output (`R2/gate1.csv`, `R2/ranking.csv`), never typed from memory or computed by hand. A field you could not fill says `TBD` and why; it is not guessed.
```yaml
idea_id: <run>-<nn>
reference:
  url:              # post URL
  account:          # handle as shown on the post
  collected_at:     # ISO date the numbers were read
  format:           # carousel, n slides, ratio (px) | reel, seconds
gate1_performance:  # from R2/gate1.csv and R2/ranking.csv
  likes:
  followers:
  reach_ratio:      # reach_ratio column, as written
  age_days:
  eng_rank:         # skor_outlier and ragu, or "ragu" / TBD when there is no history
gate2_value:
  takeaways: []     # >= 3, verbatim, each actionable without buying
  promo_share:      # e.g. "2 of 9 slides"
decode:             # the R4 table, references/decode.md §3
  slide_map: []
  hook_mechanics:
  visual_system: {palette: [], headline_body_ratio:, template:}
  value_sell_split:
  interaction:
  weak_spots: []
translate:          # R5, one line per R0 persona
  persona_<name>:
  keep: []
  fix:
  next_step:        # mini R1-R3 for this idea, or its result
```

## 2. Coverage block (once per run, at the top of the report)
```yaml
status: ok | input-required
coverage:
  terms_searched:
  posts_seen:           # from reach-gate's coverage line
  posts_with_metrics:   # under 80 % of posts_seen -> input-required
  followers_resolved:   # under 80 % of originals -> input-required
  passed_gate1:
  passed_gate2:         # under 3 -> input-required
  decoded:
  blockers: []          # e.g. "threads: login wall on profile pages (13 profiles)"
substitutions: []       # earlier-run data, platform switch, dropped gate (SKILL.md §2 item 3)
```
