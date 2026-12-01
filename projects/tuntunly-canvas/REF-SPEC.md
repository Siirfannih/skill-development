# Tuntunly Canvas Launch Video — Reference & Design Specification (`REF-SPEC.md`)

**Project:** Tuntunly Canvas Launch Video (Redesigned)  
**Format:** `16:9` (`1920x1080`), `30fps`, `68.0s` (`2,040 frames`)  
**Audio / CTA:** English VO · Primary CTA `tuntunly.com` / `canvas.jadisatu.cloud`  
**Owner Ruleset:** `irfan-motion-director` (1 focal point, 4 spatial layers L1–L4, physical camera/causal motion, zero scrim/glow behind text, real UI + honest placeholder cards)

---

## 0. Strategic & Positioning Notes (Brief Reconciliation)

Inspection of the 28 Nov 2026 documents surfaced two critical tensions that the storyboard and VO script must handle explicitly:

1. **Tagline vs. Market White Space (`GEMINI-UI-BRIEF.md` & `CATATAN-CANVAS.md` vs. `positioning/REPORT.md`):**
   - `GEMINI-UI-BRIEF.md` sets the app tagline as *"Canvas for Student, Builder and Educator"* (and `register.png` uses *"Canvas for students, builders, and educators."*).
   - `positioning/REPORT.md` warns that **"BYO-AI-subscription canvas" is already table stakes** (Wonder, Paper, pen.dev, Doop, Excalidraw+, tldraw, Canva, Figma, Miro all support MCP/BYO agents), and putting three personas in the main headline dilutes launch positioning. The real white space is **"storyboard → animated video in one canvas, driven by your own AI"**, led by **Builders / busy creators** (1), then **Educators** (2), then **Students** as free tier (3).
   - **Resolution for Video:**
     - **Act 2–3 core hook & proof** must center on the **"storyboard-to-video canvas powered by your own AI"** white space (NOT generic "AI note-taking/design canvas").
     - **Act 4 closing beat** honors Irfan's explicit kinetic-cursor beat: **"Canvas for Builder | Educator | Student"** — ordered **Builder → Educator → Student** to match `REPORT.md` priority rather than Student-first.
2. **Palette Conflict (`brand/BRAND.md` v2 vs. `tokens/tuntunly.tokens.json` & `TuntunlyBuddy.tsx`):**
   - Legacy `brand/BRAND.md` used a dark `#0F1110` canvas with neon `#FBE246 / #F1A748 / #DE7DBA / #0CCE4E`.
   - All current Canvas UI screenshots (`dashboard.png`, `document.png`, `timeline.png`, `storyboard.png`, `settings-connect-ai.png`) and `TuntunlyBuddy.tsx` use the **warm paper light system (`#F9F7F3`, `#141414`, `#7B5CE1`)**. This video **strictly uses the light `#F9F7F3` paper system** — zero dark-mode glow or neon gradients.

---

## 1. Reference Technique Matrix

> **Rule:** Extract **only mechanics, timing, and camera logic**. Never copy layouts, objects, 3D renders, color palettes, or narrative copy.

| Reference | Exact Timestamps | Camera Technique | Micro-Interaction Technique | Rhythm Metrics | Tuntunly Adaptation (100% From Scratch) |
|---|---|---|---|---|---|
| **`janengtran`** (`714x420`, `60fps`, `44.07s`) | `00:00–00:04` | Static locked center frame; sudden scale-cluster burst | Single `"Generate"` pill button clicked → spawns 9 overlapping duplicate buttons on hover/click | Cut at `5.12s` (`~4.0s` hold) | **Act 1 Problem:** On `#F9F7F3` dot-grid paper, cursor clicks a single `"Prompt AI"` pill and spawns a messy stack of disconnected `"Copy prompt"` / `"Export PNG"` / `"Redo"` pills (representing fragmented tools before Canvas) — crisp `#FFFFFF` cards with `1px solid #D6D2CA`, zero dark glow. |
| **`janengtran`** | `00:05–00:09` | Locked center anchor while peripheral widgets orbit/snap; pull-back zoom at `00:09` | **Interactive "Your process" live-widget mechanic:** Cursor drags/clicks floating widgets around centered 2-word headline; headline text & pill highlight react in real time (`"process"` → `"iterations"` → `"control"`) | `4.0s` continuous beat (`1.3s` per state change) | **Act 2 System Reveal:** Centered Geist 600 headline `"Your [notes → board → storyboard]"` surrounded by real Tuntunly micro-widgets (Document block, Board card link, Storyboard duration pill `3 s`, `Plan` buddy cursor). As cursor clicks a widget, the centered noun flips via crisp slide-swap and `#ECE6FF` / `#7B5CE1` pill selection. |
| **`janengtran`** | `00:10–00:24` | **Bezier Node-Connection Camera Dolly:** Wide map (`00:10–00:11`), push-in (`00:12`), continuous camera pan/dolly tracking along drawn cubic-bezier wires from node to node | Causal port arrival: wire draws into target port → card resolves/populates only upon connection | **14.0s zero-hard-cut** continuous spatial dolly (`~2.2s` dwell per node hop) | **Act 3 Proof in Action:** Wide Tuntunly Canvas board zooms into a `Document` card (`Video brief`), then camera dollies smoothly along `#7B5CE1` / `#D6D2CA` bezier connectors: `Document` → `Canvas Board` (2 linked cards + `Research` buddy) → `Storyboard` (4 frames + `Build` buddy) → `Video Render` placeholder card (`Review` buddy). |
| **`janengtran`** | `00:32–00:33` | Slight push-in centered frame | **Interactive Bounding-Box & Pill Toggle Transformation:** Selection handles (`4px` corner squares) snap around text; cursor drags/clicks oversized pill toggle to flip state | `2.0s` crisp mechanical snap (`200ms` cubic-bezier) | **Act 4 Transformation:** `#7B5CE1` selection bounding box snaps onto `"Scattered tools"`, cursor flips an oversized `#141414` / `#7B5CE1` pill toggle (`OFF → ON`) as the board snaps cleanly into a unified 3-frame Storyboard strip. |
| **`roshanstudio`** (`1276x718`, `30fps`, `35.13s`) | `00:00–00:05` | Centered typographic lockup (`00:00–00:03`), cut (`3.60s`) to centered peeking character (`00:04`), radial scale-portal transition (`00:05`) into desktop space | **Interactive Cursor + Speech Pill + Peeking Mascot:** Typing caret enters brand name → cursor glides in carrying attached speech pill → mascot hands/top peek over input bar with reactive expression | `3.60s` opener cut, `1.5s` peek hold; overall avg **1 cut / 3.5s** | **Act 1 Opener:** Typing caret reveals `Tuntunly Canvas|` on `#F9F7F3` paper. Arrow cursor enters with crisp `#141414` / `#FFFFFF` pill `"hey, ready to ship?"` while `TuntunlyBuddy` (`role="plan"`, `expression="idle"` → `"surprised"`) peeks over the top edge of a white Plate/Canvas prompt bar, then zooms into the cluttered workspace. |
| **`roshanstudio`** | `00:13–00:15` | Tight macro crop on document line (`00:13`), smooth pull-out (`00:14–00:15`) revealing full page context | **Document Highlight Sweep:** Cursor sweeps left-to-right across a key sentence, laying down a crisp `#FFDA4E` (or `#ECE6FF`) marker bar behind the text | `2.5s` beat (`1.2s` sweep + `1.3s` zoom-out) | **Act 3 Document→Storyboard Bridge:** Macro view inside real Tuntunly Plate Document (`Video brief`), cursor sweeps across `"Turn a messy brief into an animated video"` with `#ECE6FF` / `#FFDA4E` highlight, then camera pulls out to show the `Related → Storyboard (4 frames)` right rail. |
| **`roshanstudio`** | `00:29–00:34` | Centered locked frame over subtle square/dot grid; rapid word-selection cycles then clean logo resolve | **Kinetic Cursor-Selected Text over Subtle Grid:** Centered headline swaps final noun (`apps → workflow → buddy`) while cursor drags a `#ECE6FF` / `#7B5CE1` text-selection highlight box across the active word | `~1.2s` per noun cycle + `2.0s` final lockup | **Act 4 Closing Persona Beat:** Over Tuntunly's `24px` `#E7E4DE` dot-grid paper, centered Geist 600 headline `"Canvas for [Builder | Educator | Student]"` where the arrow cursor clicks/selects each role pill in sequence (`Build #E85D2A` → `Research #7EBB3C` → `Plan #7B5CE1` tint chips), resolving to the Tuntunly mark + URLs. |
| **`addxstudio`** (`1276x720`, `30fps`, `123.03s`) | `00:00–00:33` (`27%`), `00:34–00:58` (`20%`), `00:59–01:25` (`22%`), `01:26–02:03` (`31%`) | Slow, authoritative spatial slides and continuous pans (`4.0–5.5s` average beat); **zero jitter**, minimal hard cuts | Connected persona nodes (`Student → Faculty → Researcher`), toggle flip (`Before → After`), steady UI cursor walkthroughs | **4-Act Ratio: 27% / 20% / 22% / 31%**; calm, unhurried authority tone | **Global Pacing Skeleton (`68.0s`):** Governs macro act proportions (`18s / 14s / 15s / 21s`), calm non-salesy English VO cadence (`~135–145 WPM` with `0.4s` breathing room between acts), and stepped role-handoff chain (`Plan → Research → Build → Review`). |

---

## 2. 4-Act Pacing & Proportion Blueprint (`68.0s` / `2,040 frames` @ `30fps`)

Scaled directly from `addxstudio`'s **27% / 20% / 22% / 31%** structure, enforcing `irfan-motion-director` rules (**1 focal point per frame**, **max 4 words for display beats**, **cast consistency with `TuntunlyBuddy`**).

| Act | Timecode | Frames (`30fps`) | Duration / Share | Narrative Goal | Visual Subject & Director Mechanics (1 Focal Point Rule) | Reference Techniques Used |
|---|---|---|---|---|---|---|
| **Act 1: Problem & Empathy** | `00:00–00:18` | `0–540` | `18.0s` (`26.5%`) | Hook with buddy personality; expose the pain of fragmented AI prompts, dead notes, and disconnected tools | **Beat 1.1 (`00:00–00:05`, f0–f150):** Caret types `Tuntunly Canvas`. Cursor glides in with speech pill + peeking `Plan` buddy (`idle` → `pointing`) over search/prompt pill.<br>**Beat 1.2 (`00:05–00:11`, f150–f330):** Portal zoom into `#F9F7F3` workspace. Cursor clicks `"Ask AI"` pill → spawns overlapping stack of disconnected pills (`Copy prompt`, `Paste doc`, `Export PNG`, `Rebuild`). `Build` buddy looks `surprised`.<br>**Beat 1.3 (`00:11–00:18`, f330–f540):** Stack collapses into isolated static cards (`Notes`, `Slides`, `Script`) drifting apart along broken dashed lines. Display text (1 focal block): `"Ideas get stuck."` | `roshanstudio` peeking buddy + speech pill (`00:00–00:05`); `janengtran` duplicate-button burst (`00:01–00:04`) restyled flat light; `addxstudio` 27% problem arc |
| **Act 2: System Reveal** | `00:18–00:32` | `540–960` | `14.0s` (`20.6%`) | Reveal Tuntunly Canvas as **one workspace driven by your own AI (MCP)** — no extra AI subscription | **Beat 2.1 (`00:18–00:23`, f540–f690):** Snap to real `Connect AI / MCP` card (`http://.../mcp` + `Claude / ChatGPT / Cursor / Codex / Gemini` tabs). Display beat before card: `"Your AI. Connected."`<br>**Beat 2.2 (`00:23–00:27`, f690–f810):** All 4 `TuntunlyBuddy` roles (`Plan`, `Research`, `Build`, `Review`) slide in right-to-left along a horizontal line (physical game-select shift, no fade).<br>**Beat 2.3 (`00:27–00:32`, f810–f960):** Live-widget surround beat: `"Your [notes → board → story]"` centered while real Tuntunly micro-widgets react on click around it. | `janengtran` `"Your process"` live-widget mechanic (`00:05–00:09`); `addxstudio` 20% system reveal; `irfan-motion-director` physical L-R character shift |
| **Act 3: Proof in Action** | `00:32–00:47` | `960–1410` | `15.0s` (`22.1%`) | Prove the end-to-end white-space chain: **Brief → Canvas Board → Storyboard → Animated Video** | **Beat 3.1 (`00:32–00:36`, f960–f1080):** Macro into real Plate Document (`Video brief`), cursor sweeps `#FFDA4E` highlight across key sentence, pulls out to reveal `Related: Canvas · Storyboard` panel.<br>**Beat 3.2 (`00:36–00:43`, f1080–f1290):** **Continuous bezier camera dolly** (no hard cuts): Camera follows `#7B5CE1` bezier wire from `Document` card → `Canvas` board cards (`Research` buddy `checking`) → `Storyboard` 4-frame strip (`01..04`, `3 s` badges, `Build` buddy `working`).<br>**Beat 3.3 (`00:43–00:47`, f1290–f1410):** Bezier wire plugs into **Video Render / Remotion Export Placeholder Card** (`1080p · 30fps · Playhead Scrubbing`), `Review` buddy flips to `proud`. | `roshanstudio` document highlight sweep (`00:13–00:15`); `janengtran` bezier node-connection dolly (`00:10–00:24`); `addxstudio` 22% proof arc |
| **Act 4: Transformation & Close** | `00:47–01:08` | `1410–2040` | `21.0s` (`30.9%`) | Land the before/after flip, show workspace breadth (Timeline/Home), and close with persona selector & CTA | **Beat 4.1 (`00:47–00:53`, f1410–f1590):** Bounding-box selection snaps around messy prompt pills; cursor flips oversized toggle (`Scattered` → `One Storyboard`).<br>**Beat 4.2 (`00:53–00:58`, f1590–f1740):** Smooth pan across real `Timeline` (`Today` + `#7B5CE1` active dot) and `Home` masonry grid (`DOCUMENT`, `BOARD`, `FOLDER`) — zero fake stats.<br>**Beat 4.3 (`00:58–01:04`, f1740–f1920):** Over `24px` `#E7E4DE` dot grid, kinetic cursor selects `"Canvas for Builder | Educator | Student"` sequentially (each role chip activates its buddy tint).<br>**Beat 4.4 (`01:04–01:08`, f1920–f2040):** Clean `#F9F7F3` end card: `Tuntunly` mark + `"tuntunly.com"` / `"canvas.jadisatu.cloud"` black `#141414` pill CTA + 4 buddies (`celebrate` / `proud`). | `janengtran` bounding-box & toggle (`00:32–00:33`); `roshanstudio` kinetic cursor-selected grid closer (`00:29–00:34`); `addxstudio` 31% transformation & authority close |

---

## 3. Tuntunly Canvas Design System

### 3.1 Color Tokens (Exact Hexes — Light World Only)
Derived from `tokens/tuntunly.tokens.json`, `GEMINI-UI-BRIEF.md`, and `TuntunlyBuddy.tsx`:

| Token | Hex | Role & Strict Constraints |
|---|---|---|
| `paper` | `#F9F7F3` | Main video & app canvas background; always paired with optional `24px` dot grid in `#E7E4DE` (`L1`). |
| `surface` | `#FFFFFF` | Cards, document sheets, storyboard frames, floating toolbars, speech pills. |
| `surface-sunk` | `#F2EFEA` | Segmented control tracks, active hover rows (`Timeline`), input fills, code blocks. |
| `line` | `#E7E4DE` | `1px` structural hairlines, dividers, and background dot-grid dots. |
| `line-strong` | `#D6D2CA` | Control borders, unfocused bezier connectors, bounding-box dashed guides. |
| `ink` | `#141414` | Primary display text, body headlines, **primary black pill buttons**, and `Review` buddy fill (`17.2:1` on `paper`). |
| `ink-2` | `#5C5A63` | Subtitles, metadata captions, timestamps, secondary card labels (`6.3:1` on `paper`). |
| `ink-3` | `#8A8892` | Icons, placeholders, disabled states **ONLY** (`3.5:1`). **Never use for body text or subtitles.** |
| `accent` (`plan`) | `#7B5CE1` | Primary brand accent: active selection rings, focus outlines (`2px solid #7B5CE1`), active bezier wires, `Plan` buddy. |
| `accent-ink` | `#6A4BD0` | Small purple text, inline links, breadcrumb active labels (`5.95:1` on `#FFFFFF`). |
| `accent-tint` | `#ECE6FF` | Active sidebar pill (`Home`, `Storyboard`), selection highlight wash, `Plan` badge tint. |
| `spark` | `#FFDA4E` | Document highlight sweep bar (`roshanstudio` technique) & high-emphasis marketing callout ONLY (`ink` on it `13.5:1`). |

### 3.2 Typography & Button Rules
- **Primary Sans:** `Geist` (`450` UI, `500` medium, `600` semibold display). Fallback: `Inter`, `system-ui`.
- **Mono:** `JetBrains Mono` (`500`, `font-variant-numeric: tabular-nums`) — **strictly** for timecodes (`00:18`), frame durations (`3 s`), frame indices (`01 / 04`), and MCP URLs/IDs.
- **Scale Discipline (`NEGATIF` + `skala.tokens.json`):**
  - Display Focus Headline (`1920x1080` canvas): `72px–96px` (`Geist 600`, tracking `-0.03em`, line-height `1.05`).
  - Secondary Label / UI Title: `<= 0.42x` focus size (`28px–36px`), minimum readable text `>= 24px` (scaled for `1920x1080` from `22px` @ `1080` floor) — **max 3 text sizes per frame**.
  - Safe Margin: `>= 96px` horizontal / `>= 72px` vertical edge margin on `1920x1080`.
- **Buttons:** Primary CTA and active action pills use solid **`#141414` black pills** (`border-radius: 999px`, `#FFFFFF` text, e.g., `+ New`, `Save profile`, `tuntunly.com`). Secondary controls use `#FFFFFF` with `1px solid #D6D2CA` and `8px` radius.

### 3.3 Hard Surface Prohibitions
- **ZERO glow / radial halos** (no colored blur behind mockups, text, or cursors — unlike `addxstudio` blue orbs or `janengtran` dark button bloom).
- **ZERO glassmorphism** (`backdrop-filter: blur()` and frosted translucent cards are forbidden).
- **ZERO text scrims** (never put dark/blur gradient patches behind text; achieve readability purely through negative space).
- **Single Shadow System (light from top):**
  - `s1` (cards): `0 1px 2px rgba(20,20,20,0.06), 0 0 0 1px rgba(20,20,20,0.05)`
  - `s2` (floating toolbar / speech pills / cursor callouts): `0 8px 24px -8px rgba(20,20,20,0.14), 0 0 0 1px rgba(20,20,20,0.06)`

### 3.4 `TuntunlyBuddy` Cast System (from `TuntunlyBuddy.tsx` & `tuntunly-mascot-sheet.png`)
4 distinct SVG silhouettes, `120x120` viewBox, deterministic Remotion breathing (`Math.sin(frame * 0.1) * 0.025`) and blink (`frame % 96 >= 92`), optional circular `#FFFFFF` badge mode (`badge={true}`):

| Role | Hex Fill | Ink | Accent | Silhouette Trait | Video Responsibility |
|---|---|---|---|---|---|
| `plan` | `#7B5CE1` | `#FEFCF6` | `#FFE14D` | Top sprout/tuft | Opener peeker, brief framing, storyboard structuring |
| `research` | `#7EBB3C` | `#141414` | `#FEFCF6` | Side leaf/ear curl | References, document linking, Educator persona chip |
| `build` | `#E85D2A` | `#141414` | `#FEFCF6` | Smooth dome | Canvas layout assembly, Remotion/code execution, Builder persona chip |
| `review` | `#141414` | `#FEFCF6` | `#7EBB3C` | Squircle screen | Quality check, contrast/timing gate, closing verification |

**8 Supported Expressions:** `idle`, `thinking` (question mark), `checking` (narrowed eyes + `#7EBB3C` check badge), `surprised` (O-mouth + `!`), `proud` (happy arcs + D-grin + `#FFE14D` sparkles), `pointing` (wink + right arrow), `working` (cool shades/visor), `celebrate` (wide grin + `#E85D2A / #7B5CE1 / #7EBB3C` confetti dots).

### 3.5 L1–L4 Spatial Depth Layers (Parallax & Focus Hierarchy)
- **`L1` World Base (`0.2x` camera drift):** `#F9F7F3` paper + `24px` `#E7E4DE` dot grid (`opacity: 0.9`). Never steals focus.
- **`L2` Midground Board / Context (`0.65x–0.85x`):** Connected Document/Board cards, inactive bezier wires (`#D6D2CA`), subtle surrounding UI chrome (`Timeline`, `Home` grid).
- **`L3` Hero Subject Plane (`1.0x`):** The **single active focal point** — active `TuntunlyBuddy`, active bezier wire (`#7B5CE1` drawing head), active Document sentence highlight, active Storyboard frame, or display headline.
- **`L4` Foreground / Kinetic HUD (`1.15x`):** Crisp `#141414` / `#FFFFFF` pointer cursor, attached speech pill (`"hey, ready to ship?"`), `#7B5CE1` bounding-box corner handles, and `JetBrains Mono` timecode chips (`00:36 · Frame 02`).

---

## 4. Originality Guardrail Table

| Source | Technique Taken (Allowed) | Explicitly Forbidden Layouts / Objects (Do NOT Copy) |
|---|---|---|
| **`janengtran`** | Real-time headline/pill state reaction to peripheral widget interaction (`00:05–00:09`); continuous camera dolly along cubic-bezier node wires (`00:10–00:24`); bounding-box handles + oversized toggle flip (`00:32–00:33`). | **Forbidden:** Dark `#0B0E11` intro void; glowing/pulsing `"Generate"` buttons; 3D surreal fruit/blob renders (banana, pear, honeycomb sphere, glass vase); grayscale z-depth mask extractions; `"PASS CARD"` banana specimen layout; `"Artistic Intelligence"` yellow split frame; pixel `"W"` mark. |
| **`roshanstudio`** | Typing caret opener + attached cursor speech pill + peeking mascot hands (`00:00–00:05`); macro document highlight sweep + zoom-out (`00:13–00:15`); kinetic cursor-selected text over subtle grid (`00:29–00:34`). | **Forbidden:** Realistic photographic blue sky & clouds background; macOS Finder/Dock/FL Studio/Google Sheets windows; glossy 3D glass sphere iris transition; blue cloud mascot (`HeyClicky`) or Powerpuff-style hair avatars; dotted-circle Google-colored ring (`00:16–00:19`); vertical sky-card scroll (`00:24–00:28`). |
| **`addxstudio`** | 4-act narrative ratio (`27% / 20% / 22% / 31%`); calm, non-salesy authority VO cadence; stepped role-handoff chain (`Role A → Role B → Role C`); clean before/after toggle framing. | **Forbidden:** Blue/indigo radial gradient washes & glowing text halos; glassmorphic frosted pill buttons; serif italic accent words inside sans headlines; dark-mode grid of glowing icon tiles (`00:09–00:14`); Researchly donut/bar admin analytics dashboard (`01:16–01:25`); `"ly"` cursive badge. |
| **Brand / Legacy** | `TuntunlyBuddy.tsx` SVG components, real Canvas screenshots (`round4` / `round3`), `tuntunly.tokens.json`. | **Forbidden:** Old `#0F1110` dark neon palette (`brand/BRAND.md`); Designjoy decorative blobs; Indonesian UI labels (`Dokumen`, `Sketsa`, `Pilih`, `Tanya AI` — **UI must be 100% English**). |

---

## 5. UI Placeholder Card Spec (Live Views vs. Unfinished Views)

Per `irfan-motion-director` §1.11, **never fabricate fake screens or pretend an unbuilt screen is live**. Every UI appearance in the video is categorized below based on direct inspection of `canvas-ui-shots/` and `merge-audit/REPORT.md` (as of 28 Nov 2026):

### 5.1 Verified Live Views (Use Real Screenshots / Exact Code-Accurate Recreation)
1. **Home / Workspace Dashboard** (`round4/executor/dashboard.png`, `pc-shots/dashboard.png`): Left sidebar (`Tuntunly`, workspace card, `Home / Recent / Saved / Timeline / Trash`, `Folders`, `Projects`), top search `⌘K` + black `+ New` pill, `All / Documents / Boards / Storyboards / Sketch` segmented track, white `16px`-radius cards (`DOCUMENT`, `BOARD`, `FOLDER`).
2. **Document Editor (Plate)** (`media_1795857093086_c99c14aa.png`, `pc-shots/document.png`): Breadcrumb header, `Saved` green dot pill, `Copy link`, rich markdown body (todo checkboxes, purple-bar blockquote, subpages), right `Related` rail (`Canvas`, `Storyboard`, `Sketch`, `Show on the Canvas`).
3. **Canvas Board** (`pc-shots/canvas-check.png`, converted to English labels per `round4`): `24px` `#E7E4DE` dot grid, connected Document/Note cards, bottom floating white pill toolbar (`Select`, `Hand`, `Note`, `Text`, `Image`, `Line`, `Frame`, `Add`).
4. **Storyboard Workspace** (`round4/worker/storyboard.png`, `storyboard-preview.png`): Top mode bar (`Canvas | Storyboard | Sketch`), left `Frame` & `Layer` rail, center 16:9 stage, top-right controls (`Frames`, `Focus frame`, `Direction`, `Review with AI`, `Preview duration`, `Export storyboard`), bottom horizontal frame strip with `3 s` duration tags.
5. **Timeline View** (`pc-shots/timeline.png`): Thin icon rail, `Day | Week | Month` segmented pill, vertical timeline spine with active `#F2EFEA` row + `#7B5CE1` dot + tabular timestamp.
6. **Settings: Connect AI / MCP & Profile** (`pc-shots/settings-connect-ai.png`, `media_1795857103598_3fed0d65.png`): Left settings rail, `MCP server URL` copy block, assistant tabs (`Claude Desktop`, `Claude Code`, `Cursor`, `ChatGPT`, `Codex`, `Gemini`), JSON config snippet, Profile avatar picker + black `Save profile` pill.
7. **Auth (Login / Register)** (`pc-shots/login.png`, `pc-shots/register.png`): Split auth cards (not needed in core 68s launch flow unless used as brief backdrop).

### 5.2 Unfinished / In-Progress Views → Mandatory Placeholder Card Spec
For features that exist in the roadmap/architecture but are **not yet live UI screens** (confirmed in `storyboard-preview.png` *"Motion, transitions, and sound are not rendered yet"*, `CATATAN-CANVAS.md` round 5 in-progress, and `merge-audit/REPORT.md` §3):
- **A. Animated Video Render / Remotion Export Card** (used in Act 3 Beat 3.3)
- **B. PDF / PPT → Interactive Board Conversion Card** (optional educator sub-beat)
- **C. Multi-Buddy Simultaneous Live Cursors on Board** (when illustrating multi-agent MCP workflow)
- **D. Saved / Starred Smart View & "Send to Workspace" Connector**

**Visual Specification for every UI Placeholder Card (must look unmistakably like a crisp architectural preview card, never fake chrome):**
- **Container:** `#FFFFFF` surface, `16px` border radius, `1.5px dashed #D6D2CA` border (distinct from live `1px solid #E7E4DE` cards), `s1` shadow, internal padding `24px`.
- **Header Strip:** Top-left uppercase mono eyebrow pill in `#ECE6FF` (`#6A4BD0` text, `JetBrains Mono 12px`, e.g. `PREVIEW · VIDEO RENDER` or `PREVIEW · INTERACTIVE IMPORT`) + top-right `TuntunlyBuddy` (`badge={true}`, `32px`) representing the active role (`build` or `review`).
- **Wireframe Schematic Body:** Clean `#F2EFEA` (`surface-sunk`) structural skeleton blocks (`8px` radius) showing **only the real mechanic being demonstrated** — e.g., for Video Render: a `16:9` `#F9F7F3` viewport rectangle with `#7B5CE1` timeline scrubber bar (`00:00 / 01:08`), `1080p · 30fps · MP4` mono chip, and a solid `#141414` play/export pill button (`Export MP4 / Remotion`).
- **Prohibition:** Zero fake dense settings menus, zero Lorem Ipsum, zero fake analytics pie charts, zero unbuilt sidebar trees inside a placeholder card.
