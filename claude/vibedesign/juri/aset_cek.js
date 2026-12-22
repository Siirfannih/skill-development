// Cek sumber dan izin di assets/manifest.json terhadap gambar yang benar-benar dipakai.
// node juri/aset_cek.js --proyek projects/<p>
const fs = require("fs");
const path = require("path");
const { pathToFileURL, fileURLToPath } = require("url");
const { createHash } = require("crypto");
const { E, openProject, report } = require("./lib");

const redact = (s) => String(s).replace(/data:[^\s]*/ig, "[data URI]");
const digest = (bytes) => createHash("sha256").update(bytes).digest("hex");

function identify(raw, root) {
  if (!raw) return null;
  if (/^data:/i.test(raw)) {
    const m = /^data:image\/(jpeg|png|webp);base64,([A-Za-z0-9+/]+=*)$/i.exec(raw);
    if (!m) return null;
    const hash = digest(Buffer.from(m[2], "base64"));
    return { path: `assets/${hash}.${m[1].toLowerCase()}`, hash, embedded: true };
  }
  const url = new URL(raw, pathToFileURL(root + path.sep));
  if (url.protocol !== "file:") return { path: url.href };
  const file = fileURLToPath(url);
  const relative = path.relative(root, file).split(path.sep).join("/");
  const m = /^assets\/([a-f0-9]{64})\.(jpeg|png|webp)$/.exec(relative);
  return { path: relative, hash: m?.[1], file };
}

function checkImage(img, root, known) {
  const display = { slide: img.slide, path: "[tidak valid]" };
  try {
    const src = identify(img.path, root);
    if (!src) return display;
    display.path = src.path;
    if (src.embedded) display.embedded = true;
    if (!img.loaded || !known.has(src.path)) return display;
    if (img.slot && !src.hash) return display;
    if (img.claim !== null && img.claim !== src.hash) return display;
    if (src.hash && src.file) {
      const file = fs.lstatSync(src.file);
      if (!file.isFile() || file.size > 24 * 1024 * 1024 ||
          fs.lstatSync(path.dirname(src.file)).isSymbolicLink() ||
          digest(fs.readFileSync(src.file)) !== src.hash) return display;
    }
    display.verified = true;
  } catch {
    // Berkas hilang atau URL tidak dapat diurai.
  }
  return display;
}

(async () => {
  const a = E.args();
  const mf = path.join(a.proyek, "assets", "manifest.json");
  if (!fs.existsSync(mf)) { console.log("GAGAL · assets/manifest.json tidak ada"); process.exit(1); }
  const M = JSON.parse(fs.readFileSync(mf, "utf8"));
  const known = {
    karakter: new Set((M.karakter || []).map((x) => x.id)),
    gambar: new Set((M.gambar || []).map((x) => identify(x.path, a.proyek)?.path).filter(Boolean)),
    font: new Set((M.font || []).map((x) => x.keluarga)),
  };
  const kurangIzin = [...(M.karakter || []), ...(M.gambar || []), ...(M.font || [])]
    .filter((x) => !x.sumber || !x.izin).map((x) => redact(x.id || x.path || x.keluarga));
  const { b, page, errors } = await openProject(a.proyek);
  const found = await page.evaluate(async () => {
    const cast = [...document.querySelectorAll("[data-cast]")].map((e) => ({ id: e.dataset.cast, slide: e.closest(".slide").id }));
    const imgs = [...document.querySelectorAll(".slide img")].map((e) => ({
      path: e.currentSrc || e.src, slide: e.closest(".slide").id,
      slot: e.hasAttribute("data-asset-slot"), claim: e.getAttribute("data-asset-sha256"),
      loaded: e.complete && e.naturalWidth > 0 && e.naturalHeight > 0,
    }));
    const bg = [];
    document.querySelectorAll(".slide, .slide *").forEach((e) => {
      for (const pseudo of [null, "::before", "::after"]) {
        const v = getComputedStyle(e, pseudo).backgroundImage;
        for (const m of v.matchAll(/url\("?([^")]+)"?\)/g)) if (!m[1].startsWith("data:")) {
          bg.push({ path: m[1], slide: (e.closest(".slide") || e).id, claim: null });
        }
      }
    });
    await Promise.all(bg.map(async item => {
      const probe = new Image();
      probe.src = item.path;
      item.loaded = await probe.decode().then(() => true, () => false);
    }));
    const fonts = [...document.fonts].filter((f) => f.status === "loaded").map((f) => f.family.replace(/"/g, ""));
    return { cast, imgs: [...imgs, ...bg], fonts: [...new Set(fonts)] };
  });
  await b.close();
  const images = found.imgs.map(img => checkImage(img, a.proyek, known.gambar));
  const tak = [];
  for (const c of found.cast) if (!known.karakter.has(c.id)) tak.push(`karakter "${c.id}" (${c.slide})`);
  for (const g of images) if (!g.verified) tak.push(`gambar ${g.path} (${g.slide})`);
  for (const f of found.fonts) if (!known.font.has(f)) tak.push(`font "${f}"`);
  const ok = !tak.length && !kurangIzin.length;
  console.log(`karakter ${found.cast.length} · gambar ${images.length} · font ${found.fonts.length}`);
  for (const x of tak) console.log("   tidak tercatat atau rusak  " + redact(x));
  for (const x of kurangIzin) console.log("   tanpa sumber/izin  " + x);
  report(a.proyek, "aset_cek", { ditemukan: { karakter: [...new Set(found.cast.map((c) => c.id))], gambar: images, font: found.fonts }, tidakTercatat: tak, tanpaIzin: kurangIzin, errorsHalaman: errors.map(redact) }, ok);
})();
