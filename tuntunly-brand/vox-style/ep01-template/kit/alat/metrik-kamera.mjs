// metrik-kamera.mjs — uji numerik kamera berlapis (padanan metrik_kamera.ts Soalnya Gini ep01): per adegan, hitung balik arah
// zoom / pusat-x / pusat-y (dengan lama tahan sebelum balik), overshoot terhadap rentang waypoint, kecepatan maks.
//   node kit/alat/metrik-kamera.mjs remotion/src/ep01/kamera.ts > qc/v4/metrik_kamera.txt
// Balik arah dianggap SAH bila didahului tahan >= 0,25 dtk (plateau) — sisanya dilaporkan GAGAL.
import { build } from "../../remotion/node_modules/esbuild/lib/main.js";
import { pathToFileURL } from "node:url";
import path from "node:path";
import fs from "node:fs";
const src = path.resolve(process.argv[2] ?? "remotion/src/ep01/kamera.ts");
const kit = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../Kamera.tsx");
const entry = path.join(path.dirname(src), ".metrik-entry.ts");
fs.writeFileSync(entry, `export * from ${JSON.stringify(src.replace(/\.ts$/, ""))}; export { balikArah, overshoot, jalur } from ${JSON.stringify(kit.replace(/\.tsx$/, ""))};`);
const out = path.join(path.dirname(src), ".metrik-bundle.mjs");
try {
  await build({ entryPoints: [entry], bundle: true, format: "esm", platform: "node", outfile: out, jsx: "automatic", logLevel: "error",
    nodePaths: [path.resolve(path.dirname(kit), "../remotion/node_modules")], loader: { ".json": "json" } });
  const M = await import(pathToFileURL(out).href);
  let gagal = 0, total = 0;
  for (const [id, v] of Object.entries(M.TITIK)) {
    const kam = (t) => M.kamera(id, t);
    const a = v.titik[0].t, b = v.titik[v.titik.length - 1].t;
    const baris = [];
    for (const [nama, fn, eps] of [["zoom", (t) => Math.log(kam(t).s), 0.0004], ["pusat-x", (t) => kam(t).x, 0.05], ["pusat-y", (t) => kam(t).y, 0.05]]) {
      const ev = M.balikArah(fn, a, b, eps);
      total += ev.length;
      const buruk = ev.filter((e) => e.tahan < 0.25);
      gagal += buruk.length;
      if (ev.length) baris.push(`  ${nama}: ${ev.length} balik arah (${ev.map((e) => `${e.t} dtk ${e.dari}->${e.ke}, tahan ${e.tahan} dtk${e.tahan < 0.25 ? " GAGAL" : ""}`).join("; ")})`);
    }
    const os = M.overshoot(v.titik, kam);
    let vz = 0, vx = 0;
    for (let t = a; t < b; t += 1 / 30) { const p = kam(t), q = kam(t + 1 / 30); vz = Math.max(vz, Math.abs(Math.log(q.s / p.s)) * 30); vx = Math.max(vx, Math.hypot(q.x - p.x, q.y - p.y) * p.s); }
    const zs = v.titik.map((p) => p.s);
    console.log(`${id} ${a}-${b} dtk: zoom ${Math.min(...zs).toFixed(2)}-${Math.max(...zs).toFixed(2)}, overshoot ${os}, kecepatan maks zoom ${vz.toFixed(2)} ln/dtk, geser ${vx.toFixed(1)} px layar/frame`);
    baris.forEach((x) => console.log(x));
  }
  console.log(`\nRINGKAS: ${total} balik arah, ${gagal} tanpa tahan (GAGAL), overshoot di atas.`);
  process.exitCode = gagal ? 1 : 0;
} finally { for (const x of [entry, out]) fs.rmSync(x, { force: true }); }
