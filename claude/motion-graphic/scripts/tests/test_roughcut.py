"""Tes fase 1 rough cut (`scripts/roughcut/`): deteksi, render crossfade, pipeline, dan rekaman nyata.

Jalankan:  ~/work/mg-venv/bin/python -m unittest scripts/tests/test_roughcut.py   (atau pytest bila ada)
Tes nyata (lambat, ~5 menit) hanya jalan bila env diisi, selain itu di-skip dengan alasan jelas:
  MG_UJI_DJI=<rekaman mentah .MP4>  MG_UJI_DJI_TRANSKRIP=<transkrip.json dari roughcut/transkrip.py>
Kata sintetis menggantikan Whisper; bunyi "kata" = nada harmonik bergeser (spektrum berubah seperti ucapan),
"eee" = vokal ditahan (spektrum stabil).
"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

import numpy as np
import soundfile as sf

AKAR = Path(__file__).resolve().parents[2]
RC = AKAR / "scripts/roughcut"
sys.path.insert(0, str(RC))
import deteksi as D  # noqa: E402
import sambung as S  # noqa: E402

SR = 16000
FPS = (30000, 1001)


def bunyi_kata(x, t0, t1, f0=140, f1=230, amp=0.2):
    t = np.arange(int(t0 * SR), int(t1 * SR)) / SR
    tt = t - t0
    f = f0 + (f1 - f0) * tt / (t1 - t0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = sum(np.sin(k * ph) / k for k in (1, 2, 3, 4, 5))
    env = np.clip(np.sin(np.pi * tt / (t1 - t0)), 0, None) ** 0.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt))
    x[int(t0 * SR):int(t0 * SR) + len(t)] += amp * env * sig / 2


def bunyi_eee(x, t0, t1, amp=0.06):  # filler nyata lebih pelan dari kata (DJI: -23,9 dB vs p75 ucapan -19,5)
    t = np.arange(int(t0 * SR), int(t1 * SR)) / SR
    ph = 2 * np.pi * 150 * t
    sig = sum(np.sin(k * ph) / k for k in (1, 2, 3, 4))
    env = np.minimum(1, np.minimum((t - t0) / 0.03, (t1 - t) / 0.03))
    x[int(t0 * SR):int(t0 * SR) + len(t)] += amp * env * sig / 2


def rekam(susunan, dur=None):
    """susunan: list (teks, durasi_bunyi, jeda_setelah) ; teks '~eee' = filler tanpa kata Whisper, 'eee' = filler dengan kata.
    Kembalikan (x, kata)."""
    total = 0.5 + sum(d + j for _, d, j in susunan) + 1.0
    rng = np.random.default_rng(1)
    x = (rng.standard_normal(int((dur or total) * SR)) * 10 ** (-65 / 20)).astype(np.float64)
    kata, t = [], 0.5
    for n, (w, d, j) in enumerate(susunan):
        if w.startswith("~!"):            # bunyi tanpa kata Whisper yang sekeras ucapan (kata yang digeser Whisper)
            bunyi_kata(x, t, t + d, 130, 210, amp=0.6)
        elif w.startswith("~"):
            bunyi_eee(x, t, t + d)
        elif w.lower().strip(",.") in ("eee", "emm"):
            bunyi_eee(x, t, t + d); kata.append({"w": w, "s": round(t, 3), "e": round(t + d, 3), "p": 0.9})
        else:
            bunyi_kata(x, t, t + d, 120 + 15 * (n % 5), 200 + 20 * (n % 4))
            kata.append({"w": w, "s": round(t, 3), "e": round(t + d, 3), "p": 0.95})
        t += d + j
    return x.astype(np.float32), kata


def analisa(susunan):
    x, kata = rekam(susunan)
    return D.analisa(x, SR, kata, *FPS), kata


def teks_hasil(an):
    keep = [k for k in an["kata"] if any(a <= (k["s"] + k["e"]) / 2 < b for a, b in an["klip"])]
    return " ".join(D.norm_tok(k["w"]) for k in keep)


BERSIH = [("aku", .3, .15), ("mau", .25, .12), ("cerita", .4, .2), ("sedikit.", .35, .4), ("ini", .25, .15),
          ("tentang", .35, .14), ("video,", .35, .25), ("yang", .2, .12), ("aku", .25, .13), ("buat.", .35, .3)]


class Deteksi(unittest.TestCase):
    def test_negatif_ucapan_bersih_tidak_dipotong(self):
        an, _ = analisa(BERSIH)
        self.assertEqual(an["potong"], [], an["potong"])
        self.assertEqual(len(an["klip"]), 1)
        self.assertEqual(teks_hasil(an), " ".join(D.norm_tok(w) for w, _, _ in BERSIH))

    def test_filler_kata_dibuang(self):
        s = BERSIH[:3] + [("eee", .45, .1)] + BERSIH[3:]
        an, _ = analisa(s)
        self.assertTrue(any("filler" in c["jenis"] for c in an["potong"]))
        self.assertNotIn("eee", teks_hasil(an).split())
        self.assertEqual(teks_hasil(an), " ".join(D.norm_tok(w) for w, _, _ in BERSIH))

    def test_filler_tanpa_kata_whisper_dibuang(self):
        s = BERSIH[:2] + [("cerita", .4, .1), ("~eee", .5, .15)] + BERSIH[3:]
        x, kata = rekam(s)
        an = D.analisa(x, SR, kata, *FPS)
        c = [c for c in an["potong"] if "filler" in c["jenis"]]
        self.assertEqual(len(c), 1, an["potong"])
        t_eee = 0.5 + sum(d + j for _, d, j in s[:3])
        self.assertLessEqual(c[0]["mulai"], t_eee + 0.02)
        self.assertGreaterEqual(c[0]["akhir"], t_eee + 0.5 - 0.02)
        self.assertGreaterEqual(c[0]["confidence"], D.CONF_YAKIN)   # vokal stabil >= 0,2 dtk

    def test_negatif_bunyi_sekeras_ucapan_tanpa_kata_tidak_dipotong(self):
        """F006 (audit B): bunyi tanpa kata Whisper yang >= p75 ucapan (DJI 127,5 dtk: kata 'jadi' digeser Whisper)
        tidak boleh dipotong otomatis; masuk ragu (cek model) dan bunyinya tetap ada di klip."""
        s = BERSIH[:2] + [("cerita", .4, .1), ("~!jadi", .4, .15)] + BERSIH[3:]
        x, kata = rekam(s)
        an = D.analisa(x, SR, kata, *FPS)
        t0 = 0.5 + sum(d + j for _, d, j in s[:3]); t1 = t0 + 0.4
        dipotong = [c for c in an["potong"] if c["mulai"] < t1 - 0.05 and c["akhir"] > t0 + 0.05]
        self.assertEqual(dipotong, [], "bunyi sekeras ucapan ikut dipotong")
        self.assertTrue(any(a <= t0 + 0.05 and t1 - 0.05 <= b for a, b in an["klip"]), an["klip"])
        self.assertTrue(any(r.get("cek") and r["confidence"] < D.CONF_POTONG and abs(r["t"] - t0) < 0.6 for r in an["ragu"]),
                        an["ragu"])

    def test_jeda_panjang_dipendekkan_ke_rentang_alami(self):
        s = list(BERSIH); s[1] = ("mau", .25, 1.3)
        an, _ = analisa(s)
        self.assertEqual(len(an["potong"]), 1)
        c = an["potong"][0]
        self.assertIn("jeda", c["jenis"])
        lo, hi, _ = D.JEDA["frasa"]
        self.assertTrue(lo - 0.03 <= c["jeda_hasil"] <= hi + 0.03, c)

    def test_take_ganda_take_terakhir_dipakai(self):
        s = [("besok", .35, .35), ("aku", .3, .12), ("mau", .25, .12), ("pergi", .3, .1), ("ke", .15, .7),
             ("aku", .3, .12), ("mau", .25, .12), ("pergi", .3, .12), ("ke", .15, .1), ("pasar.", .4, .3)]
        an, _ = analisa(s)
        self.assertEqual(teks_hasil(an), "besok aku mau pergi ke pasar")
        tk = [c for c in an["potong"] if "take_ganda" in c["jenis"]]
        self.assertEqual(len(tk), 1)
        self.assertEqual([an["kata"][i]["w"] for i in tk[0]["kata_dibuang"]], ["aku", "mau", "pergi", "ke"])
        # yang dibuang take PERTAMA (lebih awal), bukan yang terakhir
        self.assertLess(tk[0]["akhir"], 0.5 + 0.7 + 1.2 + 1.5)

    def test_salah_mulai_kata_terpotong(self):
        s = [("aku", .3, .12), ("menghabis", .3, .3), ("menghabiskan", .5, .12), ("waktu.", .35, .3)]
        an, _ = analisa(s)
        self.assertEqual(teks_hasil(an), "aku menghabiskan waktu")

    def test_negatif_struktur_sejajar_bukan_take(self):
        s = [("bagaimana", .4, .1), ("sebuah", .3, .1), ("video", .3, .1), ("dibuat,", .35, .25),
             ("bagaimana", .4, .1), ("sebuah", .3, .1), ("video", .3, .1), ("diedit.", .35, .3)]
        an, _ = analisa(s)
        self.assertFalse(any("take_ganda" in c["jenis"] for c in an["potong"]), an["potong"])
        self.assertEqual(len(teks_hasil(an).split()), 8)
        self.assertTrue(any(r["jenis"] == "take_ganda_ragu" for r in an["ragu"]))   # tetap ditandai ragu

    def test_negatif_reduplikasi_bukan_salah_mulai(self):
        s = [("banyak", .3, .1), ("konten", .3, .0), ("-konten", .3, .1), ("baru.", .3, .3)]
        an, _ = analisa(s)
        self.assertEqual(an["potong"], [])
        self.assertIn("konten-konten", teks_hasil(an))

    def test_tidak_ada_klip_sangat_pendek_di_antara_dua_jeda(self):
        s = list(BERSIH); s[3] = ("sedikit.", .35, 1.0); s[4] = ("ini", .25, 1.0)
        an, _ = analisa(s)
        pendek = [b - a for a, b in an["klip"][1:-1] if b - a < D.MIN_KLIP]
        self.assertEqual(pendek, [], an["klip"])
        self.assertGreaterEqual(len(an["potong"]), 1)

    def test_titik_potong_di_batas_frame_dan_sunyi(self):
        s = list(BERSIH); s[4] = ("ini", .25, 1.0)
        an, _ = analisa(s)
        for c in an["potong"]:
            for t in (c["mulai"], c["akhir"]):
                k = t * FPS[0] / FPS[1]
                self.assertAlmostEqual(k, round(k), places=4)
                self.assertTrue(an["energi"].sunyi_titik(t), t)


class Render(unittest.TestCase):
    def test_crossfade_equal_power_panjang_tetap(self):
        rng = np.random.default_rng(3)
        x = (rng.standard_normal(SR * 4) * 0.1).astype(np.float32)
        klip = [(0.0, 1.0), (2.0, 3.0)]
        y, j = S.render_audio(x, SR, klip, 30.0)
        self.assertEqual(len(y), 2 * SR)
        self.assertEqual(j, [SR])
        h = int(0.015 * SR)
        # energi di jendela crossfade tetap ~ sama (equal-power untuk sinyal tak berkorelasi)
        rms = lambda a: float(np.sqrt(np.mean(a.astype(np.float64) ** 2)))
        self.assertAlmostEqual(rms(y[SR - h:SR + h]), 0.1, delta=0.02)
        # di luar jendela = sumber persis
        np.testing.assert_array_equal(y[:SR - h], x[:SR - h])
        np.testing.assert_array_equal(y[SR + h:], x[2 * SR + h:3 * SR])

    def test_negatif_tanpa_crossfade_ada_lompatan(self):
        x = np.concatenate([np.full(SR, 0.5, np.float32), np.full(SR, -0.5, np.float32)])
        y0, _ = S.render_audio(x, SR, [(0.0, 0.9), (1.1, 2.0)], 0.0)
        y1, _ = S.render_audio(x, SR, [(0.0, 0.9), (1.1, 2.0)], 30.0)
        self.assertGreater(np.max(np.abs(np.diff(y0))), 0.9)     # potong keras: lompatan 1,0
        self.assertLess(np.max(np.abs(np.diff(y1))), 0.01)       # crossfade: halus


def ada_ffmpeg():
    return shutil.which("ffmpeg") and shutil.which("ffprobe")


@unittest.skipUnless(ada_ffmpeg(), "ffmpeg/ffprobe tidak ada")
class Pipeline(unittest.TestCase):
    def test_pipeline_sintetis_dan_dari_edl(self):
        s = [("besok", .35, .35), ("aku", .3, .12), ("mau", .25, .12), ("pergi", .3, .1), ("ke", .15, .7),
             ("aku", .3, .12), ("mau", .25, .12), ("pergi", .3, .12), ("ke", .15, .1), ("pasar.", .4, 1.2),
             ("eee", .4, .2), ("lalu", .3, .12), ("pulang.", .4, .3)]
        x, kata = rekam(s)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            sf.write(d / "a.wav", x, SR)
            dur = len(x) / SR
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"testsrc2=size=320x180:rate=30000/1001:duration={dur:.3f}",
                            "-i", str(d / "a.wav"), "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac",
                            str(d / "m.mp4")], check=True)
            json.dump({"kata": kata, "segmen": []}, open(d / "tr.json", "w"))
            out = d / "o"
            r = subprocess.run([sys.executable, str(RC / "roughcut.py"), str(d / "m.mp4"), "--out", str(out),
                                "--transkrip", str(d / "tr.json"), "--tanpa-klip-cek"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            for f in ("transkrip.json", "kandidat.json", "edl.json", "roughcut.mp4", "vo.wav", "peta_waktu.json",
                      "cek_model.json", "sambungan.jpg", "transkrip_hasil.json", "ringkas.json"):
                self.assertTrue((out / f).exists(), f)
            ring = json.load(open(out / "ringkas.json"))
            self.assertEqual(ring["fps"], "30000/1001")              # dibaca dari sumber, bukan 30
            self.assertEqual(ring["frame_video"], ring["frame_harap"])
            self.assertLess(ring["hasil_dtk"], ring["sumber_dtk"] - 2.0)
            edl = json.load(open(out / "edl.json"))
            import jsonschema
            jsonschema.validate(edl, json.load(open(AKAR / "spec/schema/edl.schema.json")))
            jenis = {j for k in edl["klip"] for j in k.get("sambung_masuk", {}).get("jenis", [])}
            self.assertTrue({"take_ganda", "filler"} <= jenis, jenis)
            peta = json.load(open(out / "peta_waktu.json"))
            self.assertAlmostEqual(peta["dur_new"], ring["hasil_dtk"], places=3)
            # koreksi manual: buang klip terakhir lalu render ulang --dari-edl
            edl["klip"] = edl["klip"][:-1]
            json.dump(edl, open(out / "edl.json", "w"))
            r = subprocess.run([sys.executable, str(RC / "roughcut.py"), str(d / "m.mp4"), "--out", str(out),
                                "--dari-edl", str(out / "edl.json"), "--tanpa-klip-cek"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            ring2 = json.load(open(out / "ringkas.json"))
            self.assertLess(ring2["hasil_dtk"], ring["hasil_dtk"])
            self.assertEqual(ring2["klip"], ring["klip"] - 1)
            # F006 (audit B): klip < 1 frame di edl.json koreksi tidak boleh menggeser id klip di timeline.json
            edl = json.load(open(out / "edl.json"))
            k0 = edl["klip"][0]
            edl["klip"].insert(1, {"id": "KECIL", "in": k0["out"], "out": k0["out"] + 0.01})
            json.dump(edl, open(out / "edl.json", "w"))
            r = subprocess.run([sys.executable, str(RC / "roughcut.py"), str(d / "m.mp4"), "--out", str(out),
                                "--dari-edl", str(out / "edl.json"), "--tanpa-klip-cek"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            edl3 = json.load(open(out / "edl.json"))
            rows = json.load(open(out / "timeline.json"))["rows"]
            self.assertNotIn("KECIL", [k["id"] for k in edl3["klip"]])
            self.assertEqual([x["no"] for x in rows], [k["id"] for k in edl3["klip"]])
            self.assertEqual(json.load(open(out / "ringkas.json"))["klip"], len(edl3["klip"]))
            for c in json.load(open(out / "cek_model.json"))["kasus"]:
                if c.get("sambungan"):
                    self.assertEqual(c["edl_klip"], [edl3["klip"][c["sambungan"] - 1]["id"], edl3["klip"][c["sambungan"]]["id"]])

    def test_tanpa_jsonschema_pasang_dulu_exit_2(self):
        """F006 (audit B): jsonschema hilang = PASANG DULU exit 2, bukan traceback."""
        kode = ("import runpy, sys; sys.modules['jsonschema'] = None; "
                f"sys.argv = ['roughcut.py', 'tidak_ada.mp4', '--out', 'x']; runpy.run_path({str(RC / 'roughcut.py')!r}, run_name='__main__')")
        r = subprocess.run([sys.executable, "-c", kode], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("PASANG DULU", r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_negatif_edl_tumpang_tindih_ditolak(self):
        sys.path.insert(0, str(RC))
        import roughcut
        edl = {"versi": 1, "satuan": "detik", "sumber": {"path": "x", "fps": "30000/1001", "sr": 48000, "durasi": 10},
               "klip": [{"id": "K01", "in": 0, "out": 5}, {"id": "K02", "in": 4, "out": 6}]}
        with self.assertRaises(ValueError):
            roughcut.validasi_edl(edl)
        edl["klip"][1]["in"] = 5.5
        roughcut.validasi_edl(edl)


@unittest.skipUnless(os.environ.get("MG_UJI_DJI") and os.environ.get("MG_UJI_DJI_TRANSKRIP"),
                     "rekaman nyata: set MG_UJI_DJI dan MG_UJI_DJI_TRANSKRIP")
class Nyata(unittest.TestCase):
    def test_dji_mentah(self):
        out = Path(tempfile.mkdtemp(prefix="rc_dji_"))
        r = subprocess.run([sys.executable, str(RC / "roughcut.py"), os.environ["MG_UJI_DJI"], "--out", str(out),
                            "--transkrip", os.environ["MG_UJI_DJI_TRANSKRIP"]], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ring = json.load(open(out / "ringkas.json"))
        self.assertEqual(ring["frame_video"], ring["frame_harap"])
        self.assertLess(ring["drift_frame"], 1.0)
        self.assertLess(ring["hasil_dtk"], ring["sumber_dtk"])
        kand = json.load(open(out / "kandidat.json"))
        self.assertTrue(any("take_ganda" in c["jenis"] for c in kand["kandidat"] if c["dipotong"]))
        cek = json.load(open(out / "cek_model.json"))
        for c in cek["kasus"]:
            self.assertTrue((out / c["klip"]).exists())
        print(f"\nNYATA: {ring['sumber_dtk']} -> {ring['hasil_dtk']} dtk, cek {cek['jumlah']}, waktu {ring['waktu_dtk']}, out {out}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
