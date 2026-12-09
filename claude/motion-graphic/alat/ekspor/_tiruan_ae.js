/* _tiruan_ae.js — tiruan minimal object model After Effects (ExtendScript) untuk menguji .jsx dari ke_ae_jsx.py di node.
 * Bukan AE: hanya memastikan skrip berjalan tanpa galat terhadap API yang dipakai, memakai matchName yang ada, dan
 * menulis nilai/keyframe yang benar. Properti yang tidak dikenal mengembalikan null (seperti AE), lapis kamera
 * tidak punya Scale (seperti AE). Pakai: node _tiruan_ae.js skrip.jsx -> JSON rekaman di stdout.
 */
"use strict";
var fs = require("fs"), vm = require("vm");

function Prop(nama) { this.nama = nama; this.nilai = null; this.kunci = []; this.interp = []; }
Prop.prototype.setValue = function (v) { if (this.kunci.length) throw new Error(this.nama + ": setValue pada properti berkunci"); this.nilai = v; };
Prop.prototype.setValueAtTime = function (t, v) { this.kunci.push([t, v]); };
Prop.prototype.setValuesAtTimes = function (ts, vs) {
  if (!Array.isArray(ts) || ts.length !== vs.length) throw new Error(this.nama + ": setValuesAtTimes panjang tidak sama");
  for (var i = 0; i < ts.length; i++) this.kunci.push([ts[i], vs[i]]);
};
Object.defineProperty(Prop.prototype, "numKeys", { get: function () { return this.kunci.length; } });
Object.defineProperty(Prop.prototype, "value", { get: function () { return this.nilai; } });
Prop.prototype.setInterpolationTypeAtKey = function (i, a, b) {
  if (i < 1 || i > this.kunci.length) throw new Error(this.nama + ": indeks kunci " + i + " di luar 1.." + this.kunci.length);
  this.interp[i - 1] = [a, b];
};

function Grup(nama, anak) { this.nama = nama; this.anak = {}; for (var i = 0; i < anak.length; i++) this.anak[anak[i]] = new Prop(anak[i]); }
Grup.prototype.property = function (n) { return this.anak[n] || null; };

var TRANSFORM = ["ADBE Anchor Point", "ADBE Position", "ADBE Scale", "ADBE Orientation", "ADBE Rotate X", "ADBE Rotate Y", "ADBE Rotate Z", "ADBE Opacity"];
var TRANSFORM_KAM = ["ADBE Anchor Point", "ADBE Position", "ADBE Orientation", "ADBE Rotate X", "ADBE Rotate Y", "ADBE Rotate Z"];
var KAM_OPS = ["ADBE Camera Zoom", "ADBE Camera Depth of Field", "ADBE Camera Focus Distance", "ADBE Camera Aperture", "ADBE Camera Blur Level"];

function Lapis(jenis, nama) {
  this.jenis = jenis; this.name = nama; this.inPoint = 0; this.outPoint = 0; this._3d = false; this.autoOrient = "NO_AUTO_ORIENT";
  this.grup = { "ADBE Transform Group": new Grup("transform", jenis === "kamera" ? TRANSFORM_KAM : TRANSFORM), "Marker": new Prop("Marker") };
  if (jenis === "kamera") this.grup["ADBE Camera Options Group"] = new Grup("kamera", KAM_OPS);
  if (jenis === "teks") this.grup["Source Text"] = new Prop("Source Text");
}
Object.defineProperty(Lapis.prototype, "threeDLayer", {
  get: function () { return this._3d; },
  set: function (v) { if (this.jenis === "kamera") throw new Error("kamera tidak punya threeDLayer"); this._3d = v; }
});
Lapis.prototype.property = function (n) { return this.grup[n] || null; };
Lapis.prototype.sourceRectAtTime = function () { if (this.jenis !== "teks") throw new Error("sourceRectAtTime hanya teks di tiruan"); return { left: -200, top: -60, width: 400, height: 80 }; };

function Comp(nama, w, h, par, dur, fps) {
  if (!(w > 0 && h > 0 && dur > 0 && fps > 0)) throw new Error("addComp argumen tidak sah");
  this.name = nama; this.width = w; this.height = h; this.duration = dur; this.frameRate = fps; this.daftar = []; this.markerProperty = new Prop("comp marker");
  var self = this;
  this.layers = {
    addSolid: function (warna, nama, w, h, par, dur) {
      if (!Array.isArray(warna) || warna.length !== 3 || warna.some(function (c) { return c < 0 || c > 1; })) throw new Error("addSolid: warna [0..1]x3");
      var L = new Lapis("solid", nama); L.ukuran = [w, h]; L.warna = warna; self.daftar.push(L); return L;
    },
    addText: function (teks) { var L = new Lapis("teks", "teks"); L.grup["Source Text"].nilai = { text: teks }; self.daftar.push(L); return L; },
    add: function (item) { var L = new Lapis("berkas", item.nama); self.daftar.push(L); return L; },
    addCamera: function (nama, pusat) { if (!Array.isArray(pusat) || pusat.length !== 2) throw new Error("addCamera: pusat [x,y]"); var L = new Lapis("kamera", nama); self.daftar.push(L); return L; }
  };
}
Comp.prototype.openInViewer = function () {};

var rek = { undo: 0, comp: null };
var app = {
  beginUndoGroup: function () { rek.undo++; }, endUndoGroup: function () { rek.undo--; },
  project: {
    items: { addComp: function (n, w, h, par, dur, fps) { var c = new Comp(n, w, h, par, dur, fps); rek.comp = c; return c; } },
    importFile: function (opsi) { if (!fs.existsSync(opsi.file.path)) throw new Error("importFile: berkas tidak ada " + opsi.file.path); return { nama: opsi.file.path.split("/").pop() }; }
  }
};
var konteks = {
  app: app,
  File: function (p) { this.path = p; },
  ImportOptions: function (f) { this.file = f; },
  MarkerValue: function (k) { this.comment = k; },
  KeyframeInterpolationType: { LINEAR: "LINEAR", BEZIER: "BEZIER", HOLD: "HOLD" },
  AutoOrientType: { NO_AUTO_ORIENT: "NO_AUTO_ORIENT", CAMERA_OR_POINT_OF_INTEREST: "CAMERA_OR_POINT_OF_INTEREST" },
  ParagraphJustification: { CENTER_JUSTIFY: "CENTER_JUSTIFY" }
};
vm.createContext(konteks);
vm.runInContext(fs.readFileSync(process.argv[2], "utf8"), konteks, { filename: process.argv[2] });

var c = rek.comp;
if (!c) throw new Error("skrip tidak membuat comp");
if (rek.undo !== 0) throw new Error("undo group tidak ditutup");
var kam = c.daftar.filter(function (L) { return L.jenis === "kamera"; })[0];
if (!kam) throw new Error("tidak ada kamera");
function kunci(g) { var o = {}; for (var n in g.anak) { var p = g.anak[n]; if (p.kunci.length) { o[n] = p.kunci; } else if (p.nilai !== null) { o[n] = [[0, p.nilai]]; } } return o; }
var k = kunci(kam.grup["ADBE Transform Group"]), ko = kunci(kam.grup["ADBE Camera Options Group"]);
for (var n in ko) k[n] = ko[n];
var interpLinear = true;
[kam.grup["ADBE Transform Group"], kam.grup["ADBE Camera Options Group"]].forEach(function (g) {
  for (var n in g.anak) { var p = g.anak[n]; if (p.kunci.length > 1 && (p.interp.length !== p.kunci.length || p.interp.some(function (x) { return !x || x[0] !== "LINEAR"; }))) interpLinear = false; }
});
process.stdout.write(JSON.stringify({
  comp: { nama: c.name, lebar: c.width, tinggi: c.height, durasi: c.duration, fps: c.frameRate, marker: c.markerProperty.kunci.length },
  lapis: c.daftar.filter(function (L) { return L.jenis !== "kamera"; }).map(function (L) {
    var g = L.grup["ADBE Transform Group"].anak;
    return { nama: L.name, jenis: L.jenis, tigaD: L._3d, posisi: g["ADBE Position"].nilai, skala: g["ADBE Scale"].nilai,
             rotasi: [g["ADBE Rotate X"].nilai, g["ADBE Rotate Y"].nilai, g["ADBE Rotate Z"].nilai], masuk: L.inPoint, keluar: L.outPoint };
  }),
  kamera: { autoOrient: kam.autoOrient, kunci: k, dof: kam.grup["ADBE Camera Options Group"].anak["ADBE Camera Depth of Field"].nilai, marker: kam.grup["Marker"].kunci.map(function (m) { return [m[0], m[1].comment]; }), interp_linear: interpLinear }
}));
