// uji-ae-v2.ts — uji mandiri deterministik AE-Primitives v2 (fungsi murni). Jalankan dari claude/motion-graphic:
//   node_modules/.bin/esbuild scripts/remotion/ae-primitives/uji-ae-v2.ts --bundle --platform=node --outfile=$TMPDIR/uji-v2.cjs && node $TMPDIR/uji-v2.cjs
import assert from "node:assert/strict";
import { Easing } from "remotion";
import { SPEED_GRAPH, SPEED_GRAPH_BEZIER, CURVE_V2, speedMove, speedVelocity } from "./inti/SpeedGraphEase";
import { CURVE } from "./presets";
import { hitungDrift, kecepatanDrift } from "./kamera/ContinuousCameraDrift";
import { rencanaKursor, poseKursor, KURSOR_BAWAAN } from "./kursor/lintasanKursor";
import { amplopDenyut, denyutBlur } from "./inti/DirectionalBlurPulse";
import { susunMosaik, durasiEfektifMosaik, jepitDurasiMosaik } from "./transisi/MosaicBlockReveal";
import { skalaPunch } from "./talking-head/TalkingHeadPunchIn";
import { posisiRel } from "./talking-head/TalkingHeadProgressTrack";

let n = 0;
const ok = (nama: string, f: () => void) => { f(); n++; console.log("OK  " + nama); };
const dekat = (a: number, b: number, eps = 1e-6) => assert.ok(Math.abs(a - b) <= eps, `${a} != ${b}`);

// ---- SpeedGraphEase
for (const nama of ["snappyOut", "inOutStrong"] as const) {
  ok(`SpeedGraphEase.${nama}: titik akhir 0 dan 1, monoton tak turun`, () => {
    dekat(SPEED_GRAPH[nama](0), 0); dekat(SPEED_GRAPH[nama](1), 1);
    let prev = -1; for (let i = 0; i <= 200; i++) { const v = SPEED_GRAPH[nama](i / 200); assert.ok(v >= prev - 1e-9, `turun di ${i}`); prev = v; }
  });
}
ok("SpeedGraphEase: bezier sama dengan Easing.bezier(0.16,1,0.3,1) / (0.76,0,0.24,1) dan karakter benar", () => {
  const [a, b, c, d] = SPEED_GRAPH_BEZIER.snappyOut; const ref = Easing.bezier(a, b, c, d);
  for (const x of [0.05, 0.3, 0.7]) dekat(SPEED_GRAPH.snappyOut(x), ref(x));
  assert.deepEqual(SPEED_GRAPH_BEZIER.inOutStrong, [0.76, 0, 0.24, 1]);
  assert.ok(SPEED_GRAPH.snappyOut(0.1) > 0.4, "snappyOut: sebagian besar jarak di 10 % pertama"); // onset tajam
  assert.ok(SPEED_GRAPH.inOutStrong(0.1) < 0.05 && SPEED_GRAPH.inOutStrong(0.5) > 0.49 && SPEED_GRAPH.inOutStrong(0.5) < 0.51); // lambat-cepat-lambat
  assert.ok(speedVelocity(0, 0, 20, "snappyOut") > speedVelocity(15, 0, 20, "snappyOut") * 5, "ekor panjang: kecepatan awal >> akhir");
});
ok("CURVE_V2 mempertahankan semua kunci CURVE lama (tidak memutus ekspor)", () => {
  for (const k of Object.keys(CURVE)) assert.equal((CURVE_V2 as any)[k], (CURVE as any)[k]);
  assert.ok("snappyOut" in CURVE_V2 && "inOutStrong" in CURVE_V2);
  dekat(speedMove(0, 0, 10), 0); dekat(speedMove(10, 0, 10), 1); dekat(speedMove(99, 0, 10), 1);
});

// ---- ContinuousCameraDrift
const W = 1920, H = 1080, FPS = 30;
for (const mode of ["pushIn", "parallax", "keduanya"] as const) {
  ok(`ContinuousCameraDrift[${mode}]: tidak ada frame berkecepatan nol di 0..299`, () => {
    let min = Infinity; for (let f = 0; f < 300; f++) min = Math.min(min, kecepatanDrift(f, 300, FPS, W, H, { mode }));
    console.log(`     kecepatan sudut frame min = ${min.toFixed(4)} px/frame`);
    assert.ok(min > 0.02, `min ${min}`);
  });
}
ok("ContinuousCameraDrift: push-in default 1.00→1.025; reduce = diam total", () => {
  dekat(hitungDrift(0, 150, FPS, W, H).scale, 1); dekat(hitungDrift(150, 150, FPS, W, H).scale, 1.025);
  const r = { reduce: true }; assert.deepEqual(hitungDrift(77, 150, FPS, W, H, r), { scale: 1, x: 0, y: 0 });
  assert.equal(kecepatanDrift(10, 150, FPS, W, H, r), 0);
});
ok("ContinuousCameraDrift: parallax tidak membuka tepi (translasi maks <= lebihan skala)", () => {
  for (let f = 0; f < 600; f++) { const p = hitungDrift(f, 600, FPS, W, H, { mode: "keduanya" }); assert.ok(Math.abs(p.x) <= (p.scale - 1) * W / 2 + 1e-6 && Math.abs(p.y) <= (p.scale - 1) * H / 2 + 1e-6, `tepi terbuka f${f}`); }
});

// ---- ArcCursor
const langkah = [{ ke: { x: 0.62, y: 0.4 }, at: 40 }, { ke: { x: 0.3, y: 0.7 }, at: 90 }];
const dari = { x: 0.1, y: 0.1 };
const rc = rencanaKursor(dari, langkah, W, H, { seed: 7, mulai: 5 });
const ps = (f: number) => poseKursor(f, dari, rc, W, H, { seed: 7, mulai: 5 });
ok("ArcCursor: hesitation 3–5 frame sebelum klik (semua langkah, banyak seed)", () => {
  for (let seed = 1; seed <= 40; seed++) {
    const r = rencanaKursor(dari, langkah, W, H, { seed });
    for (const j of r) { assert.ok(j.ragu >= 3 && j.ragu <= 5, `seed ${seed} ragu ${j.ragu}`); assert.equal(j.at - j.raguMulai, j.ragu); }
  }
  // fase terhitung dari pose: jumlah frame fase "ragu" tepat sama dengan rencana
  const hitung = (r: typeof rc, i: number) => { let c = 0; for (let f = r[i].mulai; f < r[i].lepasSelesai; f++) if (poseKursor(f, dari, r, W, H, { seed: 7, mulai: 5 }).fase === "ragu" && poseKursor(f, dari, r, W, H, { seed: 7, mulai: 5 }).langkah === i) c++; return c; };
  assert.equal(hitung(rc, 0), rc[0].ragu); assert.equal(hitung(rc, 1), rc[1].ragu);
});
ok("ArcCursor: kecepatan saat hesitation < 1 px/frame (hampir diam, tetapi bukan teleport)", () => {
  for (const j of rc) for (let f = j.raguMulai; f < j.at; f++) {
    const a = ps(f), b = ps(f + 1); const v = Math.hypot((b.x - a.x) * W, (b.y - a.y) * H); assert.ok(v < 1, `v ${v} f${f}`);
  }
});
ok("ArcCursor: click compression 1.0→0.88→1.0 (skala 1 sebelum at; 0,88 di at+2; 1 di at+6)", () => {
  for (const j of rc) {
    dekat(ps(j.at - 1).skala, 1); dekat(ps(j.at).skala, 1);
    dekat(ps(j.at + KURSOR_BAWAAN.tekanFrames).skala, 0.88, 1e-9);
    dekat(ps(j.at + KURSOR_BAWAAN.tekanFrames + KURSOR_BAWAAN.lepasFrames).skala, 1, 1e-9);
    let min = 9; for (let f = j.at - 2; f < j.at + 12; f += 0.25) min = Math.min(min, ps(f).skala);
    dekat(min, 0.88, 1e-6);
  }
});
ok("ArcCursor: overshoot dua sampai tiga piksel melewati target searah gerak, lalu kembali", () => {
  for (const j of rc) {
    let maks = 0; for (let f = j.tiba; f <= j.raguMulai; f++) { const p = ps(f); maks = Math.max(maks, Math.hypot((p.x - j.ke.x) * W, (p.y - j.ke.y) * H)); }
    console.log(`     overshoot langkah ${j.indeks} = ${maks.toFixed(2)} px`);
    assert.ok(maks >= 2 && maks <= 3, `overshoot ${maks}`);
  }
});
ok("ArcCursor: lintasan melengkung (bukan garis lurus) dan tiba di target; deterministik per seed", () => {
  const j = rc[0]; let simpang = 0;
  const ax = dari.x * W, ay = dari.y * H, bx = j.ke.x * W, by = j.ke.y * H, d = Math.hypot(bx - ax, by - ay);
  for (let f = j.mulai; f <= j.tiba; f++) { const p = ps(f); const jarak = Math.abs((bx - ax) * (ay - p.y * H) - (ax - p.x * W) * (by - ay)) / d; simpang = Math.max(simpang, jarak); }
  console.log(`     simpangan maks dari garis lurus = ${simpang.toFixed(1)} px (jarak ${d.toFixed(0)} px)`);
  assert.ok(simpang > 0.05 * d);
  const t = ps(j.tiba); assert.ok(Math.hypot((t.x - j.ke.x) * W, (t.y - j.ke.y) * H) < 1);
  assert.deepEqual(rencanaKursor(dari, langkah, W, H, { seed: 7, mulai: 5 }), rc);
  assert.notDeepEqual(rencanaKursor(dari, langkah, W, H, { seed: 8, mulai: 5 })[0].c1, rc[0].c1);
});
ok("ArcCursor: langkah kedua mulai dari titik akhir langkah pertama tanpa lompatan (<1 px)", () => {
  const a = ps(rc[1].mulai - 1), b = ps(rc[1].mulai);
  assert.ok(Math.hypot((b.x - a.x) * W, (b.y - a.y) * H) < 1.5);
});

// ---- DirectionalBlur pulse
ok("DirectionalBlurPulse: 3–4 frame aktif, puncak=1, nol di luar", () => {
  for (const frames of [3, 4]) {
    const akt: number[] = []; for (let f = 8; f < 20; f++) if (denyutBlur(f, { at: 10, frames }).aktif) akt.push(f);
    assert.equal(akt.length, frames); assert.equal(akt[0], 10);
    const a = Array.from({ length: frames }, (_, k) => amplopDenyut(k, frames)); dekat(Math.max(...a), 1);
    assert.equal(denyutBlur(9, { at: 10, frames }).amount, 0); assert.equal(denyutBlur(10 + frames, { at: 10, frames }).amount, 0);
  }
  assert.equal(denyutBlur(10, { at: 10 }).angle, 0); assert.equal(denyutBlur(11, { at: 10, angle: 90 }).angle, 90);
});

// ---- Mosaic
ok("MosaicBlockReveal: selesai dalam 6–10 frame, semua blok terbuka, tutup tepat", () => {
  for (const d of [6, 8, 10]) for (let seed = 1; seed <= 25; seed++) {
    const b = susunMosaik({ lebar: W, tinggi: H, seed, durasi: d });
    const eff = durasiEfektifMosaik(b); assert.ok(eff <= d && eff >= 6 - 1 && b.every((x) => x.mulai >= 0), `d${d} seed${seed} eff${eff}`);
    assert.equal(Math.max(...b.map((x) => x.mulai)) + 2, d);
    const luas = b.reduce((s, x) => s + x.w * x.h, 0); dekat(luas, W * H, 1);
  }
  assert.equal(jepitDurasiMosaik(3), 6); assert.equal(jepitDurasiMosaik(30), 10); assert.equal(jepitDurasiMosaik(8), 8);
});
ok("MosaicBlockReveal: asimetris (lebar kolom/tinggi baris tak sama), deterministik, seed berbeda → susunan berbeda", () => {
  const a = susunMosaik({ lebar: W, tinggi: H, seed: 3 }), a2 = susunMosaik({ lebar: W, tinggi: H, seed: 3 }), c = susunMosaik({ lebar: W, tinggi: H, seed: 4 });
  assert.deepEqual(a, a2); assert.notDeepEqual(a, c);
  const lebar = new Set(a.map((x) => Math.round(x.w))); assert.ok(lebar.size >= 4, `variasi lebar ${lebar.size}`);
  const simetris = susunMosaik({ lebar: W, tinggi: H, seed: 3, asimetri: 0 }); assert.equal(new Set(simetris.map((x) => Math.round(x.w))).size, 1);
});

// ---- Punch / track
ok("TalkingHeadPunchIn: skala di [1, puncak], puncak tercapai di frame beat+naik, kembali ke 1; default 105–110 %", () => {
  const o = { beat: [30, 70] };
  assert.equal(skalaPunch(29, o), 1); dekat(skalaPunch(30 + 4, o), 1.07, 1e-9); dekat(skalaPunch(30 + 4 + 16, o), 1, 1e-9);
  for (let f = 0; f < 120; f++) { const s = skalaPunch(f, o); assert.ok(s >= 1 && s <= 1.07 + 1e-9); }
  assert.ok(skalaPunch(34, o) >= 1.05 && skalaPunch(34, o) <= 1.10);
  dekat(skalaPunch(34, { beat: [30], puncak: 1.1 }), 1.1, 1e-9);
  assert.ok(skalaPunch(32, { beat: [30, 31] }) <= 1.07 + 1e-9);
});
ok("TalkingHeadProgressTrack: posisi rel berpindah halus ke langkah aktif dan ditahan", () => {
  const L = [{ label: "a", dari: 0 }, { label: "b", dari: 100 }, { label: "c", dari: 200 }];
  assert.equal(posisiRel(50, L).aktif, 0); dekat(posisiRel(50, L).posisi, 0);
  const m = posisiRel(104, L); assert.equal(m.aktif, 1); assert.ok(m.posisi > 0 && m.posisi < 1);
  dekat(posisiRel(130, L).posisi, 1); dekat(posisiRel(130, L).isi, 0.5); dekat(posisiRel(999, L).isi, 1);
});

console.log(`\n${n} uji lulus`);
