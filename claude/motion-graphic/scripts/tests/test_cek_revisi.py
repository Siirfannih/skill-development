#!/usr/bin/env python3
"""Uji cek_revisi.py pada video sintetis, dan kunci uji sisa adegan render_cepat (dilewati bila Playwright tidak ada)."""
import json, os, subprocess, sys, tempfile, unittest, wave
import numpy as np
try: import cv2
except ImportError: raise unittest.SkipTest("cv2 tidak ada")
D = os.path.dirname(os.path.abspath(__file__)); MG = os.path.join(D, "..", ".."); sys.path.insert(0, os.path.join(D, "..", "gerbang"))
import cek_revisi as c

def video(p, skala, ganti=None):
    rng = np.random.default_rng(1); dasar = cv2.resize(rng.integers(0, 255, (54, 96, 3), np.uint8), (1920, 1080), interpolation=cv2.INTER_NEAREST)
    w = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"mp4v"), 30, (640, 360))
    for i, s in enumerate(skala):
        f = cv2.warpAffine(dasar, np.float32([[s / 3, 0, 320 - 320 * s], [0, s / 3, 180 - 180 * s]]), (640, 360))
        if ganti and ganti[0] <= i < ganti[1]: f[100:200, 100:300] = 255
        w.write(f)
    w.release()

def bunyi(p, y, r=48000):
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(r); w.writeframes((np.clip(y, -1, 1) * 32000).astype("<i2").tobytes())

def tulis(p, k):
    with open(p, "w") as f: json.dump(k, f)

class Kamera(unittest.TestCase):
    def cek(self, skala):
        with tempfile.TemporaryDirectory() as d:
            video(d + "/a.mp4", skala); T, Z, C, K, g = c.analisis(d + "/a.mp4", None); return c.berbalik(T, Z, C)
    def test_maju_lalu_mundur_ditemukan(self):
        self.assertTrue(self.cek(np.r_[np.linspace(1, 1.8, 30), np.linspace(1.8, 1, 30)]))
    def test_satu_arah_bersih(self):
        self.assertFalse(self.cek(np.linspace(1, 2, 60)))

class Ujung(unittest.TestCase):
    def setUp(self): self.n = np.random.default_rng(2).normal(0, .2, 33600)
    def nilai(self, y):
        with tempfile.TemporaryDirectory() as d: bunyi(d + "/n.wav", y); return c.ujung(d + "/n.wav")
    def test_napas_terputus(self): self.assertIn("awal", self.nilai(self.n))
    def test_desis_rata_terputus(self):
        e = np.ones(len(self.n)); e[:9600] = np.linspace(0, 1, 9600) ** 2; e[14000:] = .04; e[-400:] *= np.linspace(1, 0, 400); self.assertIn("belum menurun", self.nilai(self.n * e))
    def test_napas_halus(self):
        e = np.ones(len(self.n)); e[:3000] = np.sin(np.linspace(0, np.pi / 2, 3000)) ** 2 * np.linspace(0, 1, 3000); e[-12000:] = (.5 + .5 * np.cos(np.linspace(0, np.pi, 12000))) ** 2
        self.assertEqual(self.nilai(self.n * e), "")

class Diam(unittest.TestCase):
    def test_perubahan_tak_terdaftar_dan_tanpa_suara(self):
        with tempfile.TemporaryDirectory() as d:
            video(d + "/lama.mp4", np.ones(60)); video(d + "/baru.mp4", np.ones(60), (20, 40)); k = dict(video="baru.mp4", acuan="lama.mp4", yang_diubah=[])
            def jalan():
                tulis(d + "/g.json", k); return subprocess.run([sys.executable, c.__file__, d + "/g.json"], capture_output=True, text=True)
            r = jalan(); self.assertEqual(r.returncode, 1); self.assertIn("berubah_diam_diam", r.stdout); self.assertIn("TANPA SUARA", r.stdout)
            k["yang_diubah"] = [[.5, 1.5]]; self.assertNotIn("berubah_diam_diam", jalan().stdout)

class Penjaga(unittest.TestCase):
    def test_kirim(self):
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(d + "/p/kirim"); os.makedirs(d + "/bebas"); tulis(d + "/p/gerbang.json", {}); H = d + "/.cache/skill-development/lulus"; os.makedirs(H)
            for f, isi in (("p/a.mp4", "a"), ("p/kirim/b.mp4", "b"), ("p/lulus.mp4", "c"), ("bebas/x.mp4", "x")):
                with open(f"{d}/{f}", "w") as q: q.write(isi)
            open(H + "/" + hashlib.md5(b"c").hexdigest(), "w").close()
            for kode, cmd in ((2, "rclone copy a.mp4 g:x"), (2, "rclone --progress copy a.mp4 g:x"), (2, "rclone copy --transfers 4 a.mp4 g:x -P"), (2, "rclone copy kirim g:x"), (2, "rclone copy *.mp4 g:x"),
                              (2, f"D={d}/p; rclone copyto \"$D/a.mp4\" 'g:x y/a.mp4'"), (2, "rclone copy $(ls) g:x"), (2, "# catatan\nrclone copy a.mp4 g:x"), (2, "echo a#b; rclone copy a.mp4 g:x"), (2, "rclone copy \\\n a.mp4 g:x"), (2, f"cd {d}/p/kirim && rclone copy b.mp4 g:x"),
                              (0, "rclone copy lulus.mp4 g:x"), (0, "rclone copy g:x/a.mp4 kirim"), (0, "rclone lsl g:x"), (0, f"rclone copy {d}/bebas g:x"), (0, "ls a.mp4")):
                r = subprocess.run([sys.executable, MG + "/hooks/penjaga_kirim.py"], input=json.dumps(dict(cwd=d + "/p", tool_input=dict(command=cmd))), capture_output=True, text=True, env={**os.environ, "HOME": d})
                self.assertEqual(r.returncode, kode, cmd + r.stderr)

@unittest.skipUnless(os.environ.get("PLAYWRIGHT_DIR"), "PLAYWRIGHT_DIR tidak disetel")
class SisaAdegan(unittest.TestCase):
    def test_uji_seek(self):
        for f, kode in (("bersih", 0), ("sisa_adegan", 1)):
            r = subprocess.run(["node", MG + "/adaptor/html-seek/render_cepat.mjs", f"{MG}/adaptor/html-seek/contoh/{f}.html", "--uji", "--sampai", "2"], capture_output=True, text=True); self.assertEqual(r.returncode, kode, r.stdout + r.stderr)

if __name__ == "__main__": unittest.main()
