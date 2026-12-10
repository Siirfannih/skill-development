#!/usr/bin/env python3
"""Tes meteran gerak tanpa SFX (scripts/gerbang/gerak_sfx.py).

Kasus R14 Tuntunly: klip pra-render (produksi.mp4, workflow.mp4, dinding.mp4) di 39-41, 47-52, 70-77 dtk bergerak penuh
tetapi tanpa satu cue pun; G1 tetap 100 % karena hanya menghitung event terekspor. Video sintetis (ffmpeg rawvideo):
detik "talking head" (derau + bibir kecil) dan detik "klip" (kotak besar bergeser).
Opsional: MG_UJI_R14 (render R14) + MG_UJI_R14_CUES (qc_r14/cues.json) -> ketiga rentang wajib tertangkap,
detik talking head tidak boleh ditandai.
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(os.path.dirname(HERE), "gerbang")
ALAT = os.path.join(G, "gerak_sfx.py")
PY = sys.executable
sys.path.insert(0, G)


def ada_numpy():
    try:
        import numpy  # noqa: F401
        return True
    except ImportError:
        return False


ADA_MEDIA = shutil.which("ffmpeg") is not None and ada_numpy()
FPS, W, H = 24, 160, 90


def video(path, pola):
    """pola: daftar 'th' (diam + derau + bibir kecil) atau 'mg' (3 kotak 40x25 bergeser 12 px/frame, ~12 % layar berubah), satu per detik."""
    import numpy as np
    rng = np.random.default_rng(3)
    dasar = rng.integers(60, 120, (H, W)).astype(np.int16)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "12", path],
                         stdin=subprocess.PIPE)
    f_i = 0
    for jenis in pola:
        for k in range(FPS):
            f = dasar + rng.integers(-2, 3, (H, W))
            if jenis == "th":
                f[60:66, 75:85] += 40 if k % 6 < 3 else 0  # bibir: 60 piksel = 0,4 % layar
            else:
                for j in range(3):
                    x = (f_i * 12 + j * 50) % (W - 40)
                    f[5 + j * 25:5 + j * 25 + 25, x:x + 40] = 230
            p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes()); f_i += 1
    p.stdin.close(); p.wait()
    assert p.returncode == 0


def cues(path, ts):
    with open(path, "w") as f:
        json.dump({"versi": 1, "cues": [{"id": f"c{i}", "t_puncak": t} for i, t in enumerate(ts)]}, f)


def jalan(*arg):
    return subprocess.run([PY, ALAT, *arg], capture_output=True, text=True)


class Logika(unittest.TestCase):
    """jendela_ukur murni (tanpa media)."""

    def setUp(self):
        from gerak_sfx import gabung, jendela_ukur
        self.uk, self.gb = jendela_ukur, gabung

    def test_gerak_tanpa_cue_ditandai_dan_digabung(self):
        e = [0.0] + [1.0] * 23 + [20.0] * 24 + [20.0] * 24 + [1.0] * 24  # dtk 1-2 bergerak
        r = self.uk(e, 24, [], [])
        self.assertEqual([x["luar"] for x in r], [False, True, True, False])
        self.assertEqual([(x["t0"], x["t1"]) for x in self.gb(r)], [(1.0, 3.0)])

    def test_satu_cue_per_jendela_cukup_dan_t1_eksklusif(self):
        e = [0.0] + [20.0] * 47
        r = self.uk(e, 24, [(0.5, 0.4, 0.6), (2.0, 1.9, 2.1)], [])  # 2,0 milik jendela berikutnya, bukan [1, 2)
        self.assertEqual([x["luar"] for x in r], [False, True])

    def test_cue_panjang_yang_masih_berbunyi_menutup_jendela(self):
        e = [0.0] + [20.0] * 47
        r = self.uk(e, 24, [(0.5, 0.3, 1.8)], [])  # whoosh 1,5 dtk: menutup >= 50 % jendela [1, 2)
        self.assertEqual([x["luar"] for x in r], [False, False])
        r = self.uk(e, 24, [(0.5, 0.3, 1.2)], [])  # hanya 20 % jendela kedua
        self.assertEqual([x["luar"] for x in r], [False, True])

    def test_satu_frame_potong_bukan_gerak(self):
        e = [0.0] + [1.0] * 11 + [95.0] + [1.0] * 11
        self.assertFalse(self.uk(e, 24, [], [])[0]["bergerak"])

    def test_sunyi_beralasan(self):
        e = [0.0] + [20.0] * 23
        r = self.uk(e, 24, [], [(0.0, 1.0, "drift latar disetujui")])
        self.assertFalse(r[0]["luar"]); self.assertEqual(r[0]["alasan_sunyi"], "drift latar disetujui")
        r = self.uk(e, 24, [], [(0.0, 1.0, "")])  # tanpa alasan tidak dihitung
        self.assertTrue(r[0]["luar"])


@unittest.skipUnless(ADA_MEDIA, "butuh ffmpeg + numpy")
class MeteranVideo(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_klip_bergerak_tanpa_cue_di_luar_target(self):
        """Negatif: pola R14 (klip bergerak 2 dtk, cue hanya di talking head) -> detik klip ditandai."""
        v, c, j = (os.path.join(self.d, n) for n in ("a.mp4", "c.json", "ukur_gerak_sfx.json"))
        video(v, ["th", "th", "mg", "mg", "th"]); cues(c, [0.5])
        r = jalan(v, "--cues", c, "--json", j, "--strip", os.path.join(self.d, "strip"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("UKUR gerak_sfx: DI LUAR TARGET", r.stdout)
        with open(j) as f:
            d = json.load(f)
        self.assertEqual([(x["t0"], x["t1"]) for x in d["rentang_luar"]], [(2.0, 4.0)])
        self.assertTrue(os.path.isfile(d["rentang_luar"][0]["strip"]))
        th = [x["gerak"] for x in d["per_jendela"] if x["t0"] in (0.0, 1.0, 4.0)]
        self.assertTrue(all(g < 1.0 for g in th), th)  # bibir + derau jauh di bawah ambang

    def test_tiap_detik_gerak_bercue_dalam_target(self):
        v, c = os.path.join(self.d, "b.mp4"), os.path.join(self.d, "c.json")
        video(v, ["th", "mg", "mg", "th"]); cues(c, [1.2, 2.6])
        r = jalan(v, "--cues", c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("UKUR gerak_sfx: DALAM TARGET", r.stdout)

    def test_sunyi_di_peta_beat(self):
        v, c, pb = (os.path.join(self.d, n) for n in ("c.mp4", "c.json", "peta_beat.json"))
        video(v, ["th", "mg", "th"]); cues(c, [])
        with open(pb, "w") as f:
            json.dump({"sunyi": [{"t0": 1.0, "t1": 2.0, "alasan": "latar bergerak pelan, disetujui Irfan"}]}, f)
        r = jalan(v, "--cues", c, "--peta-beat", pb)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_masukan_tidak_ada_keluar_2(self):
        v = os.path.join(self.d, "d.mp4"); video(v, ["th"])
        self.assertEqual(jalan(v, "--cues", os.path.join(self.d, "tidak.json")).returncode, 2)


R14, R14_CUES = os.environ.get("MG_UJI_R14"), os.environ.get("MG_UJI_R14_CUES")


@unittest.skipUnless(ADA_MEDIA and R14 and R14_CUES, "butuh MG_UJI_R14 (render R14) + MG_UJI_R14_CUES (qc_r14/cues.json)")
class DataR14(unittest.TestCase):
    def test_klip_pra_render_tertangkap_talking_head_tidak(self):
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "g.json")
            r = jalan(R14, "--cues", R14_CUES, "--json", j)
            self.assertEqual(r.returncode, 1, r.stdout)
            with open(j) as f:
                luar = json.load(f)["rentang_luar"]
        for a, b in ((39, 42), (47, 53), (70, 78)):  # keluhan Irfan: 39-41, 47-52, 70-77 dtk
            self.assertTrue(any(x["t0"] < b and x["t1"] > a for x in luar), f"{a}-{b} tidak tertangkap: {luar}")
        th = (0, 3, 4, 12, 23, 24, 27, 28, 29, 35, 36, 37, 45, 67, 68, 78, 79, 80, 81, 95, 96, 97, 98, 99, 100, 101, 102,
              103, 104, 105)  # detik talking head murni (lembar 1 frame/dtk R14)
        for s in th:
            self.assertFalse(any(x["t0"] <= s < x["t1"] for x in luar), f"talking head {s} dtk ditandai: {luar}")


if __name__ == "__main__":
    unittest.main()
