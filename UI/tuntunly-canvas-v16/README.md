# Tuntunly Canvas v16 — UI design (for implementation)

Open this when you build or change the Tuntunly Canvas UI (app: canvas.jadisatu.cloud, code repo `Siirfannih/jadisatu-canvas`, live baseline `main` fab6271 = v15.8). Everything here is the approved v16 target design. Build toward it; do not stop to ask me whether to start a phase.

## What is in this folder

| Path | What it is | When to open |
|---|---|---|
| `SCREENS.md` | Every screen: brief section, design file, PNG, the v15.8 files to change, status | First, to find the screen you are building |
| `png/<Screen>.png` | Rendered screenshot of each artboard at 1:1 (desktop 1440 wide, mobile 390×844) | To see the target |
| `design/<Screen>.dc.html` | The artboard source. Inline styles hold the exact values (px, hex, radius, font) | To read exact measurements and copy |
| `design/Sidebar.dc.html`, `design/TopBar.dc.html` | Shared components imported by every room screen (`<dc-import>`); their props are the states | Before building the shell |
| `design/canvas.json` | Canvas layout, page grouping (P0–P3) and the sticky notes with open questions | Only to see grouping or notes |
| `tokens.md` | Design tokens, hard rules, icon set | Before writing any CSS |
| `DECISIONS.md` | Decisions taken while designing, deviations from the brief, open questions (Indonesian) | Before building a screen that a decision touches |
| `brief/BRIEF-DESAIN-CANVAS-v16.pdf`, `brief/brief-v16.txt` | The design brief (source of truth for intent; text version is greppable) | When intent or a state is unclear |

The `.dc.html` files run only inside the Claude Design canvas (they load `./support.js` from the canvas runtime). Do not try to serve them; read them as HTML+inline CSS. The live design canvas, where I review, is https://claude.ai/artifact/CoodjdXXm8Vxwc84KxR3FU (private to my account).

## How to build from it

1. Read `tokens.md`, then map the tokens to the existing `--ds-*` variables in the app (`src/tuntunly.css`, `src/base.css`). Values in `tokens.md` win over old ones; keep old names only as aliases during migration.
2. Build in phase order: P0 (shell: Sidebar, Unified Top Bar, Docs without the right "Related" sidebar, Connect AI, Auth Terms fix) → P1 (Home, Canvas rail + inspector + Frame/carousel, Activity, Settings, Trash) → P2 (Storyboard 4 zones, templates, upload) → P3 (mobile). One phase = one branch and PR.
3. Per screen: open its PNG and `.dc.html`, open the v15.8 files listed in `SCREENS.md`, change the existing components (do not rewrite working logic to match a mockup). Every state drawn (empty, loading, error, active, disabled-with-reason) must exist in code.
4. Keep the shell identical in Docs, Canvas, Storyboard and Sketch: one Top Bar component, tab order Docs · Canvas · Storyboard · Sketch.
5. Honesty rules are product rules, not styling: features marked PLANNED (MP4 export, template catalogue, skill-development editing, Sketch Reveal insert) ship disabled with the visible reason; never fake AI activity, metrics or template names.

## How to check your work

Before calling a screen done, compare a screenshot of the running app at 1440×900 (and 390×844 for mobile) side by side with `png/<Screen>.png`, then run the checklist in brief §9 (one black primary per viewport, contrast ≥ 4.5:1, no native `<select>`, aria-label on icon-only buttons, no text below 12px, reduced motion). Report what differs and why, instead of silently diverging.
