# Vendored read-only skill texts (pinned, inactive)

Text copies for reference. Nothing here is installed, executed or activated by this repo. No worker may run `npm install`, `pip install`, `browser-act-cli` or any script in `vendor/`. Files are byte-identical to upstream at the pinned SHA (checked with `cmp` against the clones). Retrieved 2026-11-30. Do not edit; to update, re-fetch at a new SHA and change this table.

Full clones (depth 1) of the three repos plus `jakeschincariol_instagram-agent-skill` live in `/home/irfan/skill-sources/` as reference material only; nothing in them is activated.

| Repo | Path in repo | Pinned SHA | License | Vendored here | Excluded |
|---|---|---|---|---|---|
| browser-act/skills | `solutions/social-listening/{instagram-profile-posts,threads-user-posts,x-tweet-by-handle,x-tweet-search-by-query}`, `solutions/video-platforms/{tiktok-profile-videos,tiktok-search-videos}` | `593316aa0f8ccd88bdf745c92b24a50641701973` | MIT (BrowserAct) | `browser-act__skills/<skill>/` (SKILL.md plus `scripts/*.py`), repo `LICENSE` | every other skill (all other solutions, any write/DM/comment/warmup skill such as `x-dm-auto-chat`, `x-keyword-comment`, `reddit-warmup`); `.github/` workflows |
| badlogic/pi-skills | `brave-search/` | `90bb51cae36515a648515b633a81c0c6efc8c74d` | MIT (Mario Zechner) | `badlogic__pi-skills/brave-search/` (SKILL.md, `search.js`, `content.js`, `package.json`), repo `LICENSE` | `brave-search/package-lock.json`, `.gitignore`; `browser-tools/` (includes `browser-cookies.js`, Chrome profile use), and all other skills |
| sickn33/agentic-awesome-skills | `skills/boring-marketing-audience-research/` | `ee8ccaad5d3e1ffc7b31dd236e54e0aadf0bba3b` | MIT (code, `LICENSE`; this skill's own `LICENSE`: Boring Marketing, LLC); CC BY 4.0 for written content (`LICENSE-CONTENT`) | `sickn33__agentic-awesome-skills/boring-marketing-audience-research/` (SKILL.md, `references/voc-mining-judgment.md`, its LICENSE), repo `LICENSE` and `LICENSE-CONTENT` | all other skills; the sibling `boring-marketing-start-here` scripts the skill mentions (not vendored; the skill falls back when they are absent) |

## Review notes (read in full before adding)
No file contains `curl|bash`, obfuscated or encoded blobs, telemetry, cookie or credential reading, or posting actions. Items to know before activating anything:
- browser-act is used as recipe text only (executed with Browser OpenBot or headless Chromium; see SKILL.md); browser-act-cli is not used (closed source). Its SKILL.md files tell the agent to invoke `browser-act` (closed-source `browser-act-cli`) and to assist a login flow; X, Threads, Instagram and TikTok-search need a logged-in browser session. This repo's rules override: no login by workers, no Irfan's browser, no stealth. The Instagram and X skills also suggest "multiple stealth browsers" for throughput: not allowed here.
- The Instagram scripts call instagram.com's internal API from inside the logged-in page (same-origin fetch, session carried by the browser; the script reads no cookie value). They only GET.
- Each browser-act skill appends notes to a `browser-act-skill-forge-memories/` file in the working directory: a local write the activation brief must scope.
- pi-skills `brave-search` sends the query and, with `--content`, fetches result pages; `BRAVE_API_KEY` is read from the environment only. Account needs a credit card (free tier). Needs `npm install` first (not done).
- boring-marketing-audience-research writes `./brand/audience.md` and `voc.md` locally, can fan out subagents, and has optional paid keys (Firecrawl, Exa, ScrapeCreators, treg); activation must say which are allowed (default: none).
