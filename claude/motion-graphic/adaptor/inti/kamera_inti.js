/* kamera_inti.js — matematika kamera 3D ala After Effects, netral engine. Tanpa DOM, tanpa GSAP, tanpa React.
 *
 * Dipakai oleh:
 *   adaptor/hyperframes/kamera.js   (browser, <script>: window.MGKameraInti)
 *   adaptor/remotion/Kamera.tsx     (import/require)
 *   scripts/tests (node)            (require)
 * Data: spec/kamera-preset.json (preset + blok `rig`) dan spec/kurva.json (di browser lewat adaptor/inti/spec.gen.js).
 *
 * Model = kamera dua simpul After Effects (Two-Node Camera), koordinat dunia AE berpusat di tengah komposisi:
 *   x ke kanan, y ke bawah, z MENJAUH dari penonton (px). Lapis pada z = 0 tampil 100 % di kamera bawaan.
 *   - Point of Interest (POI) = (x*W, y*H, z). Kamera selalu menghadap POI (auto-orient, prinsip senter).
 *   - jarak kamera ke POI = jarak_dasar / zoom, dengan jarak_dasar = zoom_px lensa awal (posisi kamera bawaan AE).
 *     zoom = DOLLY (kamera maju menuju POI); diinterpolasi di ruang log.
 *   - rotY / rotX = ORBIT kamera mengitari POI (rotY + = kamera ke kanan, rotX + = kamera naik); roll = putar bidang.
 *   - x / y / z = TRUCK / PEDESTAL / maju-mundur rig (kamera dan POI bergeser bersama).
 *   - pan / tilt = kamera tetap, arah pandang (POI efektif) berputar (pan + = melihat ke kanan, tilt + = ke atas).
 *   - lensa (mm) + film_mm (horizontal) -> sudut pandang AoV = 2*atan(film/2/lensa) -> zoom_px = (W/2)/tan(AoV/2)
 *     = CSS perspective. Ganti lensa saat kamera diam = zoom optik (rack zoom); diinterpolasi di ruang log.
 *   - fokus (px, jarak dari kamera), bukaan (px, "Aperture" AE), blur (%, "Blur Level" AE) -> depth of field:
 *     blur layar lapis = blur/100 * bukaan * |D - fokus| / D, D = kedalaman lapis di ruang kamera, dibatasi blur_maks_px.
 * Keadaan kamera = fungsi murni waktu (dtk): keadaan(t). Tidak ada state antar-frame (aman untuk seek acak HyperFrames
 * dan render paralel Remotion).
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.MGKameraInti = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  var SALURAN = ["x", "y", "z", "zoom", "rotX", "rotY", "roll", "pan", "tilt", "lensa", "fokus", "bukaan", "blur"];
  // cara kunci preset diterapkan ke keadaan saat gerak mulai
  var TAMBAH = { x: 1, y: 1, z: 1, rotX: 1, rotY: 1, roll: 1, pan: 1, tilt: 1 }; // ditambahkan
  var KALI = { zoom: 1 };                                                          // dikalikan
  var MUTLAK = { lensa: 1, fokus: 1, bukaan: 1, blur: 1 };                         // nilai mutlak
  var LOG = { zoom: 1, lensa: 1 };                                                 // interpolasi ruang log
  var NOL = { x: 0, y: 0, z: 0, zoom: 1, rotX: 0, rotY: 0, roll: 0, pan: 0, tilt: 0, lensa: null, fokus: null, bukaan: 0, blur: 100 };
  var EPS = 1e-6;
  var RIG_BAWAAN = { film_mm: 36, lensa_mm_bawaan: 50, dof: { blur_maks_px: 20, blur_min_px: 0.15 }, dekat_min: 0.05 };

  /* ---------- kurva ---------- */
  // Bezier kubik gaya CSS (algoritma bezier-easing: Newton + bagi dua), sama dengan toolkit/gerak/curves.js.
  function bezier(x1, y1, x2, y2) {
    if (x1 === y1 && x2 === y2) return function (x) { return x; };
    var N = 11, STEP = 1 / (N - 1), tbl = [];
    function A(a1, a2) { return 1 - 3 * a2 + 3 * a1; }
    function B(a1, a2) { return 3 * a2 - 6 * a1; }
    function C(a1) { return 3 * a1; }
    function calc(t, a1, a2) { return ((A(a1, a2) * t + B(a1, a2)) * t + C(a1)) * t; }
    function slope(t, a1, a2) { return 3 * A(a1, a2) * t * t + 2 * B(a1, a2) * t + C(a1); }
    for (var i = 0; i < N; i++) tbl[i] = calc(i * STEP, x1, x2);
    function tFor(x) {
      var start = 0, k = 1;
      for (; k !== N - 1 && tbl[k] <= x; k++) start += STEP;
      k--;
      var t = start + ((x - tbl[k]) / (tbl[k + 1] - tbl[k])) * STEP;
      var s = slope(t, x1, x2);
      if (s >= 0.001) {
        for (var n = 0; n < 4; n++) { var cs = slope(t, x1, x2); if (cs === 0) return t; t -= (calc(t, x1, x2) - x) / cs; }
        return t;
      }
      if (s === 0) return t;
      var lo = start, hi = start + STEP, cx, ct, m = 0;
      do { ct = lo + (hi - lo) / 2; cx = calc(ct, x1, x2) - x; if (cx > 0) hi = ct; else lo = ct; } while (Math.abs(cx) > 1e-7 && ++m < 10);
      return ct;
    }
    return function (x) { return x <= 0 ? 0 : x >= 1 ? 1 : calc(tFor(x), y1, y2); };
  }

  // Pegas: osilator teredam, respons = periode tak teredam (dtk), redaman = rasio zeta. Murni fungsi waktu.
  function pegasWaktu(respons, redaman) {
    var w0 = (2 * Math.PI) / respons, z = redaman;
    if (z < 1) {
      var wd = w0 * Math.sqrt(1 - z * z);
      return function (t) { return 1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + ((z * w0) / wd) * Math.sin(wd * t)); };
    }
    if (Math.abs(z - 1) < 1e-9) return function (t) { return 1 - Math.exp(-w0 * t) * (1 + w0 * t); };
    var r1 = -w0 * (z - Math.sqrt(z * z - 1)), r2 = -w0 * (z + Math.sqrt(z * z - 1));
    return function (t) { return 1 - (r2 * Math.exp(r1 * t) - r1 * Math.exp(r2 * t)) / (r2 - r1); };
  }

  /** Fungsi ease p (0..1) -> nilai. Pegas butuh durasi segmen (dtk); nilainya dipaskan ke 1 di p = 1. */
  function buatEase(nama, kurvaSpec, durasi) {
    var k = kurvaSpec && kurvaSpec.kurva && kurvaSpec.kurva[nama || "linear"];
    if (!k) throw new Error("kurva tidak dikenal: " + nama + " (lihat spec/kurva.json)");
    if (k.jenis === "linear") return function (p) { return p; };
    if (k.jenis === "bezier") return bezier(k.titik[0], k.titik[1], k.titik[2], k.titik[3]);
    if (k.jenis === "pegas") {
      var f = pegasWaktu(k.respons, k.redaman), d = Math.max(durasi || 0, EPS);
      return function (p) { return p <= 0 ? 0 : p >= 1 ? 1 : f(p * d); };
    }
    throw new Error("jenis kurva tidak dikenal: " + k.jenis);
  }

  /** p (0..1) saat kecepatan ease maksimum, dicari numerik (dipakai untuk v_max event). */
  function pVmax(ease, n) {
    n = n || 400; var best = -1, pb = 0, prev = ease(0);
    for (var i = 1; i <= n; i++) { var v = ease(i / n), d = Math.abs(v - prev); if (d > best + 1e-12) { best = d; pb = (i - 0.5) / n; } prev = v; }
    return pb;
  }

  /* ---------- nilai preset ---------- */
  function nilai(v, param) {
    if (typeof v === "number") return v;
    var m = /^(-?)\$([a-z_]+)(?:\*([0-9.]+))?$/.exec(String(v));
    if (!m) throw new Error("nilai kunci tidak sah: " + v);
    if (!(m[2] in param) || param[m[2]] === null || param[m[2]] === undefined) throw new Error("parameter '" + m[2] + "' wajib diberi");
    return (m[1] ? -1 : 1) * param[m[2]] * (m[3] ? parseFloat(m[3]) : 1);
  }

  function salin(s) { var o = {}; for (var i = 0; i < SALURAN.length; i++) o[SALURAN[i]] = s[SALURAN[i]]; return o; }

  /* ---------- jalur kamera ---------- */
  /**
   * Jalur = satu trek kunci per saluran (seperti properti berkeyframe di AE): trek[ch] = [{t, v, ease, lompat}] naik
   * menurut t. Gerak yang menyentuh saluran berbeda boleh tumpang tindih (orbit + rack focus); dua gerak pada saluran
   * yang sama di waktu yang sama = tabrakan (galat).
   */
  function Jalur(spec, kurvaSpec, awal, opsi) {
    this.spec = spec; this.kurvaSpec = kurvaSpec;
    this.rig = rigDari(spec);
    this.W = (opsi && opsi.lebar) || 1920; // lebar komposisi (px): jarak_dasar dan fokus bawaan bergantung padanya
    // tinggi komposisi (px): normalisasi drift vertikal. Tanpa opsi.tinggi = 16:9 (perilaku lama); adaptor meneruskan
    // tinggi comp sebenarnya (9:16, 4:5) supaya amplitudo drift dalam px sama di semua rasio (F013 audit agy 10 Des).
    this.H = (opsi && opsi.tinggi) || Math.round(this.W * 9 / 16);
    var a = salin(NOL); if (awal) for (var k in awal) if (k in a && awal[k] !== undefined) a[k] = awal[k];
    if (a.lensa == null) a.lensa = this.rig.lensa_mm_bawaan;
    this.lensa0 = a.lensa;
    this.jarakDasar = zoomPx(this.lensa0, this.rig.film_mm, this.W); // posisi kamera bawaan AE: z = -zoom_px
    if (a.fokus == null) a.fokus = this.jarakDasar / a.zoom;          // fokus bawaan = di POI
    // napas kamera saat tahan (dari toolkit/gerak/curves.js drift, rumus sama): {amp (px), seed}; truck kecil, murni waktu
    this.drift = (opsi && opsi.drift && opsi.drift.amp) ? { amp: opsi.drift.amp, seed: opsi.drift.seed == null ? 1 : opsi.drift.seed } : null;
    this.trek = {};
    for (var i = 0; i < SALURAN.length; i++) this.trek[SALURAN[i]] = [{ t: 0, v: a[SALURAN[i]], ease: "linear", lompat: true }];
    this.gerakan = []; // satu entri per preset/kunci manual: {kode, kelas, mulai, selesai, potong, saluran, param, di_luar_preset}
    this._ease = {};
  }

  Jalur.prototype._akhirCh = function (ch) { var T = this.trek[ch]; return T[T.length - 1]; };

  /** Siapkan saluran ch untuk gerak mulai `mulai`: cek tabrakan, tahan nilai sampai mulai. Mengembalikan nilai dasar. */
  Jalur.prototype._buka = function (ch, mulai, nama) {
    var akhir = this._akhirCh(ch);
    if (mulai < akhir.t - EPS) throw new Error(nama + ": saluran " + ch + " masih dipakai gerak sebelumnya sampai " + akhir.t.toFixed(3) +
      " dtk (mulai " + (+mulai).toFixed(3) + "): dua gerak kamera pada saluran yang sama bertabrakan");
    if (mulai > akhir.t + EPS) this.trek[ch].push({ t: mulai, v: akhir.v, ease: "linear", lompat: false });
    return akhir.v;
  };
  Jalur.prototype._dorong = function (ch, k) {
    var T = this.trek[ch], akhir = T[T.length - 1];
    if (k.t < akhir.t - EPS) throw new Error("kunci " + ch + " mundur waktu: " + k.t.toFixed(3) + " < " + akhir.t.toFixed(3));
    if (Math.abs(k.t - akhir.t) < EPS && !k.lompat && Math.abs(k.v - akhir.v) < EPS) return; // kunci kembar
    T.push(k);
  };

  function salurPreset(p) {
    var a = {};
    p.kunci.forEach(function (k) { SALURAN.forEach(function (ch) { if (k[ch] !== undefined) a[ch] = 1; }); });
    return Object.keys(a);
  }

  /**
   * Pasang preset spec (C.., L..) mulai `mulai` dtk.
   * opsi: { durasi (dtk), param {nama: nilai}, bebas (true = izinkan di luar rentang preset; dicatat di gerakan) }
   */
  Jalur.prototype.preset = function (kode, mulai, opsi) {
    opsi = opsi || {};
    var p = this.spec.preset[kode];
    if (!p) throw new Error("preset kamera tidak dikenal: " + kode);
    var luar = [];
    var dur = opsi.durasi != null ? opsi.durasi : p.durasi_dtk.bawaan;
    if (dur == null) throw new Error(kode + ": durasi wajib diberi (" + (p.durasi_dtk.catatan || "") + ")");
    if (p.durasi_dtk.min != null && dur < p.durasi_dtk.min - EPS) luar.push("durasi " + dur + " < " + p.durasi_dtk.min);
    if (p.durasi_dtk.maks != null && dur > p.durasi_dtk.maks + EPS) luar.push("durasi " + dur + " > " + p.durasi_dtk.maks);
    var param = {}, defs = p.parameter || {};
    for (var n in defs) param[n] = defs[n].bawaan;
    for (var n2 in (opsi.param || {})) {
      if (!(n2 in defs)) throw new Error(kode + ": parameter tidak dikenal " + n2);
      param[n2] = opsi.param[n2];
      var d = defs[n2];
      if (d.min != null && param[n2] < d.min - EPS) luar.push(n2 + " " + param[n2] + " < " + d.min);
      if (d.maks != null && param[n2] > d.maks + EPS) luar.push(n2 + " " + param[n2] + " > " + d.maks);
    }
    if (luar.length && !opsi.bebas) throw new Error(kode + " di luar rentang preset (" + luar.join("; ") + "). Pakai opsi.bebas = true bila disengaja; tercatat di events.");
    var chs = salurPreset(p), basis = {}, self = this, potong = null;
    chs.forEach(function (ch) { basis[ch] = self._buka(ch, mulai, kode); });
    for (var i = 0; i < p.kunci.length; i++) {
      var kk = p.kunci[i], t = mulai + kk.t * dur;
      for (var c = 0; c < chs.length; c++) {
        var ch = chs[c];
        if (kk[ch] === undefined) continue;
        var v = nilai(kk[ch], param);
        this._dorong(ch, { t: t, v: KALI[ch] ? basis[ch] * v : MUTLAK[ch] ? v : basis[ch] + v, ease: kk.ease || "linear", lompat: !!kk.lompat });
      }
      if (kk.potong && potong === null) potong = t;
    }
    this.gerakan.push({ kode: kode, nama: p.nama, kelas: p.kelas_event, mulai: mulai, selesai: mulai + dur, potong: potong,
      saluran: chs, param: param, di_luar_preset: luar, tahan_setelah_dtk: p.tahan_setelah_dtk || 0 });
    return this;
  };

  /** Kunci manual absolut [{t, <saluran>?, ease?, lompat?, potong?}] (nilai absolut, bukan relatif). Saluran: SALURAN. */
  Jalur.prototype.kunciManual = function (list, kelas) {
    var mulai = list[0].t, chs = {}, self = this, potong = null;
    list.forEach(function (k) { SALURAN.forEach(function (ch) { if (k[ch] !== undefined) chs[ch] = 1; }); });
    chs = Object.keys(chs);
    chs.forEach(function (ch) { self._buka(ch, mulai, "kunci manual"); });
    list.forEach(function (k) {
      chs.forEach(function (ch) { if (k[ch] !== undefined) self._dorong(ch, { t: k.t, v: k[ch], ease: k.ease || "linear", lompat: !!k.lompat }); });
      if (k.potong && potong === null) potong = k.t;
    });
    this.gerakan.push({ kode: "manual", nama: "manual", kelas: kelas || "kamera.push_halus", mulai: mulai, selesai: list[list.length - 1].t,
      potong: potong, saluran: chs, param: {}, di_luar_preset: [], tahan_setelah_dtk: 0 });
    return this;
  };

  Jalur.prototype._nilaiCh = function (ch, t) {
    var T = this.trek[ch], n = T.length;
    if (t < T[0].t - EPS) return T[0].v;
    var i = 0;
    while (i + 1 < n && T[i + 1].t <= t + EPS) i++; // lompat pada t yang sama: yang terakhir menang
    if (i === n - 1) return T[i].v;
    var a = T[i], b = T[i + 1];
    if (b.lompat) return a.v;
    var key = ch + ":" + (i + 1);
    if (!this._ease[key]) this._ease[key] = buatEase(b.ease, this.kurvaSpec, b.t - a.t);
    var p = this._ease[key]((t - a.t) / Math.max(b.t - a.t, EPS));
    return LOG[ch] ? Math.exp(Math.log(a.v) + (Math.log(b.v) - Math.log(a.v)) * p) : a.v + (b.v - a.v) * p;
  };

  /** Keadaan kamera pada t dtk (fungsi murni), termasuk napas drift bila diaktifkan. */
  Jalur.prototype.keadaan = function (t) {
    var s = {};
    for (var i = 0; i < SALURAN.length; i++) s[SALURAN[i]] = this._nilaiCh(SALURAN[i], t);
    if (this.drift) {
      s.x += this.drift.amp * Math.sin(t * 0.37 + this.drift.seed) / this.W;
      s.y += this.drift.amp * 0.6 * Math.sin(t * 0.23 + this.drift.seed * 2.1) / this.H;
    }
    return s;
  };

  Jalur.prototype.durasi = function () {
    var m = 0; for (var ch in this.trek) m = Math.max(m, this._akhirCh(ch).t); return m;
  };

  /** Besar gerak layar antara dua keadaan (satuan: lebar frame; zoom lewat log, sudut per 90 derajat). */
  function besarGerak(a, b) {
    return Math.abs(Math.log(b.zoom) - Math.log(a.zoom)) + Math.abs(Math.log(b.lensa / a.lensa)) + Math.hypot(b.x - a.x, b.y - a.y) +
      Math.abs(b.z - a.z) / 2000 + (Math.abs(b.rotX - a.rotX) + Math.abs(b.rotY - a.rotY) + Math.abs(b.roll - a.roll) +
      Math.abs(b.pan - a.pan) + Math.abs(b.tilt - a.tilt)) / 90;
  }

  /** Event kamera netral: satu per gerakan, dengan t potong / v_max dihitung dari jalur (bukan ditebak). */
  Jalur.prototype.events = function (fps) {
    var self = this, out = [];
    var lompatT = [];
    for (var ch in this.trek) this.trek[ch].forEach(function (k, i) { if (i > 0 && k.lompat) lompatT.push(k.t); });
    this.gerakan.forEach(function (g) {
      var dt = 1 / 240, best = -1, tv = g.mulai, mag = function (k) { return k.zoom * k.lensa / self.lensa0; };
      var z0 = mag(self.keadaan(g.mulai)), zmax = z0;
      for (var t = g.mulai; t < g.selesai - EPS; t += dt) {
        var t1 = Math.min(t + dt, g.selesai);
        var lintas = lompatT.some(function (L) { return L > t + EPS && L <= t1 + EPS; });
        var a = self.keadaan(t), b0 = self.keadaan(t1), b = Object.assign({}, a);
        g.saluran.forEach(function (ch) { b[ch] = b0[ch]; }); // hanya saluran milik gerak ini (gerak lain boleh tumpang tindih)
        if (Math.abs(Math.log(mag(b) / z0)) > Math.abs(Math.log(zmax / z0))) zmax = mag(b);
        if (lintas) continue;
        var v = besarGerak(a, b);
        if (v > best) { best = v; tv = (t + t1) / 2; }
      }
      var lapis = g.kelas.split(".")[0];
      var tEvent = lapis === "transisi" && g.potong !== null ? g.potong : g.mulai;
      out.push({
        kode: g.kode, kelas: g.kelas, lapis: lapis, t: tEvent, frame: Math.round(tEvent * fps),
        v_max_t: tv, v_max_frame: Math.round(tv * fps), durasi_gerak: +(g.selesai - g.mulai).toFixed(4),
        skala: [+z0.toFixed(4), +zmax.toFixed(4)], di_luar_preset: g.di_luar_preset, sumber: "kamera " + g.kode + " @" + g.mulai.toFixed(3)
      });
    });
    return out;
  };

  /* ---------- lensa ---------- */
  function rigDari(spec) {
    var r = (spec && spec.rig) || {}, o = JSON.parse(JSON.stringify(RIG_BAWAAN));
    for (var k in r) if (k[0] !== "_") o[k] = r[k];
    o.dof = Object.assign({}, RIG_BAWAAN.dof, r.dof || {});
    return o;
  }
  /** Sudut pandang horizontal (derajat) dari panjang fokus dan lebar film (mm), seperti panel kamera AE. */
  function aov(lensaMm, filmMm) { return 2 * Math.atan(filmMm / 2 / lensaMm) * 180 / Math.PI; }
  /** Zoom AE (px) = (lebar_comp/2)/tan(AoV/2) = lebar * lensa / film. Dipakai sebagai CSS perspective. */
  function zoomPx(lensaMm, filmMm, lebar) { return (lebar / 2) / Math.tan(aov(lensaMm, filmMm) * Math.PI / 360); }

  /* ---------- kamera dua simpul ---------- */
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || EPS; return [a[0] / l, a[1] / l, a[2] / l]; }
  function lin(a, ka, b, kb) { return [a[0] * ka + b[0] * kb, a[1] * ka + b[1] * kb, a[2] * ka + b[2] * kb]; }
  function basis(f) { var r = norm(cross([0, 1, 0], f)); return { r: r, u: cross(f, r) }; } // u = ke bawah layar
  var RAD = Math.PI / 180;

  /**
   * Kamera dari keadaan s: {C (posisi), POI, r, u, f (sumbu kanan/bawah/depan, koordinat AE), Z (zoom px), jarak}.
   * W, H = ukuran komposisi; jalur memberi jarakDasar dan rig (film).
   */
  function kamera(s, W, H, jalur) {
    var rig = jalur.rig, Z = zoomPx(s.lensa, rig.film_mm, W);
    var POI = [s.x * W, s.y * H, s.z], d = jalur.jarakDasar / Math.max(s.zoom, EPS);
    var yaw = s.rotY * RAD, pitch = Math.max(-89, Math.min(89, s.rotX)) * RAD;
    var off = [d * Math.sin(yaw) * Math.cos(pitch), -d * Math.sin(pitch), -d * Math.cos(yaw) * Math.cos(pitch)];
    var C = [POI[0] + off[0], POI[1] + off[1], POI[2] + off[2]];
    var f = norm(sub(POI, C)), b0 = basis(f);
    if (s.pan || s.tilt) { // senter: kamera diam, arah pandang berputar
      var p = s.pan * RAD, t = Math.max(-89, Math.min(89, s.tilt)) * RAD;
      f = norm(lin(lin(f, Math.cos(p) * Math.cos(t), b0.r, Math.sin(p) * Math.cos(t)), 1, b0.u, -Math.sin(t)));
      b0 = basis(f);
    }
    var ro = s.roll * RAD, r = lin(b0.r, Math.cos(ro), b0.u, -Math.sin(ro)), u = lin(b0.r, Math.sin(ro), b0.u, Math.cos(ro));
    return { C: C, POI: POI, r: r, u: u, f: f, Z: Z, jarak: d, W: W, H: H };
  }
  /** Proyeksi titik dunia AE -> layar (px relatif tengah frame) + kedalaman D. Rumus AE: x_layar = x_kamera * zoom / D. */
  function proyeksi(cam, X) {
    var v = sub(X, cam.C), D = dot(cam.f, v);
    return { x: dot(cam.r, v) * cam.Z / D, y: dot(cam.u, v) * cam.Z / D, D: D };
  }
  function f4(n) { return (Math.abs(n) < 1e-9 ? 0 : +n.toFixed(6)).toString(); }
  /**
   * CSS matrix3d untuk elemen dunia (transform-origin 50% 50%, induk ber-perspective = cam.Z, perspective-origin tengah).
   * Koordinat CSS lokal dunia = (x, y, -z_AE). M p = S R (S p - C) + (0, 0, Z), S = diag(1, 1, -1), R = baris r, u, f.
   */
  function matriksDunia(cam) {
    var R = [cam.r, cam.u, cam.f], S = [1, 1, -1], L = [[], [], []], t = [];
    for (var i = 0; i < 3; i++) {
      for (var j = 0; j < 3; j++) L[i][j] = S[i] * R[i][j] * S[j];
      t[i] = -S[i] * dot(R[i], cam.C) + (i === 2 ? cam.Z : 0);
    }
    return [L[0][0], L[1][0], L[2][0], 0, L[0][1], L[1][1], L[2][1], 0, L[0][2], L[1][2], L[2][2], 0, t[0], t[1], t[2], 1];
  }
  function cssDunia(cam) { return "matrix3d(" + matriksDunia(cam).map(f4).join(", ") + ")"; }

  /* ---------- lapis 3D ---------- */
  /**
   * Lapis = layer 3D AE: {x, y, z (px, koordinat AE berpusat), rx, ry, rz (derajat, arah CSS), skala, jangkar
   * ("50% 50%" = anchor point), kompensasi (true: diskalakan (Z0 + z)/Z0 supaya tampil 100 % di kamera bawaan),
   * overscan (pengali tambahan untuk latar penuh)}.
   */
  function skalaLapis(L, jalur) {
    var k = (L.skala == null ? 1 : L.skala) * (L.overscan || 1);
    return L.kompensasi ? k * (jalur.jarakDasar + (L.z || 0)) / jalur.jarakDasar : k;
  }
  function cssLapis(L, jalur) {
    return "translate3d(" + f4(L.x || 0) + "px, " + f4(L.y || 0) + "px, " + f4(-(L.z || 0)) + "px) rotateX(" + f4(L.rx || 0) +
      "deg) rotateY(" + f4(L.ry || 0) + "deg) rotateZ(" + f4(L.rz || 0) + "deg) scale(" + f4(skalaLapis(L, jalur)) + ")";
  }
  /** Kedalaman, keterlihatan, dan blur DOF satu lapis untuk keadaan s. blur_lokal = px CSS sebelum proyeksi. */
  function infoLapis(L, cam, s, jalur) {
    var D = dot(cam.f, sub([L.x || 0, L.y || 0, L.z || 0], cam.C)), dof = jalur.rig.dof;
    var terlihat = D > jalur.rig.dekat_min * cam.Z;
    var layar = s.bukaan > 0 && D > EPS ? Math.min(dof.blur_maks_px, (s.blur / 100) * s.bukaan * Math.abs(D - s.fokus) / D) : 0;
    var skalaLayar = (cam.Z / Math.max(D, EPS)) * skalaLapis(L, jalur);
    var lokal = layar < dof.blur_min_px ? 0 : Math.round((layar / Math.max(skalaLayar, EPS)) * 10) / 10;
    return { D: D, terlihat: terlihat, blur_layar: layar, blur_lokal: lokal };
  }

  return {
    SALURAN: SALURAN, NOL: NOL, bezier: bezier, pegasWaktu: pegasWaktu, buatEase: buatEase, pVmax: pVmax, nilai: nilai,
    Jalur: Jalur, buatJalur: function (spec, kurvaSpec, awal, opsi) { return new Jalur(spec, kurvaSpec, awal, opsi); },
    aov: aov, zoomPx: zoomPx, kamera: kamera, proyeksi: proyeksi, matriksDunia: matriksDunia, cssDunia: cssDunia,
    cssLapis: cssLapis, skalaLapis: skalaLapis, infoLapis: infoLapis, besarGerak: besarGerak, rigDari: rigDari,
    OVERSCAN_PENUH: 1.12 // = toolkit/kamera/camera25d.js layerParams overscan bawaan
  };
});
