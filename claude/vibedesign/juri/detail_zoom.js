// Lintasan detail (guide/ilustrasi): potret slide 2× lalu potong setiap ilustrasi jadi petak 200 %
// dan empat strip tepi kanvas, supaya mata memeriksa sambungan, bayangan, dan potongan yang tidak
// terlihat di ukuran penuh. Skrip ini TIDAK menilai: ia memaksa melihat. Penilaian ditulis di
// qc/detail/<slide>.md (kerangka dibuat otomatis) dengan jawaban per petak.
//
// Pakai:
//   node claude/vibedesign/juri/detail_zoom.js --proyek projects/<p> [--slide 3]
//   node claude/vibedesign/juri/detail_zoom.js --html slide.html [--w 1080 --h 1350] [--keluar dir]
// --html: halaman yang kanvasnya mulai di (0,0) seukuran --w × --h (mis. hasil ekspor artboard).
// Ilustrasi = setiap <svg> atau [data-ilustrasi] ≥ 80 px yang bukan [data-dekor].
// Keluar 0 bila petak berhasil dibuat (informasi, bukan lulus/gagal); 2 = argumen salah.
const fs = require("fs");
const path = require("path");

const TANYA = [
  "Ada fitur terpotong tanpa niat (wajah, tangan, ujung bentuk, tepi wadah SVG)? (ILS-03)",
  "Semua bayangan searah cahaya di RESEP, dan menempel ke bidang penerimanya? (ILS-01)",
  "Ada garis kontur warna latar di dalam figur? (ILS-02)",
  "Ada patahan, celah, atau garis rambut di sambungan/lipatan? (ILS-04)",
  "Benda yang menyentuh bidang punya bayangan kontak? (ILS-01)",
];

function argv() {
  const out = {};
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) if (a[i].startsWith("--")) out[a[i].slice(2)] = a[i + 1] && !a[i + 1].startsWith("--") ? a[++i] : true;
  if (!out.proyek && !out.html) { console.error("pakai: --proyek <folder> [--slide n]  atau  --html <file> [--w 1080 --h 1350]"); process.exit(2); }
  return out;
}

function petak(box, maks = 540) {
  // potong kotak jadi petak ≤ maks px (CSS) dengan tumpang 24 px agar sambungan di batas petak tetap terlihat
  const out = [];
  const nx = Math.ceil(box.w / maks), ny = Math.ceil(box.h / maks);
  const tw = box.w / nx, th = box.h / ny;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const x = Math.max(box.x, box.x + i * tw - 24), y = Math.max(box.y, box.y + j * th - 24);
    out.push({ x, y, w: Math.min(tw + 48, box.x + box.w - x), h: Math.min(th + 48, box.y + box.h - y) });
  }
  return out;
}

async function jalankan(page, kanvas, nama, keluar) {
  const W = kanvas.w, H = kanvas.h;
  const kotak = await page.evaluate(({ ox, oy, W, H }) => {
    const els = [...document.querySelectorAll("svg, [data-ilustrasi]")].filter((e) => !e.closest("[data-dekor]") && !(e.tagName.toLowerCase() === "svg" && e.parentElement.closest("svg")));
    const bx = [];
    for (const e of els) {
      const r = e.getBoundingClientRect();
      // ambil bagian yang benar-benar tergambar: gabungan kotak anak (SVG kanvas penuh sering kosong)
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const kids = e.tagName.toLowerCase() === "svg" ? [...e.querySelectorAll("path,rect,circle,ellipse,polygon,line,text,use,image")] : [e];
      for (const k of kids) {
        if (k.closest("defs,clipPath,mask")) continue;
        const q = k.getBoundingClientRect();
        if (q.width * q.height < 4) continue;
        x0 = Math.min(x0, q.left); y0 = Math.min(y0, q.top); x1 = Math.max(x1, q.right); y1 = Math.max(y1, q.bottom);
      }
      if (!isFinite(x0)) { x0 = r.left; y0 = r.top; x1 = r.right; y1 = r.bottom; }
      x0 = Math.max(x0 - ox, 0); y0 = Math.max(y0 - oy, 0); x1 = Math.min(x1 - ox, W); y1 = Math.min(y1 - oy, H);
      if (x1 - x0 >= 80 && y1 - y0 >= 80) bx.push({ x: x0, y: y0, w: x1 - x0, h: y1 - y0, label: (e.getAttribute("aria-label") || e.getAttribute("data-ilustrasi") || e.tagName).slice(0, 80) });
    }
    return bx;
  }, { ox: kanvas.x, oy: kanvas.y, W, H });

  fs.mkdirSync(keluar, { recursive: true });
  const baris = [`# Lintasan detail · ${nama}`, "", "Isi setiap jawaban: `tidak ada` atau temuan + perbaikannya. Slide belum boleh dikirim selama ada temuan terbuka.", ""];
  let n = 0;
  const simpan = async (clip, judul) => {
    n++;
    const f = path.join(keluar, `${nama}-${String(n).padStart(2, "0")}.png`);
    await page.screenshot({ path: f, clip: { x: kanvas.x + clip.x, y: kanvas.y + clip.y, width: clip.w, height: clip.h } });
    baris.push(`## ${String(n).padStart(2, "0")} · ${judul}`, `![](${path.basename(f)})`, ...TANYA.map((t) => `- ${t} → `), "");
  };
  for (const b of kotak) for (const t of petak(b)) await simpan(t, `${b.label} (${Math.round(t.x)},${Math.round(t.y)} ${Math.round(t.w)}×${Math.round(t.h)})`);
  const s = 90;
  for (const [judul, c] of [["tepi atas", { x: 0, y: 0, w: W, h: s }], ["tepi bawah", { x: 0, y: H - s, w: W, h: s }], ["tepi kiri", { x: 0, y: 0, w: s, h: H }], ["tepi kanan", { x: W - s, y: 0, w: s, h: H }]]) await simpan(c, judul);
  const md = path.join(keluar, `${nama}.md`);
  if (!fs.existsSync(md)) fs.writeFileSync(md, baris.join("\n"));
  console.log(`${nama}: ${n} petak → ${keluar}${fs.existsSync(md) ? "" : ""}`);
}

(async () => {
  const a = argv();
  const scale = 2;
  if (a.html) {
    const { chromium } = require(path.join(__dirname, "..", "engine", "node_modules", "playwright"));
    const exe = process.env.CHROME_PATH || (fs.existsSync("/usr/bin/google-chrome") ? "/usr/bin/google-chrome" : undefined);
    const b = await chromium.launch({ headless: true, executablePath: exe }).catch(() => chromium.launch({ headless: true }));
    const W = +(a.w || 1080), H = +(a.h || 1350);
    const page = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: scale });
    await page.goto("file://" + path.resolve(a.html), { waitUntil: "load" });
    await page.evaluate(async () => { await document.fonts.ready; });
    await page.waitForTimeout(400);
    const keluar = path.resolve(a.keluar || path.join(path.dirname(path.resolve(a.html)), "qc", "detail"));
    await jalankan(page, { x: 0, y: 0, w: W, h: H }, path.basename(a.html).replace(/\.[^.]+$/, ""), keluar);
    await b.close();
    return;
  }
  const { slideNums, build, browser, openPage } = require(path.join(__dirname, "..", "engine", "scripts", "lib"));
  const proyek = path.resolve(a.proyek);
  const nums = a.slide ? [+a.slide] : slideNums(proyek);
  const b = await browser();
  for (const n of nums) {
    const file = build(proyek, [n], `/tmp/vd-detail-${path.basename(proyek)}-${n}.html`);
    const { page } = await openPage(b, file, scale);
    const r = await page.locator(`#slide-${n}`).boundingBox();
    await jalankan(page, { x: r.x, y: r.y, w: r.width, h: r.height }, `slide-${String(n).padStart(2, "0")}`, path.join(proyek, "qc", "detail"));
    await page.close();
  }
  await b.close();
})();
