#!/usr/bin/env python3
"""Uji skrip hemat token (scripts/ops): tunggu.sh (satu panggilan memblok), paket_konteks.py (≤ 6 KB, gagal terang),
serah_terima.py (SERAH.md ≤ 2 KB dari git + keluaran gerbang). Data sintetis di folder sementara; projects/ tidak disentuh."""
import json, os, subprocess, sys, tempfile, time, unittest

OPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ops")
TUNGGU = os.path.join(OPS, "tunggu.sh")
sys.path.insert(0, OPS)
import paket_konteks as pk
import serah_terima as st


def tunggu(*args, env=None):
    e = dict(os.environ, TUNGGU_JEDA="0.2", **(env or {}))
    return subprocess.run(["bash", TUNGGU, *args], capture_output=True, text=True, env=e, timeout=60)


class Tunggu(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = self.t.name; self.log = os.path.join(self.d, "log")

    def tearDown(self):
        self.t.cleanup()

    def latar(self, skrip):
        return subprocess.Popen(["bash", "-c", skrip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def test_pid_selesai_satu_panggilan_dan_ekor_log(self):
        p = self.latar(f"for i in $(seq 1 30); do echo baris$i >> {self.log}; done; sleep 1")
        r = tunggu("--pid", str(p.pid), "--log", self.log, "--maks", "30s"); p.wait()
        self.assertEqual(r.returncode, 0, r.stdout)
        out = r.stdout.splitlines()
        self.assertTrue(out[0].startswith("SELESAI"), out[0])
        self.assertEqual(len(out), 16)                                   # 1 status + 15 baris log
        self.assertEqual(out[-1], "baris30")

    def test_masih_jalan_keluar_3_dalam_batas(self):
        p = self.latar("sleep 30")
        t0 = time.time(); r = tunggu("--pid", str(p.pid), "--maks", "1s"); p.kill(); p.wait()
        self.assertEqual(r.returncode, 3, r.stdout); self.assertIn("MASIH JALAN", r.stdout)
        self.assertLess(time.time() - t0, 10)

    def test_pola_galat_menang_atas_selesai(self):
        open(self.log, "w").write("render 50%\nError: Chrome crash\nSELESAI\n")
        r = tunggu("--log", self.log, "--selesai", "SELESAI", "--galat", "Error:", "--maks", "5s")
        self.assertEqual(r.returncode, 1); self.assertIn("GALAT", r.stdout); self.assertIn("Chrome crash", r.stdout)

    def test_pola_selesai_tanpa_pid(self):
        p = self.latar(f"sleep 1; echo 'Rendered 300/300' >> {self.log}; sleep 20")
        r = tunggu("--log", self.log, "--selesai", "Rendered [0-9]+/[0-9]+", "--maks", "20s"); p.kill(); p.wait()
        self.assertEqual(r.returncode, 0, r.stdout); self.assertTrue(r.stdout.startswith("SELESAI"))

    def test_pid_mati_tanpa_pola_selesai_galat(self):
        p = self.latar(f"echo setengah >> {self.log}"); p.wait()
        r = tunggu("--pid", str(p.pid), "--log", self.log, "--selesai", "SELESAI", "--maks", "5s")
        self.assertEqual(r.returncode, 1); self.assertIn("tanpa pola", r.stdout)

    def test_job_tools_tunggu_rc(self):
        j = os.path.join(self.d, "jobs", "render"); os.makedirs(j)
        for k, v in (("pid", "999999"), ("rc", "2"), ("mulai", "100"), ("selesai", "160"), ("log", "gagal di frame 12\n")):
            open(os.path.join(j, k), "w").write(v)
        r = tunggu("--job", "render", env={"JOBS_DIR": os.path.join(self.d, "jobs")})
        self.assertEqual(r.returncode, 1); self.assertIn("rc=2", r.stdout); self.assertIn("60 dtk", r.stdout)

    def test_salah_pakai(self):
        self.assertEqual(tunggu("--log", self.log).returncode, 2)            # log tanpa --selesai dan tanpa pid
        self.assertEqual(tunggu("--pid", "1", "--maks", "lama").returncode, 2)


REFSPEC = """# REF-SPEC uji
## 1. Warna
Latar putih.
## 5. Gerak & Transisi
Masuk di kata.
## 9. Gerbang
```gerbang
talking_head: ya
musik: tidak
```
"""
TEMA = """// komentar
export const MEREK = { merek: "#D97757", latar: "#FFFFFF" };  // aksen
export const HURUF = { keluarga: { judul: "Inter" }, ukuran: { hero: 84 } };
export const AVATAR: {posisi: string} | null = null;
export const GERAK = {masuk: {kurva: 'land', bobot: 1}};
"""
PETA = {"versi": 1, "beat": [{"t": 2.0, "sebab": "kata 'Finder'"}, {"t": 20.0, "sebab": "kata 'audio'"}],
        "musik": {"kejernihan_min_db": 7, "kejernihan_dasar": "p10", "toleransi_dtk": 0.5, "toleransi_db": 2,
                  "cue": [{"t0": 0, "t1": 10, "berkas": "a.mp3", "niat": "tahan"}, {"t0": 10, "t1": 30, "berkas": "b.mp3", "niat": "naik"}]},
        "visual": {"toleransi_dtk": 0.2, "fokus": [{"t": 2.0, "elemen": "Finder", "aksi": "masuk", "sebab": "kata 'Finder'"}]}}


class Paket(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); d = self.d = self.t.name
        os.makedirs(os.path.join(d, "src")); os.makedirs(os.path.join(d, "assets", "ui", "finder"))
        for p, isi in (("REF-SPEC.md", REFSPEC), ("src/tema.ts", TEMA), ("TASK.md", "# TASK b1 · isi Finder\nPakai finder_daftar.png.\n"),
                       ("PESAN.md", "# Pesan\n## §2\n### b1 · 0.00–5.00\nucapan Finder\n### b2 · 5.00–12.00\nucapan lain\n"),
                       ("assets/ui/finder/finder_daftar.png", "x"), ("assets/ui/finder/dock.png", "x")):
            open(os.path.join(d, p), "w").write(isi)
        json.dump(PETA, open(os.path.join(d, "peta_beat.json"), "w"))
        self.out = os.path.join(d, "paket.md")

    def tearDown(self):
        self.t.cleanup()

    def jalan(self, *extra):
        rc = pk.main([self.d, "--rentang", "0-5", "--brief", "TASK.md", "--kutip", "PESAN.md", "-o", self.out, *extra])
        return rc, (open(self.out).read() if rc == 0 else "")

    def test_isi_paket(self):
        rc, t = self.jalan("--bagian", "5")
        self.assertEqual(rc, 0)
        self.assertIn("```gerbang\ntalking_head: ya", t)
        self.assertIn("Masuk di kata", t); self.assertNotIn("Latar putih", t)          # hanya bagian yang diminta
        self.assertIn('merek: "#D97757"', t); self.assertIn("AVATAR: `null`", t); self.assertIn("kurva: 'land'", t)
        self.assertNotIn("komentar", t)
        self.assertIn("beat 2.00 · kata 'Finder'", t); self.assertNotIn("kata 'audio'", t)   # beat di luar rentang tidak masuk
        self.assertIn("cue 0–10 · a.mp3", t); self.assertNotIn("b.mp3", t)
        self.assertIn("fokus 2.00 · Finder · masuk", t)
        self.assertIn("### b1 · 0.00–5.00", t); self.assertNotIn("### b2", t)           # bersentuhan di tepi 5.00 bukan irisan
        self.assertIn("assets/ui/finder/finder_daftar.png", t); self.assertNotIn("dock.png", t)
        self.assertIn("# TASK b1", t)
        self.assertLessEqual(len(t.encode()), pk.MAKS)

    def test_lewat_batas_gagal_tanpa_memotong(self):
        rc, _ = self.jalan("--maks", "400")
        self.assertEqual(rc, 1); self.assertFalse(os.path.exists(self.out))

    def test_rentang_salah_ditolak(self):
        with self.assertRaises(SystemExit):
            pk.main([self.d, "--rentang", "9-3", "--brief", "TASK.md"])

    def test_tanpa_tema_dan_peta_disebut(self):
        os.remove(os.path.join(self.d, "src", "tema.ts")); os.remove(os.path.join(self.d, "peta_beat.json"))
        rc, t = self.jalan()
        self.assertEqual(rc, 0); self.assertIn("tema.ts tidak ada", t); self.assertIn("peta_beat.json tidak ada", t)


GERBANG_TXT = "\n".join([f"GAGAL cek5-sfx 0{i}:00.0–0{i}:10.0 celah tanpa SFX" for i in range(7)]
                        + ["GAGAL cek6-isi 00:53.3–00:54.7 b2b: kartu kosong", "GERBANG FINAL: GAGAL (8 temuan) · final.mp4"])


class Serah(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); r = self.repo = self.t.name
        g = lambda *a: subprocess.run(["git", "-C", r, *a], check=True, capture_output=True)
        g("init", "-q"); g("config", "user.email", "uji@contoh"); g("config", "user.name", "uji")
        self.pr = os.path.join(r, "proyek"); os.makedirs(self.pr)
        open(os.path.join(self.pr, "a.txt"), "w").write("1\n"); g("add", "."); g("commit", "-qm", "awal")
        self.base = subprocess.run(["git", "-C", r, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        open(os.path.join(self.pr, "a.txt"), "a").write("2\n"); g("commit", "-qam", "ubah a")
        open(os.path.join(self.pr, "baru.txt"), "w").write("x")
        self.g = os.path.join(r, "gerbang.txt"); open(self.g, "w").write(GERBANG_TXT)

    def tearDown(self):
        self.t.cleanup()

    def test_tulis_baca(self):
        rc = st.main(["tulis", self.pr, "--sekarang", "b2b r1 dibangun", "--berikut", "render lapisan b2b", "--base", self.base,
                      "--gerbang", self.g, "--path", "lego/lego.json", "--keputusan", "hook cek6: positif palsu?"])
        self.assertEqual(rc, 0)
        t = open(os.path.join(self.pr, "SERAH.md")).read()
        self.assertLessEqual(len(t.encode()), st.MAKS)
        self.assertIn(f"base: {self.base}", t)
        self.assertIn("a.txt", t); self.assertIn("1 file changed", t); self.assertIn("belum dilacak: 1 berkas", t)
        self.assertIn("ubah a", t)
        self.assertIn("GAGAL (8 temuan) · per cek: cek5-sfx 7, cek6-isi 1", t)
        self.assertIn("(5 dari 8; selengkapnya:", t)
        self.assertIn("lego/lego.json", t); self.assertIn("hook cek6", t)
        # base diingat: tulis ulang tanpa --base memakai base yang sama
        st.main(["tulis", self.pr, "--sekarang", "x", "--berikut", "y"])
        self.assertIn(f"base: {self.base}", open(os.path.join(self.pr, "SERAH.md")).read())
        self.assertEqual(st.main(["baca", self.pr]), 0)

    def test_gerbang_json(self):
        j = os.path.join(self.repo, "g.json")
        json.dump({"lulus": False, "temuan": [{"cek": "cek4a-kejernihan", "pesan": "musik menutupi"}]}, open(j, "w"))
        st.main(["tulis", self.pr, "--sekarang", "a", "--berikut", "b", "--gerbang", j])
        self.assertIn("cek4a-kejernihan 1", open(os.path.join(self.pr, "SERAH.md")).read())

    def test_lewat_batas_gagal(self):
        rc = st.main(["tulis", self.pr, "--sekarang", "x" * 3000, "--berikut", "y"])
        self.assertEqual(rc, 1); self.assertFalse(os.path.exists(os.path.join(self.pr, "SERAH.md")))

    def test_baca_tanpa_serah(self):
        self.assertEqual(st.main(["baca", self.pr]), 1)


if __name__ == "__main__":
    unittest.main()
