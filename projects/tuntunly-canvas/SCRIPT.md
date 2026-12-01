# Tuntunly Canvas — Launch Video Narrative Script (`SCRIPT.md`)

- **Format:** `16:9` (`1920x1080`, `30fps`), `71.0s` (`2,130 frames`)
- **Language & Tone:** English VO — calm, narrative, non-salesy (Addxstudio pacing & restraint + HeyClicky interactive buddy/cursor energy + `janengtran` responsive widget beat)
- **Word Count & Duration Math:**
  - **Written words:** `151` words
  - **Spoken words:** `153` words (`tuntunly.com` spoken as *"tuntunly dot com"* = 3 spoken words)
  - **Speaking rate (`140 WPM` / `2.333 wps`):** `65.57s` continuous speech + `5.43s` intentional act/beat breathing pauses = **`71.0s`** (target window: `65–72s`, `145–175` words)
- **CTA:** `tuntunly.com` (canonical app URL note: `canvas.jadisatu.cloud`)
- **Voice Direction (for later ElevenLabs generation — do NOT generate yet):** Warm, measured, unhurried studio narrator (matching `addxstudio.mp4` cadence; natural commas and em-dashes, zero hype inflection).

---

## Continuous Spoken VO Script

```text
Every strong idea starts messy — a quick sketch, a rough note, an open thought.
Then you bounce between five different tools just to make it move.

Most canvases stop at static moodboards and disconnected nodes.
Not because the idea is weak — the system just stops too early.

Meet Tuntunly Canvas.

It takes you end-to-end in one canvas — notes and sketches, to structured design, live React storyboards, and rendered motion video.
Driven by the AI you already pay for — plug in Claude, ChatGPT, or your own coding agent directly through MCP.
Copy any card as a prompt, with no extra AI subscription or token markup.

Built-in design rules and taste gates keep every frame cohesive — so you stay the director.

Your process. Your iterations. Your control.

One living workspace, built to finish what you start.

Canvas for Builder. Educator. Student.

Tuntunly. The work behind your best work.
Try it now at tuntunly.com.
```

---

## Word Count & Duration Audit (`140 WPM`)

| Act | Beats | Scenes | Written Words | Spoken Words | Speech @ 140 WPM | Pause Buffer | Runtime |
|---|---|---|---:|---:|---:|---:|---:|
| **Act 1 · Universal Creative Problem** | `B01`–`B04` | `S01`–`S02` | 47 | 47 | 20.14s | 1.06s | `00:00.0 – 00:21.2` (`21.2s`) |
| **Act 2 · End-to-End Canvas & BYO AI (MCP)** | `B05`–`B08` | `S03`–`S04` | 57 | 57 | 24.43s | 1.37s | `00:21.2 – 00:47.0` (`25.8s`) |
| **Act 3 · Taste Gates & Interactive Control** | `B09`–`B10` | `S05` | 21 | 21 | 9.00s | 1.30s | `00:47.0 – 00:57.3` (`10.3s`) |
| **Act 4 · Persona Crescendo & CTA** | `B11`–`B14` | `S06` | 26 | 28 | 12.00s | 1.70s | `00:57.3 – 01:11.0` (`13.7s`) |
| **Total** | **14 beats** | **6 scenes** | **151** | **153** | **65.57s** | **5.43s** | **`71.0s` (`2,130 frames`)** |

---

## Detailed Beat & Putaran-1 Scene Table

> **Visual Continuity Rules (`TuntunlyBuddy` + Design System):**
> - **Canvas Ground:** Warm paper `#F9F7F3`, ink `#141414`, primary accent `#7B5CE1`, Geist typography, crisp `1px` hairlines (`#E8E4E9`), no glass/neon glow.
> - **Buddy Component (`TuntunlyBuddy.tsx`):** Roles `'plan'` (`#7B5CE1`), `'research'` (`#7EBB3C`), `'build'` (`#E85D2A`), `'review'` (`#141414`). Expressions: `'idle'`, `'thinking'`, `'checking'`, `'surprised'`, `'proud'`, `'pointing'`, `'working'`, `'celebrate'`.
> - **Text Discipline:** Max `1–4` words per on-screen block, placed in clean negative space, never stacked as dual focal points over busy UI.

### Scene `S01` (`00:00.0 – 00:11.4`, `342 frames`) · Open Canvas & Fragmented Handoffs

| Beat | Time | VO Line | On-Screen Text (≤4 words) | Buddy Role & Expression | Cursor Action | UI / Surface Needed | Camera Movement |
|---|---|---|---|---|---|---|---|
| `B01` | `00:00.0 – 00:06.1` | *"Every strong idea starts messy — a quick sketch, a rough note, an open thought."* | `Ideas start messy.` | `plan` · `idle` → `surprised` | Enters right-bottom, hovers & taps TuntunlyBuddy pill (`"Ready when you are"`), then drags a sketch stroke onto paper | Warm `#F9F7F3` `BoardCanvas` grid (`1px` dots), Excalidraw-style freedraw stroke, Note card (`"Launch hook"`), Prompt card (`"Draft beat 1"`) | Gentle `1.04x → 1.00x` pull-back revealing scattered cards |
| `B02` | `00:06.1 – 00:11.4` | *"Then you bounce between five different tools just to make it move."* | `Too many handoffs.` | `plan` · `thinking` | Rapidly darts between 5 floating disconnected app tabs (`Notes`, `Figma`, `Chat`, `Timeline`, `Render`), failing to drop a file | 5 lightweight vector window tabs (`1px` border, `#FFFFFF` cards) drifting apart along disconnected dashed lines | Lateral pan following cursor right-to-left across disconnected gaps |

**`S01` Sequential Keyframes:**
- **`S01-kf1` (`00:00.0`):** Clean `#F9F7F3` paper canvas; `TuntunlyBuddy` (`plan`, `idle`) sits beside the top-center anchor as cursor taps its soft pill; first sketch line and Note card land cleanly.
- **`S01-kf2` (`00:04.2`):** More rough notes and prompt scraps pop in; `TuntunlyBuddy` shifts to `surprised` as cursor grabs a card and drags toward the right edge.
- **`S01-kf3` (`00:08.8`):** Five separated tool tabs drift into view with dashed unlinked connectors; `TuntunlyBuddy` tilts (`thinking`), framing `Too many handoffs.` in clean top negative space.

---

### Scene `S02` (`00:11.4 – 00:21.2`, `294 frames`) · Where Static Canvases Stop

| Beat | Time | VO Line | On-Screen Text (≤4 words) | Buddy Role & Expression | Cursor Action | UI / Surface Needed | Camera Movement |
|---|---|---|---|---|---|---|---|
| `B03` | `00:11.4 – 00:15.6` | *"Most canvases stop at static moodboards and disconnected nodes."* | `Static stops early.` | `research` · `thinking` → `pointing` | Clicks a static moodboard node's disabled/empty `"Play"` icon; cursor stops and nudges node | Generic node-graph cluster (grey static moodboard rectangles + unplayable frame box) on `#F9F7F3` | Slow push `1.00x → 1.08x` onto the frozen frame node |
| `B04` | `00:15.6 – 00:21.2` | *"Not because the idea is weak — the system just stops too early."* | `Built to finish.` | `build` · `idle` | Sweeps smoothly across the canvas, clearing dead grey nodes into a clean empty track ready for morph | Transitional clean `#F9F7F3` space; static grey boxes slide off-screen as purple `#7B5CE1` timeline rail enters from bottom | Camera settles center-frame (`1.08x → 1.00x`) with crisp deceleration |

**`S02` Sequential Keyframes:**
- **`S02-kf1` (`00:11.4`):** Camera pushes onto a cluster of static moodboard nodes; cursor hovers over a dead play badge while `TuntunlyBuddy` (`research`, `thinking`) inspects it.
- **`S02-kf2` (`00:15.6`):** Cursor clicks — nothing moves; `TuntunlyBuddy` points toward the blank gap beyond the last node as static nodes dim to 35% opacity.
- **`S02-kf3` (`00:19.0`):** Cursor sweeps left-to-right, wiping dead nodes clear as a `#7B5CE1` anchor line snaps into center and `TuntunlyBuddy` (`build`, `idle`) lands above it.

---

### Scene `S03` (`00:21.2 – 00:31.9`, `321 frames`) · Meet Tuntunly Canvas: End-to-End Flow

| Beat | Time | VO Line | On-Screen Text (≤4 words) | Buddy Role & Expression | Cursor Action | UI / Surface Needed | Camera Movement |
|---|---|---|---|---|---|---|---|
| `B05` | `00:21.2 – 00:23.0` | *"Meet Tuntunly Canvas."* | `Tuntunly Canvas.` | `plan` · `proud` | Cursor double-clicks center anchor pill to expand full Tuntunly Canvas shell | Real Tuntunly Canvas top bar (`T` avatar, board title, mode switch `Board` / `Sketch` / `Storyboard`) + `TuntunlyBuddy` badge | Crisp `0.96x → 1.00x` snap-in framing the workspace header |
| `B06` | `00:23.0 – 00:31.9` | *"It takes you end-to-end in one canvas — notes and sketches, to structured design, live React storyboards, and rendered motion video."* | `Notes to motion.` *(0:23–0:27)* → `Live React storyboard.` *(0:27–0:31.9)* | `plan` (`pointing`) → `build` (`working`) | Cursor connects Note + Excalidraw Sketch card → clicks `Storyboard` tab → drags frame handle to scale → hits `Render` playhead | **Real Tuntunly Canvas UI surfaces:** (1) `BoardCanvas` Note + Excalidraw Sketch + Connector arrow, (2) structured Frame layout card, (3) `Storyboard` mode (`16:9` frame layers + `Direction` panel + React code badge placeholder), (4) live preview player scrubbing rendered motion clip | Continuous horizontal camera glide (`left → right`) following the 4 connected stages inside one unbroken canvas |

**`S03` Sequential Keyframes:**
- **`S03-kf1` (`00:21.2`):** Full Tuntunly Canvas UI opens around `TuntunlyBuddy` (`plan`, `proud`) with `Tuntunly Canvas.` lockup cleanly centered above the board.
- **`S03-kf2` (`00:25.0`):** Camera glides right along a connected flow: Note card + Excalidraw sketch connect via `#7B5CE1` connector into a structured design card (`Notes to motion.`).
- **`S03-kf3` (`00:28.8`):** Mode switches to `Storyboard`; `TuntunlyBuddy` (`build`, `working`) watches as a live React storyboard frame scrubs directly into a smooth rendered motion preview (`Live React storyboard.`).

---

### Scene `S04` (`00:31.9 – 00:47.0`, `453 frames`) · Bring Your Own AI via MCP & Copy as Prompt

| Beat | Time | VO Line | On-Screen Text (≤4 words) | Buddy Role & Expression | Cursor Action | UI / Surface Needed | Camera Movement |
|---|---|---|---|---|---|---|---|
| `B07` | `00:31.9 – 00:40.7` | *"Driven by the AI you already pay for — plug in Claude, ChatGPT, or your own coding agent directly through MCP."* | `Your own AI.` | `research` · `pointing` → `working` | Cursor clicks `Connect AI` button → selects MCP connection pill; 3 clean agent badges (`Claude`, `ChatGPT`, `Coding Agent`) dock onto the MCP rail | Real Canvas `Connect AI` / MCP status pill + clean vector MCP bridge diagram (`OAuth / MCP` endpoint connecting `Claude`, `ChatGPT`, `Agent CLI` icons directly into the Canvas board) | Smooth zoom-in (`1.00x → 1.10x`) onto the `Connect AI` / MCP dock |
| `B08` | `00:40.7 – 00:47.0` | *"Copy any card as a prompt, with no extra AI subscription or token markup."* | `Copy as prompt.` | `build` · `proud` | Cursor right-clicks / selects a Canvas card, clicks `"Copy as prompt"`, pastes into agent chat/terminal strip, and the frame updates live without a credit meter | Canvas selected-card toolbar showing `"Copy as prompt"` action + clean prompt payload chip + instant updated storyboard card (and zero-credit/no-markup clean bar) | Pull-back (`1.10x → 1.00x`) showing prompt going out and updated design landing back on the board |

**`S04` Sequential Keyframes:**
- **`S04-kf1` (`00:31.9`):** Cursor clicks `Connect AI` in the Canvas top bar; `TuntunlyBuddy` (`research`, `pointing`) opens the MCP rail.
- **`S04-kf2` (`00:36.5`):** `Claude`, `ChatGPT`, and `Coding Agent` icons slide along clean `#7B5CE1` lines and lock into the `MCP Connected` pill (`Your own AI.`).
- **`S04-kf3` (`00:42.5`):** Cursor clicks `"Copy as prompt"` on a selected card; prompt chip hops into the connected agent bar and immediately refines the card on-canvas (`Copy as prompt.`).

---

### Scene `S05` (`00:47.0 – 00:57.3`, `309 frames`) · Taste Gates & Interactive Process Beat (`janengtran` style)

| Beat | Time | VO Line | On-Screen Text (≤4 words) | Buddy Role & Expression | Cursor Action | UI / Surface Needed | Camera Movement |
|---|---|---|---|---|---|---|---|
| `B09` | `00:47.0 – 00:53.8` | *"Built-in design rules and taste gates keep every frame cohesive — so you stay the director."* | `Stay the director.` | `review` · `checking` → `proud` | Cursor drags a crowded/misaligned frame; built-in taste gate inspector flags & snaps spacing, type scale, and contrast into `PASS` | Canvas `Storyboard` frame + compact `AI Review` / Taste Gate checklist card (`Hierarchy · Contrast · Spacing · Focus` flipping to green `#7EBB3C` `PASS` checks) | Subtle `1.00x → 1.05x` tighten as checks turn green, then hold steady |
| `B10` | `00:53.8 – 00:57.3` | *"Your process. Your iterations. Your control."* | `Your process.` → `Your iterations.` → `Your control.` | `plan` → `build` → `review` (`pointing` / `working` / `checking`) | **`janengtran`-style live rhythm:** Cursor clicks 3 interactive Canvas widgets in exact sync with the 3 phrases (`Board/Sketch` tile → `MCP/Prompt` toggle → `Export/Render` switch) | Modular white/paper Canvas control widgets arranged on a clean grid (`1px` `#E8E4E9` hairline, `#7B5CE1` active state, `#141414` pill) reacting instantaneously to each cursor click | Tight rhythm push (`1.00x → 1.04x` per click step, micro-settle) |

**`S05` Sequential Keyframes:**
- **`S05-kf1` (`00:47.0`):** `TuntunlyBuddy` (`review`, `checking`) inspects a storyboard frame; 3 crisp taste-gate pills (`Hierarchy`, `Contrast`, `Spacing`) snap into alignment and tick `#7EBB3C` `PASS`.
- **`S05-kf2` (`00:51.0`):** Camera holds `Stay the director.` as the clean, balanced frame locks into place.
- **`S05-kf3` (`00:54.0`):** Rapid interactive triplet (`janengtran` beat): cursor clicks Widget 1 (`Your process.`), Widget 2 (`Your iterations.`), and Widget 3 (`Your control.`) while widgets pop and `TuntunlyBuddy` cycles `plan → build → review`.

---

### Scene `S06` (`00:57.3 – 01:11.0`, `411 frames`) · Closing Crescendo & CTA (`tuntunly.com`)

| Beat | Time | VO Line | On-Screen Text (≤4 words) | Buddy Role & Expression | Cursor Action | UI / Surface Needed | Camera Movement |
|---|---|---|---|---|---|---|---|
| `B11` | `00:57.3 – 01:01.4` | *"One living workspace, built to finish what you start."* | `Built to finish.` | `build` · `proud` | Cursor zooms out over the complete canvas project (Notes → Design → Storyboard → Video card all visibly linked) | Macro bird's-eye view of the full Tuntunly Canvas board with connected cards, `Storyboard` strip, and final video preview | Smooth `1.12x → 0.96x` wide pull-back revealing the cohesive whole |
| `B12` | `01:01.4 – 01:04.2` | *"Canvas for Builder. Educator. Student."* | `Builder.` → `Educator.` → `Student.` | `build`, `research`, `plan` (`celebrate` / `proud` trio) | Cursor glides across 3 crisp persona pills as each lights up in `#141414` / `#7B5CE1` (`Builder` · `Educator` · `Student`) | Clean centered `#F9F7F3` end-stage with 3 crisp persona cards + matching `TuntunlyBuddy` avatars popping sequentially (`Builder` orange, `Educator` green, `Student` purple) | Centered rhythmic micro-step zoom (`0.96x → 1.00x`) |
| `B13` | `01:04.2 – 01:07.6` | *"Tuntunly. The work behind your best work."* | `Tuntunly.` | `plan` · `proud` (centered above wordmark) | Cursor rests cleanly next to the Tuntunly wordmark as the buddy smiles & blinks | Official `Tuntunly` wordmark (`#141414` on `#F9F7F3`) + tagline `"The work behind your best work."` | Static, calm lockup with subtle buddy breath |
| `B14` | `01:07.6 – 01:11.0` | *"Try it now at tuntunly.com."* | `tuntunly.com` | `plan` · `celebrate` | Cursor clicks the solid black `#141414` pill CTA (`tuntunly.com`) with a crisp press & subtle `#7B5CE1` ring pulse | Black pill CTA button (`tuntunly.com`) + clean sub-note `canvas.jadisatu.cloud` | Clean final hold (`18 frames` tail) |

**`S06` Sequential Keyframes:**
- **`S06-kf1` (`00:57.3`):** Wide pull-back reveals the entire connected Tuntunly Canvas project (`Notes → Design → Storyboard → Video`) glowing cleanly on `#F9F7F3`.
- **`S06-kf2` (`01:01.4`):** HeyClicky-style crescendo: `Builder.`, `Educator.`, and `Student.` cards & buddy trio pop sequentially left-to-right as cursor sweeps across them.
- **`S06-kf3` (`01:05.5`):** Clean paper `#F9F7F3` lockup with `TuntunlyBuddy` (`plan`, `celebrate`), `Tuntunly.` wordmark, *"The work behind your best work."*, and cursor clicking the black `tuntunly.com` pill button.

---

## Strategic Contradictions & Readiness Flags (28 Nov Brief vs `positioning/REPORT.md` & `merge-audit/REPORT.md`)

1. **BYO AI Positioning Tension (`REPORT.md` §0 & §2 vs Brief):**
   - `positioning/REPORT.md` notes that *"bring your own AI subscription over MCP"* is already offered by Wonder, Paper, pen.dev, Doop, Excalidraw+, and tldraw, so leading with BYO-AI alone would blend in.
   - **How this script resolves it:** Act 2 leads with **end-to-end storyboard → live React → rendered motion video in one canvas** (the real white space identified in `REPORT.md`), and positions **BYO AI via MCP + Copy as prompt** as the frictionless engine underneath it.
2. **Three-Persona Tagline Tension (`REPORT.md` §0 & §2 vs Brief):**
   - `REPORT.md` flags that putting 3 personas (`Builder, Educator, Student`) in a launch headline is too broad and recommends leading with **builders/creators**.
   - **How this script resolves it:** Per Irfan's explicit decision, the opening and body speak directly to the creator/builder workflow, and **"Canvas for Builder. Educator. Student."** is held back until the **Act 4 closing crescendo (`01:01.4`)**.
3. **Domain & Product Merge Readiness (`merge-audit/REPORT.md` §2 & §6):**
   - As of 28 Nov 2026, `tuntunly.com` still serves **Pandu** (Indonesian AI tutor on paid server API keys), while `canvas.jadisatu.cloud` was reported down (`404`/`500` / expired TLS cert) with v13/round 4–5 running locally on PC. Additionally, the Canvas-storyboard-to-Remotion converter (`~35%`) and Playwright+ffmpeg render trigger are still being connected.
   - **Action needed before launch:** Per `working-with-irfan` §7, the VO stays optimistic on the product experience and says `tuntunly.com`, but **`tuntunly.com` routing / landing page and `canvas.jadisatu.cloud` TLS/vhost must be unified and live before publishing this video**.
4. **Consumer MCP Access (`REPORT.md` §2 & §3):**
   - ChatGPT Plus has limited custom MCP support and Claude Free allows 1 custom connector. Pairing **"MCP"** alongside **"Copy any card as a prompt"** in `B08` ensures both technical MCP users and everyday ChatGPT/Claude web users have a real, friction-free workflow.
