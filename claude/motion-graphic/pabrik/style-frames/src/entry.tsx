// entry.tsx · Root proyek uji style frame. Font dimuat dari public-dir (`fonts/`, salinan folder fonts/ repo) sebelum render.
import React from "react";
import { Composition, continueRender, delayRender, registerRoot, staticFile } from "remotion";
import { MixedMedia, SplitSfx, TypoHero, UiProof } from "./StyleFrames";

const HURUF: [string, string, string, string][] = [
  ["Instrument Serif", "instrument-serif", "400", "normal"], ["Instrument Serif", "instrument-serif", "400", "italic"],
  ["Geist", "geist", "400", "normal"], ["Geist", "geist", "500", "normal"], ["Geist", "geist", "600", "normal"],
  ["Inter", "inter", "400", "normal"], ["Inter", "inter", "600", "normal"], ["Inter", "inter", "700", "normal"],
];
const tunggu = delayRender("memuat huruf");
Promise.all(HURUF.map(([keluarga, folder, bobot, gaya]) =>
  new FontFace(keluarga, `url(${staticFile(`fonts/${folder}/${folder}-latin-${bobot}-${gaya}.woff2`)})`, { weight: bobot, style: gaya })
    .load().then((f) => document.fonts.add(f)),
)).then(() => continueRender(tunggu));

const p = { width: 1920, height: 1080, fps: 30 } as const;
const Root: React.FC = () => (
  <>
    <Composition id="TYPO-HERO" component={TypoHero} durationInFrames={90} {...p} />
    <Composition id="MIXED-MEDIA" component={MixedMedia} durationInFrames={150} {...p} />
    <Composition id="UI-PROOF" component={UiProof} durationInFrames={120} {...p} />
    <Composition id="SPLIT-SFX" component={SplitSfx} durationInFrames={120} {...p} />
  </>
);
registerRoot(Root);
