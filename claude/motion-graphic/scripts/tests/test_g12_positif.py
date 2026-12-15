"""G12 regresi keluhan: tes POSITIF mandiri (temuan auditor A F004: g12 hanya punya tes negatif yang butuh data R13).

Kasus sintetis (tanpa data PC): MP4 testsrc 3 dtk + keluhan.json. Alur editor sungguhan:
  jalan 1 -> VERDICT.md templat dibuat, keluhan belum diputus -> DI LUAR TARGET (exit 1);
  editor menonton strip, menulis catatan + satu baris PUTUSAN: TERATASI -> jalan 2 -> DALAM TARGET (exit 0).
Kontrol di sekitar kasus positif (supaya "dalam target" bukan karena alat selalu lolos):
  PUTUSAN: BELUM TERATASI -> exit 1; TERATASI tanpa catatan tonton -> exit 1; render berubah (md5 lain) -> VERDICT basi -> exit 1;
  0 keluhan tertulis -> exit 0.
  tafsir/acuan opsional -> tampil di VERDICT, tidak dihitung sebagai catatan tonton, kode keluar sama.
g12_regresi_keluhan.py tidak diubah oleh tes ini.

Jalankan (PC): python scripts/tests/test_g12_positif.py -v
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

SINI = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(SINI, "..", ".."))
G12 = os.path.join(AKAR, "scripts", "gerbang", "g12_regresi_keluhan.py")


def ada_alat():
    try:
        import numpy, cv2  # noqa: F401
    except ImportError:
        return False
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


def buat_mp4(path, warna="testsrc"):
    src = "testsrc=size=160x90:rate=24:duration=3" if warna == "testsrc" else "testsrc2=size=160x90:rate=24:duration=3"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, "-c:v", "libx264", "-pix_fmt", "yuv420p", path],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


@unittest.skipUnless(ada_alat(), "ffmpeg/numpy/cv2 belum terpasang")
class G12Positif(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="g12pos-")
        self.mp4 = f"{self.d}/render.mp4"; buat_mp4(self.mp4)
        self.kel = f"{self.d}/keluhan.json"
        json.dump({"versi": 1, "keluhan": [{"id": "K01", "t": 1.5, "teks": "flash putih tiba-tiba", "dari": "Irfan",
                                            "rentang_dtk": 0.25}]}, open(self.kel, "w"))
        self.keluar = f"{self.d}/qc/keluhan"

    def g12(self, mp4=None, kel=None):
        return subprocess.run([sys.executable, G12, mp4 or self.mp4, "--keluhan", kel or self.kel, "--keluar", self.keluar,
                               "--json", f"{self.d}/g12.json"], capture_output=True, text=True)

    def verdict(self):
        dd = [x for x in os.listdir(self.keluar) if x.startswith("K01_")]
        self.assertEqual(len(dd), 1, os.listdir(self.keluar))
        return os.path.join(self.keluar, dd[0], "VERDICT.md")

    def putus(self, putusan, catatan="Frame f34-f38 ditonton satu per satu dan detik 0:01.50 diputar ulang: tidak ada flash putih, "
                                        "potongan bersih dari pola ke pola."):
        vp = self.verdict(); t = open(vp, encoding="utf-8").read()
        kepala = "\n".join(l for l in t.splitlines() if l.startswith(("# VERDICT", "MD5_RENDER:", "KELUHAN:", "STRIP:")))
        open(vp, "w", encoding="utf-8").write(kepala + "\n\n" + (catatan + "\n" if catatan else "") + f"PUTUSAN: {putusan}\n")

    def test_alur_positif_teratasi_dalam_target(self):
        r = self.g12()
        self.assertEqual(r.returncode, 1, r.stdout)          # belum ditonton: VERDICT templat
        self.assertIn("VERDICT KOSONG", r.stdout)
        vp = self.verdict(); self.assertTrue(os.path.exists(os.path.join(os.path.dirname(vp), "strip.jpg")))
        self.putus("TERATASI")
        r = self.g12()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("UKUR g12_regresi_keluhan: DALAM TARGET", r.stdout)
        self.assertIn("1/1", r.stdout)
        self.assertNotIn("LULUS", r.stdout)
        d = json.load(open(f"{self.d}/g12.json"))
        self.assertTrue(d["dalam_target"]); self.assertEqual(d["keluhan"][0]["putusan"], "TERATASI")

    def test_kontrol_belum_teratasi_di_luar_target(self):
        self.g12(); self.putus("BELUM TERATASI")
        r = self.g12()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("DI LUAR TARGET", r.stdout)

    def test_kontrol_teratasi_tanpa_catatan_di_luar_target(self):
        self.g12(); self.putus("TERATASI", catatan="")
        r = self.g12()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("tanpa catatan tonton", r.stdout)

    def test_kontrol_render_berubah_verdict_basi(self):
        self.g12(); self.putus("TERATASI")
        self.assertEqual(self.g12().returncode, 0)
        mp4b = f"{self.d}/render_b.mp4"; buat_mp4(mp4b, "testsrc2")
        r = self.g12(mp4=mp4b)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("VERDICT BASI", r.stdout)
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(self.verdict()), "VERDICT.prev.md")))

    def test_tafsir_acuan_tampil_tanpa_mengubah_putusan(self):
        self.g12(); self.assertNotIn("TAFSIR/ACUAN", open(self.verdict(), encoding="utf-8").read())  # opsional
        shutil.rmtree(self.keluar)
        k = json.load(open(self.kel)); k["keluhan"][0].update(atribut="audio", tafsir="musiknya kembali\nke mix yang diterima",
                                                              acuan="mix R22; dugaan")
        json.dump(k, open(self.kel, "w"))
        self.assertEqual(self.g12().returncode, 1)
        baris = [l for l in open(self.verdict(), encoding="utf-8").read().splitlines() if l.startswith("TAFSIR/ACUAN")]
        self.assertEqual(len(baris), 1)
        self.assertIn("atribut: audio · tafsir: musiknya kembali ke mix yang diterima · acuan: mix R22; dugaan", baris[0])
        self.putus("TERATASI", catatan=baris[0])            # acuan saja bukan catatan tonton
        r = self.g12(); self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("tanpa catatan tonton", r.stdout)
        self.putus("TERATASI"); self.assertEqual(self.g12().returncode, 0)

    def test_nol_keluhan_tertulis_dalam_target(self):
        k0 = f"{self.d}/keluhan0.json"; json.dump({"versi": 1, "keluhan": []}, open(k0, "w"))
        r = self.g12(kel=k0)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 keluhan tercatat", r.stdout)


if __name__ == "__main__":
    unittest.main()
