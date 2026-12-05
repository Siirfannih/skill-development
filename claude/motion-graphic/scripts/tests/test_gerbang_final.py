#!/usr/bin/env python3
"""Uji gerbang final (lego/gerbang.py lewat compose.py --gerbang): parser blok ```gerbang REF-SPEC, parameter hilang = gagal,
cek 1 frame seragam pada video sintetis, dan kode keluar compose.py --gerbang."""
import json, os, subprocess, sys, tempfile, unittest

LEGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lego")
sys.path.insert(0, LEGO)
import gerbang

LENGKAP = """# REF-SPEC · uji

## 9. Gerbang final
```gerbang
talking_head: tidak        # full motion graphic
musik: tidak
sfx_cue: tidak ada
sfx_max_gap: 12,5
```
"""


def tulis(d, teks, nama="REF-SPEC.md"):
    p = os.path.join(d, nama)
    with open(p, "w", encoding="utf-8") as f: f.write(teks)
    return p


class ParserBlok(unittest.TestCase):
    def test_blok_dibaca_komentar_dibuang(self):
        raw = gerbang.baca_blok(LENGKAP)
        self.assertEqual(raw, {"talking_head": "tidak", "musik": "tidak", "sfx_cue": "tidak ada", "sfx_max_gap": "12,5"})

    def test_tanpa_blok_none(self):
        self.assertIsNone(gerbang.baca_blok("# REF-SPEC\n```yaml\nmusik: ya\n```\n"))

    def test_lengkap_tanpa_temuan_dan_nilai_ditafsir(self):
        with tempfile.TemporaryDirectory() as d:
            cfg, t = gerbang.parameter(tulis(d, LENGKAP))
        self.assertEqual(t, [])
        self.assertIs(cfg["talking_head"], False); self.assertIs(cfg["musik"], False)
        self.assertIsNone(cfg["sfx_cue"]); self.assertEqual(cfg["sfx_max_gap"], 12.5)
        self.assertEqual(cfg["seragam_maks_dtk"], gerbang.SERAGAM_MAKS)

    def test_path_relatif_ke_folder_refspec(self):
        with tempfile.TemporaryDirectory() as d:
            cfg, t = gerbang.parameter(tulis(d, LENGKAP.replace("sfx_cue: tidak ada", "sfx_cue: audio/cue.json")))
            self.assertEqual(cfg["sfx_cue"], os.path.join(d, "audio", "cue.json"))


class ParameterHilangGagal(unittest.TestCase):
    def pesan(self, teks):
        with tempfile.TemporaryDirectory() as d:
            _, t = gerbang.parameter(tulis(d, teks))
        return " | ".join(x["pesan"] for x in t)

    def test_refspec_tidak_ada(self):
        _, t = gerbang.parameter("/tidak/ada/REF-SPEC.md")
        self.assertTrue(t and "nyatakan di REF-SPEC" in t[0]["pesan"])

    def test_tanpa_blok_gagal(self):
        self.assertIn("blok ```gerbang tidak ada", self.pesan("# REF-SPEC\nisi prosa saja\n"))

    def test_setiap_kunci_wajib_hilang_disebut(self):
        for k in gerbang.WAJIB:
            teks = "\n".join(l for l in LENGKAP.splitlines() if not l.startswith(k + ":"))
            self.assertIn(f"nyatakan di REF-SPEC: `{k}`", self.pesan(teks), k)

    def test_max_gap_nol_tidak_sah(self):
        self.assertIn("harus angka detik > 0", self.pesan(LENGKAP.replace("12,5", "0")))

    def test_talking_head_ya_butuh_kamera_diam_maks(self):
        self.assertIn("`kamera_diam_maks`", self.pesan(LENGKAP.replace("talking_head: tidak", "talking_head: ya")))

    def test_talking_head_ya_butuh_kartu_wajah(self):
        self.assertIn("`kartu_wajah`", self.pesan(LENGKAP.replace("talking_head: tidak", "talking_head: ya\nkamera_diam_maks: 2")))

    def test_kartu_wajah_pola_dan_tidak_ada(self):
        with tempfile.TemporaryDirectory() as d:
            th = LENGKAP.replace("talking_head: tidak", "talking_head: ya\nkamera_diam_maks: 2\nkartu_wajah: \"b*, kt_*\"")
            cfg, t = gerbang.parameter(tulis(d, th)); self.assertEqual(t, []); self.assertEqual(cfg["kartu_wajah"], ["b*", "kt_*"])
            cfg, t = gerbang.parameter(tulis(d, th.replace('"b*, kt_*"', "tidak ada"))); self.assertEqual(t, []); self.assertIsNone(cfg["kartu_wajah"])

    def test_musik_ya_butuh_rencana_dan_profil(self):
        p = self.pesan(LENGKAP.replace("musik: tidak", "musik: ya"))
        self.assertIn("`musik_rencana`", p); self.assertIn("`musik_profil`", p); self.assertIn("`musik_profil_berkas`", p)

    def test_nilai_bukan_ya_tidak(self):
        self.assertIn("bukan ya/tidak", self.pesan(LENGKAP.replace("musik: tidak", "musik: mungkin")))


class ProfilMusikProyek(unittest.TestCase):
    """Cek 4 hanya memakai profil musik PROYEK yang dikalibrasi dari stem kiblat (Irfan 6 Des 2026, keputusan (a))."""
    def cfg(self, d, berkas):
        return {"musik_profil": "fokus", "musik_profil_berkas": berkas, "musik_rencana": os.path.join(d, "tidak-ada.json"), "musik_vo": None}

    def test_berkas_belum_ada_memberi_perintah_kalibrasi(self):
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "music-profil.json")
            t = gerbang.cek_musik(self.cfg(d, b), d)
        self.assertEqual(len(t), 1, t)
        self.assertIn("belum ada", t[0]["pesan"]); self.assertIn("--calibrate fokus --profiles " + b, t[0]["pesan"]); self.assertIn("cp ", t[0]["pesan"])

    def test_belum_dikalibrasi_gagal_dengan_perintah(self):
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "music-profil.json")
            prof = json.load(open(gerbang.GLOBAL_PROFIL)); prof["fokus"]["kalibrasi"] = None
            json.dump(prof, open(b, "w"))
            t = gerbang.cek_musik(self.cfg(d, b), d)
        self.assertEqual(len(t), 1, t)
        self.assertIn("belum dikalibrasi", t[0]["pesan"]); self.assertIn("--profiles " + b, t[0]["pesan"]); self.assertNotIn("cp ", t[0]["pesan"])

    def test_profil_global_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            t = gerbang.cek_musik(self.cfg(d, gerbang.GLOBAL_PROFIL), d)
        self.assertEqual(len(t), 1, t); self.assertIn("profil global", t[0]["pesan"])

    def test_terkalibrasi_lanjut_ke_rencana(self):
        with tempfile.TemporaryDirectory() as d:
            b = os.path.join(d, "music-profil.json")
            prof = json.load(open(gerbang.GLOBAL_PROFIL)); prof["fokus"]["kalibrasi"] = {"sumber": ["stem.wav"], "n": 1}
            json.dump(prof, open(b, "w"))
            t = gerbang.cek_musik(self.cfg(d, b), d)
        self.assertEqual([x["pesan"][:21] for x in t], ["rencana musik tidak a"])

    def test_path_berkas_relatif_ke_refspec(self):
        with tempfile.TemporaryDirectory() as d:
            teks = LENGKAP.replace("musik: tidak", "musik: ya\nmusik_rencana: a/plan.json\nmusik_profil: fokus\nmusik_profil_berkas: audio/music-profil.json")
            cfg, t = gerbang.parameter(tulis(d, teks))
            self.assertEqual(t, []); self.assertEqual(cfg["musik_profil_berkas"], os.path.join(d, "audio", "music-profil.json"))


class GerbangVideo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory(); cls.d = cls.t.name
        cls.v = os.path.join(cls.d, "v.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=160x90:r=30:d=2", "-f", "lavfi", "-i", "color=white:s=160x90:r=30:d=1.6",
                        "-f", "lavfi", "-i", "color=black:s=160x90:r=30:d=0.5", "-filter_complex", "[0][1][2][0]concat=n=4,format=yuv420p",
                        cls.v], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def test_cek1_putih_panjang_gagal_hitam_pendek_lulus(self):
        t = gerbang.cek_seragam(self.v, 1.0)
        self.assertEqual(len(t), 1, t)
        self.assertIn("putih", t[0]["pesan"]); self.assertAlmostEqual(t[0]["t0"], 2.0, delta=0.05)

    def compose(self, *a):
        return subprocess.run([sys.executable, os.path.join(LEGO, "compose.py"), "--gerbang", "--video", self.v, *a],
                              capture_output=True, text=True, timeout=300)

    def test_compose_gerbang_tanpa_refspec_keluar_1(self):
        r = self.compose("--refspec", os.path.join(self.d, "tidak-ada.md"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr); self.assertIn("nyatakan di REF-SPEC", r.stdout)

    def test_compose_gerbang_lengkap_hanya_temuan_putih(self):
        ref = tulis(self.d, LENGKAP)
        js = os.path.join(self.d, "lap.json")
        r = self.compose("--refspec", ref, "--json", js, "--kerja", os.path.join(self.d, "kerja"))
        out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 1, out)
        lap = json.load(open(js))
        self.assertEqual([t["cek"] for t in lap["temuan"]], ["cek1-seragam"], out)
        self.assertIn("cek3-lapisan tidak berlaku: bukan lego", out); self.assertIn("talking_head: tidak", out)

    def test_compose_gerbang_lulus_bila_bersih(self):
        ref = tulis(self.d, LENGKAP.replace("sfx_max_gap: 12,5", "sfx_max_gap: 60\nseragam_maks_dtk: 2"), "REF2.md")
        r = self.compose("--refspec", ref, "--kerja", os.path.join(self.d, "kerja2"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("GERBANG FINAL: LULUS", r.stdout)


class AlfaLapisanPerSampel(unittest.TestCase):
    """dasar_kamera.alfa_lapisan: frame lapisan yang dibaca = frame yang tampil pada waktu sampel (select + passthrough;
    tanpa passthrough ffmpeg menggandakan frame dan alpha bergeser ke sampel lain)."""
    def test_alpha_hanya_di_sampel_yang_tepat(self):
        import dasar_kamera
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "l.mov")   # 2 dtk; frame 30-44 (1,0-1,5 dtk) kotak putih penuh, lainnya transparan
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=white@0.0:s=64x36:r=30:d=2,format=yuva444p",
                            "-vf", "geq=lum='255':cb='128':cr='128':a='if(between(N,30,44),255,0)'", "-c:v", "prores_ks", "-profile:v", "4444",
                            "-pix_fmt", "yuva444p10le", src], check=True)
            L = {"fps": 30, "w": 64, "h": 36, "dasar": [], "lapisan": [{"id": "A", "src": "l.mov", "t": 0.5, "x": 0, "y": 0}]}
            gab, _ = dasar_kamera.alfa_lapisan(L, d, 12, 32, 16, [None] * 12)
            tertutup = [k for k in range(12) if (gab[k] > 127).mean() > 0.9]
            self.assertEqual(tertutup, [6, 7], [round(float((g > 127).mean()), 2) for g in gab])   # t 1,5 dan 1,75 = frame 30 dan 37


if __name__ == "__main__":
    unittest.main()
