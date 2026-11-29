// Usage (from vox-vector-draw/): node blind-test/render.mjs   -> blind-test/scene*.png
// Same pipeline as harness/render.mjs (esbuild bundle -> static SVG -> headless Chrome screenshot).
import { build } from "esbuild";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
const here = dirname(fileURLToPath(import.meta.url));
const tmp = join(here, "..", ".tmp"); mkdirSync(tmp, { recursive: true });
const pw = join(homedir(), ".cache/ms-playwright");
let chrome = process.env.VOX_CHROME;
if (!chrome && existsSync(pw)) for (const d of readdirSync(pw).sort().reverse()) for (const c of ["chrome-headless-shell-linux64/chrome-headless-shell","chrome-linux/chrome","chrome-linux64/chrome"]) { const p = join(pw,d,c); if (!chrome && existsSync(p)) chrome = p; }
if (!chrome) throw new Error("no chrome");
const bundle = join(tmp, "blind.mjs");
await build({ entryPoints: [join(here, "scenes.tsx")], bundle: true, platform: "node", format: "esm", outfile: bundle, jsx: "automatic", logLevel: "warning",
  banner: { js: "import { createRequire } from 'module'; const require = createRequire(import.meta.url);" } });
const mod = await import(pathToFileURL(bundle).href + "?t=" + Date.now());
for (const [name, C] of [["scene1-student-night", mod.Scene1], ["scene2-warung", mod.Scene2]]) {
  const html = join(tmp, name + ".html");
  writeFileSync(html, `<!doctype html><html><body style="margin:0;overflow:hidden">${mod.toSvg(C)}</body></html>`);
  const png = join(here, name + ".png");
  execFileSync(chrome, ["--headless","--no-sandbox","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1","--window-size=1080,1920",`--screenshot=${png}`,pathToFileURL(html).href],{stdio:"ignore"});
  console.log("wrote", png);
}
