# SUMBER · riset-konten-sosmed

Provenance of this skill. Instruction files carry no names, dates or stories; they live here. Vendored texts have their own record in `vendor/SUMBER.md`.

## Origin
- First version: steps R1 collect, R2 rank (eng-rank), R3 disqualify (owner rubric) for read-only social research, with the X JSON to CSV converter, browser recipes per platform and pinned vendor texts (git history up to the merge "Merge riset-konten-sosmed: read-only social research skill").
- Version 2 (R0-R6, three gates, decode, translate, evidence card, honesty contract) comes from two events on 2026-11-30:
  - **Kirana x Tuntunly research failure.** The idea batch for Tuntunly came back with 10 of 10 ideas built on promo or flexing posts, and the agents kept working through tool blockers as if the data were complete. This produced the value gate (R3), the honesty contract (§2) and the coverage block.
  - **Owner walkthrough of a 9-slide carousel**, "5 Hobi yang bikin kamu pede" (2373 likes on an account of about 8000 followers, 4 days old). The owner showed how a reference should be judged: reach relative to the account, value before sell, the slide-by-slide structure, and translation of the mechanism to the brand's personas (student, early-career worker). This became R0, R4, R5 and the golden eval `evals/cases/rks-001-carousel-referensi.json`. Slides were given as a local archive; they are not stored in the repo.
- Source proposal files (owner's Mac, workspace KhususAG): `usulan-riset-konten-v2/SKILL-PATCH.md` (method R0-R6 and honesty contract), `CONTOH-BEDAH.md` (worked evidence card), `SORT-FEED.md` (design of a dedicated tool).

## Not adopted from the proposal
- The proposal's R1 used a planned tool `rb` (`rb feed` for a sorted multi-term feed by reach ratio and age, `rb fetch --sheet` for shortlist download plus contact sheet, `rb check` as card and coverage validator, also as MCP). It is not built, so R1 is written tool-agnostically (sorted candidate table from today's collection, `reach-gate.py` for the numbers). When `rb` exists, R1, R4 and R6 can point to it. Its prerequisite is the open decision on a logged-in research account (K-RB1, same scope as D3): without it, Instagram search and follower counts are mostly unavailable and runs end `input-required`.
- eng-rank does not compute followers ratios, so gate 1 is a separate script (`scripts/reach-gate.py`); eng-rank stays the confirmation on account history.

## Changes
- 2026-11-30 [I] SKILL.md §1-§8, references/decode.md, references/evidence-card.md, scripts/reach-gate.py, evals/cases/rks-001: pipeline R0-R6 with gate 1 by script, value gate, decode, translate, evidence card and honesty contract; platform recipes moved verbatim to references/platforms.md; old "R4 = script-workshop" renumbered (writing stays in script-workshop) (2026-11-30-riset-konten-v2)
