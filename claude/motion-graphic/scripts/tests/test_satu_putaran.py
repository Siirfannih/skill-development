#!/usr/bin/env python3
"""Tes paket "satu putaran": brief pekerja dari skill (A1), proyek warisan (A2), penonton != pembangun (B1), tonton penuh
lembar_tonton (B3), meteran halo_teks (B4a) dan sorot_tambat + lint sorot_koordinat (B4b), rantai_tambal (B5).

Fixture B4a/B4b di scripts/tests/fixtures/satu_putaran/: crop frame Tuntunly R21 (tanpa plat) dan R22 (plat subtitle
`r22-plat-g`) pada 15,4 dan 58,9 dtk; crop sorot 94,6 dtk R21 dan R22 (sorot memotong kartu); crop sorot 11,5 dtk R22
(sorot yang menempel, kontrol).
Jalankan: python3 scripts/tests/test_satu_putaran.py   (unittest; butuh ffmpeg + numpy + cv2 untuk sebagian tes)
"""
import json, os, shutil, subprocess, sys, tempfile, time, unittest

AKAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = os.path.join(AKAR, "scripts", "gerbang")
FIX = os.path.join(AKAR, "scripts", "tests", "fixtures", "satu_putaran")
LINT = os.path.join(AKAR, "adaptor", "hyperframes", "lint", "sorot_koordinat.py")
BRIEF = os.path.join(AKAR, "scripts", "ops", "brief_pekerja.py")
PY = sys.executable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, G)
import test_indera_v3 as iv3  # noqa: E402


def ada_modul(*m):
    try:
        for x in m:
            __import__(x)
        return True
    except ImportError:
        return False


ADA_MEDIA = shutil.which("ffmpeg") is not None and ada_modul("numpy", "cv2")


def jalan(*arg, **kw):
    return subprocess.run([PY, *arg], capture_output=True, text=True, **kw)


def ubah(mp, f):
    d = json.load(open(mp)); f(d); json.dump(d, open(mp, "w"))


def serah(mp4, mp, *arg):
    return jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp, *arg)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe tidak ada")
class SerahSatuPutaran(unittest.TestCase):
    def lt(self, mp):
        return os.path.join(os.path.dirname(mp), "lembar_tonton", "lembar_tonton.json")

    def test_manifest_lengkap_diterima(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("SERAH: DITERIMA", r.stdout)
            self.assertIn("TONTON PENUH: 1 lembar @ 4 fps, sel 960 px", r.stdout)

    def test_tanpa_blok_skill_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            ubah(mp, lambda x: x.pop("skill"))
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("skill: blok tidak ada", r.stdout)

    def test_commit_salah_format_dan_dimuat_kurang_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            ubah(mp, lambda x: x["skill"].update(commit="main", dimuat=["SKILL.md"]))
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("bukan sha git", r.stdout); self.assertIn("buku-editor.md, NEGATIF.md", r.stdout)

    def test_pembangun_sama_dengan_penonton_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            ubah(mp, lambda x: x["pembangun"].update(sesi="sesi-penonton-b"))
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("penonton.sesi = pembangun.sesi", r.stdout)

    def test_sesi_kosong_atau_templat_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            ubah(mp, lambda x: (x.pop("pembangun"), x["penonton"].update(sesi="ISI: id sesi penonton steril")))
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("pembangun.sesi: kosong", r.stdout); self.assertIn("penonton.sesi: kosong", r.stdout)

    def test_catatan_bukan_tulisan_penonton_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            cat = os.path.join(os.path.dirname(mp), "catatan_tonton.md")
            open(cat, "w").write(open(cat).read().replace("PENULIS: sesi-penonton-b", "PENULIS: sesi-pembangun-a"))
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("bukan penonton.sesi", r.stdout)

    def test_lembar_tonton_kurang_ditolak(self):
        kasus = [("cakupan", lambda j: j["cakupan"].update(akhir=0.75, frame=4), "cakupan 0.00-0.75"),
                 ("fps 2", lambda j: j.update(fps=2), "2 fps (minimal 4"),
                 ("lebar 480", lambda j: j.update(lebar_sel=480), "sel 480 px (minimal 960"),
                 ("md5 lain", lambda j: j["render"].update(md5="0" * 32), "dibuat dari md5 " + "0" * 32)]
        for nama, f, pesan in kasus:
            with self.subTest(nama), tempfile.TemporaryDirectory() as d:
                mp4, mp = iv3.bukti_sintetis(d)
                ubah(self.lt(mp), f)
                r = serah(mp4, mp)
                self.assertEqual(r.returncode, 1, r.stdout); self.assertIn(pesan, r.stdout)

    def test_lembar_tonton_tidak_ada_atau_lembar_diganti_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            open(os.path.join(os.path.dirname(self.lt(mp)), "lembar_001.jpg"), "ab").write(b"x")
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("diganti sesudah dibuat", r.stdout)
            ubah(mp, lambda x: x["tonton"].pop("lembar_tonton"))
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("tonton.lembar_tonton: tidak ada", r.stdout)

    @unittest.skipUnless(ADA_MEDIA, "numpy/cv2 tidak ada")
    def test_lembar_tonton_sungguhan_diterima(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            out = os.path.join(os.path.dirname(mp), "lt2")
            r = jalan(os.path.join(G, "lembar_tonton.py"), mp4, "--out", out)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            j = json.load(open(os.path.join(out, "lembar_tonton.json")))
            self.assertEqual((j["fps"], j["lebar_sel"], j["cakupan"]["frame"]), (4.0, 960, 8))
            self.assertEqual(len(j["lembar"]), 1)
            ubah(mp, lambda x: x["tonton"].update(lembar_tonton={"path": "lt2/lembar_tonton.json"}))
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 0, r.stdout)
            r = jalan(os.path.join(G, "lembar_tonton.py"), mp4, "--out", out, "--fps", "2", "--lebar", "480")
            r = serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("2.0 fps", r.stdout)

    def test_proyek_warisan_ditolak_lengkap_diterima_rantai_diperingatkan(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            r = serah(mp4, mp, "--proyek", d)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("DECISIONS.md tidak ada", r.stdout); self.assertIn("kunci taste tidak ada", r.stdout)
            open(os.path.join(d, "DECISIONS.md"), "w").write("# DECISIONS\n- taste: taste/kunci.html\n")
            os.makedirs(os.path.join(d, "taste")); open(os.path.join(d, "taste", "kunci.html"), "w").write("<html></html>")
            os.makedirs(os.path.join(d, "scripts"))
            open(os.path.join(d, "scripts", "render_r2.sh"), "w").write(
                "#!/bin/bash\npython3 scripts/patch_r1.py\npython3 scripts/patch_r2.py\nnpx hyperframes render hf\n")
            r = serah(mp4, mp, "--proyek", d)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("PERINGATAN (tidak menolak): rantai tambalan scripts/render_r2.sh: 2 lapis", r.stdout)


@unittest.skipUnless(ADA_MEDIA, "numpy/cv2/ffmpeg tidak ada")
class MeteranHaloSorot(unittest.TestCase):
    def test_halo_r22_ditandai_r21_tidak(self):
        for t in ("15_4", "58_9"):
            for v, harap in (("21", 0), ("22", 1)):
                with self.subTest(t=t, v=v), tempfile.TemporaryDirectory() as d:
                    j = os.path.join(d, "h.json")
                    r = jalan(os.path.join(G, "halo_teks.py"), os.path.join(FIX, f"sub_r{v}_{t}s.jpg"), "--json", j,
                              "--out", os.path.join(d, "crop"))
                    b = json.load(open(j))["butir"]
                    self.assertEqual(len(b), harap, r.stdout)
                    self.assertEqual(r.returncode, harap, r.stdout)
                    if harap:
                        self.assertEqual(b[0]["jenis"], "gelap"); self.assertGreaterEqual(b[0]["skor_maks"], 0.2)
                        self.assertGreater(b[0]["bbox"][1], 150)  # zona subtitle di crop
                        self.assertTrue(os.path.isfile(b[0]["crop"]))

    def test_sorot_94_6_ditandai_r21_dan_r22_sorot_menempel_tidak(self):
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "s.json")
            r = jalan(os.path.join(G, "sorot_tambat.py"), *[os.path.join(FIX, f) for f in
                      ("sorot_r21_94_6s.jpg", "sorot_r22_94_6s.jpg", "sorot_r22_11_5s_menempel.jpg")], "--json", j)
            self.assertEqual(r.returncode, 1, r.stdout)
            b = json.load(open(j))
            self.assertEqual(b["sorot"], 3, r.stdout)
            lepas = sorted(os.path.basename(x["still"]) for x in b["butir"])
            self.assertEqual(lepas, ["sorot_r21_94_6s.jpg", "sorot_r22_94_6s.jpg"], r.stdout)
            for x in b["butir"]:
                self.assertTrue(x["memotong"])

    def test_sorot_sintetis_menempel_bersih_bergeser_ditandai(self):
        import numpy as np, cv2
        with tempfile.TemporaryDirectory() as d:
            def gambar(geser):
                im = np.full((400, 900, 3), 240, np.uint8)
                for x0 in (60, 330, 600):  # tiga kartu putih bertepi
                    cv2.rectangle(im, (x0, 120), (x0 + 240, 260), (255, 255, 255), -1)
                    cv2.rectangle(im, (x0, 120), (x0 + 240, 260), (200, 200, 200), 2)
                x0 = 330 + geser
                cv2.rectangle(im, (x0 - 4, 116), (x0 + 244, 264), (30, 240, 230), 5)  # sorot kuning-hijau (BGR)
                p = os.path.join(d, f"g{geser}.png"); cv2.imwrite(p, im); return p
            r = jalan(os.path.join(G, "sorot_tambat.py"), gambar(0))
            self.assertEqual(r.returncode, 0, r.stdout)
            r = jalan(os.path.join(G, "sorot_tambat.py"), gambar(140))
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("garis memotong", r.stdout)


class LintDanRantai(unittest.TestCase):
    def test_lint_sorot_koordinat_tetap_vs_tertambat(self):
        tetap = ('<div id="r19-hm-ring" style="position:absolute;left:462px;top:596px;width:387px;height:105px;'
                 'border:4px solid #E8F420"></div>\n<script>tl.to("#r19-hm-ring", { y: 112, duration: 0.1 }, 3);</script>')
        tambat = ('<div id="sorot-a" style="position:absolute;left:0px;top:0px;width:10px;height:10px;border:4px solid red">'
                  '</div>\n<script>const b = document.querySelector("#kartu").getBoundingClientRect(); '
                  'place("#sorot-a", b);</script>')
        anak = '<div class="kartu"><div class="ring" style="position:absolute;left:-6px;top:-6px;width:100%;border:3px solid red"></div></div>'
        izin = '<!-- sorot-lint: izinkan lingkaran tangan bebas disetujui pemilik -->\n' + tetap.split("\n")[0]
        with tempfile.TemporaryDirectory() as d:
            for nama, isi in (("tetap", tetap), ("tambat", tambat), ("anak", anak), ("izin", izin)):
                open(os.path.join(d, nama + ".html"), "w").write(isi)
            r = jalan(LINT, os.path.join(d, "tetap.html"))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("SOROT_KOORDINAT_TETAP #r19-hm-ring", r.stdout); self.assertIn("SOROT_GESER_TETAP", r.stdout)
            for n in ("tambat", "anak", "izin"):
                r = jalan(LINT, os.path.join(d, n + ".html"))
                self.assertEqual(r.returncode, 0, f"{n}: {r.stdout}")
            self.assertIn("DIIZINKAN", jalan(LINT, os.path.join(d, "izin.html")).stdout)

    def test_rantai_tambal_lapis(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "scripts"))
            sh = os.path.join(d, "render.sh")
            open(sh, "w").write("#!/bin/bash\n# python3 scripts/patch_lama.py (komentar, bukan lapis)\npython3 scripts/patch_r1.py\n"
                                "npx hyperframes render hf -o out.mp4\n")
            j = os.path.join(d, "r.json")
            r = jalan(os.path.join(G, "rantai_tambal.py"), "--proyek", d, "--json", j)
            self.assertEqual(r.returncode, 0, r.stdout); self.assertEqual(json.load(open(j))["lapis_terdalam"], 1)
            open(sh, "a").write("python3 scripts/patch_r2.py\npython3 scripts/patch_r3.py\n")
            r = jalan(os.path.join(G, "rantai_tambal.py"), "--proyek", d, "--json", j)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertEqual(json.load(open(j))["lapis_terdalam"], 3)
            self.assertIn("patch_r1.py -> scripts/patch_r2.py -> scripts/patch_r3.py", r.stdout)


class BriefPekerja(unittest.TestCase):
    def test_warisan_ditolak_lengkap_memuat_tugas_dulu(self):
        from _proyek import cek_blok_skill
        with tempfile.TemporaryDirectory() as d:
            tugas = os.path.join(d, "TUGAS.md"); open(tugas, "w").write("# Tugas\n- perbaiki transisi 0:12\n")
            pr = os.path.join(d, "proyek"); os.makedirs(pr)
            r = jalan(BRIEF, "--proyek", pr, "--tugas", tugas)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("Proyek warisan", r.stdout)
            r = jalan(BRIEF, "--proyek", pr, "--tugas", tugas, "--isi-warisan")
            self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("isi fase 1-2 dulu", r.stdout)
            open(os.path.join(pr, "DECISIONS.md"), "w").write("# D\n")
            os.makedirs(os.path.join(pr, "taste")); open(os.path.join(pr, "taste", "index.html"), "w").write("<html/>")
            open(os.path.join(pr, "keluhan.json"), "w").write('{"versi": 1, "keluhan": []}')
            out = os.path.join(d, "BRIEF.md")
            r = jalan(BRIEF, "--proyek", pr, "--tugas", tugas, "-o", out)
            self.assertEqual(r.returncode, 0, r.stdout)
            from pathlib import Path
            focused = json.loads(Path(out).read_text().split("```json\n", 1)[1].split("```",1)[0])["skill"]
            self.assertEqual(focused["mode"], "focused-v2")
            self.assertEqual(set(focused["sha256"]), {"SKILL.md", "worker.md"})
            self.assertNotIn("NEGATIF.md", Path(out).read_text())
            self.assertTrue(cek_blok_skill(dict(focused, commit="0000000")))
            self.assertTrue(cek_blok_skill(dict(focused, dimuat=["other/SKILL.md", "worker.md"])))
            from _proyek import MG
            import hashlib
            legacy = dict(focused, mode="focused-v1", dimuat=focused["dimuat"]+["NEGATIF.md"])
            legacy["sha256"] = {**focused["sha256"], "NEGATIF.md":
                hashlib.sha256((Path(MG).parent/"_bersama/NEGATIF.md").read_bytes()).hexdigest()}
            self.assertEqual(cek_blok_skill(legacy), [])
            self.assertEqual(cek_blok_skill(focused), [])
            focused["sha256"].clear()
            self.assertTrue(cek_blok_skill(focused))
            r = jalan(BRIEF, "--proyek", pr, "--tugas", tugas, "--full", "-o", out)
            self.assertEqual(r.returncode, 0, r.stdout)
            t = open(out).read()
            urut = [t.index(x) for x in ("perbaiki transisi 0:12", "SKILL.md", "buku-editor.md", "NEGATIF.md", "DECISIONS.md", "kunci taste",
                                         "keluhan.json")]
            self.assertEqual(urut, sorted(urut), "tugas sebelum daftar sumber")
            blok = json.loads(t.split("```json\n", 1)[1].split("```", 1)[0])
            self.assertEqual(cek_blok_skill(blok["skill"]), [])
            self.assertIn("pembangun", blok)
            r = jalan(BRIEF, "--proyek", pr, "--tugas", tugas, "--peran", "penonton", "--render", "akhir.mp4")
            self.assertIn("TANPA daftar keluhan", r.stdout); self.assertIn("Overlay menempel", r.stdout)
            self.assertIn("lembar_tonton.py akhir.mp4", r.stdout)
            self.assertNotIn("keluhan.json`", r.stdout.split("## 3.")[0])  # penonton tidak dipandu keluhan


if __name__ == "__main__":
    unittest.main()
