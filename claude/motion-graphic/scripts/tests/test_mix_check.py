"""mix_check.py: lantai bising diukur di jeda VO nyata, klasifikasi whoosh, ambang puncak SFX, stem hilang."""
import os, sys, tempfile, unittest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "audio"))
import mix_check  # noqa: E402

SR = 16000


def vo_ber_ekor(floor_db=-80.0, dur=30):
    """Bicara 0,6 dtk + ekor peluruhan 0,4 dtk (−6 dB per 50 ms) lalu jeda 1,0 dtk bersih di lantai `floor_db`."""
    rng = np.random.default_rng(3)
    x = rng.standard_normal(dur * SR) * 10 ** (floor_db / 20)
    t0 = 0
    while t0 + int(2 * SR) <= len(x):
        n = int(0.6 * SR); tt = np.arange(n) / SR
        x[t0:t0 + n] += 0.3 * np.sin(2 * np.pi * 180 * tt)
        m = int(0.4 * SR); x[t0 + n:t0 + n + m] += 0.3 * np.sin(2 * np.pi * 180 * np.arange(m) / SR) * 10 ** (-np.arange(m) / (0.05 * SR) * 6 / 20)
        t0 += int(2 * SR)
    return x


class LantaiBising(unittest.TestCase):
    def test_vo_bersih_dengan_ekor_kata_tidak_false_fail(self):
        vo = vo_ber_ekor(-80.0)
        lantai = mix_check.lantai_jeda(vo, SR)
        self.assertIsNotNone(lantai)
        self.assertLess(lantai, -70.0, f"ekor kata ikut terukur: {lantai}")
        self.assertEqual(mix_check.cek_bising(vo, np.zeros_like(vo), SR)[0], [])

    def test_vo_bising_tetap_gagal(self):
        vo = vo_ber_ekor(-40.0)
        self.assertTrue(any("lantai bising" in x for x in mix_check.cek_bising(vo, np.zeros_like(vo), SR)[0]))

    def test_tanpa_jeda_nyata_tidak_diukur(self):
        vo = 0.3 * np.sin(2 * np.pi * 180 * np.arange(10 * SR) / SR)
        self.assertIsNone(mix_check.lantai_jeda(vo, SR))


def sfx_dengan_cue(cue_extra, dur=10):
    """VO puncak 0,3 dan satu bunyi mendadak (1 ms) di t=5 pada stem SFX."""
    vo = 0.3 * np.sin(2 * np.pi * 180 * np.arange(dur * SR) / SR)
    fx = np.zeros(dur * SR); fx[5 * SR:5 * SR + 200] = 0.01
    return vo, fx, [dict({"t": 5.0}, **cue_extra)]


class LantaiVoSangatBising(unittest.TestCase):
    def test_lantai_minus_30_tidak_false_pass(self):
        rng = np.random.default_rng(2); t = np.arange(40 * SR) / SR
        gate = ((t % 1.0) < 0.6).astype(float)
        vo = 0.05 * np.sin(2 * np.pi * 180 * t) * gate + rng.standard_normal(len(t)) * 10 ** (-30 / 20)   # bicara hampir tenggelam di bising −30 dBFS
        fx, sr = np.zeros_like(vo), SR
        self.assertIsNone(mix_check.lantai_jeda(vo, sr))
        g, _ = mix_check.cek_bising(vo, fx, sr)
        self.assertTrue(any("lantai bising" in x for x in g), g)

    def test_vo_bersih_tidak_kena_cadangan(self):
        vo, mu, fx, sr, _ = mix_check._sintetis(floor_db=-75.0)
        g, info = mix_check.cek_bising(vo, fx, sr)
        self.assertEqual(g, [])

    def test_lantai_lebih_dari_minus_55_di_jeda_selalu_gagal(self):
        """Uji tepi AUDIT-S0-R3: amp 0,15 dan 0,10, lantai −30…−40 dBFS (dulu −36/−38 false-pass, tak monoton)."""
        for amp in (0.15, 0.10):
            for floor in (-30, -32, -34, -36, -38, -40, -45, -50):
                rng = np.random.default_rng(5); t = np.arange(40 * SR) / SR
                gate = ((t % 1.0) < 0.6).astype(float)
                vo = amp * np.sin(2 * np.pi * 180 * t) * gate + rng.standard_normal(len(t)) * 10 ** (floor / 20)
                g, _ = mix_check.cek_bising(vo, np.zeros_like(vo), SR)
                self.assertTrue(any("lantai bising" in x for x in g), (amp, floor, g))

    def test_lantai_di_bawah_minus_55_lulus(self):
        for floor in (-60, -70, -80):
            rng = np.random.default_rng(5); t = np.arange(40 * SR) / SR
            gate = ((t % 1.0) < 0.6).astype(float)
            vo = 0.15 * np.sin(2 * np.pi * 180 * t) * gate + rng.standard_normal(len(t)) * 10 ** (floor / 20)
            self.assertEqual(mix_check.cek_bising(vo, np.zeros_like(vo), SR)[0], [], floor)

    def test_vo_bersih_potong_rapat_tanpa_jeda_tidak_false_fail(self):
        """Uji tepi AUDIT-S0-R3 (E23): bicara kontinu, tanpa jeda ≥ 300 ms, dinamika suku kata; dulu p10 −31 gagal palsu."""
        rng = np.random.default_rng(9); t = np.arange(40 * SR) / SR
        seg = rng.uniform(0.02, 1.0, int(40 / 0.1) + 1)               # amplitudo acak per 100 ms (jeda dangkal, tak ada gerombol)
        env = np.repeat(seg, int(0.1 * SR))[:len(t)]
        vo = 0.3 * env * np.sin(2 * np.pi * 180 * t) + rng.standard_normal(len(t)) * 10 ** (-65 / 20)
        self.assertEqual(mix_check.cek_bising(vo, np.zeros_like(vo), SR)[0], [])

    def test_sinus_kontinu_tanpa_jeda_tidak_diukur(self):
        vo = 0.3 * np.sin(2 * np.pi * 180 * np.arange(10 * SR) / SR)
        self.assertIsNone(mix_check.lantai_klaster(vo, SR))
        self.assertEqual(mix_check.cek_bising(vo, np.zeros_like(vo), SR)[0], [])


class KlasifikasiWhoosh(unittest.TestCase):
    def test_cue_bukan_whoosh_tidak_dihukum(self):
        for extra in ({"kind": "ting", "pilar": "transisi"}, {"kind": "cut_kontras", "peran": "transisi"},
                      {"kind": "foto_ganti", "pilar": "transisi", "file": "foto.wav"}, {"kind": "kinetik-cincin", "dengar": "transisi halus"}):
            vo, fx, cues = sfx_dengan_cue(extra)
            self.assertEqual(mix_check.cek_sfx(vo, fx, SR, cues), [], extra)

    def test_whoosh_mendadak_tetap_gagal(self):
        for extra in ({"kind": "whoosh"}, {"peran": "swoosh_slide"}, {"kind": "x", "file": "v17_whoosh_1.wav"},
                      {"kind": "whip"}, {"peran": "whip_transisi"}, {"kind": "x", "file": "v17_whip_1.wav"}):
            vo, fx, cues = sfx_dengan_cue(extra)
            self.assertTrue(any("fade-in" in x for x in mix_check.cek_sfx(vo, fx, SR, cues)), extra)


class AmbangPuncakSfx(unittest.TestCase):
    """Satu angka: whoosh ≤ puncak VO −6 dB (audio.md); median referensi −9…−10 tidak boleh gagal."""
    def _whoosh(self, db_bawah_vo):
        vo = 0.5 * np.sin(2 * np.pi * 180 * np.arange(10 * SR) / SR)
        L = int(0.5 * SR); amp = 0.5 * 10 ** (-db_bawah_vo / 20)
        w = np.sin(2 * np.pi * 900 * np.arange(L) / SR) * amp * np.sin(np.pi * np.arange(L) / L) ** 2
        fx = np.zeros(10 * SR); fx[int(4.75 * SR):int(4.75 * SR) + L] = w
        return mix_check.cek_sfx(vo, fx, SR, [{"t": 5.0, "kind": "whoosh"}])

    def test_minus_9_lulus(self):
        self.assertEqual(self._whoosh(9.0), [])

    def test_minus_7_lulus(self):
        self.assertEqual(self._whoosh(7.0), [])

    def test_minus_4_gagal(self):
        self.assertTrue(any("puncak" in x for x in self._whoosh(4.0)))

    def test_minus_22_gagal(self):
        self.assertTrue(any("terlalu pelan" in x for x in self._whoosh(22.0)))


class BerkasHilang(unittest.TestCase):
    def _tulis(self, d, nama):
        import soundfile as sf
        sf.write(os.path.join(d, nama), np.zeros(SR * 2), SR)

    def test_stem_hilang_pesan_jelas_bukan_traceback(self):
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            self._tulis(d, "stem_vo.wav")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mix_check.jalankan(d)
        self.assertEqual(rc, 1)
        self.assertIn("berkas hilang", buf.getvalue())
        self.assertIn("stem_music.wav", buf.getvalue())

    def test_cue_tanpa_t_dilaporkan_bukan_keyerror(self):
        import contextlib, io, json
        with tempfile.TemporaryDirectory() as d:
            for n in ("stem_vo.wav", "stem_music.wav", "stem_sfx.wav", "mix.wav"):
                self._tulis(d, n)
            json.dump([{"kind": "whoosh"}], open(os.path.join(d, "cues.json"), "w"))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mix_check.jalankan(d)
        self.assertEqual(rc, 1)
        self.assertIn("tanpa 't' berupa angka", buf.getvalue())

    def test_cue_t_null_atau_bukan_angka_dilaporkan(self):
        import contextlib, io, json
        with tempfile.TemporaryDirectory() as d:
            for n in ("stem_vo.wav", "stem_music.wav", "stem_sfx.wav", "mix.wav"):
                self._tulis(d, n)
            json.dump([{"kind": "whoosh", "t": None}, {"kind": "whoosh", "t": "3"}], open(os.path.join(d, "cues.json"), "w"))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mix_check.jalankan(d)
        self.assertEqual(rc, 1)
        self.assertIn("2 cue", buf.getvalue())

    def test_audio_phone_gate_cue_tanpa_t_tidak_keyerror(self):
        import json, subprocess, sys as _s
        ap = os.path.join(os.path.dirname(mix_check.__file__), "audio_phone.py")
        vo, mu, fx, sr, _ = mix_check._sintetis()
        import soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            for n, x in (("stem_vo.wav", vo), ("stem_music.wav", mu), ("stem_sfx.wav", fx), ("mix.wav", vo + mu + fx)):
                sf.write(os.path.join(d, n), x, 48000)
            json.dump([{"kind": "whoosh"}, {"kind": "whoosh", "t": None}], open(os.path.join(d, "cues.json"), "w"))
            r = subprocess.run([_s.executable, ap, "--root", d, "--gate"], capture_output=True, text=True)
        self.assertNotIn("KeyError", r.stderr + r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn("tanpa 't' berupa angka", r.stdout)
        self.assertEqual(r.returncode, 1)


    def test_audio_phone_gate_t_infinity_tidak_overflow(self):
        """Uji tepi AUDIT-S0-R3: t = Infinity/NaN (JSON longgar) dulu OverflowError di audio_phone.py."""
        import subprocess, sys as _s
        ap = os.path.join(os.path.dirname(mix_check.__file__), "audio_phone.py")
        vo, mu, fx, sr, _ = mix_check._sintetis()
        import soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            for n, x in (("stem_vo.wav", vo), ("stem_music.wav", mu), ("stem_sfx.wav", fx), ("mix.wav", vo + mu + fx)):
                sf.write(os.path.join(d, n), x, 48000)
            with open(os.path.join(d, "cues.json"), "w") as f:
                f.write('[{"kind": "whoosh", "t": Infinity}, {"kind": "whoosh", "t": NaN}]')
            r = subprocess.run([_s.executable, ap, "--root", d, "--gate"], capture_output=True, text=True)
        self.assertNotIn("Traceback", r.stderr)
        self.assertNotIn("OverflowError", r.stderr + r.stdout)
        self.assertIn("2 cue", r.stdout)
        self.assertEqual(r.returncode, 1)

class MusikDenganPetaBeat(unittest.TestCase):
    """Dengan peta_beat.json, level/lubang musik mengikuti niat cue (gerbang final cek 4): mix_check hanya melaporkan."""
    def jalan(self, peta):
        import soundfile as sf
        vo, mu, fx, sr, cues = mix_check._sintetis(lubang=True)
        with tempfile.TemporaryDirectory() as d:
            for n, x in (("stem_vo", vo), ("stem_music", mu), ("stem_sfx", fx), ("mix", vo + mu + fx)): sf.write(os.path.join(d, n + ".wav"), x, sr)
            if peta: open(os.path.join(d, "peta_beat.json"), "w").write("{}")
            return mix_check.jalankan(d)

    def test_lubang_gagal_tanpa_peta_lulus_dengan_peta(self):
        self.assertEqual(self.jalan(False), 1); self.assertEqual(self.jalan(True), 0)

    def test_musik_tenggelam_gagal_walau_ada_peta_beat(self):
        import contextlib, io, soundfile as sf
        vo, mu, fx, sr, _ = mix_check._sintetis(musik_db=-20.0)
        with tempfile.TemporaryDirectory() as d:
            for n, x in (("stem_vo", vo), ("stem_music", mu), ("stem_sfx", fx), ("mix", vo + mu + fx)):
                sf.write(os.path.join(d, n + ".wav"), x, sr)
            open(os.path.join(d, "peta_beat.json"), "w").write("{}")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = mix_check.jalankan(d)
        self.assertEqual(rc, 1)
        self.assertIn("musik tenggelam", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
