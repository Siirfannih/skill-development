#!/usr/bin/env python3
"""Uji peta beat (lego/peta_beat.py): validator skema, 4a kejernihan, 4b peta terwujud, 4c loop, 4d fokus visual, 6 isi kotak.
Data sintetis kecil; tidak ada angka kiblat di uji ini (batas datang dari peta yang ditulis uji)."""
import json, os, subprocess, sys, tempfile, unittest
import numpy as np, soundfile as sf

LEGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lego")
sys.path.insert(0, LEGO)
import peta_beat as pb

SR = 22050


def peta(**kw):
    P = {"versi": 1, "beat": [{"t": 1.0, "sebab": "kata 'Claude'"}],
         "musik": {"kejernihan_min_db": 6, "kejernihan_dasar": "VO bersih, p10 -9 dB dari median", "toleransi_dtk": 0.5, "toleransi_db": 2,
                   "cue": [{"t0": 0, "t1": 10, "berkas": "a.wav", "niat": "tahan"}]},
         "visual": {"toleransi_dtk": 0.3, "fokus": [{"t": 1.0, "elemen": "A", "aksi": "masuk", "sebab": "kata 'Claude'"}]}}
    for k, v in kw.items(): P[k] = v
    return P


def tulis_json(d, nama, obj):
    p = os.path.join(d, nama)
    with open(p, "w") as f: json.dump(obj, f)
    return p


class Validator(unittest.TestCase):
    def cek(self, P, musik=True):
        with tempfile.TemporaryDirectory() as d:
            return pb.baca(tulis_json(d, "p.json", P), musik)

    def test_peta_tidak_ada_nyatakan(self):
        P, t = pb.baca("/tidak/ada/peta_beat.json", True)
        self.assertIsNone(P); self.assertIn("nyatakan peta beat", t[0]["pesan"])

    def test_peta_lengkap_sah(self):
        P, t = self.cek(peta()); self.assertEqual(t, []); self.assertIsNotNone(P)

    def test_musik_wajib_bila_musik_ya_tidak_bila_tidak(self):
        P = peta(); P.pop("musik")
        self.assertIn("`musik` wajib", self.cek(P)[1][0]["pesan"]); self.assertEqual(self.cek(P, musik=False)[1], [])

    def test_batas_dan_dasar_wajib(self):
        P = peta(); P["musik"].pop("kejernihan_min_db"); P["musik"].pop("kejernihan_dasar")
        p = " | ".join(x["pesan"] for x in self.cek(P)[1])
        self.assertIn("kejernihan_min_db", p); self.assertIn("kejernihan_dasar", p)

    def test_loop_harus_alasan(self):
        P = peta(); P["musik"]["cue"][0]["loop"] = True
        self.assertIn("loop harus alasan", self.cek(P)[1][0]["pesan"])

    def test_aksi_dan_niat_tervalidasi(self):
        P = peta(); P["visual"]["fokus"][0]["aksi"] = "goyang"; P["musik"]["cue"][0]["niat"] = "keras"
        p = " | ".join(x["pesan"] for x in self.cek(P)[1])
        self.assertIn("visual.fokus[0]", p); self.assertIn("musik.cue[0]", p)

    def test_beat_wajib_sebab(self):
        self.assertIn("beat[0]", self.cek(peta(beat=[{"t": 1}]))[1][0]["pesan"])


class Musik(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory(); d = cls.d = cls.t.name
        n = 12 * SR; tt = np.arange(n) / SR; rng = np.random.default_rng(1)
        bicara = ((tt % 2) < 1.4).astype(np.float32)                       # VO: 1,4 dtk bicara, 0,6 dtk jeda
        cls.vo = os.path.join(d, "vo.wav"); sf.write(cls.vo, (0.3 * rng.standard_normal(n) * bicara).astype(np.float32), SR)
        bed = 0.02 * rng.standard_normal(n).astype(np.float32)
        keras = bed.copy(); keras[6 * SR:] *= 15                           # 0-6 dtk dalam, 6-12 dtk sejajar suara
        cls.musik = os.path.join(d, "musik.wav"); sf.write(cls.musik, keras, SR)
        cls.pendek = os.path.join(d, "pendek.wav"); sf.write(cls.pendek, bed[: 4 * SR], SR)

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def P(self, cue):
        P = peta(); P["musik"]["cue"] = cue; return P

    def test_4a_hanya_cue_yang_menutupi_suara(self):
        t = pb.cek_kejernihan(self.P([{"t0": 0, "t1": 6, "berkas": "m", "niat": "tahan"}, {"t0": 6, "t1": 12, "berkas": "m", "niat": "tahan"}]), self.vo, self.musik)
        self.assertEqual([(x["cek"], x["t0"]) for x in t], [("cek4a-kejernihan", 6)])

    def test_4c_loop_diam_diam_dan_loop_beralasan(self):
        r = tulis_json(self.d, "rencana.json", {"cues": [{"file": self.pendek, "t0": 0, "t1": 10, "src_start": 0, "loop": True}]})
        self.assertEqual([x["cek"] for x in pb.cek_loop(None, r)], ["cek4c-loop"])
        ok = self.P([{"t0": 0, "t1": 10, "berkas": "pendek.wav", "niat": "tahan", "loop": "pola ostinato sengaja diulang"}])
        self.assertEqual(pb.cek_loop(ok, r), [])

    def test_4b_niat_naik_harus_naik(self):
        t = pb.cek_terwujud(self.P([{"t0": 0, "t1": 12, "berkas": "m", "niat": "turun"}]), self.musik)
        self.assertTrue(any("berniat turun" in x["pesan"] for x in t), t)
        t = pb.cek_terwujud(self.P([{"t0": 0, "t1": 12, "berkas": "m", "niat": "naik"}]), self.musik)
        self.assertFalse(any("berniat naik" in x["pesan"] for x in t), t)

    def test_4b_hit_tanpa_peristiwa(self):
        t = pb.cek_terwujud(self.P([{"t0": 0, "t1": 12, "berkas": "m", "niat": "tahan", "hit": [2.0]}]), self.musik)
        self.assertTrue(any("hit cue 0 2.0" in x["pesan"] for x in t), t)


def lapisan(d, nama, geq_a, geq_lum="255", dur=3, s="64x36"):
    src = os.path.join(d, nama)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black@0.0:s={s}:r=30:d={dur},format=yuva444p",
                    "-vf", f"geq=lum='{geq_lum}':cb='128':cr='128':a='{geq_a}'", "-c:v", "prores_ks", "-profile:v", "4444",
                    "-pix_fmt", "yuva444p10le", src], check=True)
    return src


class Visual(unittest.TestCase):
    def jalan(self, P, geq_a, geq_lum="255"):
        with tempfile.TemporaryDirectory() as d:
            lapisan(d, "a.mov", geq_a, geq_lum)
            L = {"fps": 30, "w": 64, "h": 36, "lapisan": [{"id": "A", "src": "a.mov", "t": 0, "x": 0, "y": 0}]}
            return pb.cek_visual(P, L, d)

    def test_4d_masuk_tepat_lulus_terlambat_gagal(self):
        muncul = "if(gte(T,1),255,0)"                       # kotak penuh muncul di 1,0 dtk lalu diam
        t4, _ = self.jalan(peta(), muncul); self.assertEqual(t4, [])
        P = peta(); P["visual"]["fokus"][0]["t"] = 2.0; P["beat"] = [{"t": 2.0, "sebab": "x"}]
        t4, _ = self.jalan(P, muncul)
        self.assertTrue(any("`masuk` pada 2.00" in x["pesan"] for x in t4), t4)
        self.assertTrue(any("gerak tanpa sebab" in x["pesan"] for x in t4), t4)

    def test_4d_diam_tetapi_bergerak(self):
        P = peta(); P["visual"]["fokus"] = [{"t": 0, "elemen": "A", "aksi": "diam", "sebab": "latar"}]; P["beat"] = [{"t": 0.0, "sebab": "awal"}]
        t4, _ = self.jalan(P, "255", geq_lum="128+100*sin(T*6)")
        self.assertTrue(any("ditandai `diam`" in x["pesan"] for x in t4), t4)

    def test_6_kartu_kosong_gagal_kartu_berisi_lulus(self):
        kartu = "if(between(X,8,56)*between(Y,4,32),255,0)"
        _, t6 = self.jalan(None, kartu)
        self.assertEqual([x["cek"] for x in t6], ["cek6-isi"])
        _, t6 = self.jalan(None, kartu, geq_lum="if(between(Y,10,12)*between(X,12,40),20,240)")   # satu baris teks gelap
        self.assertEqual(t6, [])

    def test_6_teks_tanpa_kartu_tidak_dihitung(self):
        _, t6 = self.jalan(None, "if(between(Y,10,12),255,0)")              # hanya garis tipis, bukan kartu
        self.assertEqual(t6, [])


if __name__ == "__main__":
    unittest.main()
