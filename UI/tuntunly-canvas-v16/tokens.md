# Tuntunly Canvas v16 — tokens and rules

Source: design brief v16 §3 (PRD wins over old spec 04). Use only these values; anything missing is "belum ditentukan" in the brief, so ask instead of inventing.

## 1. Tokens (implement as CSS variables `--ds-*` in the app)

| Token | Hex | Use |
|---|---|---|
| bg-app | #F4F4F5 | workspace surface, Canvas surface, app bg |
| bg-paper | #F9F7F3 | Docs reading surface, public pages |
| bg | #FFFFFF | cards, panels, popovers, top bar |
| bg-subtle | #F7F7F8 | sidebar background |
| bg-muted | #EFEFF1 | row hover, segmented track, skeleton |
| line | #E8E6E1 | 1px border of cards/panels |
| line-strong | #D4D4D8 | input/select border, card hover border |
| ink | #141414 | main text, primary button bg (text #FFFFFF) |
| ink-2 | #5C5B57 | secondary text |
| ink-3 | #71717A | meta / placeholder (minimum for any text) |
| ink-muted | #8E8D88 | ICONS/DECOR ONLY, never text |
| accent | #7B5CE1 | selection, focus ring, MCP/AI status |
| accent-soft | #F2EEFC | active highlight, focus card |
| success / warning / danger | #1F7A4D / #9A5B00 / #C4352B | semantic text & icons |
| canvas-dot | #D9D9DE | optional 1px dot grid, 24px pitch |
| scrim | rgba(24,24,27,.32) | dialog backdrop |

Pastel tints (bg / accent): Violet #F2EEFC / #7B5CE1 (Template Scene, AI, Track 1) · Sky #EAF4FF / #2563EB (Text & Overlay, Docs, Track 2) · Mint #EAF9F0 / #16A34A (Audio/VO, Live, Track 3) · Amber #FEF6E7 / #D97706 (Needs Review, Draft).
Contrast rule: text on a tint is #141414 or #5C5B57. The tint's accent colour is only for a 6px dot, a 3px left line, or an icon. Exception: status text may use #1F7A4D on mint or #9A5B00 on amber.

Typography: font-family `'Geist', system-ui, sans-serif` everywhere. Load:
`<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;450;500;600;650&display=swap">`
Sizes: Display 32/38/650 (doc title 40/48), letter-spacing -0.02em · Room title 20–24/600 · Title (panel, dialog) 17/24/600 -0.01em · Body 14/20/400 · UI (buttons, menu, inputs) 13/18/500 · Meta 12/16/450 colour #71717A · Doc body 16/26/400, column max 720px · Group label 11px uppercase 600 letter-spacing .04em #71717A (group headings only). No UI text below 12px except that 11px group label.

Spacing scale 4 8 12 16 20 24 32 48. Page padding 32. Between sections 24–32 (always more than card padding 12–16).
Radius: controls 8, popover/menu 10, cards 12, dialog 14. Never 32.
Shadows: cards = 1px border only, no shadow. Floating menu/popover/toolbar only: `box-shadow: 0 8px 24px -6px rgba(24,24,27,.16), 0 0 0 1px rgba(24,24,27,.06)`.
Structural: shell full-bleed, no inset/radius/shadow. Sidebar 220 (collapsed rail 64). Top bar 48. Canvas tool rail 56. Storyboard left panel 280. Right inspector 280. Bottom timeline 170. Docs column ≤720 (toggle 1100). Dialog 440/520. Mobile touch ≥44, test 390×844.

## 2. Hard rules (brief §7, checklist §9)
- Max ONE black primary button (#141414 bg, white text) per viewport. Others: secondary (white bg, 1px #D4D4D8 border) or ghost.
- Max ONE accent focus card (#F2EEFC bg) per screen. One accent colour (violet). No gradients, glow, glassmorphism, emoji, 3D, serif, monospace titles.
- PLANNED features (MP4 export, templates catalogue content, AI editing via skill-development, Sketch Reveal insert) are shown DISABLED (opacity .45) with a visible reason, e.g. tooltip text "Segera hadir · butuh integrasi template" — the tooltip carries the reason.
- No fake data: no invented metrics, no fake "AI sedang mengerjakan…", no invented template names. Unknown values are bracket placeholders: `[Nama template]`, `[Kategori folder]`. Realistic USER content (project names, doc text, note text) is fine and expected — it is the user's own example work, e.g. project "Iklan kopi susu", doc "Brief", "Naskah".
- UI labels in English (K21: Home, Projects, Connect AI, Saved…). Empty-state and helper sentences follow the brief's Indonesian copy where the brief gives it verbatim.
- Every icon-only button has `aria-label`; real `<button>`, `<a href>`, `<input>`+`<label>`. No native `<select>` look: draw custom select triggers (button + chevron).
- Tabs order everywhere: Docs · Canvas · Storyboard · Sketch.


## 3. Icons (outline, 16–18px, stroke 1.75)

The app already uses `lucide-react`; use its components with `strokeWidth={1.75}`. The SVG paths below are what the mockups draw, for matching.
Wrapper: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">…</svg>`
house `<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/><path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>`
folder `<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>`
grid `<rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/>`
activity `<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>`
trash `<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>`
settings `<path d="M20 7h-9"/><path d="M14 17H5"/><circle cx="17" cy="17" r="3"/><circle cx="7" cy="7" r="3"/>`
search `<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>`
plus `<path d="M5 12h14"/><path d="M12 5v14"/>` · minus `<path d="M5 12h14"/>`
chevron-down `<path d="m6 9 6 6 6-6"/>` · right `<path d="m9 18 6-6-6-6"/>` · left `<path d="m15 18-6-6 6-6"/>`
star `<path d="M12 2.5l2.9 5.9 6.6 1-4.8 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5L2.5 9.4l6.6-1z"/>`
more `<circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/><circle cx="5" cy="12" r="1"/>`
file-text `<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M16 13H8"/><path d="M16 17H8"/><path d="M10 9H8"/>`
plug `<path d="M12 22v-5"/><path d="M9 8V2"/><path d="M15 8V2"/><path d="M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8Z"/>`
play `<polygon points="6 3 20 12 6 21 6 3"/>` · pause `<rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/>`
export `<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="M17 8l-5-5-5 5"/><path d="M12 3v12"/>`
arrow-left `<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>`
check `<path d="M20 6 9 17l-5-5"/>` · x `<path d="M18 6 6 18"/><path d="m6 6 12 12"/>`
image `<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>`
link `<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>`
type `<path d="M4 7V4h16v3"/><path d="M9 20h6"/><path d="M12 4v16"/>`
pointer `<path d="M4.04 4.69a.5.5 0 0 1 .65-.65l16 6.5a.5.5 0 0 1-.06.95l-6.12 1.58a2 2 0 0 0-1.44 1.43l-1.58 6.13a.5.5 0 0 1-.95.06z"/>`
note `<path d="M16 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V8Z"/><path d="M15 3v4a2 2 0 0 0 2 2h4"/>`
section `<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/><path d="M13 8h5"/><path d="M13 12h5"/>`
connector `<circle cx="5" cy="19" r="2"/><circle cx="19" cy="5" r="2"/><path d="M7 17 17 7" stroke-dasharray="2.5 3"/>`
pencil `<path d="M21.17 6.81a1 1 0 0 0-3.99-3.99L3.84 16.17a2 2 0 0 0-.5.83l-1.32 4.35a.5.5 0 0 0 .62.62l4.35-1.32a2 2 0 0 0 .83-.5z"/>`
panel-left `<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/>`
menu `<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>`
lock `<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>`
eye `<path d="M2.06 12.35a1 1 0 0 1 0-.7 10.75 10.75 0 0 1 19.88 0 1 1 0 0 1 0 .7 10.75 10.75 0 0 1-19.88 0"/><circle cx="12" cy="12" r="3"/>`
retry `<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>`
info `<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>`
copy `<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>`
send `<path d="M14.54 21.69a.5.5 0 0 0 .94-.03l6.5-19a.5.5 0 0 0-.64-.63l-19 6.5a.5.5 0 0 0-.02.93l7.93 3.18a2 2 0 0 1 1.11 1.11z"/><path d="m21.85 2.15-10.94 10.94"/>`
shapes `<path d="M8.3 10a.7.7 0 0 1-.63-1.08L11.4 3a.7.7 0 0 1 1.2-.04L16.3 8.9a.7.7 0 0 1-.57 1.1Z"/><rect x="3" y="14" width="7" height="7" rx="1"/><circle cx="17.5" cy="17.5" r="3.5"/>`
phone `<rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/>` · monitor `<rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>` · square `<rect width="18" height="18" x="3" y="3" rx="2"/>`
audio `<path d="M2 10v3"/><path d="M6 6v11"/><path d="M10 3v18"/><path d="M14 8v7"/><path d="M18 5v13"/><path d="M22 10v3"/>`
cloud-check `<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/><path d="m9 14 2 2 4-4"/>`
grip `<circle cx="9" cy="6" r="1"/><circle cx="9" cy="12" r="1"/><circle cx="9" cy="18" r="1"/><circle cx="15" cy="6" r="1"/><circle cx="15" cy="12" r="1"/><circle cx="15" cy="18" r="1"/>`
upload-cloud `<path d="M12 13v8"/><path d="M4 14.9A7 7 0 1 1 15.7 8h1.8a4.5 4.5 0 0 1 2.5 8.2"/><path d="m8 17 4-4 4 4"/>`
film `<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M7 3v18"/><path d="M17 3v18"/><path d="M3 12h18"/><path d="M3 7.5h4"/><path d="M3 16.5h4"/><path d="M17 7.5h4"/><path d="M17 16.5h4"/>`
filter `<path d="M3 6h18"/><path d="M7 12h10"/><path d="M10 18h4"/>`
bot (AI avatar glyph) `<rect width="16" height="12" x="4" y="8" rx="3"/><path d="M12 8V4"/><path d="M9 14h.01"/><path d="M15 14h.01"/>`
Logo (Tuntunly mark, 22px): `<span style="width:22px;height:22px;border-radius:6px;background:#141414;display:grid;place-items:center;flex:none"><span style="width:9px;height:9px;border-radius:3px;background:#FFFFFF;box-shadow:3px 3px 0 -1px #7B5CE1"></span></span>`

