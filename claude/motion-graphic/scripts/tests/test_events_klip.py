#!/usr/bin/env python3
"""Tes adaptor/hyperframes/events_klip.py: gerak di dalam klip pra-render (<video>) menjadi event.

R14 Tuntunly: produksi.mp4/workflow.mp4/dinding.mp4 membawa gerak kartu di dalam MP4; events_export.js hanya melihat
tween GSAP, jadi events.json nol event di 39-41, 47-52, 70-77 dtk dan tidak ada cue. Klip sintetis (ffmpeg rawvideo).
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MG = os.path.normpath(os.path.join(HERE, "..", ".."))
ALAT = os.path.join(MG, "adaptor", "hyperframes", "events_klip.py")
sys.path.insert(0, os.path.join(MG, "adaptor", "hyperframes"))
sys.path.insert(0, os.path.join(MG, "scripts", "audio"))
PY = sys.executable
FPS, W, H = 24, 160, 90


def ada_numpy():
    try:
        import numpy  # noqa: F401
        return True
    except ImportError:
        return False


ADA_MEDIA = shutil.which("ffmpeg") is not None and ada_numpy()


def klip(path, pola):
    """pola: daftar (jenis, n_frame): 'diam', 'gerak' (3 kotak bergeser 8 px/f, arah berganti tiap gundukan, ~8 % layar
    berubah per frame), 'potong' (1 frame putih)."""
    import numpy as np
    rng = np.random.default_rng(5)
    dasar = rng.integers(30, 60, (H, W)).astype(np.int16)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "12", path], stdin=subprocess.PIPE)
    x0, arah = 4, -1
    for jenis, n in pola:
        if jenis == "gerak":
            arah = -arah
        for _ in range(n):
            f = dasar.copy()
            if jenis == "potong":
                f[:] = 235
            else:
                if jenis == "gerak":
                    x0 += 8 * arah
                for j in range(3):
                    x = x0 + j * 10
                    f[5 + j * 28:5 + j * 28 + 25, x:x + 40] = 220
            p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    assert p.returncode == 0


class Deteksi(unittest.TestCase):
    def setUp(self):
        from events_klip import deteksi
        self.d = deteksi

    def test_dua_gundukan_dua_onset(self):
        e = [0, 1, 1, 1, 20, 25, 22, 2, 1, 1, 1, 18, 30, 28, 1, 1]
        o = self.d(e, 24, ulang=0)
        self.assertEqual([(x["f"], x["jenis"]) for x in o], [(4, "onset"), (11, "onset")])
        self.assertEqual([x["f_puncak"] for x in o], [5, 12])
        self.assertEqual([x["n_f"] for x in o], [3, 3])

    def test_fluktuasi_kecil_satu_onset(self):
        e = [0] + [14, 16, 13, 17, 12, 15] * 3  # pan dinding: naik-turun 1-5 poin = satu gerak
        self.assertEqual(len(self.d(e, 24, ulang=0)), 1)

    def test_potong_satu_frame(self):
        e = [0, 1, 1, 90, 1, 1]
        self.assertEqual([(x["f"], x["jenis"]) for x in self.d(e, 24)], [(3, "potong")])

    def test_gerak_bersambung_diberi_event_lanjut_tiap_ulang(self):
        e = [0] + [20.0] * 60  # 2,5 dtk gerak tanpa lembah (R14 produksi.mp4)
        o = self.d(e, 24, ulang=1.0)
        self.assertEqual([(x["f"], x["jenis"]) for x in o], [(1, "onset"), (25, "lanjut"), (49, "lanjut")])


@unittest.skipUnless(ADA_MEDIA, "butuh ffmpeg + numpy")
class Alat(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.d, "assets"))
        klip(os.path.join(self.d, "assets", "kartu.mp4"), [("diam", 12), ("gerak", 12), ("diam", 12), ("gerak", 12), ("diam", 12)])
        self.ev = os.path.join(self.d, "events.json")
        with open(self.ev, "w") as f:
            json.dump({"fps": 24, "durasi": 20, "segmen": [{"t0": 0, "t1": 20, "jenis": "motion_graphic"}],
                       "events": [{"id": "ev-001", "frame": 48, "t": 2.0, "kelas": "transisi.cut", "lapis": "transisi",
                                   "wajib_bunyi": True, "sumber": "uji"}], "catatan_ekspor": []}, f)

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def html(self, video):
        p = os.path.join(self.d, "index.html")
        with open(p, "w") as f:
            f.write(f'<html><body><div data-composition-id="main" data-duration="20">{video}</div></body></html>')
        return p

    def jalan(self, *arg):
        return subprocess.run([PY, ALAT, *arg], capture_output=True, text=True)

    def baca(self):
        with open(self.ev) as f:
            return json.load(f)

    def test_klip_bertanda_jadi_event_di_waktu_komposisi(self):
        h = self.html('<video id="kartu-v" data-mg-klip src="assets/kartu.mp4" data-start="10" data-duration="2" '
                      'data-media-start="0.25"></video><video id="kartu-fill" data-mg-klip src="assets/kartu.mp4" '
                      'data-start="10" data-duration="2" data-media-start="0.25"></video>')
        r = self.jalan(h, "--events", self.ev)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        k = [e for e in self.baca()["events"] if e["id"].startswith("klip-")]
        # onset sumber 0,5 dan 1,5 dtk (frame 12 dan 36) -> komposisi 10 + t - 0,25 = 10,25 dan 11,25; kembar dihitung sekali
        self.assertEqual(len(k), 2, k)
        for e, t in zip(k, (10.25, 11.25)):
            self.assertLessEqual(abs(e["t"] - t), 1.5 / 24, k)
            self.assertEqual((e["kelas"], e["lapis"], e["wajib_bunyi"]), ("objek.muncul", "objek", True))
        self.assertIn("kembar", r.stdout)
        # dijalankan ulang: tidak menggandakan
        self.assertEqual(self.jalan(h, "--events", self.ev).returncode, 0)
        self.assertEqual(len([e for e in self.baca()["events"] if e["id"].startswith("klip-")]), 2)
        # cue turun dari event klip (tanpa cue tulis tangan)
        import turunkan_cue as tc
        sys.path.insert(0, HERE)
        from test_audio_v3 import katalog_uji
        cues, err = tc.turunkan(self.baca(), katalog_uji(), tc.muat_kelas())
        self.assertEqual(err, [])
        self.assertEqual(sorted(c["event"] for c in cues if c["event"].startswith("klip-")), ["klip-001", "klip-002"])

    def test_tanpa_tanda_tidak_dibaca_kecuali_semua_video(self):
        h = self.html('<video id="a-roll" src="assets/kartu.mp4" data-start="0" data-duration="3"></video>'
                      '<video id="klip-b" src="assets/kartu.mp4" data-start="5" data-duration="3"></video>')
        self.assertEqual(self.jalan(h, "--events", self.ev).returncode, 0)
        self.assertEqual([e for e in self.baca()["events"] if e["id"].startswith("klip-")], [])
        self.assertEqual(self.jalan(h, "--events", self.ev, "--semua-video", "--kecuali", "a-roll").returncode, 0)
        k = [e for e in self.baca()["events"] if e["id"].startswith("klip-")]
        self.assertTrue(k and all("#klip-b" in e["sumber"] for e in k), k)

    def test_kelas_tak_berbunyi_ditolak(self):
        h = self.html('<video data-mg-klip="kamera.drift" src="assets/kartu.mp4" data-start="0"></video>')
        r = self.jalan(h, "--events", self.ev)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("tidak berbunyi", r.stdout)


if __name__ == "__main__":
    unittest.main()
