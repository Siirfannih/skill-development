import { execFileSync } from 'node:child_process';
import fs from 'node:fs';

const STILLS = [
  { id: 'F01a', frame: 32, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'L4 Foreground + Grok Buddy', vo: 'Every strong idea...', note: 'Foreground giant 2-weight "Every strong idea" + massive Grok-scale Plan Buddy.' },
  { id: 'F01b', frame: 88, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'C05 Fly-Through + Dive', vo: '...idea [dive to white]', note: 'Camera flies past 50% foreground text as giant Buddy dives into bright white sun light.' },
  { id: 'F02a', frame: 126, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Macro Track', vo: '...starts...', note: 'Huge 275px 2-weight "starts messy." filling 75%+ frame with DirectionalBlur.' },
  { id: 'F02b', frame: 168, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Macro Settle', vo: '...messy.', note: 'Minimal whitespace: camera lands sharp on oversized #7B5CE1 "messy."' },
  { id: 'F03a', frame: 215, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C19 Micro Drift', vo: 'a quick sketch,', note: '1 focus: blank redrawn 16:9 artboard with vector ruler ticks & pencil cursor.' },
  { id: 'F03b', frame: 255, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'X07 Cut', vo: 'a rough note,', note: '1 focus: blank crisp document sheet with blinking line-1 caret.' },
  { id: 'F03c', frame: 295, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C20 Punch', vo: 'an empty prompt.', note: '1 focus: blank rounded AI prompt pill with blinking cursor & disabled send.' },
  { id: 'F04', frame: 345, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: 'Spring 2-Weight', vo: 'Then you bounce', note: 'Dual-weight Geist 500+800 kinetic "Then you bounce" over Dark Linear gradient.' },
  { id: 'F05a', frame: 405, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'FIGMA CHAOS', camera: 'C08 Collage', vo: 'between five different tools...', note: 'Tilted Figma-style chaos with 5 official SVGs: Notion, Figma, ChatGPT, Claude, CapCut.' },
  { id: 'F05b', frame: 468, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'CAMERA PAN', camera: 'C04/C07 Pan L->R', vo: '...just to make it move.', note: 'NO slider wipe: pure camera pan shifts Figma collage off left as dark world enters right.' },
  { id: 'F06a', frame: 530, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: '90% Cutout + BG Icons', vo: 'Static canvases stop at disconnected nodes.', note: '90%-width ALL-CAPS cutout typography moving with camera + subtle ghosted icons behind.' },
  { id: 'F06b', frame: 620, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'CLAUDE AI UI', camera: 'C03 Push', vo: 'Ask AI to turn Figma into video...', note: 'User prompts Claude for video -> Claude renders visibly broken AI-slop box output.' },
  { id: 'F07', frame: 715, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK RED LINEAR', camera: 'X07 Red Failure', vo: '...and you get AI slop.', note: 'RED linear failure theme (#0B0506 -> #C81E2E): "Result: AI SLOP." (No "idea is weak").' },
  { id: 'F08a', frame: 760, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: 'L4 Foreground Type', vo: "Tools don't speak the same language.", note: 'PURE 2-weight text first in foreground (zero objects competing): camera ready to dive.' },
  { id: 'F08b', frame: 802, act: 'ACT 1B · 5 TOOLS CHAOS, CAMERA PAN & RED FAILURE', theme: 'DARK LINEAR', camera: 'C05 Merge Flash', vo: '...until one canvas connects them.', note: 'Camera dives past text into Figma + Video chips merging inside bright #7B5CE1 birth light.' },
  { id: 'F09a', frame: 855, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'LIGHT LINEAR', camera: 'HeyClicky Opener', vo: 'Meet Tuntunly Canvas.', note: 'Pure frame reveal first (no UI): 2-weight typing + cursor pill + peeking Buddy.' },
  { id: 'F09b', frame: 935, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Spring Assemble', vo: 'Meet Tuntunly Canvas.', note: 'Real Canvas top bar + floating bottom toolbar bounce cleanly into frame.' },
  { id: 'F10a', frame: 1040, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Papan C04 1.08x', vo: 'Notes and sketches to structured design...', note: 'Full-frame real Canvas (no PPT header): cursor wires F01 Cloud Opener -> Storyboard.' },
  { id: 'F10b', frame: 1175, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL MCP DRAWER', camera: 'Papan C03 1.18x', vo: 'Plug in Claude or ChatGPT through MCP. Copy as prompt.', note: 'Real Connect AI drawer (Claude/ChatGPT logos) + cursor clicking Copy as prompt.' },
  { id: 'F10c', frame: 1310, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'CLAUDE + STORYBOARD UI', camera: 'Half-Left Claude Gen', vo: 'Prompt Claude inside Canvas -> Live Storyboard!', note: 'Left panel opens Claude chat prompting Frame 01 -> Storyboard builds live F01 on stage.' },
  { id: 'F11a', frame: 1415, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'janengtran Beat', vo: 'Your process.', note: 'Centered 2-weight "Your process." surrounded by live modular Canvas widgets + Plan buddy.' },
  { id: 'F11b', frame: 1520, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'Snap Widget State', vo: 'Your control.', note: 'Widgets & buddy react live; center snaps to #ECE6FF handled "Your control."' },
  { id: 'F12a', frame: 1620, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Kinetic 2-Weight Type', vo: 'Canvas for Builder...', note: 'PURE 2-weight kinetic typography (no card boxes): cursor selects Builder + inline Buddy.' },
  { id: 'F12b', frame: 1695, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Rapid Word Cycle', vo: '...Educator. Student. Anything.', note: 'Cursor sweeps across pure typographic cycle: Educator | Student | Anything...' },
  { id: 'F12c', frame: 1815, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'C19 Calm Lockup', vo: 'Tuntunly. The work behind your best work. tuntunly.com', note: 'Clean final lockup: celebrate Buddy, Tuntunly wordmark, cursor cleanly on tuntunly.com pill.' },
];

fs.mkdirSync('out/layout-r3', { recursive: true });
fs.writeFileSync('out/layout-r3/stills.json', JSON.stringify(STILLS, null, 2));

console.log('Re-bundling src/index.ts...');
execFileSync('npx', ['remotion', 'bundle', 'src/index.ts', '--out-dir=/tmp/tuntunly_v2_bundle', '--quiet'], { stdio: 'inherit' });

for (const s of STILLS) {
  const out = `out/layout-r3/${s.id}.png`;
  execFileSync('npx', ['remotion', 'still', '/tmp/tuntunly_v2_bundle', 'TuntunlyCanvasV2', out, `--frame=${s.frame}`, '--quiet'], {
    stdio: 'inherit',
  });
  console.log(`DONE ${s.id} (f${s.frame})`);
}

execFileSync('python3', ['scripts/make_board_r3.py'], { stdio: 'inherit' });
console.log('ALL_25_STILLS_AND_HTML_OK');
