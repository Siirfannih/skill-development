import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition, openBrowser } from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';

const STILLS = [
  { id: 'F01a', frame: 32, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'C19 + TextPath', vo: 'Every strong idea...', note: 'Layered vector clouds + floating MindsparkleBuddy + circular writing ring.' },
  { id: 'F01b', frame: 88, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'CLOUD SKY', camera: 'C05 Zoom-Through', vo: '...idea [zoom cut]', note: '1.85x zoom into center orb; clouds rush outward into hard cut.' },
  { id: 'F02a', frame: 126, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Track + Blur', vo: '...starts...', note: 'Close-up camera tracks left-to-right across oversized "starts"; DirectionalBlur trail.' },
  { id: 'F02b', frame: 168, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'LIGHT LINEAR', camera: 'C04 Settle', vo: '...messy.', note: 'Camera settles sharp on #7B5CE1 "messy." over Light Linear lavender wash.' },
  { id: 'F03a', frame: 215, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C19 Micro Drift', vo: 'a quick sketch,', note: '1 focus: blank redrawn 16:9 artboard with vector ruler ticks & pencil cursor.' },
  { id: 'F03b', frame: 255, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'X07 Cut', vo: 'a rough note,', note: '1 focus: blank crisp document sheet with blinking line-1 caret.' },
  { id: 'F03c', frame: 295, act: 'ACT 1 · OPENING & EMPTY SURFACES', theme: 'PAPER DOT', camera: 'C20 Punch', vo: 'an empty prompt.', note: '1 focus: blank rounded AI prompt pill with blinking cursor & disabled send.' },
  { id: 'F04', frame: 345, act: 'ACT 1B · 5 TOOLS CHAOS, SLIDER & DEAD END', theme: 'DARK LINEAR', camera: 'Spring Kinetic', vo: 'Then you bounce', note: 'Pure kinetic words mid-bounce over Dark Linear black->purple gradient.' },
  { id: 'F05a', frame: 405, act: 'ACT 1B · 5 TOOLS CHAOS, SLIDER & DEAD END', theme: 'FIGMA CHAOS', camera: 'C08 Collage', vo: 'between five different tools...', note: 'Tilted Figma-style chaos with 5 official SVGs: Notion, Figma, ChatGPT, Claude, CapCut.' },
  { id: 'F05b', frame: 468, act: 'ACT 1B · 5 TOOLS CHAOS, SLIDER & DEAD END', theme: 'SLIDER WIPE', camera: 'X08 Slider R->L', vo: '...just to make it move.', note: 'Right-to-left vertical slider handle sweeps collage into Dark Linear canvas.' },
  { id: 'F06a', frame: 530, act: 'ACT 1B · 5 TOOLS CHAOS, SLIDER & DEAD END', theme: 'DARK LINEAR', camera: 'C19 Orbit', vo: 'Static canvases stop at disconnected nodes.', note: '"Static stops early." centered; disconnected .fig/.doc/.png/.mp4 chips orbit.' },
  { id: 'F06b', frame: 620, act: 'ACT 1B · 5 TOOLS CHAOS, SLIDER & DEAD END', theme: 'CLAUDE CHAT UI', camera: 'C03 Push', vo: '...disconnected nodes.', note: 'Authentic redrawn Claude chat (zero Invideo): Figma->video prompt hits dead end.' },
  { id: 'F07', frame: 725, act: 'ACT 1B · 5 TOOLS CHAOS, SLIDER & DEAD END', theme: 'DARK LINEAR TOP', camera: 'X07 Kinetic', vo: 'Not because the idea is weak —', note: 'Pure kinetic center typography on reversed Dark Linear top wash.' },
  { id: 'F08', frame: 785, act: 'ACT 1B · 5 TOOLS CHAOS, SLIDER & DEAD END', theme: 'DARK LINEAR', camera: 'C03 Bridge Spark', vo: "your tools don't speak the same language.", note: '.fig & .mp4 chips pull apart on snapped dashed line as #7B5CE1 spark ignites.' },
  { id: 'F09a', frame: 855, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'LIGHT LINEAR', camera: 'HeyClicky Opener', vo: 'Meet Tuntunly Canvas.', note: 'Pure frame reveal first (no UI): typing caret + cursor pill + peeking Buddy.' },
  { id: 'F09b', frame: 935, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Spring Assemble', vo: 'Meet Tuntunly Canvas.', note: 'Real Canvas top bar + floating bottom toolbar bounce cleanly into frame.' },
  { id: 'F10a', frame: 1040, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL CANVAS UI', camera: 'Papan C04 1.08x', vo: 'Notes and sketches to structured design...', note: 'Full-frame real Canvas (no PPT header): cursor wires "F01 Cloud Opener" -> Storyboard.' },
  { id: 'F10b', frame: 1175, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL MCP DRAWER', camera: 'Papan C03 1.18x', vo: 'Plug in Claude or ChatGPT through MCP. Copy as prompt.', note: 'Real Connect AI drawer (Claude/ChatGPT logos) + cursor clicking Copy as prompt.' },
  { id: 'F10c', frame: 1310, act: 'ACT 2 · HEYCLICKY REVEAL & REAL CANVAS UI', theme: 'REAL STORYBOARD UI', camera: 'Papan C20 Scrub', vo: 'Live React storyboards, taste gates, rendered video.', note: 'META CASE: Real Storyboard UI animating F01 Cloud Opener + Review PASS on stage.' },
  { id: 'F11a', frame: 1415, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'janengtran Beat', vo: 'Your process.', note: 'Centered "Your process." surrounded by live modular Canvas widgets + Plan buddy.' },
  { id: 'F11b', frame: 1520, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'PAPER DOT', camera: 'Snap Widget State', vo: 'Your control.', note: 'Widgets & buddy react live; center snaps to #ECE6FF handled "Your control."' },
  { id: 'F12a', frame: 1620, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Kinetic Selection', vo: 'Canvas for Builder...', note: 'PURE kinetic typography (no card boxes): cursor selects "Builder" + inline Buddy.' },
  { id: 'F12b', frame: 1695, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'Rapid Word Cycle', vo: '...Educator. Student. Anything.', note: 'Cursor sweeps across pure typographic cycle: Educator | Student | Anything...' },
  { id: 'F12c', frame: 1815, act: 'ACT 3-4 · INTERACTIVE PROCESS, PERSONA TYPOGRAPHY & CTA', theme: 'LIGHT LINEAR', camera: 'C19 Calm Lockup', vo: 'Tuntunly. The work behind your best work. tuntunly.com', note: 'Clean final lockup: celebrate Buddy, Tuntunly wordmark, black pill tuntunly.com.' },
];

const outDir = path.resolve('out/layout-r2');
fs.mkdirSync(outDir, { recursive: true });

console.log('Bundling src/index.ts...');
const serveUrl = await bundle({
  entryPoint: path.resolve('src/index.ts'),
  webpackOverride: (cfg) => cfg,
});

const browser = await openBrowser('chrome', {
  chromiumOptions: {
    gl: 'angle',
    enableMultiProcessOnLinux: true,
  },
});

const comp = await selectComposition({
  serveUrl,
  id: 'TuntunlyCanvasV2',
  puppeteerInstance: browser,
});

for (const s of STILLS) {
  const outPath = path.join(outDir, `${s.id}.png`);
  await renderStill({
    composition: comp,
    serveUrl,
    output: outPath,
    frame: s.frame,
    imageFormat: 'png',
    puppeteerInstance: browser,
  });
  console.log(`RENDERED ${s.id}.png (frame=${s.frame})`);
}

await browser.close({ silent: false });
fs.writeFileSync(path.join(outDir, 'stills.json'), JSON.stringify(STILLS, null, 2));
console.log('ALL_24_STILLS_OK');
