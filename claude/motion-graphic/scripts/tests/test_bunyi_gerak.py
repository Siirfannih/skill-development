#!/usr/bin/env python3
"""Tes "bunyi mengikuti jenis gerak" (KEPUTUSAN #24 usulan) di turunkan_cue.py: goresan pensil hanya untuk animasi menulis.

R14 Tuntunly: tulisan tangan dianimasikan pop (clip-path + scale 0,84 -> 1 + rotasi, 0,17 dtk), kelas teks.blok_muncul,
diberi d_pensil/i_pensil/h_pen/j_pen/c_tangan (kelas tick). Tidak ada cek apa pun. Sekarang: pemilih tidak memilih goresan
untuk event yang tidak menulis selama ada berkas lain, dan --periksa mencetak PERINGATAN (indera, bukan penolak).
Opsional: MG_UJI_R14_QC (folder qc_r14: cues.json, events.json, sfx_katalog.json) -> cue goresan R14 diberi peringatan.
"""
import json, os, re, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(AKAR, "scripts", "audio")); sys.path.insert(0, HERE)
import turunkan_cue as tc  # noqa: E402
from test_audio_v3 import ev, events_uji, katalog_uji  # noqa: E402

SPEC = tc.muat_kelas()
TURUNKAN = os.path.join(AKAR, "scripts", "audio", "turunkan_cue.py")


def kat_pensil(dengan_tick_lain=True):
    tambah = {f"d_pensil{i}.wav": {"path": f"/x/tick/d_pensil{i}.wav", "kelas": "tick", "varian_grup": "tick", "puncak_ms": 15,
                                    "onset_ms": 5, "durasi": 0.3, "lufs_s": -20.0, "isi_tengah_db": -4.0} for i in range(3)}
    tambah.update({f"gores{i}.wav": {"path": f"/x/gores/gores{i}.wav", "kelas": "gores", "varian_grup": "gores", "puncak_ms": 40,
                                      "onset_ms": 10, "durasi": 0.8, "lufs_s": -20.0, "isi_tengah_db": -4.0} for i in range(3)})
    k = katalog_uji(**tambah)
    if not dengan_tick_lain:
        k["berkas"] = {n: m for n, m in k["berkas"].items() if not n.startswith("tick")}
    return k


class BunyiGerak(unittest.TestCase):
    def test_pop_teks_tidak_diberi_goresan_bila_ada_tick_lain(self):
        e = events_uji([ev(f"t{i}", 48 + 24 * i, "teks.blok_muncul", "teks", props=["clipPath", "rotation", "scale"]) for i in range(4)])
        cues, err = tc.turunkan(e, kat_pensil(), SPEC)
        self.assertEqual(err, [])
        self.assertFalse(any(tc.berkas_gores(c["berkas"], kat_pensil()["berkas"][c["berkas"]]) for c in cues), [c["berkas"] for c in cues])

    def test_goresan_pada_event_bukan_tulis_diperingatkan_bukan_ditolak(self):
        """Negatif R14: katalog hanya punya tick pensil -> dulu dipakai diam-diam; kini tetap dipakai + PERINGATAN."""
        e = events_uji([ev("t1", 48, "teks.blok_muncul", "teks", props=["clipPath", "rotation", "scale"])])
        info = []
        cues, err = tc.turunkan(e, kat_pensil(dengan_tick_lain=False), SPEC, peringatan=info)
        self.assertEqual(err, [])
        self.assertTrue(cues[0]["berkas"].startswith("d_pensil"))
        self.assertTrue(any(x.startswith("bunyi-gerak:") and "goresan" in x for x in info), info)

    def test_teks_tulis_diberi_goresan_sepanjang_menulis(self):
        e = events_uji([ev("w1", 48, "teks.tulis", "teks", durasi_gerak=0.6, props=["clipPath"])])
        info = []
        cues, err = tc.turunkan(e, kat_pensil(), SPEC, peringatan=info)
        self.assertEqual(err, [])
        self.assertEqual(cues[0]["kelas_sfx"], "gores")
        self.assertGreaterEqual(cues[0]["durasi"], 0.6 - 1e-6)  # goresan selama tulisan ditulis
        self.assertEqual(info, [])

    def test_teks_tulis_yang_di_scale_diperingatkan(self):
        e = events_uji([ev("w1", 48, "teks.tulis", "teks", durasi_gerak=0.17, props=["clipPath", "rotation", "scale"])])
        info = []
        _, err = tc.turunkan(e, kat_pensil(), SPEC, peringatan=info)
        self.assertEqual(err, [])
        self.assertTrue(any("pop" in x and "teks.tulis" in x for x in info), info)

    def test_huruf_melayang_bunyi_udara(self):
        e = events_uji([ev("m1", 48, "teks.huruf_melayang", "teks", v_max_frame=50, durasi_gerak=0.5)])
        cues, err = tc.turunkan(e, kat_pensil(), SPEC)
        self.assertEqual(err, [])
        self.assertIn(cues[0]["kelas_sfx"], ("swell", "whoosh_pendek"))

    def test_cli_periksa_mencetak_peringatan_dan_keluar_0(self):
        import tempfile
        d = tempfile.mkdtemp()
        e = events_uji([ev("t1", 48, "teks.blok_muncul", "teks")]); kat = kat_pensil(dengan_tick_lain=False)
        cues, _ = tc.turunkan(e, kat, SPEC)
        for n, o in (("ev", e), ("kat", kat), ("cues", {"cues": cues})):
            json.dump(o, open(f"{d}/{n}.json", "w"))
        r = subprocess.run([sys.executable, TURUNKAN, "--periksa", f"{d}/cues.json", "--events", f"{d}/ev.json", "--katalog",
                            f"{d}/kat.json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PERINGATAN: bunyi-gerak", r.stdout)


import shutil, tempfile  # noqa: E402
from test_gesekan_r14 import ADA_NODE, EXPORT, cari_gsap  # noqa: E402

CDN = re.compile(r'<script src="https://cdn\.jsdelivr\.net/npm/gsap@[^"]+"[^>]*></script>')


@unittest.skipUnless(ADA_NODE and os.environ.get("MG_UJI_PUPPETEER") and cari_gsap(),
                     "butuh node + MG_UJI_PUPPETEER (Chrome via CHROME/CHROMIUM_PATH) + gsap.min.js lokal (MG_UJI_GSAP)")
class PresetTeksChrome(unittest.TestCase):
    """Preset E: adaptor HF diekspor di Chrome nyata -> satu event per kata, tanpa scale, bunyi sesuai jenis gerak."""

    def ekspor(self, pid):
        d = tempfile.mkdtemp(prefix=f"preset-{pid}-"); self.addCleanup(shutil.rmtree, d, True)
        html = open(os.path.join(AKAR, "pustaka", "hyperframes", pid, "index.html")).read()
        html = CDN.sub('<script src="gsap.min.js"></script>', html)
        open(os.path.join(d, "index.html"), "w").write(html)
        shutil.copy(cari_gsap(), os.path.join(d, "gsap.min.js"))
        r = subprocess.run(["bash", os.path.join(AKAR, "adaptor", "hyperframes", "pasang.sh"), d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        env = dict(os.environ, PUPPETEER_MODULE=os.environ["MG_UJI_PUPPETEER"])
        if not env.get("CHROME") and env.get("CHROMIUM_PATH"):
            env["CHROME"] = env["CHROMIUM_PATH"]
        r = subprocess.run(["node", EXPORT, os.path.join(d, "index.html"), "--fps", "24", "--out", os.path.join(d, "ev.json")],
                           capture_output=True, text=True, timeout=180, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.load(open(os.path.join(d, "ev.json")))

    def test_huruf_melayang_satu_event_tanpa_scale(self):
        doc = self.ekspor("teks-huruf-melayang"); ev = doc["events"]
        self.assertEqual([e["kelas"] for e in ev], ["teks.huruf_melayang"])
        self.assertFalse(any("scale" in p or "rotation" in p for p in ev[0].get("props", [])), ev[0])
        n = len("langkahkecil")  # 12 huruf, stagger 0,028 + 0,36
        self.assertAlmostEqual(ev[0]["durasi_gerak"], 0.36 + 0.028 * (n - 1), delta=0.01)
        doc["segmen"] = doc.get("segmen") or [{"t0": 0, "t1": 3, "jenis": "motion_graphic"}]
        cues, err = tc.turunkan(doc, kat_pensil(), SPEC)
        self.assertEqual(err, []); self.assertIn(cues[0]["kelas_sfx"], ("swell", "whoosh_pendek"))

    def test_tulis_tangan_satu_event_goresan_sepanjang_tulisan(self):
        doc = self.ekspor("teks-tulis-tangan"); ev = doc["events"]
        self.assertEqual([e["kelas"] for e in ev], ["teks.tulis"])
        self.assertEqual(ev[0].get("props"), ["clipPath"])
        self.assertAlmostEqual(ev[0]["durasi_gerak"], 0.055 * len("mudah"), delta=0.01)
        doc["segmen"] = doc.get("segmen") or [{"t0": 0, "t1": 3, "jenis": "motion_graphic"}]
        info = []; cues, err = tc.turunkan(doc, kat_pensil(), SPEC, peringatan=info)
        self.assertEqual(err, []); self.assertEqual(cues[0]["kelas_sfx"], "gores"); self.assertEqual(info, [])


QC = os.environ.get("MG_UJI_R14_QC")


@unittest.skipUnless(QC, "butuh MG_UJI_R14_QC (folder qc_r14 R14 Tuntunly)")
class DataR14(unittest.TestCase):
    def test_goresan_r14_pada_teks_pop_diperingatkan(self):
        info = []
        tc.periksa(json.load(open(f"{QC}/cues.json")), json.load(open(f"{QC}/events.json")),
                   json.load(open(f"{QC}/sfx_katalog.json")), SPEC, peringatan=info)
        g = [x for x in info if x.startswith("bunyi-gerak:")]
        self.assertGreaterEqual(len(g), 10, info[:5])  # 25+ cue teks.blok_muncul memakai pensil/pena/tangan


if __name__ == "__main__":
    unittest.main()
