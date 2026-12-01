import { execFileSync } from 'node:child_process';
import fs from 'node:fs';

const STILLS = [
  { id: 'F00', frame: 22, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'Rise From Bottom', vo: '[pre-roll · before VO]', note: 'NEW: Plan Buddy rises from below and fills the frame, then shrinks to rest at bottom center.' },
  { id: 'F01a', frame: 68, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'L4 Front Type Pop', vo: 'Every strong...', note: 'EVERY STRONG pops FIRST on the front layer (top): whimsical cut-paper letters, cream #FEFCF6 + ink stroke + flat offset shadow.' },
  { id: 'F01b', frame: 90, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'Hero Word Pop', vo: '...idea', note: 'I-D-E-A pops LATER on its own row in the CENTER, ~2x size, yellow #FFE14D, scattered rhythm; Buddy sits below.' },
  { id: 'F01c', frame: 113, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'Rigid Dolly Through Type', vo: '[camera flies between D|E]', note: 'One rigid camera dolly: flies between D and E into the cloud behind; nearer layers grow faster; clouds never move or reshape.' },
  { id: 'F02a', frame: 156, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Macro Track', vo: '...starts...', note: 'Huge 275px 2-weight "starts messy." filling 75%+ frame with DirectionalBlur.' },
  { id: 'F02b', frame: 198, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Macro Settle', vo: '...messy.', note: 'Minimal whitespace: camera lands sharp on oversized #7B5CE1 "messy."' },
  { id: 'F03a', frame: 245, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C19 Micro Drift', vo: 'a quick sketch,', note: '1 focus: blank redrawn 16:9 artboard with vector ruler ticks & pencil cursor.' },
  { id: 'F03b', frame: 285, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'X07 Cut', vo: 'a rough note,', note: '1 focus: blank crisp document sheet with blinking line-1 caret.' },
  { id: 'F03c', frame: 325, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C20 Punch', vo: 'an empty prompt.', note: '1 focus: blank rounded AI prompt pill with blinking cursor & disabled send.' },
  { id: 'F04', frame: 375, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: 'Spring 2-Weight', vo: 'Then you bounce', note: 'Dual-weight Geist 500+800 kinetic "Then you bounce" over Dark Linear gradient.' },
  { id: 'F05a', frame: 435, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'FIGMA CHAOS', camera: 'C08 Collage', vo: 'between five different tools...', note: 'Tilted Figma-style chaos with 5 official SVGs: Notion, Figma, ChatGPT, Claude, CapCut.' },
  { id: 'F05b', frame: 498, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'CAMERA PAN', camera: 'C04/C07 Pan L->R', vo: '...just to make it move.', note: 'NO slider wipe: pure camera pan shifts Figma collage off left as dark world enters right.' },
  { id: 'F06a', frame: 560, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: '90% Cutout + BG Icons', vo: 'Static canvases stop at disconnected nodes.', note: '90%-width ALL-CAPS cutout typography moving with camera + subtle ghosted icons behind.' },
  { id: 'F06b', frame: 650, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'CLAUDE AI UI', camera: 'C03 Push', vo: 'Ask AI to turn Figma into video...', note: 'User prompts Claude for video -> Claude renders visibly broken AI-slop box output.' },
  { id: 'F07', frame: 745, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK RED LINEAR', camera: 'X07 Red Failure', vo: '...and you get AI slop.', note: 'RED linear failure theme (#0B0506 -> #C81E2E): "Result: AI SLOP." (No "idea is weak").' },
  { id: 'F08a', frame: 790, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: 'L4 Foreground Type', vo: "Tools don't speak the same language.", note: 'PURE 2-weight text first in foreground (zero objects competing): camera ready to dive.' },
  { id: 'F08b', frame: 832, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: 'C05 Merge Flash', vo: '...until one canvas connects them.', note: 'Camera dives past text into Figma + Video chips merging inside bright #7B5CE1 birth light.' },
  { id: 'F09a', frame: 885, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'LIGHT LINEAR', camera: 'HeyClicky Opener', vo: 'Meet Tuntunly Canvas.', note: 'Pure frame reveal first (no UI): 2-weight typing + cursor pill + peeking Buddy.' },
  { id: 'F09b', frame: 965, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Spring Assemble', vo: 'Meet Tuntunly Canvas.', note: 'Real Canvas top bar + floating bottom toolbar bounce cleanly into frame.' },
  { id: 'F10a', frame: 1070, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Papan C04 1.08x', vo: 'Notes and sketches to structured design...', note: 'Full-frame real Canvas (no PPT header): cursor wires F01 Cloud Opener -> Storyboard.' },
  { id: 'F10b', frame: 1205, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL MCP DRAWER', camera: 'Papan C03 1.18x', vo: 'Plug in Claude or ChatGPT through MCP. Copy as prompt.', note: 'Real Connect AI drawer (Claude/ChatGPT logos) + cursor clicking Copy as prompt.' },
  { id: 'F10c', frame: 1340, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'CLAUDE + STORYBOARD UI', camera: 'Half-Left Claude Gen', vo: 'Prompt Claude inside Canvas -> Live Storyboard!', note: 'Left panel opens Claude chat prompting Frame 01 -> Storyboard builds live F01 on stage.' },
  { id: 'F11a', frame: 1445, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'janengtran Beat', vo: 'Your process.', note: 'Centered 2-weight "Your process." surrounded by live modular Canvas widgets + Plan buddy.' },
  { id: 'F11b', frame: 1550, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'Snap Widget State', vo: 'Your control.', note: 'Widgets & buddy react live; center snaps to #ECE6FF handled "Your control."' },
  { id: 'F12a', frame: 1650, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Kinetic 2-Weight Type', vo: 'Canvas for Builder...', note: 'PURE 2-weight kinetic typography (no card boxes): cursor selects Builder + inline Buddy.' },
  { id: 'F12b', frame: 1725, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Rapid Word Cycle', vo: '...Educator. Student. Anything.', note: 'Cursor sweeps across pure typographic cycle: Educator | Student | Anything...' },
  { id: 'F12c', frame: 1845, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'C19 Calm Lockup', vo: 'Tuntunly. The work behind your best work. tuntunly.com', note: 'Clean final lockup: celebrate Buddy, Tuntunly wordmark, cursor cleanly on tuntunly.com pill.' },
];

fs.mkdirSync('out/layout-r4', { recursive: true });
fs.writeFileSync('out/layout-r4/stills.json', JSON.stringify(STILLS, null, 2));

console.log('Re-bundling src/index.ts...');
execFileSync('npx', ['remotion', 'bundle', 'src/index.ts', '--out-dir=/tmp/tc_r4_bundle', '--quiet'], { stdio: 'inherit' });

for (const s of STILLS) {
  const out = `out/layout-r4/${s.id}.png`;
  execFileSync('npx', ['remotion', 'still', '/tmp/tc_r4_bundle', 'TuntunlyCanvasV2', out, `--frame=${s.frame}`, '--quiet'], {
    stdio: 'inherit',
  });
  console.log(`DONE ${s.id} (f${s.frame})`);
}

execFileSync('python3', ['scripts/make_board_r4.py'], { stdio: 'inherit' });
console.log('ALL_27_STILLS_AND_HTML_OK');
