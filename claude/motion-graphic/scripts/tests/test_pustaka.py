#!/usr/bin/env python3
"""Pustaka preset (paket I5): INDEX valid terhadap skema, semua path ada, preset siap punya demo + strip + events,
kelas event/SFX valid terhadap spec/sfx-kelas.json (I1), rentang kamera cocok dengan spec/kamera-preset.json (I2),
dan cek silang menolak preset rusak (uji negatif). Juga unit panen.py dan pabrik/ke_pustaka.py pada fixture.

Jalankan di PC (butuh jsonschema): ~/work/mg-venv/bin/python -m unittest claude/motion-graphic/scripts/tests/test_pustaka.py
"""
import copy, hashlib, json, os, re, subprocess, sys, unittest
from pathlib import Path

MG = Path(__file__).resolve().parents[2]
PUSTAKA = MG / "pustaka"
sys.path.insert(0, str(PUSTAKA))
sys.path.insert(0, str(MG / "pabrik"))
import indeks  # noqa: E402
import panen  # noqa: E402

try:
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None

SIAP_R14 = {"subtitle-albertusaxel", "teks-kinetik-raksasa", "teks-kinetik-belakang-subjek", "transisi-whip", "transisi-flash",
            "transisi-zoom-through", "transisi-cut-in-punch", "kamera-th-push-halus", "kamera-th-punch", "ui-kartu-25d"}


def semua():
    out = {}
    for berkas, d in indeks.semua_preset():
        assert Path(berkas).stem == d["id"], "nama berkas != id: %s" % berkas
        out[d["id"]] = d
    return out


@unittest.skipIf(jsonschema is None, "PASANG DULU: jsonschema")
class TestIndex(unittest.TestCase):
    def test_cek_cli_lulus(self):
        r = subprocess.run([sys.executable, str(PUSTAKA / "indeks.py"), "cek"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("LULUS", r.stdout)

    def test_index_valid_skema_dan_sinkron(self):
        skema = json.loads((PUSTAKA / "schema/preset.schema.json").read_text())
        idx = json.loads((PUSTAKA / "INDEX.json").read_text())
        jsonschema.Draft202012Validator(skema).validate(idx)
        self.assertEqual(idx["preset"], indeks.bangun_data()["preset"], "INDEX.json basi: jalankan indeks.py bangun")
        self.assertEqual(idx["jumlah"]["total"], len(idx["preset"]))

    def test_tiap_preset_valid_skema(self):
        skema = json.loads((PUSTAKA / "schema/preset.schema.json").read_text())
        v = jsonschema.Draft202012Validator({"$ref": "#/$defs/preset", "$defs": skema["$defs"]})
        for pid, d in semua().items():
            with self.subTest(pid):
                self.assertEqual([e.message for e in v.iter_errors(d)], [])


class TestPathDanDemo(unittest.TestCase):
    def test_semua_path_ada(self):
        for pid, d in semua().items():
            for eng, a in d.get("adaptor", {}).items():
                with self.subTest(pid=pid, adaptor=eng):
                    self.assertTrue((MG / a["path"]).exists(), a["path"])
            for s in d.get("sumber", []):
                if s["jenis"] in indeks.JENIS_BERKAS:
                    rel = s["rujukan"].split("#")[0].split()[0]
                    with self.subTest(pid=pid, sumber=rel):
                        self.assertTrue((MG / rel).exists(), rel)

    def test_r14_siap_dengan_demo_strip_events(self):
        d = semua()
        siap = {k for k, v in d.items() if v["status"] == "siap"}
        self.assertTrue(SIAP_R14 <= siap, "preset prioritas R14 belum siap: %s" % sorted(SIAP_R14 - siap))
        for pid in siap:
            demo = d[pid]["demo"]
            with self.subTest(pid):
                self.assertEqual(d[pid]["adaptor"]["hyperframes"]["status"], "jalan")
                mp4, strip, ev = MG / demo["mp4"], MG / demo["strip"], MG / demo["events"]
                self.assertGreater(mp4.stat().st_size, 10_000)
                self.assertEqual(strip.read_bytes()[:3], b"\xff\xd8\xff", "strip bukan JPEG")
                self.assertEqual(hashlib.md5(mp4.read_bytes()).hexdigest(), demo["md5_mp4"])
                self.assertIn("events", json.loads(ev.read_text()))

    def test_tidak_ada_fps_terkunci_di_adaptor_siap(self):
        for pid, d in semua().items():
            if d["status"] != "siap":
                continue
            with self.subTest(pid):
                self.assertIn("fps", d["parameter"], "fps harus parameter (tidak dikunci)")


class TestKelasI1I2(unittest.TestCase):
    def setUp(self):
        self.K = indeks.Kelas()
        self.kam = json.loads((MG / "spec/kamera-preset.json").read_text())

    def test_event_dan_sfx_valid_terhadap_i1(self):
        for pid, d in semua().items():
            for ev in d["events"]:
                with self.subTest(pid=pid, kelas=ev["kelas"]):
                    k = self.K.kanonik(ev["kelas"])
                    self.assertIsNotNone(k, "kelas tidak ada di spec/sfx-kelas.json")
                    self.assertTrue(set(ev.get("sfx", [])) <= self.K.sfx_boleh(k), ev.get("sfx"))

    def test_events_demo_sama_dengan_deklarasi(self):
        for pid, d in semua().items():
            if d["status"] != "siap":
                continue
            ada = {self.K.kanonik(e["kelas"]) for e in json.loads((MG / d["demo"]["events"]).read_text())["events"]}
            dek = {self.K.kanonik(e["kelas"]) for e in d["events"]}
            with self.subTest(pid):
                self.assertEqual(ada, dek)

    def test_rentang_kamera_ikut_i2(self):
        n = 0
        for pid, d in semua().items():
            for nama, p in d["parameter"].items():
                sa = p.get("sumber_angka", "")
                if sa.startswith("spec/kamera-preset.json#") and "rentang" in p:
                    kode, prm = sa.split("#")[1].split(".")[:2]
                    s = self.kam["preset"][kode]["durasi_dtk"] if prm == "durasi" else self.kam["preset"][kode]["parameter"][prm]
                    with self.subTest(pid=pid, param=nama):
                        self.assertEqual(p["rentang"], [s["min"], s["maks"]])
                    n += 1
        self.assertGreater(n, 5)


@unittest.skipIf(jsonschema is None, "PASANG DULU: jsonschema")
class TestNegatif(unittest.TestCase):
    """cek_preset harus menolak preset rusak (gerbang tidak boleh selalu lulus)."""

    def setUp(self):
        self.K, self.kam = indeks.Kelas(), json.loads((MG / "spec/kamera-preset.json").read_text())
        self.ev = jsonschema.Draft202012Validator(json.loads((MG / "spec/schema/events.schema.json").read_text()))
        self.dasar = semua()["kamera-th-push-halus"]

    def cek(self, d):
        return indeks.cek_preset(d, self.K, self.kam, jsonschema, self.ev)

    def test_dasar_lulus(self):
        self.assertEqual(self.cek(self.dasar), [])

    def test_kelas_tidak_dikenal(self):
        d = copy.deepcopy(self.dasar); d["events"][0]["kelas"] = "kamera.joget"
        self.assertTrue(any("tidak ada di spec/sfx-kelas.json" in e for e in self.cek(d)))

    def test_sfx_bukan_anggota_kelas(self):
        d = copy.deepcopy(self.dasar); d["events"][0]["sfx"] = ["riser"]
        self.assertTrue(any("bukan anggota kelas" in e for e in self.cek(d)))

    def test_rentang_kamera_dilonggarkan(self):
        d = copy.deepcopy(self.dasar); d["parameter"]["zoom"]["rentang"] = [1.0, 2.0]
        self.assertTrue(any("!= spec kamera" in e for e in self.cek(d)))

    def test_default_di_luar_rentang(self):
        d = copy.deepcopy(self.dasar); d["parameter"]["zoom"]["default"] = 1.5
        self.assertTrue(any("di luar rentang" in e for e in self.cek(d)))

    def test_siap_tanpa_demo(self):
        d = copy.deepcopy(self.dasar); d.pop("demo")
        self.assertTrue(self.cek(d))

    def test_path_hilang(self):
        d = copy.deepcopy(self.dasar); d["adaptor"]["hyperframes"]["path"] = "pustaka/hyperframes/tidak-ada/index.html"
        self.assertTrue(any("tidak ada" in e for e in self.cek(d)))

    def test_parameter_tanpa_variabel_hf(self):
        d = copy.deepcopy(self.dasar); d["parameter"]["hantu"] = {"tipe": "angka", "default": 1, "arti": "tidak ada di HF"}
        self.assertTrue(any("tanpa variabel HF" in e for e in self.cek(d)))

    def test_md5_demo_berubah(self):
        d = copy.deepcopy(self.dasar); d["demo"]["md5_mp4"] = "0" * 32
        self.assertTrue(any("md5" in e for e in self.cek(d)))


FIX_HTML = """<html><head><style>
:root { --a: 1; }
#blok { position: absolute; left: 10px; }
.kata { font: 800 40px Poppins; }
#lain { color: red; }
@font-face { font-family: X; src: url(assets/x.ttf); }
</style></head><body><div id="root" data-composition-id="main" data-width="1280" data-height="720">
<div id="lain">x</div>
<div id="blok" class="clip" data-start="2.5" data-duration="1.5"><span id="blok-w0" class="kata">halo</span><div><img src="assets/a.png"></div></div>
</div><script>
const tl = gsap.timeline({ paused: true });
tl.fromTo("#blok-w0", { y: 10 },
  { y: 0, duration: 0.2 }, 2.6);
tl.to("#lain", { x: 5 }, 0);
tl.set(".kata", { opacity: 1 }, 2.5);
</script></body></html>"""


class TestPanen(unittest.TestCase):
    def test_elemen_luar_bersarang(self):
        luar, buka = panen.elemen_luar(FIX_HTML, "blok")
        self.assertTrue(luar.startswith('<div id="blok"') and luar.endswith("</div></div>"))
        self.assertEqual(panen.atribut(buka, "data-start"), "2.5")
        self.assertEqual(panen.elemen_luar(FIX_HTML, "tidak-ada"), (None, None))

    def test_css_dan_gsap_yang_menyasar(self):
        sel = [s for s, _ in panen.aturan_css(FIX_HTML)]
        self.assertIn("#blok", sel); self.assertIn(".kata", sel)
        g = panen.baris_gsap(FIX_HTML, ["#blok", "#blok-w0", ".kata"])
        self.assertEqual(len(g), 2)
        self.assertIn("duration: 0.2", g[0])  # pernyataan multi-baris utuh
        self.assertFalse(any("#lain" in x for x in g))

    def test_kering_pada_fixture(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "index.html"; p.write_text(FIX_HTML)
            r = subprocess.run([sys.executable, str(PUSTAKA / "panen.py"), str(p), "blok", "--kering"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("2 pernyataan GSAP", r.stdout)
            r = subprocess.run([sys.executable, str(PUSTAKA / "panen.py"), str(p), "hilang", "--kering"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)


class TestPabrikKePustaka(unittest.TestCase):
    def test_props_zod_ke_variabel(self):
        import ke_pustaka
        src = """export const DemoPropsSchema = z.object({
  tokens: z.object({ teks: z.string(), huruf: z.string() }),
  kata: z.array(z.object({ teks: z.string(), mulai: z.number() })),
  ukuran: z.number().optional(),
  mode: z.enum(["a", "b"]).default("b"),
  aktif: z.boolean().default(true),
});
const x = p.ukuran ?? 0.07;"""
        v = {x["id"]: x for x in ke_pustaka.props_zod(src, "Demo")}
        self.assertEqual(v["tokens_teks"]["type"], "color")
        self.assertEqual(v["tokens_huruf"]["type"], "string")
        self.assertEqual(v["ukuran"]["default"], 0.07)
        self.assertEqual(v["mode"]["default"], "b")
        self.assertIs(v["aktif"]["default"], True)
        self.assertEqual(v["kata"]["default"], "[]")


@unittest.skipIf(jsonschema is None, "PASANG DULU: jsonschema")
class TestCariKontrakReadme(unittest.TestCase):
    """F005 (audit B): README pustaka: bawaan hanya preset siap; --semua melonggarkan status, bukan kata kunci."""

    def cari(self, *a, **k):
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            return [d for *_, d in indeks.cari(*a, **k)]

    def test_bawaan_hanya_siap(self):
        h = self.cari(["whip"])
        self.assertTrue(h)
        self.assertEqual({d["status"] for d in h}, {"siap"}, [d["id"] for d in h])
        self.assertEqual({d["status"] for d in self.cari([])}, {"siap"})

    def test_semua_tetap_memfilter_kata(self):
        self.assertEqual(self.cari(["zzzznonexistent"], semua=True), [])
        h = self.cari(["whip"], semua=True)
        self.assertTrue(any(d["status"] != "siap" for d in h))
        self.assertTrue(all("whip" in json.dumps(d).lower() for d in h))

    def test_status_eksplisit(self):
        self.assertEqual({d["status"] for d in self.cari([], status="kandidat")}, {"kandidat"})


@unittest.skipIf(jsonschema is None, "PASANG DULU: jsonschema")
class TestKePustakaDaftar(unittest.TestCase):
    """F004 (audit B): `ke_pustaka.py daftar --diff` harus memakai kontrak path indeks.py (relatif claude/motion-graphic,
    bukti di pustaka/bukti/diff/), dan r2h-lint.json galat (blockers -1) ditolak. Pustaka asli tidak disentuh:
    DIR_PRESET/INDEX diarahkan ke salinan sementara."""
    ID = "uji-fixb-sementara"

    def setUp(self):
        import argparse, shutil, tempfile
        import ke_pustaka
        self.kp, self.shutil = ke_pustaka, shutil
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(PUSTAKA / "preset", self.tmp / "preset")
        shutil.copyfile(PUSTAKA / "INDEX.json", self.tmp / "INDEX.json")
        self.asli = (indeks.DIR_PRESET, indeks.INDEX)
        indeks.DIR_PRESET, indeks.INDEX = str(self.tmp / "preset"), str(self.tmp / "INDEX.json")
        self.hf = PUSTAKA / "hyperframes" / self.ID
        self.hf.mkdir()
        var = [{"id": "durasi", "type": "number", "label": "durasi", "default": 1.0, "min": 0.5, "max": 2.0}]
        (self.hf / "index.html").write_text("<html data-composition-variables='%s'><body></body></html>" % json.dumps(var))
        self.diff_repo = PUSTAKA / "bukti" / "diff" / ("%s.summary.json" % self.ID)
        nama = json.loads((MG / "pabrik/registry.json").read_text())["komponen"][0]["nama"]
        self.a = argparse.Namespace(nama=nama, id=self.ID, diff=None, kelas=[], kategori="teks")

    def tearDown(self):
        indeks.DIR_PRESET, indeks.INDEX = self.asli
        self.shutil.rmtree(self.hf, ignore_errors=True)
        self.shutil.rmtree(self.tmp, ignore_errors=True)
        if self.diff_repo.exists():
            self.diff_repo.unlink()

    def daftar(self):
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            kode = self.kp.daftar(self.a)
        return kode, buf.getvalue()

    def summary(self, path):
        path.write_text(json.dumps({"ssim": {"mean": 0.97, "p05": 0.95}}))
        return path

    def test_diff_di_pustaka_bukti_diff_diterima(self):
        self.a.diff = str(self.summary(self.diff_repo))
        kode, out = self.daftar()
        self.assertEqual(kode, 0, out)
        d = json.loads((self.tmp / "preset" / ("%s.json" % self.ID)).read_text())
        self.assertEqual(d["diff"]["log"], "pustaka/bukti/diff/%s.summary.json" % self.ID)
        self.assertTrue(indeks.path_ada(d["diff"]["log"]))

    def test_diff_di_luar_repo_disalin_ke_pustaka_bukti_diff(self):
        self.a.diff = str(self.summary(self.tmp / "summary.json"))
        kode, out = self.daftar()
        self.assertEqual(kode, 0, out)
        d = json.loads((self.tmp / "preset" / ("%s.json" % self.ID)).read_text())
        self.assertEqual(d["diff"]["log"], "pustaka/bukti/diff/%s.summary.json" % self.ID)
        self.assertTrue(self.diff_repo.is_file())

    def test_r2h_lint_galat_ditolak(self):
        (self.hf / "r2h-lint.json").write_text(json.dumps({"blockers": -1, "warnings": -1, "findings": [], "galat": "crash"}))
        kode, out = self.daftar()
        self.assertEqual(kode, 1, out)
        self.assertFalse((self.tmp / "preset" / ("%s.json" % self.ID)).exists())

    def test_r2h_lint_log_relatif_akar_skill(self):
        (self.hf / "r2h-lint.json").write_text(json.dumps({"blockers": 0, "warnings": 2, "findings": []}))
        kode, out = self.daftar()
        self.assertEqual(kode, 0, out)
        d = json.loads((self.tmp / "preset" / ("%s.json" % self.ID)).read_text())
        self.assertEqual(d["r2h_lint"], {"blocker": 0, "peringatan": 2, "log": "pustaka/hyperframes/%s/r2h-lint.json" % self.ID})


class VersiHyperFrames(unittest.TestCase):
    """Satu sumber versi CLI: adaptor/hyperframes/VERSI. Tidak ada perintah npx untuk hyperframes tanpa versi; versi lain hanya boleh
    di catatan bukti diff lama (field "alat" preset/INDEX dan TRANSLATION_NOTES yang mencatat CLI saat diff dijalankan).
    adaptor/hyperframes/lint/ dikecualikan sementara: dikerjakan paket lain (pin menyusul di sana)."""

    LEWATI = ("adaptor/hyperframes/lint/",)
    SEJARAH = re.compile(r'"alat": "npx hyperframes@[0-9.]+ diff')

    def berkas(self):
        r = subprocess.run(["git", "ls-files", "-z"], cwd=MG, capture_output=True, text=True)
        if r.returncode != 0:
            self.skipTest("bukan checkout git")
        for rel in r.stdout.split("\0"):
            if rel and not rel.startswith(self.LEWATI) and rel.endswith((".md", ".py", ".sh", ".html", ".json", ".js", ".ts")):
                p = MG / rel
                if p.is_file():
                    yield rel, p.read_text(encoding="utf-8", errors="replace")

    def test_versi_tunggal(self):
        self.assertRegex(indeks.HF_VERSI, r"^\d+\.\d+\.\d+$")
        self.assertEqual(indeks.HF_NPX, "npx hyperframes@" + indeks.HF_VERSI)

    def test_tanpa_npx_hyperframes_tanpa_versi(self):
        salah = []
        for rel, s in self.berkas():
            for i, baris in enumerate(s.splitlines(), 1):
                if re.search(r"npx (-y )?hyperframes(?!@)\b", baris):
                    salah.append("%s:%d" % (rel, i))
                for m in re.finditer(r"npx (?:-y )?hyperframes@([0-9.]+)", baris):
                    if m.group(1) != indeks.HF_VERSI and not self.SEJARAH.search(baris):
                        salah.append("%s:%d versi %s" % (rel, i, m.group(1)))
        self.assertEqual(salah, [])


if __name__ == "__main__":
    unittest.main()
