#!/usr/bin/env python3
"""Tes SFX bersambung (arahan Irfan 10 Des 12:20, usulan KEPUTUSAN #23/#26) dan hierarki level di mix_cues.py.

Negatif dulu (dijalankan pada snapshot main e94c0a92 sebelum perbaikan):
  - katalog_sfx.py tidak menyimpan ekor_ms/kepala/ekor  -> KatalogPita gagal (KeyError)
  - mix_cues.py tidak kenal --log-sambung / --sfx-maks-vs-vo, SFX boleh di atas VO, bass BGM dipotong per kata
                                                         -> MixerSambung gagal (exit 2 argumen / angka)
  - scripts/gerbang/sambung_sfx.py tidak ada            -> MeteranSambung gagal
"""
import json, os, re, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(AKAR, "scripts", "audio"))
import test_audio_v3 as v3  # noqa: E402

PY = sys.executable
KATALOG = os.path.join(AKAR, "scripts", "audio", "katalog_sfx.py")
MIXER = os.path.join(AKAR, "scripts", "audio", "mix_cues.py")
METER = os.path.join(AKAR, "scripts", "gerbang", "sambung_sfx.py")
SR = 48000; DUR = 32.0  # = test_audio_v3b.DUR (vo_sintetis memakainya); VO bicara 0,3-6,0 dtk


def jalan(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def siapkan(d):
    import numpy as np, soundfile as sf
    import test_audio_v3b as v3b
    src = v3.sintesis_sfx(f"{d}/sfx")
    r = jalan([PY, KATALOG, "--keluar", f"{d}/kat.json"] + src); assert r.returncode == 0, r.stdout + r.stderr
    vo, _ = v3b.vo_sintetis(int(DUR * SR), np.random.default_rng(3))
    sf.write(f"{d}/vo.wav", vo.astype(np.float32), SR)
    sf.write(f"{d}/bgm.wav", v3b.bgm_sintetis("build", DUR, 19.0).astype(np.float32), SR)
    return json.load(open(f"{d}/kat.json"))


def cue(kat, cid, berkas, t_on, kelas_event="objek.muncul", level=-3.0, **x):
    m = kat["berkas"][berkas]
    c = {"id": cid, "event": f"e-{cid}", "bagian": "utama", "kelas_event": kelas_event, "kelas_sfx": m["kelas"],
         "berkas": berkas, "t_puncak": round(t_on - m["onset_ms"] / 1000 + m["puncak_ms"] / 1000, 4),
         "t_mulai": round(t_on - m["onset_ms"] / 1000, 4), "puncak_ms": m["puncak_ms"], "onset_ms": m["onset_ms"],
         "level_target_db_vs_vo": level, "durasi": m["durasi"], "pitch": 1.0, "alasan": "uji sambung"}
    c.update(x)
    return c


def tulis_cues(d, nama, cues):
    json.dump({"versi": 1, "sumber": {"katalog": f"{d}/kat.json", "events": "(sintetis)", "kelas": "spec/sfx-kelas.json"}, "cues": cues}, open(f"{d}/{nama}", "w"), indent=1)
    return f"{d}/{nama}"


def mix(d, cues_p, out, *ekstra):
    return jalan([PY, MIXER, cues_p, "--vo", f"{d}/vo.wav", "--bgm", f"{d}/bgm.wav", "--out", f"{d}/{out}.wav",
                  "--stem-dir", f"{d}/{out}", "--bed-vs-vo", "-18", "--lufs", "-14", "--log-sambung", f"{d}/{out}.json"]
                 + list(ekstra))


@unittest.skipUnless(v3.ada_alat(), "numpy/scipy/soundfile/ffmpeg belum terpasang")
class KatalogPita(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="sambung-kat-"); cls.kat = siapkan(cls.d)["berkas"]

    def test_ekor_dan_pita_kepala_ekor_tersimpan(self):
        hit, tick = self.kat["hit0.wav"], self.kat["tick0.wav"]
        self.assertEqual(hit["ekor"]["pita"], "rendah")        # badan 110 Hz
        self.assertEqual(tick["kepala"]["pita"], "tengah")     # derau 900-2400 Hz
        self.assertGreater(hit["ekor_ms"], tick["ekor_ms"])     # ekor hit 0,45 dtk > tick 60 ms
        for m in (hit, tick):
            self.assertEqual(set(m["kepala"]["pita_db"]), {"rendah", "tengah", "tinggi"})


@unittest.skipUnless(v3.ada_alat(), "numpy/scipy/soundfile/ffmpeg belum terpasang")
class MixerSambung(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = d = tempfile.mkdtemp(prefix="sambung-mix-"); kat = cls.kat = siapkan(d)
        cls.cues = [cue(kat, "a1", "hit0.wav", 2.00, "transisi.cut"), cue(kat, "b1", "hit1.wav", 2.10, "kamera.punch"),   # pita sama
                    cue(kat, "a2", "hit2.wav", 3.00, "transisi.cut"), cue(kat, "b2", "tick0.wav", 3.10, "teks.blok_muncul"),  # pita beda
                    cue(kat, "a3", "hit0.wav", 4.00, "transisi.cut"),
                    cue(kat, "b3", "hit1.wav", 4.10, "kamera.punch", sambung={"fade_out_ms": 25}),                     # editor
                    cue(kat, "c1", "pop0.wav", 5.00), cue(kat, "c2", "pop1.wav", 5.25),                                # selang
                    cue(kat, "k1", "pluck0.wav", 5.70, "objek.muncul", level=6.0)]                                     # di atas VO
        cls.p = tulis_cues(d, "cues.json", cls.cues)
        cls.r = mix(d, cls.p, "bawaan")
        cls.r_mati = mix(d, cls.p, "mati", "--sambung", "mati=1")
        cls.r_lepas = mix(d, cls.p, "lepas", "--sfx-maks-vs-vo", "10")

    def baris(self, r, cid):
        return next(l for l in r.stdout.splitlines() if re.match(rf"\s+{cid}\s", l))

    def gain(self, r, cid):
        return float(re.search(r"gain\s+([+-][\d.]+) dB", self.baris(r, cid)).group(1))

    def test_mixer_keluar_0(self):
        for r in (self.r, self.r_mati, self.r_lepas):
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_log_per_pasangan_pita_sama_vs_beda(self):
        log = {(p["a"], p["b"]): p for p in json.load(open(f"{self.d}/bawaan.json"))["pasangan"]}
        sama, beda = log[("a1", "b1")], log[("a2", "b2")]
        self.assertTrue(sama["pita_sama"]); self.assertFalse(beda["pita_sama"])
        self.assertEqual((sama["fade_out_ms"], sama["dalam_db"]), (10.0, None))     # pita sama: cepat, sampai sunyi
        self.assertEqual((beda["fade_out_ms"], beda["dalam_db"]), (30.0, -12.0))    # pita beda: lebih lama, ekor tetap terasa
        self.assertLessEqual(sama["fade_in_ms"], 5.0)                               # hit: transien utuh
        self.assertEqual(log[("a3", "b3")]["fade_out_ms"], 25.0)
        self.assertEqual(log[("a3", "b3")]["keputusan"], "editor (cue.sambung)")
        self.assertIn("sambung a1 -> b1", self.r.stdout)

    def test_fade_hanya_mengubah_sesudah_onset_b(self):
        import numpy as np, soundfile as sf
        x, _ = sf.read(f"{self.d}/bawaan/stem_sfx.wav"); y, _ = sf.read(f"{self.d}/mati/stem_sfx.wav")
        # loudness akhir dinormalisasi per mix: samakan skala di bagian sebelum onset B dulu
        t_on_b = 2.10; i0, i1 = int(1.95 * SR), int((t_on_b - 0.002) * SR)
        k = np.sum(x[i0:i1] * y[i0:i1]) / np.sum(y[i0:i1] ** 2); y = y * k
        puncak = np.abs(y[i0:i1]).max(); beda = np.abs(x - y).max(1)
        self.assertLess(beda[i0:i1].max() / puncak, 1e-3)                                  # sebelum onset B: sama
        self.assertGreater(beda[int(t_on_b * SR):int((t_on_b + 0.05) * SR)].max() / puncak, 0.05)  # sesudahnya ekor A turun

    def test_sfx_tidak_melampaui_vo(self):
        self.assertIn("batas atas VO+0", self.baris(self.r, "k1"))
        self.assertAlmostEqual(self.gain(self.r_lepas, "k1") - self.gain(self.r, "k1"), 6.0, delta=0.6)

    def test_gain_editor_dihormati_dengan_peringatan(self):
        c = [dict(self.cues[-1], gain_db=self.gain(self.r_lepas, "k1"))]
        r = mix(self.d, tulis_cues(self.d, "cues_gain.json", c), "gain")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("gain_db editor membuat SFX", r.stdout)
        self.assertIn("gain_db cue (editor)", self.baris(r, "k1"))

    def test_level_berselang_gerak_beruntun(self):
        self.assertNotIn("selang", self.baris(self.r, "c1")); self.assertIn("selang-2", self.baris(self.r, "c2"))

    def test_pitch_suara_asli(self):
        self.assertNotIn("pitch", self.r.stdout.split("aturan ducking")[0].lower().replace("pitch 1", ""))

    def test_ducking_bawaan_tanpa_carve_dan_tanpa_potong_bass(self):
        import mix_cues as mc
        self.assertEqual((mc.ATURAN_BAWAAN["duck_db"], mc.ATURAN_BAWAAN["bass_db"]), (0.0, 0.0))
        self.assertGreater(mc.ATURAN_BAWAAN["lebar_db"], 0.0)
        import numpy as np
        m = np.array([0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0], bool)
        self.assertEqual(mc.tahan_jeda(m, 3).astype(int).tolist(), [0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 0])


@unittest.skipUnless(v3.ada_alat(), "numpy/scipy/soundfile/ffmpeg belum terpasang")
class MeteranSambung(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = d = tempfile.mkdtemp(prefix="sambung-ukur-"); kat = siapkan(d)
        cls.p = tulis_cues(d, "cues.json", [cue(kat, "a1", "hit0.wav", 2.00), cue(kat, "b1", "hit1.wav", 2.10),
                                            cue(kat, "t1", "tick0.wav", 4.0, pan=0.4), cue(kat, "t2", "tick1.wav", 4.2, pan=0.4),
                                            cue(kat, "t3", "tick2.wav", 4.4, pan=0.4)])
        assert mix(d, cls.p, "bawaan").returncode == 0
        assert mix(d, cls.p, "mati", "--sambung", "mati=1").returncode == 0

    def ukur(self, *ekstra):
        j = tempfile.mktemp(suffix=".json")
        r = jalan([PY, METER, self.p, "--json", j] + list(ekstra))
        return r, (json.load(open(j)) if os.path.exists(j) else None)

    def test_tanpa_log_tabrakan_pita_sama_dilaporkan(self):
        r, j = self.ukur()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertEqual([(p["a"], p["b"]) for p in j["tabrakan"]], [("a1", "b1")])
        self.assertIn("Saran keputusan editor", r.stdout)
        self.assertNotIn("terlalu banyak", r.stdout)

    def test_log_mixer_tersambung_bukan_tabrakan(self):
        r, j = self.ukur("--log-sambung", f"{self.d}/bawaan.json")
        self.assertEqual(r.returncode, 0, r.stdout); self.assertEqual(j["tabrakan"], [])
        r, j = self.ukur("--log-sambung", f"{self.d}/mati.json")
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_deret_seragam_posisi_dan_level_sama(self):
        r, j = self.ukur()
        self.assertEqual([s["cue"] for s in j["seragam"]], [["t1", "t2", "t3"]])


if __name__ == "__main__":
    unittest.main()
