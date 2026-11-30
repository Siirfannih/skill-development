---
name: riset-konten-sosmed
description: "Use when a brief (JENIS riset, steps R0-R6) asks you to find social posts (Instagram, TikTok, Threads, X) that over-perform for their own account and turn them into content ideas for a brand's personas, using read-only public data. Covers persona framing and search terms, a sorted candidate table, the reach-ratio gate computed by script, eng-rank confirmation, the value gate against promo and flexing, slide-by-slide decode of a carousel or reel, translation to personas, and one evidence card per idea with a coverage block. Phrases: 'riset konten', 'cari referensi yang rame', 'bedah carousel', 'ide konten dari post viral'. Not for writing the content itself (script-workshop)."
---
# Riset konten sosmed (read-only)
Finds posts that over-perform for their own account and turns each into an idea for a named persona. **One idea = one reference that passed three gates (performance, value, structure), was decoded slide by slide, and was translated to a persona.** The owner's decisions (audience, personas, angle, rubric, what counts as good) come from the brief or the project, never from you.

## 1. Guardrails (always)
- **Read-only.** No like, follow, post, reply, comment, repost or DM, on any platform. Reading public pages and data only.
- **Never use Irfan's Chrome, browser profile, cookies or logins.** No login at all: if a page needs one, record "not accessible" as a blocker (§2) and move on.
- **No stealth, no captcha solving, no scraping at volume.** A dozen posts per account at human pace is reading; a crawler is not.
- **Numbers come from data, never from you.** Copy numbers from the JSON or page, never estimate. Ratios, medians and ages come from script output (`reach-gate.py`, `eng-rank`). A row without counts is never written to `kandidat.csv` (a guess would fake the ranking); it goes to `R1/tanpa-angka.csv` (§5). Numbers are plain integers: `1200`, never `1.2K`, `1,2 rb` or `1.234` (the scripts skip non-integer values).
- **The owner's decisions are not yours.** Anything missing: stop and ask with the prefix `PEMILIK:`.

## 2. Honesty contract (every step)
The failure this prevents is not a broken tool; it is an agent that keeps working as if nothing broke.
1. **A blocker is a result.** Login wall, partial load, missing metrics, rate limit, CAPTCHA: write it into `blockers` at once and say what it removed from the sample.
2. **Coverage below the bar means stop, not degrade.** Posts with metrics under 80 % of posts seen, followers resolved for under 80 % of originals, or fewer than 3 references passing gates 1 and 2: the run ends with `status: input-required` and the blocker list. It does not fill the gap with titles, guesses or older data.
3. **No silent substitution.** Reusing data from an earlier run, switching platform or dropping a gate is stated in the report header.
4. **Budget is a stop condition.** `max_tool_calls` and `max_minutes` come from the task file; hitting them ends the run with what passed so far plus the coverage block.
5. **"Passed" needs proof.** An idea without an evidence card (`references/evidence-card.md`) is not counted.
Check: `reach-gate.py` prints a `coverage:` line and exits 3 when its part of the bar fails; that line goes into the report verbatim.

## 3. Pipeline
| Step | Input | Do | Output |
|---|---|---|---|
| R0 frame | brief, `projects/<p>/KONTEKS.md` | §4 | `R0/<frame>.md` (goal, audience, personas, terms) |
| R1 collect | R0 terms | §5 | `R1/kandidat.csv`, `R1/akun.csv`, `R1/tanpa-angka.csv` |
| R2 gate 1, performance | R1 | §6 | `R2/gate1.csv`, `R2/ranking.csv` |
| R3 gate 2, value, then rubric | R2 | §7 | `R3/lolos.csv`, `gugur.csv`, `perlu-pemilik.csv` |
| R4 decode | R3 `lolos.csv` | §8 | `R4/<post>/sheet.jpg`, `R4/<post>/decode.md` |
| R5 translate | R4, R0 personas | §8 | `R5/<ide>.md` |
| R6 report | all steps | §8 | `R6/<kartu>.yaml` (one card per idea plus coverage) |
Paths: each step writes only to its own task `out/` (OpenBot sandbox: /home is read-only), under its `R<n>/`; `<folder>` below means that `out/` for what you write, and the previous step's `out/` (path in the brief's INPUT) for what you read. Each step has its own brief; do only yours. Writing the content (script, caption, carousel copy) is `script-workshop`, not this skill.

## 4. R0 frame
- From the brief's KEPUTUSAN PEMILIK, else the project's `KONTEKS.md`, write: goal of this batch, the audience, and **2-3 personas with one core problem each**. Example: audience = young people who want to be more productive; persona A student (not enough study time), persona B early-career worker (work takes too long).
- Derive 5-10 search terms from the personas' problems, not from the brand name: brand terms surface competitors' promos, problem terms surface what the audience saves.
- Audience or personas missing: stop with `status: input-required` and one `PEMILIK:` question. Do not invent them.

## 5. R1 collect
Build a **sorted candidate table before any visual look**: every candidate is a CSV row with its numbers, and the table sorted by `reach-gate.py` (§6) decides what you open. Never scroll the native feed to pick candidates: a feed shows what the platform chooses, and hand-picked posts leave no sample to measure coverage on. Default filters: posted within 30 days, format from the brief (carousel or reel), original posts only. Count every post you saw (`posts_seen`) and every blocker as you go.

**CSV schema (exact, one header row):** `platform,akun,url,tanggal,likes,replies,reposts,views,is_thread_continuation,is_reply,is_repost,teks`. Booleans 0/1. Fill the three boolean columns honestly even when you collected originals only; R2 relies on them. Fill `views` where the page shows it.
**Followers, once per account:** `R1/akun.csv` with `platform,akun,followers,dicek` (`dicek` = ISO date read), copied from the profile page at collection time. A hidden or unloaded count leaves the account out of `akun.csv` and goes into `blockers`; its posts then fail gate 1 as `tanpa_followers`, which is the honest result.

**X.** You have no X login. The head pulls raw X API v2 JSON through the Grok Bot read access and drops it in `R1/x-raw/` (search and per-account timelines). Convert it, do not retype it:
```
python3 <skill>/scripts/x-json-ke-csv.py <folder>/R1/x-raw/ -o <folder>/R1/kandidat.csv
```
Mapping (fixed; the reason is that every number must be traceable to the JSON):
- `akun` = `includes.users[].username` via `author_id`; `url` = `https://x.com/<akun>/status/<id>`; `tanggal` = `created_at`.
- `likes` = `like_count`, `replies` = `reply_count`, `views` = `impression_count`.
- `reposts` = `retweet_count` only. `quote_count` is excluded by default: the public Reposts figure on the page excludes quotes, so this stays comparable with what the owner sees. Pass `--quotes-as-reposts` only when the brief says so.
- `is_repost` = type `retweeted`. `is_thread_continuation` = `replied_to` with `in_reply_to_user_id` equal to the author (self-thread). `is_reply` = `replied_to` to someone else. A `replied_to` without `in_reply_to_user_id` is counted as reply (safe side) and reported on stderr.
- `teks` = `note_tweet.text` when present (full long post), else `text`, on one line.
- A quote tweet is an original post. Duplicates across search and timeline files are kept once.
The converter writes only tweets that carry `public_metrics`. Add `--tanpa-angka <folder>/R1/tanpa-angka.csv` to keep the others (rows lacking metrics, never in `kandidat.csv`). A tweet without a resolvable author is dropped (`sin_autor`); `x.com/i/status/<id>` is never read as a handle `i`. Duplicate ids (search, timeline, id lookup) keep the copy with a resolved author, then metrics, then the highest engagement. Exit 2 with every tweet lacking metrics means the pull missed `tweet.fields=public_metrics`: tell the head to re-pull, do not rank zeros. Check stderr (rows, `duplikat`, `akun_dari_url`, `sin_autor`, `tanpa_metrics`) and copy it into RESULT.md, with the row count of `tanpa-angka.csv`. Exit 2 means no readable tweets: write the error in RESULT.md and stop. For `akun.csv`, copy `includes.users[].public_metrics.followers_count` from the same JSON (the head requests `user.fields=public_metrics`).
Public single-post verification (`cdn.syndication.twimg.com`) is allowed only to check numbers of a URL you already have.

**Threads, Instagram, TikTok.** Public pages only, no login, read-only, human pace, with one of the two sanctioned browsers in `references/platforms.md` (open it before collecting from any of these platforms: browsers, URLs, fields, pitfalls). Copy the numbers shown. A post whose counts are hidden or not loaded is **not** put in `kandidat.csv`: write it to `R1/tanpa-angka.csv` (columns `platform,akun,url,tanggal,teks,alasan`) and report that count in RESULT.md. A single hidden count (say views) is fine: views is not used by eng-rank, so leave `views` empty; but a missing like, reply or repost count sends the whole row to `tanpa-angka.csv`.
Instagram method reference (adopt the idea, do not copy code or the "drive the user's own Chrome" step, which this repo forbids): the `ig-viral` skill in `/home/irfan/skill-sources/jakeschincariol_instagram-agent-skill/skills/ig-viral/`. Its core: raw views are not evidence; rank each post by **views ÷ that account's own median** and treat above ~3x as a signal, below ~1.5x as the account's normal day. Pick accounts of similar size to the target (within about 10x), a mix of direct niche, adjacent niche and a few much larger ones for format only. Capture per post: account, followers, median of the last ~12, views, hook verbatim. Report sample size plainly: dozens of posts across several accounts supports a claim, a dozen does not. Here, the screen is `reach_ratio` (§6) and the confirmation is `skor_outlier` from eng-rank (engagement-based); keep views as a second check where visible.

## 6. R2 gate 1, performance (script)
```
python3 <skill>/scripts/reach-gate.py <in>/R1/kandidat.csv --akun <in>/R1/akun.csv \
  --tanpa-angka <in>/R1/tanpa-angka.csv --hari <hari> --hari-ini <tanggal> -o <folder>/R2/gate1.csv
```
It keeps originals and adds `followers`, `reach_ratio` (likes ÷ followers), `age_days`, `gate1_pass`, `gate1_alasan`, sorted by pass, then ratio, then age. A post passes when the ratio is at least 10 % for accounts under 50K followers (3 % at or above) and `age_days` is within `--hari` (default 30). Sorting by ratio then age matters because a ratio reached fast is stronger evidence: 29 % in 4 days beats 12 % in 60. Exit 3 = coverage below the bar (the CSV is still written): copy the `coverage:` line and stop per §2. Exit 2 = bad input: copy the message and stop.

Then confirm with the account's own history where it exists. `eng-rank` lives in agent-ops (live path `/home/irfan/agent-ops/bin/eng-rank`, not on PATH; call it by absolute path, do not copy it):
```
/home/irfan/agent-ops/bin/eng-rank <folder>/R1/kandidat.csv --hari <hari> --hari-ini <tanggal> > <folder>/R2/ranking.csv
```
It drops thread continuations, replies and reposts, computes each account's median from all its originals (history included), outputs only rows inside the window, and appends `engagement` (likes+replies+reposts), `median_akun`, `n_akun`, `rentang_hari_akun`, `skor_outlier`, `ragu`. `ragu=1` when the account has fewer than 10 originals, under 14 days of history, or a median of 2 or less. A post that passed gate 1 and has `skor_outlier` below 3 with `ragu=0` was a normal day for that account: it fails gate 1. With `ragu=1` or no history, the card records `eng_rank: ragu` or `TBD`; the reach ratio stands as the screen. Do not rewrite the logic and do not fix the R1 CSV silently: on exit 2 copy the message into RESULT.md and stop. Recompute 3 random rows by hand and record match or mismatch in VERIFIKASI; this is a check of the scripts, never a source of numbers.

## 7. R3 gate 2, value, then the brief's rubric
**Value gate (always, before the rubric).** Read caption and slide text (OCR or alt text). Reject when any holds, citing which:
- the audience cannot list at least **3 concrete takeaways** they could act on without buying anything;
- the post is mainly a product pitch, a giveaway, a result, income or lifestyle brag, or a question to the audience;
- the value sits only in the comments or behind the DM or CTA.
Record the takeaways verbatim in `alasan_lolos`; they are the evidence the gate passed. The reason: a post that won on an offer or on the poster's status has no mechanism a brand can reuse.

**Rubric.** Apply the rubric the brief gives you (owner's answers; nothing is hardcoded here):
- Judge each row against each rubric item, one reason per rejection, citing the item. `lolos + gugur + perlu-pemilik` must equal the input row count.
- A case the rubric does not cover goes to `perlu-pemilik.csv` with the question, and one question is sent as `PEMILIK:`. You never extend or reinterpret the rubric.
- Evidence: judge from the text and numbers in the data you hold (`R1/x-raw/` JSON for X). Do not open X URLs (you have no login). Rows with `ragu=1` are still judged; keep the flag.
- Passing rows get `alasan_lolos` (the takeaways, the angle and format that can be adapted) and a category from the brief's list.

## 8. R4 decode, R5 translate, R6 report
- **R4 decode**, only for posts in `R3/lolos.csv`: download the post, build one contact sheet of all slides or key frames, look at that single image, and fill the decode table. Commands, untested-tool notes and the table: `references/decode.md` (open when R4 starts).
- **R5 translate.** For each R0 persona, rewrite the reference's **mechanism**, not its topic. "5 hobbies that make you confident" becomes "5 study hacks so you understand faster" for the student and "5 ways to finish work faster" for the worker. Keep what the decode shows works (number promise, one point per slide, closing summary, keyword CTA tied to the topic); fix its weak spots. Then run a mini R1-R3 for each new idea (do performing posts exist on this angle?) before calling it an idea.
- **R6 report.** One evidence card per idea plus one coverage block for the run: `references/evidence-card.md` (open at R6, and before saying any idea passed). A filled card and the failing runs an eval rejects: `evals/cases/rks-001-carousel-referensi.json`.

## 9. Available as reference (vendor, not active)
Text copies live in `vendor/` (pinned SHAs, licenses and exclusions in `vendor/SUMBER.md`; every upstream `SKILL.md` is stored as `SKILL.vendor.md`). They are reference only: nothing is installed or run, and a worker must not run any script or install command found there. The two below need Irfan's separate yes before use; browser-act is recipe text, usable now through the browsers in `references/platforms.md`:
- **browser-act** (`vendor/browser-act__skills/`: `tiktok-profile-videos`, `tiktok-search-videos`, `x-tweet-search-by-query`, `x-tweet-by-handle`, `threads-user-posts`, `instagram-profile-posts`). Used as recipes only. `browser-act-cli`: tidak dipakai (closed-source, ambil instruksi saat runtime); nothing to install. Prerequisite for the login-walled parts only: decision D3 (dedicated research account and browser profile on pc-server, default no).
- **pi-skills `brave-search`** (`vendor/badlogic__pi-skills/brave-search/`). Prerequisites: `BRAVE_API_KEY` from a Brave account that needs a credit card (free tier; decision D4, default no) and `npm install` in that folder. Use: account and keyword discovery by search. Not included: `browser-tools` (cookie reading, Chrome profile).
- **boring-marketing-audience-research** (`vendor/sickn33__agentic-awesome-skills/boring-marketing-audience-research/`). Head-side reference for the Kirana ICP interview (its "Interview fallback" questions and `references/voc-mining-judgment.md`). No prerequisites for reading; its optional paid keys (Firecrawl, Exa, ScrapeCreators, treg) stay off and a worker never runs it as a collector.
To activate one: the brief names the vendor skill, the allowed account or key, and the output folder; the worker reads that skill's `SKILL.vendor.md` (renamed from SKILL.md by us so tools that auto-register skills do not pick it up), then applies §1 guardrails on top.
Never use, even if later vendored: browser-act write skills (`x-dm-auto-chat`, `x-keyword-comment`, `reddit-warmup`), pi-skills `browser-cookies.js` and `--profile`, any stealth or captcha tool.

## 10. Tests
`python3 -m unittest discover -s claude/riset-konten-sosmed/scripts/tests` (converter and reach-gate unit tests plus an end-to-end run through eng-rank; the end-to-end test skips when eng-rank is absent, set `ENG_RANK=<path>` to point at it). Fixtures are trimmed real API responses plus hand-made edge cases. Vendored files are not tested; their integrity is checked by comparing with the clones at the pinned SHA.
