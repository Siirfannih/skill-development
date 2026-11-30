---
name: riset-konten-sosmed
description: "Use when a brief (JENIS riset, steps R1 collect, R2 rank, R3 disqualify) asks you to find high-engagement social posts (X, Threads, Instagram, TikTok) for content ideas, using read-only public data. Covers turning X API v2 JSON into the eng-rank CSV, deterministic engagement ranking, and rubric-based disqualification. Not for writing the content itself (script-workshop, R4)."
---
# Riset konten sosmed (read-only)
Finds posts that over-perform for their own account, so the owner can adapt the angle. Three mechanical-to-judgment steps; the owner's decisions (audience, angle, reference examples, what counts as good) always come from the brief, never from you.

## 1. Guardrails (always)
- **Read-only.** No like, follow, post, reply, comment, repost or DM, on any platform. Reading public pages and data only.
- **Never use Irfan's Chrome, browser profile, cookies or logins.** No login at all: if a page needs one, record "not accessible" and move on.
- **No stealth, no captcha solving, no scraping at volume.** A dozen posts per account at human pace is reading; a crawler is not.
- **Numbers you cannot verify are marked RAGU.** Copy numbers from the JSON or page, never estimate. A row without counts is never written to `kandidat.csv` (eng-rank skips and counts such rows, so a guess would fake the ranking); it goes to `R1/tanpa-angka.csv` (see §3). Numbers are plain integers: `1200`, never `1.2K`, `1,2 rb` or `1.234` (eng-rank skips rows with non-integer metrics).
- **The owner's decisions are not yours.** Audience, angle, reference examples and "good/relevant" criteria come from the brief's KEPUTUSAN PEMILIK section. Anything missing: stop and ask with the prefix `PEMILIK:`.

## 2. Pipeline
| Step | Input | Do | Output |
|---|---|---|---|
| R1 collect | brief, `R1/x-raw/` | §3 | `R1/kandidat.csv` |
| R2 rank | `R1/kandidat.csv` | §4 | `R2/ranking.csv` |
| R3 disqualify | `R2/ranking.csv` | §5 | `R3/lolos.csv`, `gugur.csv`, `perlu-pemilik.csv` |
Paths: each step writes only to its own task `out/` (OpenBot sandbox: /home is read-only), under `R1/`, `R2/`, `R3/`; the `<folder>` below means that `out/` for what you write, and the previous step's `out/` (path in the brief's INPUT) for what you read. R4 (shortlist and adaptation) is `script-workshop`, not this skill. Each step has its own brief; do only yours.

## 3. R1 collect
**CSV schema (exact, one header row):** `platform,akun,url,tanggal,likes,replies,reposts,views,is_thread_continuation,is_reply,is_repost,teks`. Booleans 0/1. Fill the three boolean columns honestly even when you collected originals only; R2 relies on them.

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
The converter writes only tweets that carry `public_metrics`. Add `--tanpa-angka <folder>/R1/tanpa-angka.csv` to keep the others (rows lacking metrics, never in `kandidat.csv`). A tweet without a resolvable author is dropped (`sin_autor`); `x.com/i/status/<id>` is never read as a handle `i`. Duplicate ids (search, timeline, id lookup) keep the copy with a resolved author, then metrics, then the highest engagement. Exit 2 with every tweet lacking metrics means the pull missed `tweet.fields=public_metrics`: tell the head to re-pull, do not rank zeros. Check stderr (rows, `duplikat`, `akun_dari_url`, `sin_autor`, `tanpa_metrics`) and copy it into RESULT.md, with the row count of `tanpa-angka.csv`. Exit 2 means no readable tweets: write the error in RESULT.md and stop.
Public single-post verification (`cdn.syndication.twimg.com`) is allowed only to check numbers of a URL you already have.

**Threads, Instagram, TikTok.** Public pages only, no login, read-only, human pace, with one of the two sanctioned browsers in "Recipes per platform" below (never Irfan's Chrome or profile). Copy the numbers shown. A post whose counts are hidden or not loaded is **not** put in `kandidat.csv`: write it to `R1/tanpa-angka.csv` (columns `platform,akun,url,tanggal,teks,alasan`) and report that count in RESULT.md. A single hidden count (say views) is fine: views is not used by eng-rank, so leave `views` empty; but a missing like, reply or repost count sends the whole row to `tanpa-angka.csv`.
Instagram method reference (adopt the idea, do not copy code or the "drive the user's own Chrome" step, which this repo forbids): the `ig-viral` skill in `/home/irfan/skill-sources/jakeschincariol_instagram-agent-skill/skills/ig-viral/`. Its core: raw views are not evidence; rank each post by **views ÷ that account's own median** and treat above ~3x as a signal, below ~1.5x as the account's normal day. Pick accounts of similar size to the target (within about 10x), a mix of direct niche, adjacent niche and a few much larger ones for format only. Capture per post: account, followers, median of the last ~12, views, hook verbatim. Report sample size plainly: dozens of posts across several accounts supports a claim, a dozen does not. Here, the ratio is `skor_outlier` from eng-rank (engagement-based); keep views as a second check where visible.

### Recipes per platform (browser)
Two sanctioned browsers, both on pc-server, both without login and read-only (GET of public pages; no click on like/follow/reply, no typing in forms, no new login):
- **(1) Browser OpenBot**: the built-in browser of OpenBot agents (workers on `openbot:*`). Example of use: `/var/lib/openbot/OpenBot/Shared/aops/kon-tuntunly-ide-v3b-3011/JEJAK.md` (steps 3-6, 9).
- **(2) Headless Chromium + Python (playwright)**, for claude2 or any headless worker. Example: `/home/irfan/agent-ops/tasks/kon-tuntunly-ide-v3e-3011/tmp/search.py` (keyword search) and `prof2.py` (profile). Approach, do not copy blindly: launch chromium without a profile, viewport about 1000x1600, `goto` with `domcontentloaded`, scroll by `mouse.wheel` in steps with a 1.5-2.2 s wait, collect the text of every `div[data-pressable-container="true"]` after each step and de-duplicate by the first ~100 characters, then parse the trailing numeric lines (order: like, reply, repost, share; share is not counted by eng-rank) and the date line (`dd/mm/yy` or `5h/3d/2w`).
The vendored browser-act `SKILL.vendor.md` files are **recipes only** (which URL, which fields, which order, known pitfalls). `browser-act-cli` itself is not used: closed source, instructions are taken at runtime, so read the recipe and execute it with browser (1) or (2). Where a recipe says "assist login", "stealth browsers" or "multiple fingerprints", skip that part.
| Platform | URL and fields | Pitfalls |
|---|---|---|
| Threads | `threads.com/@<user>` (profile) and `threads.com/search?q=<kw>&serp_type=default` (search, Top tab). Per post: text, date, like, reply, repost, post URL. Recipe: `vendor/browser-act__skills/threads-user-posts/SKILL.vendor.md` | **No login = text visible but counts sometimes missing: the post goes to `R1/tanpa-angka.csv`, not `kandidat.csv`.** **Profile lists are virtualized**: only the posts near the viewport are in the DOM (a profile may show just the last ~5), so scroll and wait, collect after every step, and never compute an account median from one pass; a median from a partial list is thin (eng-rank flags small n as RAGU, but only from the rows you give it) and an earlier wrong median in practice came from exactly this. Thread continuations (low numbers 0-4) are not top-level posts. Without login the wall appears after roughly 15 posts. |
| TikTok | profile `tiktok.com/@<user>`: video list with play/like/comment/share counts, public without login. Search `tiktok.com/search/video?q=` needs login: not available (D3). Recipes: `tiktok-profile-videos`, `tiktok-search-videos` | Counts load from signed XHR the page makes itself; in a plain headless browser read what is rendered, and only what is rendered. Region blocks (e.g. Hong Kong) mean no data: record "not accessible". |
| Instagram | public profile page only. Per-post detail and the feed API need login (D3): stays off, numbers missing: rows go to `R1/tanpa-angka.csv`. Recipe: `instagram-profile-posts` (its API calls only work logged in) | Do not call instagram.com internal API endpoints. Views are usually hidden on public pages: use `ig-viral` logic only where views are visible. |
| X | **Primary: Grok Bot API JSON, §3 above.** Browser only to spot-check a known URL (or syndication `cdn.syndication.twimg.com` for a known post id). Recipes `x-tweet-by-handle`, `x-tweet-search-by-query` are not run. | X search and timelines need login (D3): not available in the browser path. Never infer an account's median from spot checks. |
Login-walled data (X search, IG detail, TikTok search) stays behind decision D3: a dedicated research account on a dedicated browser profile on pc-server, default no. Never Irfan's Chrome profile.

## 4. R2 rank
`eng-rank` lives in agent-ops (live path `/home/irfan/agent-ops/bin/eng-rank`, not on PATH; call it by absolute path, do not copy it):
```
/home/irfan/agent-ops/bin/eng-rank <folder>/R1/kandidat.csv --hari <hari> --hari-ini <tanggal> > <folder>/R2/ranking.csv
```
It drops thread continuations, replies and reposts, computes each account's median from all its originals (history included), outputs only rows inside the window, and appends `engagement` (likes+replies+reposts), `median_akun`, `n_akun`, `rentang_hari_akun`, `skor_outlier`, `ragu`. `ragu=1` when the account has fewer than 10 originals, under 14 days of history, or a median of 2 or less. Do not rewrite the logic and do not fix the R1 CSV silently: on exit 2 copy the message into RESULT.md and stop. Recompute 3 random rows by hand and record match or mismatch in VERIFIKASI.

## 5. R3 disqualify
Apply the rubric the brief gives you (owner's answers, passed in the brief; nothing is hardcoded here). Rules of use:
- Judge each row against each rubric item, one reason per rejection, citing the item. `lolos + gugur + perlu-pemilik` must equal the input row count.
- A case the rubric does not cover goes to `perlu-pemilik.csv` with the question, and one question is sent as `PEMILIK:`. You never extend or reinterpret the rubric.
- Evidence: judge from the text and numbers in the data you hold (`R1/x-raw/` JSON for X). Do not open X URLs (you have no login). Rows with `ragu=1` are still judged; keep the flag.
- Passing rows get `alasan_lolos` (the angle and format that can be adapted) and a category from the brief's list.

## 6. Available as reference (vendor, not active)
Text copies live in `vendor/` (pinned SHAs, licenses and exclusions in `vendor/SUMBER.md`; every upstream `SKILL.md` is stored as `SKILL.vendor.md`). They are reference only: nothing is installed or run, and a worker must not run any script or install command found there. The two below need Irfan's separate yes before use; browser-act is recipe text, usable now through browsers (1)/(2):
- **browser-act** (`vendor/browser-act__skills/`: `tiktok-profile-videos`, `tiktok-search-videos`, `x-tweet-search-by-query`, `x-tweet-by-handle`, `threads-user-posts`, `instagram-profile-posts`). Used as recipes only (see "Recipes per platform"). `browser-act-cli`: tidak dipakai (closed-source, ambil instruksi saat runtime); nothing to install. Prerequisite for the login-walled parts only: decision D3 (dedicated research account and browser profile on pc-server, default no).
- **pi-skills `brave-search`** (`vendor/badlogic__pi-skills/brave-search/`). Prerequisites: `BRAVE_API_KEY` from a Brave account that needs a credit card (free tier; decision D4, default no) and `npm install` in that folder. Use: account and keyword discovery by search. Not included: `browser-tools` (cookie reading, Chrome profile).
- **boring-marketing-audience-research** (`vendor/sickn33__agentic-awesome-skills/boring-marketing-audience-research/`). Head-side reference for the Kirana ICP interview (its "Interview fallback" questions and `references/voc-mining-judgment.md`). No prerequisites for reading; its optional paid keys (Firecrawl, Exa, ScrapeCreators, treg) stay off and a worker never runs it as a collector.
To activate one: the brief names the vendor skill, the allowed account or key, and the output folder; the worker reads that skill's `SKILL.vendor.md` (renamed from SKILL.md by us so tools that auto-register skills do not pick it up), then applies §1 guardrails on top.
Never use, even if later vendored: browser-act write skills (`x-dm-auto-chat`, `x-keyword-comment`, `reddit-warmup`), pi-skills `browser-cookies.js` and `--profile`, any stealth or captcha tool.

## 7. Tests
`python3 -m unittest discover -s claude/riset-konten-sosmed/scripts/tests` (converter unit tests plus an end-to-end run through eng-rank; the end-to-end test skips when eng-rank is absent, set `ENG_RANK=<path>` to point at it). Fixtures are trimmed real API responses plus one hand-made edge-case file. Vendored files are not tested; their integrity is checked by comparing with the clones at the pinned SHA.
