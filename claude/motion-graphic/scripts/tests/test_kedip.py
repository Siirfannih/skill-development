#!/usr/bin/env python3
"""Tes meteran kedip (scripts/gerbang/kedip.py): flash/dip 1-2 frame di seluruh render.

Kasus dari R14 Tuntunly: flash yang jatuh tepat di titik potong (142 > 188 > 64) lolos tanda KEDIP frame_audit.py
dan lolos G12 karena hanya timestamp keluhan K01 yang diperiksa. Video sintetis (ffmpeg rawvideo), tanpa data proyek.
Opsional: MG_UJI_R13 (MP4 R13) -> flash 13,125 dtk dan 69,5 dtk wajib tertangkap.
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(os.path.dirname(HERE), "gerbang")
KEDIP = os.path.join(G, "kedip.py")
PY = sys.executable
sys.path.insert(0, G)


def ada_numpy():
    try:
        import numpy  # noqa: F401
        return True
    except ImportError:
        return False


ADA_MEDIA = shutil.which("ffmpeg") is not None and ada_numpy()


def video_luma(path, lumas, fps=24, W=160, H=90):
    """Satu frame per nilai luma (abu-abu rata) + derau kecil supaya codec tidak meratakan semuanya."""
    import numpy as np
    rng = np.random.default_rng(7)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
                          "-r", str(fps), "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "12", path],
                         stdin=subprocess.PIPE)
    for v in lumas:
        f = np.clip(v + rng.integers(-2, 3, (H, W)), 0, 255).astype(np.uint8)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    assert p.returncode == 0


def jalan(*arg):
    return subprocess.run([PY, KEDIP, *arg], capture_output=True, text=True)


class LogikaCari(unittest.TestCase):
    """cari_kedip murni (tanpa media)."""

    def setUp(self):
        from kedip import cari_kedip
        self.cari = cari_kedip

    def test_flash_di_titik_potong_tertangkap(self):
        y = [142] * 5 + [188] + [64] * 5  # data R13/R14 f315: terang 1 f lalu potong ke adegan gelap
        k = self.cari(y, 24)
        self.assertEqual([(x["f"], x["n"], x["arah"]) for x in k], [(5, 1, "TERANG")])

    def test_dip_inversi_k01_tertangkap(self):
        k = self.cari([140] * 4 + [109] + [138] * 4, 24)  # K01 R13 f869
        self.assertEqual([(x["arah"], x["n"]) for x in k], [("GELAP", 1)])

    def test_anak_tangga_potong_biasa_tidak_ditandai(self):
        self.assertEqual(self.cari([68] * 5 + [169] + [151] * 5, 24), [])  # f1611: naik 17 lalu tetap = potong
        self.assertEqual(self.cari([140] * 5 + [60] * 5, 24), [])

    def test_kedip_dua_frame(self):
        k = self.cari([60] * 4 + [150, 150] + [60] * 4, 24)
        self.assertEqual([(x["f"], x["n"]) for x in k], [(4, 2)])

    def test_dip_transisi_kecil_di_bawah_ambang(self):
        self.assertEqual(self.cari([69, 69, 59, 45, 134, 130, 130], 24), [])  # R14 19,0 dtk: blur ke gelap lalu potong


@unittest.skipUnless(ADA_MEDIA, "butuh ffmpeg + numpy")
class MeteranVideo(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_flash_di_luar_target_dengan_json_dan_strip(self):
        v = os.path.join(self.d, "a.mp4"); j = os.path.join(self.d, "ukur_kedip.json")
        video_luma(v, [140] * 24 + [230] + [60] * 24)
        r = jalan(v, "--json", j, "--strip", os.path.join(self.d, "strip"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("UKUR kedip: DI LUAR TARGET", r.stdout)
        with open(j) as f:
            d = json.load(f)
        self.assertFalse(d["dalam_target"])
        self.assertEqual(len(d["kedip"]), 1)
        self.assertAlmostEqual(d["kedip"][0]["t"], 24 / 24, places=2)
        self.assertTrue(os.path.isfile(d["kedip"][0]["strip"]))

    def test_potong_bersih_dalam_target(self):
        v = os.path.join(self.d, "b.mp4")
        video_luma(v, [140] * 24 + [60] * 24)
        r = jalan(v)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("UKUR kedip: DALAM TARGET", r.stdout)

    def test_kedip_beralasan_di_peta_beat(self):
        v = os.path.join(self.d, "c.mp4"); pb = os.path.join(self.d, "peta_beat.json")
        video_luma(v, [140] * 24 + [230] + [60] * 24)
        with open(pb, "w") as f:
            json.dump({"kedip": [{"t": 1.0, "alasan": "flash gaya transisi disetujui Irfan"}]}, f)
        r = jalan(v, "--peta-beat", pb)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("beralasan: flash gaya", r.stdout)

    def test_berkas_tidak_ada_keluar_2(self):
        self.assertEqual(jalan(os.path.join(self.d, "tidak.mp4")).returncode, 2)


@unittest.skipUnless(ADA_MEDIA and os.environ.get("MG_UJI_R13"), "butuh MG_UJI_R13 (MP4 R13) + ffmpeg + numpy")
class DataR13(unittest.TestCase):
    def test_flash_sekelas_k01_tertangkap(self):
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "k.json")
            r = jalan(os.environ["MG_UJI_R13"], "--json", j)
            self.assertEqual(r.returncode, 1, r.stdout)
            with open(j) as f:
                t = [x["t"] for x in json.load(f)["kedip"]]
            for target in (13.125, 36.208, 69.5):
                self.assertTrue(any(abs(x - target) < 0.05 for x in t), f"{target} tidak tertangkap: {t}")


if __name__ == "__main__":
    unittest.main()
