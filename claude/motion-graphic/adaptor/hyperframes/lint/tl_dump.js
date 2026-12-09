/* tl_dump.js — lint adaptor HyperFrames: muat index.html di Chrome headless lalu buang isi window.__timelines (tween GSAP
 * nyata dengan waktu mulai global, durasi, target, properti) sebagai JSON. Dipakai `tween_tabrakan.py --runtime` untuk
 * template yang waktunya baru diketahui saat jalan (kata, variabel, perulangan).
 *   node tl_dump.js <index.html>        (PUPPETEER_MODULE=<node_modules/puppeteer-core>, CHROME=<path> opsional)
 * Keluar: 0 ok · 2 puppeteer/Chrome tidak ada (PASANG DULU) · 1 halaman gagal dimuat.
 */
"use strict";
const fs = require("fs"), path = require("path"), os = require("os");

// Muat puppeteer(-core). Bila modulnya ADA tetapi gagal dimuat karena node terlalu tua (puppeteer-core 24 butuh node >= 22.12;
// node 18 di PATH ssh server render), pesannya menyebut versi node yang dibutuhkan dan yang sedang jalan, bukan
// "PASANG DULU: puppeteer-core" (temuan B2 F005 putaran 2). Keluar 2 = PASANG DULU.
function muatPuppeteer(calon) {
  var fs = require("fs"), path = require("path"), gagal = [];
  for (var i = 0; i < calon.length; i++) {
    try { return require(calon[i]); } catch (e) { gagal.push([calon[i], e]); }
  }
  var kini = process.versions.node.split(".").map(Number);
  for (var j = 0; j < gagal.length; j++) {
    var m = gagal[j][0], e = gagal[j][1], pj = null;
    try { pj = path.isAbsolute(m) ? path.join(m, "package.json") : require.resolve(m + "/package.json"); } catch (x) { pj = null; }
    if (!pj || !fs.existsSync(pj)) continue;                       // modul memang tidak ada: coba calon berikutnya
    var p = {}; try { p = JSON.parse(fs.readFileSync(pj, "utf8")); } catch (x) { p = {}; }
    var syarat = (p.engines && p.engines.node) || "", mm = /(\d+)(?:\.(\d+))?/.exec(syarat);
    var butuh = mm ? [+mm[1], +(mm[2] || 0)] : null;
    var tua = butuh && (kini[0] < butuh[0] || (kini[0] === butuh[0] && kini[1] < butuh[1]));
    if (tua) {
      console.error("PASANG DULU: node " + syarat + " (" + (p.name || m) + " " + (p.version || "") + " butuh node " + syarat +
        "; yang menjalankan: node v" + process.versions.node + " di " + process.execPath + "). Jalankan dengan node >= " +
        butuh.join(".") + ", mis. PATH=$HOME/.local/bin:$PATH di server render (tools/doctor.sh --pc memeriksa versi node).");
    } else {
      console.error("PASANG DULU: " + (p.name || m) + " ada di " + path.dirname(pj) + " tetapi gagal dimuat oleh node v" +
        process.versions.node + " (" + String(e && e.message || e).split("\n")[0] + "). Pasang ulang: npm i -D puppeteer-core");
    }
    process.exit(2);
  }
  return null;
}

function cariChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const temu = (d, dalam) => {
    if (dalam > 6 || !fs.existsSync(d)) return null;
    for (const n of fs.readdirSync(d)) {
      const p = path.join(d, n), s = fs.statSync(p);
      if (s.isFile() && /^(chrome|chrome-headless-shell)$/.test(n) && (s.mode & 0o111)) return p;
      if (s.isDirectory()) { const r = temu(p, dalam + 1); if (r) return r; }
    }
    return null;
  };
  for (const a of [path.join(os.homedir(), ".cache/hyperframes/chrome"), path.join(os.homedir(), ".cache/puppeteer")]) {
    const r = temu(a, 0); if (r) return r;
  }
  return null;
}

function dump() { // berjalan di halaman
  const BUKAN = new Set(["duration", "ease", "immediateRender", "transformOrigin", "stagger", "onUpdate", "onComplete", "onStart",
    "overwrite", "repeat", "yoyo", "delay", "repeatDelay", "paused", "id", "data", "callbackScope", "onReverseComplete",
    "onRepeat", "lazy", "inherit", "runBackwards", "startAt", "keyframes", "parent", "onInterrupt"]);
  const nama = new Map(); let n = 0;
  const kunci = (t) => {
    if (t && t.nodeType === 1) {
      if (t.id) return "#" + t.id;
      if (!nama.has(t)) { const p = []; let e = t; while (e && e.nodeType === 1 && p.length < 6) { const i = e.parentNode ? Array.prototype.indexOf.call(e.parentNode.children, e) : 0; p.unshift(e.tagName.toLowerCase() + ":" + i + (e.id ? "#" + e.id : "")); if (e.id) break; e = e.parentNode; } nama.set(t, p.join(">")); }
      return nama.get(t);
    }
    if (!nama.has(t)) nama.set(t, "obj" + (++n));
    return nama.get(t);
  };
  const out = [];
  const jalan = (tl, off, namaTl) => {
    for (const c of tl.getChildren(false, true, true)) {
      const t0 = off + c.startTime();
      if (typeof c.getChildren === "function") { jalan(c, t0, namaTl); continue; }
      const v = c.vars || {}, props = new Set();
      for (const k of Object.keys(v)) if (!BUKAN.has(k)) props.add(k);
      if (v.startAt) for (const k of Object.keys(v.startAt)) if (!BUKAN.has(k)) props.add(k);
      const ow = v.overwrite === true || v.overwrite === "auto";
      for (const t of c.targets()) out.push({ tl: namaTl, target: kunci(t), props: [...props], t0: +t0.toFixed(4), t1: +(t0 + c.totalDuration()).toFixed(4), overwrite: ow });
    }
  };
  for (const [k, tl] of Object.entries(window.__timelines || {})) jalan(tl, 0, k);
  return { gsap: typeof window.gsap !== "undefined", timelines: Object.keys(window.__timelines || {}), tween: out };
}

(async () => {
  const html = process.argv[2];
  if (!html) { console.error("pakai: node tl_dump.js <index.html>"); process.exit(2); }
  const pp = muatPuppeteer([process.env.PUPPETEER_MODULE, "puppeteer", "puppeteer-core"].filter(Boolean));
  if (!pp) { console.error("PASANG DULU: puppeteer-core (npm i -D puppeteer-core, atau set PUPPETEER_MODULE=<path node_modules/puppeteer-core>; butuh node >= 22)"); process.exit(2); }
  const chrome = cariChrome();
  if (!chrome) { console.error("PASANG DULU: Chrome untuk puppeteer atau set CHROME=<path>"); process.exit(2); }
  const br = await pp.launch({ executablePath: chrome, headless: true, args: ["--no-sandbox", "--allow-file-access-from-files"] });
  try {
    const pg = await br.newPage();
    await pg.setViewport({ width: 1920, height: 1080 });
    // runtime HyperFrames menyediakan window.__timelines; di Chrome polos templat yang hanya menulis
    // window.__timelines["main"] = tl akan melempar TypeError tanpa ini.
    await pg.evaluateOnNewDocument(() => { window.__timelines = window.__timelines || {}; });
    const galat = [];
    pg.on("pageerror", (e) => galat.push(String(e.message || e)));
    await pg.goto("file://" + path.resolve(html), { waitUntil: "networkidle0", timeout: 60000 });
    await pg.waitForFunction(() => window.__timelines && Object.keys(window.__timelines).length > 0, { timeout: 30000 }).catch(() => {});
    const hasil = await pg.evaluate(dump);
    hasil.galat_halaman = galat;
    process.stdout.write(JSON.stringify(hasil) + "\n");
  } finally { await br.close(); }
})().catch((e) => { console.error("GAGAL: " + e.message); process.exit(1); });
