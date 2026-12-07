// uji-tema.ts — uji mandiri preset opsional di pabrik/tema.ts (fungsi murni, tanpa Remotion). Jalankan dari claude/motion-graphic:
//   node_modules/.bin/esbuild pabrik/uji-tema.ts --bundle --platform=node --outfile=$TMPDIR/uji-tema.cjs && node $TMPDIR/uji-tema.cjs
import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { buatTema, temaDariProyek, PRESETS, NAMA_PRESET, FONT_DI_REPO, frame30, type NamaPreset, type Tema } from "./tema";
import type { TokenTata } from "../scripts/remotion/ae-primitives/tata-letak/token";

const MG = process.cwd();
let n = 0;
const ok = (nama: string, f: () => void) => { f(); n++; console.log("OK  " + nama); };

const brand = { sumber: "BRAND.md", warna: { aksen: "#D2461C", latar: "#F4F1EA", teks: "#1B1A17" }, huruf: { judul: { keluarga: "Fraunces" }, isi: { keluarga: "Manrope" } } };
const brandLain = { ...brand, warna: { aksen: "#1F9D6B", latar: "#FFFFFF", teks: "#111111" } };
const HEX = /^#[0-9A-F]{6}$/;

ok("tanpa preset: sama dengan W1 (tidak ada kunci preset, huruf dari brand)", () => {
  const t = buatTema(brand);
  for (const k of ["preset", "permukaan", "aksenTipe", "ukuranTipe", "gerak", "tataLetakTH", "belumDitentukan"] as const) assert.equal(t[k], undefined, k);
  assert.deepEqual(t.tipografi, { display: "Fraunces", body: "Manrope", accentFont: undefined });
  assert.equal(t.surface, "#F4F1EA");
  assert.deepEqual(t.radius, { kartu: 24, tombol: 12 });
});

for (const nama of NAMA_PRESET) {
  ok(`${nama}: token lengkap dan aksen dari brand`, () => {
    const t = buatTema(brand, { preset: nama });
    assert.equal(t.preset, nama);
    assert.equal(t.accentPrimary, "#D2461C");
    for (const k of ["surface", "surfaceAlt", "ink", "inkMuted", "line"] as const) assert.match(t[k], HEX, k);
    assert.ok(t.tipografi.display && t.tipografi.body);
    assert.ok(t.permukaan && t.aksenTipe && t.ukuranTipe && t.gerak && t.tataLetakTH);
    const p = t.permukaan!;
    assert.match(p.ground, HEX); assert.match(p.groundGelap, HEX);
    for (const v of [p.grain, p.halftoneOpacity, p.gridOpacity, p.wash.opacity]) assert.ok(v >= 0 && v <= 1);
    assert.ok(p.grain <= 0.05);
    const g = t.gerak!;
    assert.ok(g.masuk30 > 0 && g.keluar30 > 0 && g.stagger30 >= 0 && g.ritmeCutPerMenit > 0);
    assert.ok(g.rujukKomponen.length > 0);
    const tk: TokenTata = t; void tk; // memenuhi bentuk yang dibaca komponen tata-letak
  });
  ok(`${nama}: wash dari AKSEN brand, berubah mengikuti brand`, () => {
    const a = buatTema(brand, { preset: nama }).permukaan!.wash.warna;
    const b = buatTema(brandLain, { preset: nama }).permukaan!.wash.warna;
    assert.match(a, /^rgba\(210,70,28,/); assert.match(b, /^rgba\(31,157,107,/);
  });
}

ok("preset tidak membawa warna aksen referensi (tidak ada kunci aksen, hex hanya di `netral`)", () => {
  const terlarang = ["#D97757", "#D77657", "#D46C4F", "#D67C61", "#0D83F0", "#F0C9E0", "#CF8FA3", "#8F79D3", "#9D85F3", "#6F58B0", "#2E5BFF", "#F97066"];
  const json = JSON.stringify(PRESETS).toUpperCase();
  for (const h of terlarang) assert.ok(!json.includes(h), `${h} bocor di PRESETS`);
  for (const nama of NAMA_PRESET) {
    const d = PRESETS[nama] as unknown as Record<string, unknown>;
    assert.ok(!Object.keys(d).some((k) => /aksen|accent/i.test(k) && k !== "aksenTipe"), `${nama} punya kunci aksen`);
    const tanpaNetral = JSON.stringify({ ...d, netral: undefined });
    assert.ok(!/#[0-9a-fA-F]{3,8}\b/.test(tanpaNetral), `${nama}: hex di luar netral`);
  }
});

ok("netral bawaan dari brand; netral:'preset' memakai netral preset tetapi aksen tetap brand", () => {
  const a = buatTema(brand, { preset: "EDITORIAL_SAAS" });
  assert.equal(a.surface, "#F4F1EA"); assert.equal(a.ink, "#1B1A17");
  const b = buatTema(brand, { preset: "EDITORIAL_SAAS", netral: "preset" });
  assert.equal(b.surface, "#F5F0F2"); assert.equal(b.ink, "#261D1B"); assert.equal(b.permukaan!.groundGelap, "#403127");
  assert.equal(b.accentPrimary, "#D2461C");
  assert.throws(() => buatTema(brand, { preset: "EDITORIAL_SAAS", netral: "x" as any }), /TEMA_OPSI_TIDAK_VALID/);
});

ok("campuran preset ditolak: array, nama gabungan, spasi/koma", () => {
  assert.throws(() => buatTema(brand, { preset: ["EDITORIAL_SAAS", "CLEAN_EDUCATOR"] as any }), /TEMA_PRESET_CAMPUR/);
  for (const s of ["EDITORIAL_SAAS+CLEAN_EDUCATOR", "EDITORIAL_SAAS,TACTILE_CREATOR", "EDITORIAL_SAAS CLEAN_EDUCATOR", "A|B", "A/B"]) {
    assert.throws(() => buatTema(brand, { preset: s as any }), /TEMA_PRESET_CAMPUR/, s);
  }
});

ok("nama preset tak dikenal / nama prototype ditolak", () => {
  assert.throws(() => buatTema(brand, { preset: "ZEEL" as any }), /TEMA_PRESET_TIDAK_DIKENAL/);
  assert.throws(() => buatTema(brand, { preset: "constructor" as any }), /TEMA_PRESET_TIDAK_DIKENAL/);
  assert.throws(() => buatTema(brand, { preset: "" as any }), /TEMA_PRESET_TIDAK_DIKENAL/);
});

ok("tanpa brand tetap TEMA_TANPA_BRAND, juga dengan preset", () => {
  for (const nama of NAMA_PRESET) {
    assert.throws(() => buatTema({ ...brand, warna: { ...brand.warna, aksen: "?" } }, { preset: nama }), /TEMA_TANPA_BRAND/);
    assert.throws(() => buatTema({ ...brand, warna: { latar: "#fff", teks: "#000" } as any }, { preset: nama }), /TEMA_TANPA_BRAND/);
    assert.throws(() => buatTema({ ...brand, sumber: "" }, { preset: nama }), /TEMA_TANPA_BRAND/);
  }
  assert.throws(() => buatTema(undefined as any, { preset: "CLEAN_EDUCATOR" }), /TEMA_TANPA_BRAND/);
  assert.throws(() => buatTema({ ...brand, warna: { ...brand.warna, aksen: "#2E5BFF" } }, { preset: "CLEAN_EDUCATOR" }), /TEMA_WARNA_BAWAAN_LAMA/);
});

ok("koreksi W0c: rasio aksen italic EDITORIAL_SAAS ~1,03em (bukan 1,14)", () => {
  const a = PRESETS.EDITORIAL_SAAS.aksenTipe;
  assert.equal(a.peran, "italic"); assert.ok(a.rasioEm >= 1.0 && a.rasioEm <= 1.05);
});

ok("progress track hanya CLEAN_EDUCATOR; utama/cadangan tata letak dikenal", () => {
  const nama: NamaPreset[] = [...NAMA_PRESET];
  for (const k of nama) {
    const th = PRESETS[k].tataLetakTH;
    assert.equal(th.progressTrack !== undefined, k === "CLEAN_EDUCATOR", k);
    for (const l of [th.utama, ...th.cadangan]) assert.ok(["FloatingCard", "FaceAwareSplit", "FullStageCutaway"].includes(l));
    assert.ok(!th.cadangan.includes(th.utama));
  }
  assert.equal(PRESETS.CLEAN_EDUCATOR.tataLetakTH.progressTrack!.komponen, "TalkingHeadProgressTrack");
});

ok("font preset hanya yang ada di fonts/ (daftar sinkron dengan folder); tulisan tangan = belum ditentukan", () => {
  const slug = (s: string) => s.toLowerCase().replace(/\s+/g, "-");
  const folder = readdirSync(join(MG, "fonts"), { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort();
  assert.deepEqual([...FONT_DI_REPO].map(slug).sort(), folder);
  for (const k of NAMA_PRESET) {
    const tp = PRESETS[k].tipografi;
    for (const f of [tp.display, tp.body, tp.accentFont, tp.mono]) if (f) assert.ok(FONT_DI_REPO.includes(f), `${k}: ${f} tidak ada di fonts/`);
  }
  const t = buatTema(brand, { preset: "TACTILE_CREATOR" });
  assert.equal(t.tipografi.accentFont, undefined);
  assert.equal(t.aksenTipe!.belumDitentukan, true);
  assert.ok(FONT_DI_REPO.includes(t.aksenTipe!.fallback!.font));
  assert.ok(t.belumDitentukan && t.belumDitentukan.length === 1);
  assert.equal(buatTema(brand, { preset: "EDITORIAL_SAAS" }).belumDitentukan, undefined);
});

ok("nama kurva preset ada di toolkit/gerak/curves.ts", () => {
  const src = readFileSync(join(MG, "toolkit/gerak/curves.ts"), "utf8");
  const blok = src.slice(src.indexOf("export const CURVE"), src.indexOf("} as const;", src.indexOf("export const CURVE")));
  const kunci = [...blok.matchAll(/^\s{2}(\w+):\s*Easing\.bezier/gm)].map((m) => m[1]);
  assert.ok(kunci.length >= 7);
  for (const k of NAMA_PRESET) {
    const g = PRESETS[k].gerak;
    for (const c of [g.kurvaMasuk, g.kurvaKeluar, g.kurvaKamera]) assert.ok(kunci.includes(c), `${k}: kurva ${c}`);
  }
});

ok("huruf dari brand dipertahankan dengan hurufDariBrand; penimpa radius menang", () => {
  const t = buatTema(brand, { preset: "CLEAN_EDUCATOR", hurufDariBrand: true, penimpa: { radius: { kartu: 30, tombol: 15 } } });
  assert.equal(t.tipografi.display, "Fraunces"); assert.deepEqual(t.radius, { kartu: 30, tombol: 15 });
  const d = buatTema(brand, { preset: "CLEAN_EDUCATOR" });
  assert.equal(d.tipografi.display, "Inter"); assert.deepEqual(d.radius, { kartu: 16, tombol: 10 });
});

ok("gaya W1 (objek penimpa) dan adaptor temaDariProyek masih jalan", () => {
  const t = buatTema(brand, { preset: { radius: { kartu: 8, tombol: 4 }, tipografi: { display: "X", body: "Y" } } });
  assert.equal(t.radius.kartu, 8); assert.equal(t.accentPrimary, "#D2461C"); assert.equal(t.preset, undefined);
  const proyek = { MEREK: { primer: "#D2461C", latar: "#F4F1EA" }, NETRAL: { tinta: "#1B1A17" }, HURUF: { keluarga: { judul: "Fraunces", isi: "Manrope" } }, RADIUS: { kartu: 9, tombol: 5 } };
  assert.equal(temaDariProyek(proyek, "p").radius.kartu, 9);
  const p2 = temaDariProyek(proyek, "p", { preset: "EDITORIAL_SAAS" });
  assert.equal(p2.radius.kartu, 9); assert.equal(p2.preset, "EDITORIAL_SAAS");
});

ok("tema hasil tidak berbagi referensi dengan PRESETS (mutasi aman)", () => {
  const t: Tema = buatTema(brand, { preset: "EDITORIAL_SAAS" });
  t.gerak!.drift.aktif = false; t.gerak!.rujukKomponen.push("X"); t.tataLetakTH!.cadangan.push("FaceAwareSplit"); t.tipografi.display = "Z";
  assert.equal(PRESETS.EDITORIAL_SAAS.gerak.drift.aktif, true);
  assert.ok(!PRESETS.EDITORIAL_SAAS.gerak.rujukKomponen.includes("X"));
  assert.deepEqual(PRESETS.EDITORIAL_SAAS.tataLetakTH.cadangan, ["FloatingCard"]);
  assert.equal(PRESETS.EDITORIAL_SAAS.tipografi.display, "Instrument Serif");
});

ok("frame30: konversi fps, stagger 0 tetap 0", () => {
  assert.equal(frame30(18, 30), 18); assert.equal(frame30(18, 60), 36); assert.equal(frame30(8, 24), 6);
  assert.equal(frame30(0, 24), 0); assert.equal(frame30(1, 6), 1);
});

console.log(`${n} uji lulus`);
