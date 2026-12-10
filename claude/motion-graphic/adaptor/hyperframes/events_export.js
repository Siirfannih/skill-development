/* events_export.js — ekspor events.json (format spec/schema/events.schema.json, E §6.2) dari komposisi HyperFrames.
 *
 * Dua cara pakai:
 *   1) Di browser (halaman memuat skrip ini sesudah kamera.js):
 *        const ev = MGEvents.kumpulkan({ fps: 24 });            // objek events.json
 *   2) CLI (Node + puppeteer-core; Chrome dari cache HyperFrames/puppeteer atau env CHROME):
 *        node adaptor/hyperframes/events_export.js <proyek>/index.html --fps 24 [--out events.json]
 *      Alat tidak ada -> keluar 2 dengan perintah pasang. Halaman dimuat sampai DOMContentLoaded lalu menunggu
 *      window.__timelines terisi; TIDAK menunggu networkidle0, karena video/audio lokal ratusan MB membuat jaringan tidak
 *      pernah diam (R14: habis waktu 60 dtk). Sesudah timeline terdaftar, event `load` ditunggu paling lama
 *      MG_EVENTS_TUNGGU_MUAT_DTK (bawaan 5) dtk tanpa gagal. Batas: MG_EVENTS_TIMEOUT_DTK (bawaan 60) untuk parse halaman
 *      dan 30 dtk untuk timeline.
 *
 * Sumber event (semuanya dari timeline, tidak ada waktu yang ditulis tangan di sini):
 *   - rig kamera (window.__mgKamera, dari kamera.js): kelas dari spec/kamera-preset.json, t potong / v_max dihitung jalur;
 *   - tween GSAP di semua window.__timelines yang target-nya ber-atribut data-mg-kelas (mis. "teks.blok_muncul",
 *     "transisi.flash_negatif", "objek.pop"): t = awal tween dalam waktu KOMPOSISI (waktu lokal timeline terluar yang
 *     terdaftar di window.__timelines; bukan waktu globalTimeline GSAP, yang bergeser sebesar waktu muat halaman),
 *     v_max dari kurva ease tween itu;
 *   - tween berdurasi 0 (tl.set, .to(..., {duration: 0})) TIDAK menjadi event: set hanya mengatur keadaan (visibilitas,
 *     posisi awal), bukan gerak yang berbunyi. Kontrak: satu elemen data-mg-kelas = satu tween berdurasi > 0 = satu event.
 *     Elemen ber-kelas yang hanya punya set: pakai data-start (jalur clip di bawah) atau catatan_ekspor menyebutnya;
 *   - clip [data-mg-kelas] tanpa tween berdurasi > 0: t = data-start.
 *   - gerak DI DALAM klip pra-render (<video> yang animasinya sudah ada di MP4) TIDAK terlihat di sini: jalankan sesudahnya
 *     adaptor/hyperframes/events_klip.py (onset gerak dari beda frame klip sumber -> event "klip-NNN"). R14: kartu di
 *     produksi/workflow/dinding.mp4 nol event, nol cue. Meteran scripts/gerbang/gerak_sfx.py membandingkan gerak render
 *     dengan cue.
 * Tiap event tween membawa `props` (properti yang dianimasikan) sebagai indera jenis gerak (tulis vs pop).
 * Segmen: elemen [data-mg-segmen="talking_head|footage|motion_graphic"] dengan data-start/data-duration.
 * Struktur (busur BGM, meteran G10): elemen [data-mg-babak] = awal babak baru (data-start, babak pertama di 0 tidak dihitung
 *   sebagai batas); elemen [data-mg-engsel] = engsel cerita (data-start). CLI --struktur <json {babak_batas, engsel}>
 *   menimpa (mis. dari peta beat). Tidak ada keduanya -> `struktur` tidak ditulis dan dicatat di catatan_ekspor.
 * wajib_bunyi: dari kelas_event spec/sfx-kelas.json (paket I1, dibundel ke window.MGSpec.kelasEvent): berbunyi && segmen
 *   event termasuk segmen_wajib. Tabel tidak ada -> semua kelas kecuali kamera.drift dianggap wajib, dicatat di `catatan`.
 */
(function (root) {
  "use strict";
  if (typeof window === "undefined") return; // jalur CLI di bawah

  function angka(v, d) { var n = parseFloat(v); return isFinite(n) ? n : d; }

  // Waktu komposisi sebuah tween = waktunya di timeline TERLUAR yang terdaftar di window.__timelines (root komposisi).
  // Jangan menjumlah sampai globalTimeline GSAP: timeline root dibuat saat skrip halaman jalan, jadi startTime-nya di
  // globalTimeline = waktu muat halaman (R14: +0,167 dtk = +4 f), dan runtime/render menyeek waktu LOKAL root.
  // Tanpa leluhur terdaftar (tidak terjadi lewat kumpulkan()) jatuh ke waktu global seperti sebelumnya.
  function waktuKomposisi(anim, terdaftar) {
    var t = anim.startTime(), p = anim.parent, hasil = null;
    while (p) {
      if (terdaftar.indexOf(p) >= 0) hasil = t;   // t di sini = waktu lokal p
      if (!p.parent) break;
      t = p.startTime() + t / (p.timeScale() || 1); p = p.parent;
    }
    return hasil !== null ? hasil : t;
  }

  function pVmaxEase(ease) {
    var f = typeof ease === "function" ? ease : window.gsap.parseEase(ease || "power1.out");
    var best = -1, pb = 0, prev = f(0);
    for (var i = 1; i <= 200; i++) { var v = f(i / 200), d = Math.abs(v - prev); if (d > best + 1e-12) { best = d; pb = (i - 0.5) / 200; } prev = v; }
    return pb;
  }

  // properti yang dianimasikan tween (mis. ["clipPath","scale","rotation"]): turunkan_cue.py --periksa memakainya sebagai
  // indera "bunyi mengikuti jenis gerak" (teks.tulis yang di-scale = pop, bukan menulis). Bukan penolak.
  var BUKAN_PROPS = ["duration", "ease", "delay", "immediateRender", "onComplete", "onStart", "onUpdate", "overwrite", "stagger", "parent", "defaults",
    "id", "paused", "repeat", "yoyo", "repeatDelay", "startAt", "runBackwards", "data", "callbackScope", "lazy", "inherit"];
  function propsTween(tw) {
    var v = tw.vars || {}, out = [];
    [v, v.startAt || {}].forEach(function (o) {
      Object.keys(o).forEach(function (k) { if (BUKAN_PROPS.indexOf(k) < 0 && out.indexOf(k) < 0) out.push(k); });
    });
    return out.length ? out.sort() : undefined;
  }

  function tabelKelas() {
    var S = window.MGSpec || {}, K = S.kelasEvent, idx = {};
    if (!K) return null;
    Object.keys(K).forEach(function (nama) {
      idx[nama] = K[nama];
      (K[nama].alias || []).forEach(function (a) { idx[a] = K[nama]; });
    });
    return idx;
  }

  function strukturDari() {
    var bb = [], en = [];
    document.querySelectorAll("[data-mg-babak]").forEach(function (el) { var t = angka(el.getAttribute("data-start"), NaN); if (t > 1e-6) bb.push(t); });
    document.querySelectorAll("[data-mg-engsel]").forEach(function (el) { var t = angka(el.getAttribute("data-start"), NaN); if (t >= 0) en.push(t); });
    var urut = function (a) { return a.sort(function (x, y) { return x - y; }).filter(function (v, i) { return i === 0 || v !== a[i - 1]; }); };
    return (bb.length || en.length) ? { babak_batas: urut(bb), engsel: urut(en), sumber: "markup [data-mg-babak]/[data-mg-engsel]" } : null;
  }

  function segmenDari(durasi) {
    var out = [];
    document.querySelectorAll("[data-mg-segmen]").forEach(function (el) {
      var t0 = angka(el.getAttribute("data-start"), 0), d = angka(el.getAttribute("data-duration"), durasi - t0);
      out.push({ t0: t0, t1: t0 + d, jenis: el.getAttribute("data-mg-segmen"), catatan: "#" + (el.id || el.tagName.toLowerCase()) });
    });
    out.sort(function (a, b) { return a.t0 - b.t0; });
    return out;
  }

  function kumpulkan(opsi) {
    opsi = opsi || {};
    var fps = opsi.fps; if (!(fps > 0)) throw new Error("events_export: fps wajib (baca dari render/komposisi, jangan ditebak)");
    var rootEl = document.querySelector("[data-composition-id]");
    var durasi = opsi.durasi || angka(rootEl && rootEl.getAttribute("data-duration"), 0);
    var catatan = [], ev = [];
    var segmen = segmenDari(durasi);
    if (!segmen.length) {
      segmen = [{ t0: 0, t1: durasi, jenis: opsi.segmenBawaan || "motion_graphic", catatan: "BAWAAN: tidak ada [data-mg-segmen] di komposisi" }];
      catatan.push("segmen tidak ditandai; seluruh durasi dianggap " + segmen[0].jenis);
    }
    // 1) rig kamera
    (window.__mgKamera || []).forEach(function (rig) {
      rig.jalur.events(fps).forEach(function (e) {
        ev.push({ frame: e.frame, t: e.frame / fps, kelas: e.kelas, lapis: e.lapis, v_max_frame: e.v_max_frame,
          durasi_gerak: e.durasi_gerak, skala: e.skala, sumber: "#" + rig.id + " " + e.sumber,
          _di_luar_preset: e.di_luar_preset.length ? e.di_luar_preset : undefined });
      });
    });
    // 2) tween GSAP pada elemen ber-data-mg-kelas
    var dilihat = new Set(), tweenDilihat = new Set(), hanyaSet = new Map();
    var tls = window.__timelines || {};
    var terdaftar = Object.keys(tls).map(function (k) { return tls[k]; });
    Object.keys(tls).forEach(function (nama) {
      tls[nama].getChildren(true, true, false).forEach(function (tw, i) {
        if (tweenDilihat.has(tw)) return;   // timeline terdaftar yang bersarang di root: tween yang sama jangan dihitung dua kali
        tweenDilihat.add(tw);
        (tw.targets() || []).forEach(function (el) {
          if (!el || !el.getAttribute || !el.getAttribute("data-mg-kelas")) return;
          var kelas = el.getAttribute("data-mg-kelas"), t = waktuKomposisi(tw, terdaftar), d = tw.duration();
          if (!(d > 0)) { if (!hanyaSet.has(el)) hanyaSet.set(el, nama + ":tween#" + i); return; }  // tl.set: bukan event
          var tv = t + d * (d > 0 ? pVmaxEase(tw.vars.ease) : 0);
          dilihat.add(el);
          ev.push({ frame: Math.round(t * fps), t: Math.round(t * fps) / fps, kelas: kelas, lapis: kelas.split(".")[0],
            v_max_frame: Math.round(tv * fps), durasi_gerak: +d.toFixed(4), ease: String(tw.vars.ease || "power1.out"),
            teks: el.getAttribute("data-mg-teks") || (el.textContent || "").trim().slice(0, 80) || undefined,
            kata_kunci: el.hasAttribute("data-mg-kata-kunci") || undefined,
            props: propsTween(tw),
            sumber: nama + ":tween#" + i + " #" + (el.id || el.className) });
        });
      });
    });
    // 3) clip ber-data-mg-kelas tanpa tween berdurasi > 0
    document.querySelectorAll("[data-mg-kelas][data-start]").forEach(function (el) {
      hanyaSet.delete(el);
      if (dilihat.has(el)) return;
      var t = angka(el.getAttribute("data-start"), 0), kelas = el.getAttribute("data-mg-kelas");
      ev.push({ frame: Math.round(t * fps), t: Math.round(t * fps) / fps, kelas: kelas, lapis: kelas.split(".")[0],
        teks: (el.textContent || "").trim().slice(0, 80) || undefined, sumber: "clip #" + (el.id || el.tagName.toLowerCase()) });
    });
    hanyaSet.forEach(function (sumber, el) {
      if (dilihat.has(el)) return;
      catatan.push("#" + (el.id || el.className || el.tagName) + " (" + el.getAttribute("data-mg-kelas") + "): hanya tween durasi 0 (" +
        sumber + ", mis. tl.set) dan tanpa data-start -> tidak ada event; beri satu tween berdurasi > 0 atau data-start");
    });
    // wajib_bunyi menurut tabel I1 dan segmen
    var tab = tabelKelas();
    if (!tab) catatan.push("spec/sfx-kelas.json tidak dibundel: wajib_bunyi = semua kelas kecuali kamera.drift");
    ev.sort(function (a, b) { return a.t - b.t || a.kelas.localeCompare(b.kelas); });
    ev.forEach(function (e, i) {
      e.id = "ev-" + String(i + 1).padStart(3, "0");
      var seg = segmen.filter(function (s) { return e.t >= s.t0 - 1e-6 && e.t < s.t1; })[0] || segmen[segmen.length - 1];
      if (tab) {
        var k = tab[e.kelas];
        if (!k) { e.wajib_bunyi = true; e._catatan = "kelas tidak ada di spec/sfx-kelas.json: dianggap wajib"; }
        else e.wajib_bunyi = !!k.berbunyi && (k.segmen_wajib || []).indexOf(seg.jenis) >= 0;
      } else e.wajib_bunyi = e.kelas !== "kamera.drift";
      Object.keys(e).forEach(function (q) { if (e[q] === undefined) delete e[q]; });
    });
    var out = { fps: fps, durasi: durasi, sumber_ekspor: "adaptor/hyperframes/events_export.js", segmen: segmen, events: ev,
      catatan_ekspor: catatan };
    var st = opsi.struktur || strukturDari();
    if (st) out.struktur = st;
    else catatan.push("struktur tidak ditandai ([data-mg-babak]/[data-mg-engsel] atau --struktur): meteran G10 akan minta struktur");
    return out;
  }

  root.MGEvents = { kumpulkan: kumpulkan, unduh: function (o) { return JSON.stringify(kumpulkan(o), null, 1); } };
})(typeof self !== "undefined" ? self : this);

/* ---------------- CLI (Node) ---------------- */
if (typeof window === "undefined" && typeof require === "function" && require.main === module) {
  // Muat puppeteer(-core). Bila modulnya ADA tetapi gagal dimuat karena node terlalu tua (puppeteer-core 24 butuh node >= 22.12;
  // node 18 di PATH ssh server render), pesannya menyebut versi node yang dibutuhkan dan yang sedang jalan, bukan
  // "PASANG DULU: puppeteer-core" (temuan B2 F005 putaran 2). Keluar 2 = PASANG DULU.
  var muatPuppeteer = function (calon) {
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
  };

  (async function () {
    var fs = require("fs"), path = require("path"), os = require("os");
    var a = process.argv.slice(2), html = a.find(function (x) { return !x.startsWith("--") && /\.html?$/.test(x); });
    function arg(n) { var i = a.indexOf(n); return i >= 0 ? a[i + 1] : undefined; }
    if (!html || !(+arg("--fps") > 0)) {
      console.error("pakai: node events_export.js <index.html> --fps <fps render> [--out events.json] [--segmen-bawaan talking_head] [--struktur struktur.json]");
      process.exit(2);
    }
    var pp = muatPuppeteer([process.env.PUPPETEER_MODULE, "puppeteer", "puppeteer-core"].filter(Boolean));
    if (!pp) {
      console.error("PASANG DULU: npm i -D puppeteer-core   (atau set PUPPETEER_MODULE=<path node_modules/puppeteer-core>)");
      process.exit(2);
    }
    var chrome = process.env.CHROME;
    if (!chrome) {
      var akar = [path.join(os.homedir(), ".cache/hyperframes/chrome"), path.join(os.homedir(), ".cache/puppeteer")];
      var temu = function (d, dalam) {
        if (dalam > 6 || !fs.existsSync(d)) return null;
        for (var n of fs.readdirSync(d)) {
          var p = path.join(d, n), s = fs.statSync(p);
          if (s.isFile() && /^(chrome|chrome-headless-shell)$/.test(n) && (s.mode & 0o111)) return p;
          if (s.isDirectory()) { var r = temu(p, dalam + 1); if (r) return r; }
        }
        return null;
      };
      for (var k = 0; k < akar.length && !chrome; k++) chrome = temu(akar[k], 0);
    }
    if (!chrome) { console.error("PASANG DULU: Chrome untuk puppeteer (npx @puppeteer/browsers install chrome-headless-shell) atau set CHROME=<path>"); process.exit(2); }
    var br = await pp.launch({ executablePath: chrome, headless: true, args: ["--no-sandbox", "--allow-file-access-from-files"] });
    try {
      var pg = await br.newPage();
      // ukuran viewport = ukuran comp (data-width/data-height pertama di index.html; bawaan 1920x1080), bukan 16:9 tetap
      var src = fs.readFileSync(html, "utf8");
      var lw = /data-width="(\d+)"/.exec(src), lh = /data-height="(\d+)"/.exec(src);
      await pg.setViewport({ width: lw ? +lw[1] : 1920, height: lh ? +lh[1] : 1080 });
      // runtime HyperFrames menyediakan window.__timelines; di Chrome polos templat yang hanya menulis
      // window.__timelines["main"] = tl melempar TypeError tanpa ini (sama dengan lint/tl_dump.js).
      await pg.evaluateOnNewDocument(function () { window.__timelines = window.__timelines || {}; });
      var batasNav = Math.max(1, +(process.env.MG_EVENTS_TIMEOUT_DTK || 60));
      var batasMuat = Math.max(0, +(process.env.MG_EVENTS_TUNGGU_MUAT_DTK || 5));
      try {
        await pg.goto("file://" + path.resolve(html), { waitUntil: "domcontentloaded", timeout: batasNav * 1000 });
      } catch (e) {
        throw new Error(html + ": halaman tidak selesai di-parse (DOMContentLoaded) dalam " + batasNav + " dtk (" +
          String(e.message || e).split("\n")[0] + "). Periksa skrip sinkron yang macet; naikkan MG_EVENTS_TIMEOUT_DTK bila memang lambat.");
      }
      try {
        await pg.waitForFunction(function () { return window.__timelines && Object.keys(window.__timelines).length > 0; }, { timeout: 30000 });
      } catch (e) {
        throw new Error(html + ": window.__timelines masih kosong 30 dtk sesudah DOMContentLoaded. Komposisi harus mendaftarkan " +
          "timeline root: window.__timelines[\"<id komposisi>\"] = tl (cek galat skrip di konsol, mis. GSAP gagal dimuat).");
      }
      // skrip yang mendaftar sesudah DOMContentLoaded (font siap, onload) diberi waktu sampai `load`; media yang terus dimuat
      // tidak ditunggu lebih dari batasMuat dtk dan bukan galat.
      await pg.waitForFunction(function () { return document.readyState === "complete"; }, { timeout: batasMuat * 1000 + 1 })
        .catch(function () { console.error("catatan: event load belum datang setelah " + batasMuat + " dtk (media masih dimuat); ekspor memakai timeline yang sudah terdaftar"); });
      var ada = await pg.evaluate(function () { return !!window.MGEvents; });
      if (!ada) await pg.addScriptTag({ path: __filename });
      var st = arg("--struktur") ? Object.assign({ sumber: arg("--struktur") }, JSON.parse(fs.readFileSync(arg("--struktur"), "utf8"))) : null;
      var out = await pg.evaluate(function (fps, sb, st) { return window.MGEvents.kumpulkan({ fps: fps, segmenBawaan: sb, struktur: st }); }, +arg("--fps"), arg("--segmen-bawaan"), st);
      var js = JSON.stringify(out, null, 1);
      if (arg("--out")) fs.writeFileSync(arg("--out"), js + "\n"); else process.stdout.write(js + "\n");
      console.error("events: " + out.events.length + " · segmen: " + out.segmen.length + (out.catatan_ekspor.length ? " · catatan: " + out.catatan_ekspor.join("; ") : ""));
    } finally { await br.close(); }
  })().catch(function (e) { console.error("GAGAL: " + e.message); process.exit(1); });
}
