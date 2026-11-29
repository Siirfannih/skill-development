// Render sheets to PNG.  Usage: node harness/render.mjs <outdir> [sheetName...] [--entry file.tsx] [--check] [--kritik]
//   default entry = harness/sheets.tsx. --entry = your own scene file anywhere (it imports the lib by relative path) that exports
//   SHEETS: {name, w, h, render}[]  — or a default-exported component (rendered as one 1080×1920 sheet named after the file).
// Needs: npm install (once, in this folder) + a headless Chrome (auto-found, or set VOX_CHROME=/path/to/chrome).
import { build } from "esbuild";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");
const argv = process.argv.slice(2);
const ei = argv.indexOf("--entry");
const entry = ei >= 0 ? resolve(argv[ei + 1]) : join(here, "sheets.tsx");
if (ei >= 0) argv.splice(ei, 2);
// --check (r8): after each PNG, run harness/check.js in the page (edges, figure-on-figure touches, covered heads, covered focus).
const ci = argv.indexOf("--check");
let check = ci >= 0;
if (check) argv.splice(ci, 1);
// --kritik (r10): implies --check; after each PNG builds the self-critique sheet (harness/kritik.py): scene + anchors +
// 100 % crops of every hand and prop → <outdir>/kritik/<name>.png (own anchors, committable) and kritik/local/ (reference frames).
const ki = argv.indexOf("--kritik");
const kritik = ki >= 0;
if (kritik) { argv.splice(ki, 1); check = true; }
let failed = 0;
const out = resolve(argv[0] ?? join(root, "out"));
const only = argv.slice(1);
mkdirSync(out, { recursive: true });
const tmp = join(root, ".tmp");
mkdirSync(tmp, { recursive: true });

const findChrome = () => {
  if (process.env.VOX_CHROME) return process.env.VOX_CHROME;
  const pw = join(homedir(), ".cache/ms-playwright");
  if (existsSync(pw)) {
    for (const d of readdirSync(pw).sort().reverse()) {
      for (const c of ["chrome-headless-shell-linux64/chrome-headless-shell", "chrome-linux/chrome", "chrome-linux64/chrome"]) {
        const p = join(pw, d, c);
        if (existsSync(p)) return p;
      }
    }
  }
  for (const c of ["chromium", "chromium-browser", "google-chrome"]) {
    try { return execFileSync("which", [c]).toString().trim(); } catch {}
  }
  throw new Error("No headless Chrome found. Set VOX_CHROME=/path/to/chrome");
};

// wrapper: gives every entry the same interface (SHEETS + toSvg), whatever it exports
const base = entry.replace(/^.*[\\/]/, "").replace(/\.[tj]sx?$/, "");
const wrapper = join(tmp, "entry.tsx");
writeFileSync(wrapper, `import * as M from ${JSON.stringify(entry)};
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
const m: any = M;
export const SHEETS = m.SHEETS ?? [{ name: ${JSON.stringify(base)}, w: 1080, h: 1920, render: () => createElement(m.default) }];
export const toSvg = (s: any) => renderToStaticMarkup(s.render());
`);
const bundle = join(tmp, "sheets.mjs");
await build({
  entryPoints: [wrapper], bundle: true, platform: "node", format: "esm", nodePaths: [join(root, "node_modules")],
  outfile: bundle, jsx: "automatic", logLevel: "warning",
  banner: { js: "import { createRequire } from 'module'; const require = createRequire(import.meta.url);" },
});
const mod = await import(pathToFileURL(bundle).href + "?t=" + Date.now());
const chrome = findChrome();
for (const sheet of mod.SHEETS) {
  if (only.length && !only.includes(sheet.name)) continue;
  const svg = mod.toSvg(sheet);
  writeFileSync(join(tmp, sheet.name + ".svg"), svg);
  const html = join(tmp, sheet.name + ".html");
  writeFileSync(html, `<!doctype html><html><body style="margin:0;overflow:hidden">${svg}</body></html>`);
  const png = join(out, sheet.name + ".png");
  execFileSync(chrome, ["--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
    `--window-size=${sheet.w},${sheet.h}`, `--screenshot=${png}`, pathToFileURL(html).href], { stdio: "ignore" });
  console.log("wrote", png, `${sheet.w}x${sheet.h}`);
  if (check) {
    const chk = join(tmp, sheet.name + ".check.html");
    writeFileSync(chk, `<!doctype html><html><body style="margin:0">${svg}<script>${readFileSync(join(here, "check.js"), "utf8")}</script></body></html>`);
    const dom = execFileSync(chrome, ["--headless", "--no-sandbox", "--disable-gpu", `--window-size=${sheet.w},${sheet.h}`, "--virtual-time-budget=20000",
      "--dump-dom", pathToFileURL(chk).href], { maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString();
    const m = dom.match(/<pre id="vox-report">([\s\S]*?)<\/pre>/);
    if (!m) { console.log("  CEK: tidak ada laporan (script gagal)"); failed++; continue; }
    const r = JSON.parse(m[1].replace(/&quot;/g, '"').replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">"));
    for (const w of r.warns) console.log("  peringatan:", w);
    for (const f of r.fails) console.log("  GAGAL:", f);
    // r9: hierarchy check on the pixels (harness/ramai.py, needs python3 + Pillow): background busier than the figure = BUSY
    if (r.boxes?.length) {
      try {
        console.log(execFileSync("python3", [join(here, "ramai.py"), png, ...r.boxes.map((b) => b.map(Math.round).join(","))]).toString().trimEnd());
      } catch (e) {
        const o = e.stdout?.toString().trimEnd(); if (o) console.log(o);
        if (e.status === 1) r.fails.push("BUSY"); else console.log("  ramai.py tidak jalan (python3/Pillow?)");
      }
    }
    console.log(`  CEK ${sheet.name}: ${r.fails.length ? "GAGAL" : "LULUS"} (${r.figures.length} tokoh)`);
    const rep = join(tmp, sheet.name + ".check.json");
    writeFileSync(rep, JSON.stringify(r));
    if (kritik) {
      try { console.log(execFileSync("python3", [join(here, "kritik.py"), png, rep, join(out, "kritik")]).toString().trimEnd()); }
      catch (e) { console.log("  kritik.py gagal:", e.stdout?.toString() ?? "", e.stderr?.toString() ?? ""); }
    }
    if (r.fails.length) failed++;
  }
}
if (check && failed) process.exit(1);
