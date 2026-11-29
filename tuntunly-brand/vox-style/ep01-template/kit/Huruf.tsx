// Huruf.tsx — memuat Geist (300 normal/italic, 700, 800) + JetBrains Mono 700 dari public/fonts sebelum frame dirender.
import React, { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import { HURUF } from "./tokens";

const FILE: { fam: string; file: string; weight: string; style?: string }[] = [
  { fam: HURUF.keluarga.utama, file: "fonts/geist-latin-300-normal.woff2", weight: "300" },
  { fam: HURUF.keluarga.utama, file: "fonts/geist-latin-300-italic.woff2", weight: "300", style: "italic" },
  { fam: HURUF.keluarga.utama, file: "fonts/geist-latin-700-normal.woff2", weight: "700" },
  { fam: HURUF.keluarga.utama, file: "fonts/geist-latin-800-normal.woff2", weight: "800" },
  { fam: HURUF.keluarga.serif, file: "fonts/instrument-serif-latin-400-italic.woff2", weight: "400", style: "italic" },
  { fam: HURUF.keluarga.mono, file: "fonts/jetbrains-mono-latin-700-normal.woff2", weight: "700" },
];

export const MuatHuruf: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [h] = useState(() => delayRender("huruf"));
  useEffect(() => {
    Promise.all(
      FILE.map((x) => {
        const ff = new FontFace(x.fam, `url(${staticFile(x.file)}) format("woff2")`, { weight: x.weight, style: x.style ?? "normal" });
        return ff.load().then((l) => (document.fonts as unknown as { add: (f: FontFace) => void }).add(l));
      }),
    ).then(() => continueRender(h));
  }, [h]);
  return <>{children}</>;
};
