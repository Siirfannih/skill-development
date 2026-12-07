// uji-tata-letak.ts — uji mandiri fungsi murni (tanpa Remotion). Jalankan:
//   node_modules/.bin/esbuild scripts/remotion/ae-primitives/tata-letak/uji-tata-letak.ts --bundle --platform=node --outfile=$TMPDIR/uji.cjs && node $TMPDIR/uji.cjs
// (dari claude/motion-graphic; bundel cukup menarik rentangFrame, faceAware, tema.)
import assert from "node:assert/strict";
import { jadwalSwap, rapatkanKeluar, validasiJadwal } from "./rentangFrame";
import { hitungFaceAware } from "./faceAware";
import { buatTema } from "../../../../pabrik/tema";

let n = 0;
const ok = (nama: string, f: () => void) => { f(); n++; console.log("OK  " + nama); };

ok("jadwalSwap: keluar selesai <= masuk mulai", () => {
  const j = jadwalSwap(100, 10, 0, 12);
  assert.ok(j.keluar.selesai <= j.masuk.mulai);
  assert.deepEqual(j.keluar, { mulai: 100, selesai: 110 });
});
ok("validasiJadwal: tumpang area sama dilaporkan (kasus 'Benar' di atas 'salah')", () => {
  const v = validasiJadwal([
    { id: "salah", area: "badge", tampil: { mulai: 0, selesai: 268.4 + 10 } },
    { id: "benar", area: "badge", tampil: { mulai: 268.4, selesai: 300 } },
  ]);
  assert.equal(v.length, 1); assert.equal(v[0].kode, "TUMPANG_AREA_SAMA");
});
ok("validasiJadwal: jadwal swap bersih lulus", () => {
  const j = jadwalSwap(100, 10, 0, 12);
  assert.deepEqual(validasiJadwal([
    { id: "a", area: "x", tampil: { mulai: 0, selesai: j.keluar.selesai } },
    { id: "b", area: "x", tampil: { mulai: j.masuk.mulai, selesai: 200 } },
  ]), []);
});
ok("validasiJadwal: area berbeda boleh bersamaan", () => {
  assert.deepEqual(validasiJadwal([{ id: "a", area: "kiri", tampil: { mulai: 0, selesai: 50 } }, { id: "b", area: "kanan", tampil: { mulai: 10, selesai: 60 } }]), []);
});
ok("validasiJadwal: wipe melampaui batas klip dasar (270,157 dtk vs 270,17 dtk @30fps)", () => {
  const v = validasiJadwal([{ id: "C2-split", area: "split", terikatDasar: true, tampil: { mulai: 7754, selesai: Math.round(270.157 * 30) } }], { batasKlipDasar: Math.round(270.17 * 30) });
  assert.deepEqual(v, []); // 8105 <= 8105: dibulatkan sama; versi 11 frame setelahnya yang gagal:
  const v2 = validasiJadwal([{ id: "x", area: "split", terikatDasar: true, tampil: { mulai: 0, selesai: 8110 } }], { batasKlipDasar: 8105 });
  assert.equal(v2[0].kode, "MELAMPAUI_BATAS_KLIP_DASAR");
});
ok("rapatkanKeluar: dirapatkan ke batas", () => {
  assert.deepEqual(rapatkanKeluar(300, 11, 295), { mulai: 284, selesai: 295 });
  assert.deepEqual(rapatkanKeluar(300, 11), { mulai: 289, selesai: 300 });
});
ok("faceAware: kotak wajah footage nyata -> panel dari wajah, zoom <= 1,25, napas cukup, bukan 760 literal", () => {
  const r = hitungFaceAware({ lebarFrame: 1920, tinggiFrame: 1080, sumberLebar: 1920, sumberTinggi: 1080, wajah: { x0: 0.388, y0: 0.125, x1: 0.62, y1: 0.64 } });
  console.log("    ", JSON.stringify({ panel: r.lebarPanel, zoom: +r.zoom.toFixed(3), napas: r.napas, lolos: r.lolos, catatan: r.catatan }));
  assert.ok(r.zoom <= 1.25); assert.ok(r.lolos);
  assert.ok(r.napas.kiri >= 0.35 * (r.wajahDiPanel.x1 - r.wajahDiPanel.x0) - 0.5);
});
ok("faceAware: wajah terlalu lebar untuk panel maks -> lolos:false (saran ganti layout), zoom tidak naik", () => {
  const r = hitungFaceAware({ lebarFrame: 1920, tinggiFrame: 1080, sumberLebar: 1920, sumberTinggi: 1080, wajah: { x0: 0.2, y0: 0.1, x1: 0.8, y1: 0.9 } });
  assert.equal(r.lolos, false); assert.ok(r.zoom <= 1.25);
});
ok("faceAware: zoomMaks bisa diatur", () => {
  const r = hitungFaceAware({ lebarFrame: 1920, tinggiFrame: 1080, sumberLebar: 1920, sumberTinggi: 1080, wajah: { x0: 0.45, y0: 0.2, x1: 0.55, y1: 0.5 }, zoomMaks: 1.1 });
  assert.ok(r.zoom <= 1.1 + 1e-9);
});
// dosa-ok: warna brand contoh uji, bukan bawaan library
const brand = { sumber: "brand contoh uji", warna: { aksen: "#D2461C", latar: "#F4F1EA", teks: "#1B1A17" }, huruf: { judul: { keluarga: "Fraunces" }, isi: { keluarga: "Inter" } } };
ok("buatTema: brand lengkap -> token semantik terisi, netral diturunkan", () => {
  const t = buatTema(brand);
  // dosa-ok: warna asersi nilai brand contoh uji
  assert.equal(t.accentPrimary, "#D2461C"); assert.equal(t.ink, "#1B1A17"); assert.equal(t.tipografi.display, "Fraunces");
  assert.match(t.surfaceAlt, /^#[0-9A-F]{6}$/);
});
ok("buatTema: aksen '?' / hilang -> melempar TEMA_TANPA_BRAND (tanpa biru bawaan)", () => {
  assert.throws(() => buatTema({ ...brand, warna: { ...brand.warna, aksen: "?" } }), /TEMA_TANPA_BRAND/);
  assert.throws(() => buatTema({ ...brand, warna: { latar: "#fff", teks: "#000" } as any }), /TEMA_TANPA_BRAND/);
  assert.throws(() => buatTema({ ...brand, sumber: "" }), /TEMA_TANPA_BRAND/);
});
// dosa-ok: warna uji penolakan warna bawaan lama (bukan dipakai)
ok("buatTema: #2E5BFF (bawaan lama) ditolak kecuali diizinkan eksplisit", () => {
  // dosa-ok: warna uji penolakan warna bawaan lama
  assert.throws(() => buatTema({ ...brand, warna: { ...brand.warna, aksen: "#2E5BFF" } }), /TEMA_WARNA_BAWAAN_LAMA/);
  // dosa-ok: warna uji izin eksplisit warna bawaan lama
  assert.equal(buatTema({ ...brand, warna: { ...brand.warna, aksen: "#2E5BFF" } }, { izinkan: ["#2E5BFF"] }).accentPrimary, "#2E5BFF");
});
ok("buatTema: preset hanya mengubah tipografi/radius/ruang aman, warna tetap brand", () => {
  const t = buatTema(brand, { preset: { radius: { kartu: 8, tombol: 4 }, tipografi: { display: "X", body: "Y" } } });
  // dosa-ok: warna asersi nilai brand contoh uji
  assert.equal(t.radius.kartu, 8); assert.equal(t.accentPrimary, "#D2461C");
});
console.log(`${n} uji lulus`);
