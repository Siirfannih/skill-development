"""Reproduksi temuan audit agy putaran 3 (A3/B3, non-pemblokir) sebelum perbaikan.

A3-F001 / B3-F001  serah_gate menerima lembar_kontak / lembar_hp 0 byte, direktori, atau bukan gambar; keluhan.path
                   kosong memicu IsADirectoryError.
A3-F002            g01_g10_audio.py --json tanpa kunci atas "dalam_target": serah_gate selalu membaca laporan audio
                   sebagai DI LUAR TARGET.
B3-F002            serah_gate tidak memeriksa apakah t keluhan tercakup rentang t0..t1 strip.json.
"""
import json
import os
import sys
import tempfile
import unittest

SINI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SINI)
import test_indera_v3 as iv3  # noqa: E402
from test_temuan_r2 import SERAH, jalan, md5  # noqa: E402

JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 64 + b"\xff\xd9"


class R3(unittest.TestCase):
    def serah(self, mp4, mp):
        r = jalan(SERAH, mp4, "--manifest", mp)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        return r

    def ubah(self, mp, f):
        d = json.load(open(mp)); f(d); json.dump(d, open(mp, "w"))

    def qc(self, mp):
        return os.path.dirname(mp)

    def test_kontrol_bukti_sintetis_diterima(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 0, r.stdout)

    # A3-F001 / B3-F001
    def test_lembar_kontak_nol_byte_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            open(os.path.join(self.qc(mp), "SELURUH.jpg"), "wb").close()
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("0 byte", r.stdout)

    def test_lembar_hp_direktori_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            self.ubah(mp, lambda x: x["tonton"]["lembar_hp"].update(path="."))
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("bukan berkas", r.stdout)

    def test_lembar_kontak_bukan_gambar_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            open(os.path.join(self.qc(mp), "SELURUH.jpg"), "w").write("bukan gambar sama sekali")
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("bukan gambar", r.stdout)

    def test_keluhan_path_kosong_tidak_crash(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            self.ubah(mp, lambda x: x["keluhan"].update(path=""))
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("keluhan", r.stdout)

    # B3-F002
    def test_strip_tidak_mencakup_t_keluhan_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            vd = os.path.join(d, "qc", "keluhan", "K01_0001.00s"); sj = os.path.join(vd, "strip.json")
            j = json.load(open(sj)); j.update(t0=5.0, t1=6.0); json.dump(j, open(sj, "w"))  # keluhan t=1.0
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("tidak mencakup", r.stdout)

    # A3-F002
    def test_ukur_audio_bentuk_g01_dalam_target_terbaca_dalam_target(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            h = md5(mp4)
            g01 = {"video": "akhir.mp4", "render_md5": h,
                   "hasil": {"G1": {"dalam_target": True, "berlaku": True}, "G6": {"dalam_target": True, "berlaku": True}},
                   "tidak_terukur": []}
            json.dump(g01, open(os.path.join(self.qc(mp), "ukur_audio.json"), "w"))
            self.ubah(mp, lambda x: x["ukur"].append({"alat": "audio", "json": "ukur_audio.json"}))
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("ukur audio: DALAM TARGET", r.stdout)

    def test_ukur_audio_tidak_terukur_bukan_dalam_target(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = iv3.bukti_sintetis(d)
            g01 = {"render_md5": md5(mp4), "hasil": {"G1": {"dalam_target": True}}, "tidak_terukur": ["G10"]}
            json.dump(g01, open(os.path.join(self.qc(mp), "ukur_audio.json"), "w"))
            self.ubah(mp, lambda x: x["ukur"].append({"alat": "audio", "json": "ukur_audio.json"}))
            r = self.serah(mp4, mp)
            self.assertIn("ukur audio: DI LUAR TARGET", r.stdout)


if __name__ == "__main__":
    unittest.main()
