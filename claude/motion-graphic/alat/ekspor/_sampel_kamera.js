/* _sampel_kamera.js — dipanggil ke_ae_jsx.py: sampel kamera per frame dari adaptor/inti/kamera_inti.js (satu sumber
 * matematika kamera untuk HyperFrames, Remotion, dan ekspor AE).
 * Pakai: node _sampel_kamera.js adegan.json  -> JSON di stdout
 *   {fps, lebar, tinggi, durasi, aov_deg0, zoom_px0, frame: [{f, t, C[3], POI[3], Z, roll, fokus, bukaan, blur, lensa}],
 *    gerakan: [{kode, nama, mulai, selesai, potong}], lapis: [{nama, skala, D0}]}
 * Koordinat = dunia kamera_inti (pusat komposisi, x kanan, y bawah, z menjauh, px). ke_ae_jsx.py menggeser ke AE
 * (asal kiri atas) dengan + [W/2, H/2, 0].
 */
"use strict";
var fs = require("fs"), path = require("path");
var AKAR = path.resolve(__dirname, "..", "..");
var K = require(path.join(AKAR, "adaptor", "inti", "kamera_inti.js"));

function baca(p) { return JSON.parse(fs.readFileSync(p, "utf8")); }

var adegan = baca(process.argv[2]);
var spec = baca(adegan.kamera_preset ? path.resolve(path.dirname(process.argv[2]), adegan.kamera_preset) : path.join(AKAR, "spec", "kamera-preset.json"));
var kurva = baca(adegan.kurva ? path.resolve(path.dirname(process.argv[2]), adegan.kurva) : path.join(AKAR, "spec", "kurva.json"));
var W = adegan.lebar, H = adegan.tinggi, fps = adegan.fps, dur = adegan.durasi;
var kam = adegan.kamera || {};
// tinggi comp ikut diteruskan (sama dengan adaptor HyperFrames/Remotion): tanpa ini kamera_inti mengira 16:9 dan drift
// vertikal 9:16 membengkak 3,16x di ekspor AE (temuan B2 F004 putaran 2).
var jalur = K.buatJalur(spec, kurva, kam.awal || {}, { lebar: W, tinggi: H, drift: kam.drift || null });
(kam.gerak || []).forEach(function (g) {
  if (g.kunci) jalur.kunciManual(g.kunci, g.kelas);
  else jalur.preset(g.preset, g.mulai, { durasi: g.durasi, param: g.param || {}, bebas: !!g.bebas });
});

var n = Math.round(dur * fps), frame = [];
for (var f = 0; f <= n; f++) {
  var t = f / fps, s = jalur.keadaan(t), c = K.kamera(s, W, H, jalur);
  var POI = [c.C[0] + c.f[0] * c.jarak, c.C[1] + c.f[1] * c.jarak, c.C[2] + c.f[2] * c.jarak]; // POI efektif (pan/tilt)
  frame.push({ f: f, t: t, C: c.C, POI: POI, Z: c.Z, roll: s.roll, fokus: s.fokus, bukaan: s.bukaan, blur: s.blur, lensa: s.lensa });
}
var lapis = (adegan.lapis || []).map(function (L) {
  var c0 = K.kamera(jalur.keadaan(0), W, H, jalur);
  return { nama: L.nama, skala: K.skalaLapis(L, jalur), D0: K.infoLapis(L, c0, jalur.keadaan(0), jalur).D };
});
process.stdout.write(JSON.stringify({
  fps: fps, lebar: W, tinggi: H, durasi: dur, film_mm: jalur.rig.film_mm,
  aov_deg0: K.aov(jalur.lensa0, jalur.rig.film_mm), zoom_px0: K.zoomPx(jalur.lensa0, jalur.rig.film_mm, W),
  jarak_dasar: jalur.jarakDasar, frame: frame, lapis: lapis,
  gerakan: jalur.gerakan.map(function (g) { return { kode: g.kode, nama: g.nama, mulai: g.mulai, selesai: g.selesai, potong: g.potong, di_luar_preset: g.di_luar_preset }; }),
  events: jalur.events(fps)
}));
