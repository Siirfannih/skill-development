/* kamera.js — rig kamera 3D ala After Effects untuk HyperFrames (adaptor tipis; matematika di adaptor/inti/kamera_inti.js).
 * Satu rig untuk skill ini: Remotion memakai adaptor/remotion/Kamera.tsx dengan spec dan matematika yang sama.
 *
 * Muat berurutan (salin dengan adaptor/hyperframes/pasang.sh <proyek>):
 *   <script src="lib/mg/spec.gen.js"></script>      window.MGSpec (bundel spec/*.json)
 *   <script src="lib/mg/kamera_inti.js"></script>   window.MGKameraInti
 *   <script src="lib/mg/kamera.js"></script>        window.MGKamera
 *
 * Markup (di dalam clip adegan). Koordinat AE berpusat di tengah komposisi: x kanan, y bawah, z MENJAUH (px).
 *   <div class="mg-kamera" id="kam">                        viewport: perspective = zoom px lensa, overflow hidden
 *     <div class="mg-dunia">                                 dunia: preserve-3d, matrix3d dari kamera dua simpul
 *       <div class="mg-lapis" data-z="2600" data-penuh="1.4">…latar jauh…</div>
 *       <div class="mg-lapis" data-z="0">…subjek (POI bawaan)…</div>
 *       <div class="mg-lapis" data-z="-400" data-kompensasi data-ry="-8">…teks dunia…</div>
 *       <div class="mg-lapis" data-z="-1100" data-kompensasi>…depan dekat…</div>
 *   Atribut lapis (layer 3D AE): data-z, data-x, data-y (px), data-rx, data-ry, data-rz (derajat), data-skala,
 *   data-jangkar (anchor point = CSS transform-origin, mis. "50% 100%"), data-kompensasi (tampil 100 % di kamera
 *   bawaan walau jauh/dekat), data-penuh[="overscan"] (latar penutup frame: kompensasi + overscan, bawaan 1,12),
 *   data-dof="mati" (selalu tajam). Lapis berisi <video> tidak diberi blur DOF (kontrak HyperFrames: tanpa CSS filter
 *   pada footage) kecuali data-dof="paksa".
 *
 * Pakai (sesudah tl dibuat, sebelum window.__timelines didaftarkan):
 *   const kam = MGKamera.rig("#kam", { lensa: 35, awal: { bukaan: 45 } });
 *   kam.gerak("L01", 0.3, { durasi: 5.4, param: { sudut: 24 } })   // orbit mengitari POI
 *      .gerak("L02", 2.0, { durasi: 1.2, param: { fokus: kam.kedalaman("#subjek-lapis") } }); // rack focus
 *   kam.pasang(tl, DURASI_KOMPOSISI);
 *
 * Kontrak HyperFrames: keadaan kamera = fungsi murni waktu. Satu tween proksi sepanjang komposisi (ease "none")
 * memanggil terapkan(t) di setiap seek, jadi urutan seek tidak berpengaruh. Dunia dan lapis TIDAK di-tween GSAP lain;
 * animasikan anak di dalam lapis. Tanpa Date.now / Math.random / timer.
 */
(function () {
  "use strict";
  var I = window.MGKameraInti, S = window.MGSpec;
  if (!I || !S) throw new Error("kamera.js: muat spec.gen.js dan kamera_inti.js lebih dulu");

  function angka(el, nama, bawaan) { var v = el.getAttribute(nama); return v === null || v === "" ? bawaan : +v; }

  function Rig(el, opsi) {
    opsi = opsi || {};
    this.el = typeof el === "string" ? document.querySelector(el) : el;
    if (!this.el) throw new Error("kamera.js: elemen rig tidak ditemukan: " + el);
    this.dunia = this.el.querySelector(".mg-dunia");
    if (!this.dunia) throw new Error("kamera.js: .mg-dunia tidak ada di dalam rig");
    this.W = this.el.clientWidth || opsi.lebar || 1920;
    this.H = this.el.clientHeight || opsi.tinggi || 1080;
    var awal = Object.assign({}, opsi.awal || {});
    var lensa = opsi.lensa != null ? opsi.lensa : angka(this.el, "data-lensa", null);
    if (lensa != null) awal.lensa = lensa;
    this.jalur = I.buatJalur(S.kameraPreset, S.kurva, awal, { lebar: this.W, tinggi: this.H, drift: opsi.drift });
    var st = this.el.style;
    st.perspectiveOrigin = "50% 50%"; st.overflow = "hidden";
    var d = this.dunia.style;
    d.position = "absolute"; d.inset = "0"; d.transformStyle = "preserve-3d"; d.transformOrigin = "50% 50%";
    var self = this;
    this.lapis = Array.prototype.map.call(this.dunia.querySelectorAll(":scope > [data-z]"), function (l) {
      var penuh = l.hasAttribute("data-penuh");
      var L = {
        el: l, x: angka(l, "data-x", 0), y: angka(l, "data-y", 0), z: angka(l, "data-z", 0),
        rx: angka(l, "data-rx", 0), ry: angka(l, "data-ry", 0), rz: angka(l, "data-rz", 0), skala: angka(l, "data-skala", 1),
        kompensasi: penuh || l.hasAttribute("data-kompensasi"),
        overscan: penuh ? (angka(l, "data-penuh", null) || I.OVERSCAN_PENUH) : 1,
        dof: l.getAttribute("data-dof") || (l.querySelector("video") ? "mati-footage" : "aktif"),
        _blur: null, _vis: null
      };
      if (L.dof === "paksa") L.dof = "aktif";
      l.style.position = "absolute"; l.style.inset = "0";
      l.style.transformOrigin = l.getAttribute("data-jangkar") || "50% 50%";
      l.style.transform = I.cssLapis(L, self.jalur);
      return L;
    });
    this.id = this.el.id || "kamera";
  }

  /** Tambah gerak preset (C.., L.. di spec/kamera-preset.json). mulai dalam dtk timeline. */
  Rig.prototype.gerak = function (kode, mulai, opsi) { this.jalur.preset(kode, mulai, opsi); return this; };
  /** Kunci absolut manual [{t, x?, y?, z?, zoom?, rotX?, rotY?, roll?, pan?, tilt?, lensa?, fokus?, bukaan?, blur?, ease?, lompat?}]. */
  Rig.prototype.kunci = function (list, kelas) { this.jalur.kunciManual(list, kelas); return this; };

  /** Kedalaman (px dari kamera, sepanjang arah pandang) sebuah lapis pada t: nilai untuk `fokus` rack focus. */
  Rig.prototype.kedalaman = function (sel, t) {
    var el = typeof sel === "string" ? this.dunia.querySelector(sel) : sel;
    var L = this.lapis.filter(function (x) { return x.el === el; })[0];
    if (!L) throw new Error("kamera.js: lapis tidak ditemukan: " + sel);
    var s = this.jalur.keadaan(t || 0);
    return I.infoLapis(L, I.kamera(s, this.W, this.H, this.jalur), s, this.jalur).D;
  };

  /** Pasang keadaan kamera pada t dtk. Mengembalikan {s, cam, lapis: [{z, D, terlihat, blur_layar}]} (dipakai tes). */
  Rig.prototype.terapkan = function (t) {
    var s = this.jalur.keadaan(t), cam = I.kamera(s, this.W, this.H, this.jalur), info = [];
    this.el.style.perspective = (+cam.Z.toFixed(4)) + "px";
    this.dunia.style.transform = I.cssDunia(cam);
    for (var i = 0; i < this.lapis.length; i++) {
      var L = this.lapis[i], f = I.infoLapis(L, cam, s, this.jalur);
      var vis = f.terlihat ? "visible" : "hidden";
      if (L._vis !== vis) { L.el.style.visibility = vis; L._vis = vis; }
      var b = L.dof === "aktif" ? f.blur_lokal : 0;
      if (L._blur !== b) { L.el.style.filter = b > 0 ? "blur(" + b + "px)" : "none"; L._blur = b; }
      info.push({ z: L.z, D: f.D, terlihat: f.terlihat, blur_layar: L.dof === "aktif" ? f.blur_layar : 0 });
    }
    return { s: s, cam: cam, lapis: info };
  };

  /** Pasang ke timeline GSAP: satu tween proksi [0, durasi] + label per gerak. Daftarkan rig untuk events_export.js. */
  Rig.prototype.pasang = function (tl, durasi) {
    var self = this, proksi = { t: 0 };
    if (!(durasi > 0)) throw new Error("kamera.js: durasi komposisi wajib (dtk)");
    tl.fromTo(proksi, { t: 0 }, {
      t: durasi, duration: durasi, ease: "none", immediateRender: false,
      onUpdate: function () { self.terapkan(proksi.t); }
    }, 0);
    this.jalur.gerakan.forEach(function (g) { tl.addLabel("kam_" + g.kode + "_" + g.mulai.toFixed(2), g.mulai); });
    this.terapkan(0);
    window.__mgKamera = window.__mgKamera || [];
    window.__mgKamera.push(this);
    return this;
  };

  window.MGKamera = { rig: function (el, opsi) { return new Rig(el, opsi); }, Rig: Rig };
})();
