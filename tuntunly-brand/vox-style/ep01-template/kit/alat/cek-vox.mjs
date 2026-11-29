// cek-vox.mjs — padanan `render.mjs --check` pustaka vox-vector-draw untuk adegan Remotion proyek ini.
// Harness pustaka tidak bisa membundel adegan (impor "remotion" + dua salinan React), jadi skrip ini membundel entri
// dengan SATU React (remotion/node_modules), merender SVG statis, lalu menjalankan harness/check.js + ramai.py yang sama.
// Pakai: node kit/alat/cek-vox.mjs <entri.tsx> <outdir> [nama...]   (entri mengekspor SHEETS [{name, w, h, render}])
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { createRequire } from "node:module";
const here = dirname(fileURLToPath(import.meta.url));
const proj = resolve(here, "../..");
const vox = resolve(proj, "../skill/vox-vector-draw");
const req = createRequire(join(vox, "package.json"));
const { build } = req("esbuild");
const [entryArg, outArg, ...only] = process.argv.slice(2);
const entry = resolve(entryArg), out = resolve(outArg);
mkdirSync(out, { recursive: true });
const tmp = join(out, ".tmp"); mkdirSync(tmp, { recursive: true });
const nm = join(proj, "remotion/node_modules");
const wrapper = join(tmp, "entry.tsx");
writeFileSync(wrapper, `import { SHEETS } from ${JSON.stringify(entry)};\nimport { renderToStaticMarkup } from "react-dom/server";\nexport { SHEETS };\nexport const toSvg = (s: any) => renderToStaticMarkup(s.render());\n`);
const bundle = join(tmp, "b.mjs");
await build({ entryPoints: [wrapper], bundle: true, platform: "node", format: "esm", outfile: bundle, jsx: "automatic", logLevel: "warning",
  nodePaths: [nm], alias: { react: join(nm, "react"), "react-dom": join(nm, "react-dom") },
  banner: { js: "import { createRequire } from 'module'; const require = createRequire(import.meta.url);" } });
const mod = await import(pathToFileURL(bundle).href + "?t=" + Date.now());
const chrome = process.env.VOX_CHROME || execFileSync("bash", ["-c", "ls -d ~/.cache/ms-playwright/*/chrome-headless-shell-linux64/chrome-headless-shell ~/.cache/ms-playwright/*/chrome-linux/chrome 2>/dev/null | sort -r | head -1"]).toString().trim();
let gagal = 0;
for (const s of mod.SHEETS) {
  if (only.length && !only.includes(s.name)) continue;
  const svg = mod.toSvg(s);
  const html = join(tmp, s.name + ".html"), png = join(out, s.name + ".png");
  writeFileSync(html, `<!doctype html><html><body style="margin:0;overflow:hidden;position:relative;width:${s.w}px;height:${s.h}px">${svg}</body></html>`);
  execFileSync(chrome, ["--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", `--window-size=${s.w},${s.h}`, `--screenshot=${png}`, pathToFileURL(html).href], { stdio: "ignore" });
  const chk = join(tmp, s.name + ".check.html");
  writeFileSync(chk, `<!doctype html><html><body style="margin:0;position:relative;width:${s.w}px;height:${s.h}px">${svg}<script>${readFileSync(join(vox, "harness/check.js"), "utf8")}</script></body></html>`);
  const dom = execFileSync(chrome, ["--headless", "--no-sandbox", "--disable-gpu", `--window-size=${s.w},${s.h}`, "--virtual-time-budget=20000", "--dump-dom", pathToFileURL(chk).href], { maxBuffer: 1 << 28, stdio: ["ignore", "pipe", "ignore"] }).toString();
  const m = dom.match(/<pre id="vox-report">([\s\S]*?)<\/pre>/);
  if (!m) { console.log(`${s.name}: CEK tidak ada laporan`); gagal++; continue; }
  const r = JSON.parse(m[1].replace(/&quot;/g, '"').replace(/&amp;/g, "&").replace(/&lt;/g, "<").replace(/&gt;/g, ">"));
  console.log(`== ${s.name}`);
  for (const w of r.warns) console.log("  peringatan:", w);
  for (const f of r.fails) console.log("  GAGAL:", f);
  if (r.boxes?.length) {
    try { console.log(execFileSync("python3", [join(vox, "harness/ramai.py"), png, ...r.boxes.map((b) => b.map(Math.round).join(","))]).toString().trimEnd()); }
    catch (e) { const o = e.stdout?.toString().trimEnd(); if (o) console.log(o); if (e.status === 1) r.fails.push("BUSY"); }
  }
  try { console.log("  " + execFileSync("python3", [join(vox, "harness/kosong.py"), png, "--text-zone", "600"]).toString().trim().split("\n").slice(-1)[0]); }
  catch (e) { console.log("  KOSONG: " + (e.stdout?.toString().trim().split("\n").slice(-1)[0] ?? "")); r.fails.push("KOSONG"); }
  console.log(`  CEK ${s.name}: ${r.fails.length ? "GAGAL" : "LULUS"} (${r.figures.length} tokoh)`);
  if (r.fails.length) gagal++;
}
process.exit(gagal ? 1 : 0);
