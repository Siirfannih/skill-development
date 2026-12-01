import React, { useEffect, useState } from 'react';
import { cancelRender, continueRender, delayRender, staticFile } from 'remotion';

const GEIST_WEIGHTS = [400, 500, 600, 700, 800] as const;
const MONO_WEIGHTS = [400, 500, 600, 700] as const;

let fontsLoaded = false;
let fontsPromise: Promise<void> | null = null;

/** Preloads local Geist & JetBrains Mono woff2 faces deterministically before Remotion renders a frame. */
export function ensureCanvasFonts(): Promise<void> {
  if (typeof document === 'undefined') return Promise.resolve();
  if (fontsLoaded) return Promise.resolve();
  if (fontsPromise) return fontsPromise;

  const faces: FontFace[] = [
    ...GEIST_WEIGHTS.map(
      (weight) =>
        new FontFace('Geist', `url(${staticFile(`fonts/geist-latin-${weight}-normal.woff2`)})`, {
          weight: String(weight),
          style: 'normal',
        }),
    ),
    ...MONO_WEIGHTS.map(
      (weight) =>
        new FontFace(
          'JetBrains Mono',
          `url(${staticFile(`fonts/jetbrains-mono-latin-${weight}-normal.woff2`)})`,
          { weight: String(weight), style: 'normal' },
        ),
    ),
    // R8 (Irfan 30 Nov): semua teks selain "Every strong idea" pakai huruf ala Grokbot -> Inter (OFL)
    ...GEIST_WEIGHTS.map(
      (weight) =>
        new FontFace('Inter', `url(${staticFile(`fonts/inter-latin-${weight}-normal.woff2`)})`, {
          weight: String(weight),
          style: 'normal',
        }),
    ),
    // R5 kandidat font hero (OFL, Google Fonts), dipilih Irfan dari lembar banding
    ...([
      ['Bricolage Grotesque', 'bricolage', 500],
      ['Bricolage Grotesque', 'bricolage', 800],
      ['Fredoka', 'fredoka', 500],
      ['Fredoka', 'fredoka', 700],
      ['Baloo 2', 'baloo2', 500],
      ['Baloo 2', 'baloo2', 800],
    ] as const).map(
      ([family, file, weight]) =>
        new FontFace(family, `url(${staticFile(`fonts/${file}-${weight}.woff2`)})`, {
          weight: String(weight),
          style: 'normal',
        }),
    ),
    // Huruf kedua (R4, permintaan Irfan): Londrina Solid (OFL) — peran: tipografi hero pembuka "Every strong idea"
    ...([400, 900] as const).map(
      (weight) =>
        new FontFace('Londrina Solid', `url(${staticFile(`fonts/londrina-solid-${weight}.woff2`)})`, {
          weight: String(weight),
          style: 'normal',
        }),
    ),
  ];

  const fontSet = document.fonts as unknown as { add?: (face: FontFace) => void };
  fontsPromise = Promise.all(faces.map((f) => f.load())).then((loaded) => {
    for (const face of loaded) {
      fontSet.add?.(face);
    }
    fontsLoaded = true;
  });

  return fontsPromise;
}

export const CanvasFonts: React.FC = () => {
  const [handle] = useState(() => delayRender('Load Geist & JetBrains Mono'));

  useEffect(() => {
    let active = true;
    ensureCanvasFonts()
      .then(() => {
        if (active) continueRender(handle);
      })
      .catch((err) => {
        if (active) cancelRender(err);
      });
    return () => {
      active = false;
    };
  }, [handle]);

  const geistRules = GEIST_WEIGHTS.map(
    (w) =>
      `@font-face{font-family:'Geist';src:url('${staticFile(`fonts/geist-latin-${w}-normal.woff2`)}') format('woff2');font-weight:${w};font-style:normal;font-display:block;}`,
  ).join('\n');

  const monoRules = MONO_WEIGHTS.map(
    (w) =>
      `@font-face{font-family:'JetBrains Mono';src:url('${staticFile(`fonts/jetbrains-mono-latin-${w}-normal.woff2`)}') format('woff2');font-weight:${w};font-style:normal;font-display:block;}`,
  ).join('\n');

  return <style>{`${geistRules}\n${monoRules}`}</style>;
};
