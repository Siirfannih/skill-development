#!/usr/bin/env python3
"""Tes lanjutan review R15: pustaka kurasi + asal katalog, potongan olahan, gaya bunyi, onset per objek, jeda mati, kunci.

Konsolidasi (#35, tanpa script baru): resolusi pustaka hidup di katalog_sfx.py (bukan pustaka_sfx.py), jeda mati
menjadi bagian laporan frame_statis.py (bukan jeda_mati.py). Perilaku dan angka sama; yang pindah hanya rumahnya.

Ditulis negatif dulu (gagal pada basis aeada0c9). Kasus nyata opsional:
  MG_UJI_R15_QC  folder qc R15 Tuntunly (cues.json, sfx_katalog.json): 27 potongan c-pb-ev-* menutup 84 cue;
  MG_UJI_R15     render R15 (render/r15.mp4): jeda mati pembuka 1,42-1,79 dan 2,21-2,46 dtk;
  MG_UJI_R15_KLIP klip sumber produksi.mp4: kemunculan beruntun di 0,45-2,0 dtk.
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MG = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(os.path.dirname(MG))
AUDIO, GERBANG, HF = os.path.join(MG, "scripts", "audio"), os.path.join(MG, "scripts", "gerbang"), os.path.join(MG, "adaptor", "hyperframes")
for p in (AUDIO, GERBANG, HF, os.path.join(MG, "scripts")):
    sys.path.insert(0, p)
PY = sys.executable
PUSTAKA_REPO = os.path.join(REPO, "Asset", "musik")


def ada(*mod):
    try:
        for m in mod:
            __import__(m)
        return True
    except ImportError:
        return False


ADA_NP = ada("numpy")
ADA_AUDIO = ADA_NP and ada("scipy", "pyloudnorm") and shutil.which("ffmpeg") is not None


class ResolusiPustaka(unittest.TestCase):
    """urutan akar: env > repo (Asset/musik) > lama; SFXIrfan lama hanya bila repo tidak ada."""

    def setUp(self):
        import katalog_sfx as ps
        self.ps = ps; self.tmp = tempfile.mkdtemp()
        self.env1, self.repo = os.path.join(self.tmp, "kenyset"), os.path.join(self.tmp, "repo", "Asset", "musik")
        self.lama = {k: os.path.join(self.tmp, "sfx", k) for k in ("SFXIrfan", "Kenyset", "Epidemic")}
        for d in [self.env1, self.repo] + list(self.lama.values()):
            os.makedirs(d); open(os.path.join(d, os.path.basename(d) + ".wav"), "wb").write(os.urandom(64))
        self._lama = ps.AKAR_LAMA; ps.AKAR_LAMA = tuple(self.lama.values())

    def tearDown(self):
        self.ps.AKAR_LAMA = self._lama; shutil.rmtree(self.tmp)

    def test_env_lalu_repo(self):
        r, sumber = self.ps.akar(env=self.env1, repo=self.repo)
        self.assertEqual(r, [self.env1, self.repo]); self.assertIn("MG_SFX_PUSTAKA", sumber)

    def test_tanpa_env_repo_lalu_lama_tanpa_sfxirfan_ganda(self):
        r, _ = self.ps.akar(env="", repo=self.repo)
        self.assertEqual(r[0], self.repo)
        self.assertNotIn(self.lama["SFXIrfan"], r)
        self.assertIn(self.lama["Kenyset"], r)

    def test_repo_hilang_pakai_sfxirfan_lama(self):
        r, sumber = self.ps.akar(env="", repo=os.path.join(self.tmp, "tak_ada"))
        self.assertEqual(r[0], self.lama["SFXIrfan"]); self.assertIn("tidak ada", sumber)

    def test_status_kosong_keluar_1(self):
        env = dict(os.environ, MG_SFX_PUSTAKA=os.path.join(self.tmp, "kosong"))
        os.makedirs(env["MG_SFX_PUSTAKA"])
        # repo asli ikut sebagai akar kedua; status hanya 1 bila SEMUA kosong, jadi uji fungsi status langsung
        st = self.ps.status([env["MG_SFX_PUSTAKA"]], "uji")
        self.assertEqual(st["berkas"], 0)

    def test_manifest_beda_dan_hilang(self):
        man = os.path.join(self.tmp, "man.json")
        json.dump({"berkas": {"musik.wav": "0" * 32, "hilang.mp3": "1" * 32}}, open(man, "w"))
        open(os.path.join(self.repo, "musik.wav"), "wb").write(b"lain")
        m = self.ps.cek_manifest(self.repo, man)
        self.assertEqual(m["beda"], ["musik.wav"]); self.assertEqual(m["hilang"], ["hilang.mp3"])


@unittest.skipUnless(os.path.isdir(PUSTAKA_REPO), "repo tanpa Asset/musik")
class PustakaRepo(unittest.TestCase):
    def test_manifest_cocok_semua(self):
        import katalog_sfx as ps
        m = ps.cek_manifest()
        self.assertGreaterEqual(m["berkas"], 35)
        self.assertEqual((m["beda"], m["hilang"]), ([], []))

    def test_larangan_mesin_ada_di_repo_dan_dokumen(self):
        fam = json.load(open(os.path.join(MG, "guide", "sfx", "FAMILI.json"), encoding="utf-8"))
        nama = [b["nama"] for b in fam["larangan"]["berkas"]]
        dok = open(os.path.join(MG, "guide", "sfx", "SFXIRFAN.md"), encoding="utf-8").read()
        for n in nama:
            self.assertTrue(os.path.isfile(os.path.join(PUSTAKA_REPO, n)), n)
            self.assertIn(n, dok)

    def test_dokumen_tanpa_jalur_lama_dan_nama_titik_dua(self):
        for f in ("SFXIRFAN.md", "GUIDE.md", "FAMILI.md"):
            s = open(os.path.join(MG, "guide", "sfx", f), encoding="utf-8").read()
            self.assertNotIn("`~/sfx/SFXIrfan`", s, f)
            for x in ("Pergantianfoto:gambarpertama", "ResponAI:AIpopup", "Popup user interface : AI"):
                self.assertNotIn(x, s, f)


@unittest.skipUnless(ADA_AUDIO and os.path.isdir(PUSTAKA_REPO), "butuh numpy scipy pyloudnorm ffmpeg + Asset/musik")
class KatalogAsal(unittest.TestCase):
    """katalog dari Asset/musik: asal pustaka + md5; salinan wav = turunan (isi); nama id cue = olahan; larangan."""

    @classmethod
    def setUpClass(cls):
        import katalog_sfx
        cls.tmp = tempfile.mkdtemp()
        src = os.path.join(PUSTAKA_REPO, "pop up.mp3")
        wav = os.path.join(cls.tmp, "pop", "pop_a.wav"); os.makedirs(os.path.dirname(wav))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "48000", wav], check=True)
        ol = os.path.join(cls.tmp, "pop", "c-pb-ev-010.wav"); shutil.copy(wav, ol)
        cls.out = os.path.join(cls.tmp, "kat.json")
        env0 = os.environ.pop("MG_SFX_PUSTAKA", None)
        try:
            rc = katalog_sfx.main(["--keluar", cls.out, "--pustaka", "",
                                   f"{os.path.join(PUSTAKA_REPO, 'Enter.mp3')}:klik",
                                   f"{os.path.join(PUSTAKA_REPO, 'Wooshcameramovementtransisi.mp3')}:whoosh",
                                   f"{os.path.join(cls.tmp, 'pop')}:pop"])
        finally:
            if env0 is not None:
                os.environ["MG_SFX_PUSTAKA"] = env0
        cls.rc = rc; cls.kat = json.load(open(cls.out))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_asal_md5_pustaka(self):
        b = self.kat["berkas"]["Enter.mp3"]
        self.assertEqual(b["asal"]["jenis"], "pustaka"); self.assertEqual(b["asal"]["dasar"], "md5")
        self.assertEqual(b["asal"]["md5_sumber"], b["md5"]); self.assertTrue(b["asal"]["pustaka"].startswith("Asset/musik/"))

    def test_salinan_wav_turunan_isi(self):
        a = self.kat["berkas"]["pop_a.wav"]["asal"]
        self.assertEqual((a["jenis"], a["dasar"], a["pustaka"]), ("turunan", "isi", "Asset/musik/pop up.mp3"))

    def test_potongan_olahan_ditandai(self):
        o = self.kat["berkas"]["c-pb-ev-010.wav"].get("olahan")
        self.assertTrue(o); self.assertEqual(o["cue"], "c-pb-ev-010")
        self.assertEqual(self.kat["asal_ringkas"]["olahan"], 1)

    def test_derau_sintetis_bukan_turunan_pustaka(self):
        """selubung meluruh saja tidak cukup: derau pendek tidak boleh 'cocok' ke scaningfast/whoosh pustaka."""
        import numpy as np, soundfile as sf, katalog_sfx as ps
        rng = np.random.default_rng(7); n = int(0.25 * 48000)
        x = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.04 * 48000)) * 0.5
        p = os.path.join(self.tmp, "derau.wav"); sf.write(p, x, 48000)
        self.assertIsNone(ps.Indeks([PUSTAKA_REPO]).cocok_isi(p)[0])

    def test_larangan_dan_gaya(self):
        w = self.kat["berkas"]["Wooshcameramovementtransisi.mp3"]
        self.assertIn("Wooshcameramovementtransisi", w.get("dilarang", ""))
        self.assertEqual(w["gaya"], "kasar")  # serangan 45 ms untuk whoosh (FAMILI air: >= 150 ms)
        self.assertIn(self.kat["berkas"]["Enter.mp3"]["gaya"], ("editorial_halus",))
        self.assertEqual(self.rc, 0)


@unittest.skipUnless(ADA_NP, "butuh numpy")
class GayaSintetis(unittest.TestCase):
    sr = 48000

    def sifat(self, x):
        import katalog_sfx
        return katalog_sfx.sifat(x, self.sr)

    def gaya(self, x, kelas="pop"):
        import katalog_sfx
        return katalog_sfx.gaya_dari(self.sifat(x), kelas, katalog_sfx.muat_famili())

    def test_dering_tinggi_terang_tajam(self):
        import numpy as np
        t = np.arange(int(0.5 * self.sr)) / self.sr
        self.assertEqual(self.gaya(np.sin(2 * np.pi * 8000 * t) * np.exp(-t * 3), "swell"), "terang_tajam")

    def test_whoosh_serangan_mendadak_kasar(self):
        import numpy as np
        rng = np.random.default_rng(1); n = int(0.6 * self.sr)
        env = np.minimum(1, np.arange(n) / (0.01 * self.sr)) * np.exp(-np.arange(n) / (0.2 * self.sr))
        lp = np.convolve(rng.standard_normal(n), np.ones(24) / 24, "same")
        self.assertEqual(self.gaya(lp * env, "whoosh"), "kasar")

    def test_riser_naik_pelan_sinematik(self):
        import numpy as np
        rng = np.random.default_rng(2); n = int(2.0 * self.sr)
        x = np.convolve(rng.standard_normal(n), np.ones(48) / 48, "same") * (np.arange(n) / n) ** 3
        self.assertEqual(self.gaya(x, "riser"), "sinematik")

    def test_pop_rendah_halus(self):
        import numpy as np
        t = np.arange(int(0.08 * self.sr)) / self.sr
        self.assertEqual(self.gaya(np.sin(2 * np.pi * 600 * t) * np.exp(-t * 60), "pop"), "editorial_halus")


class OlahanTurunkan(unittest.TestCase):
    """batas integritas: potongan per-cue tidak dipilih, dan dipakai cue lain = TOLAK."""

    def kat(self):
        m = lambda k, **x: {"path": "/x", "kelas": k, "puncak_ms": 20, "onset_ms": 5, "durasi": 0.3, "lufs_s": -20,  # noqa: E731
                            "isi_tengah_db": -3, "varian_grup": "g", **x}
        return {"versi": 1, "sr_ukur": 48000, "berkas": {
            "pull.wav": m("whoosh"), "c-pb-ev-026.wav": m("whoosh"),
            "olah.wav": m("pop", olahan={"alasan": "sidecar", "cue": "c-ev-009"}),
            "Wooshcameramovementtransisi.wav": m("whoosh", dilarang="Wooshcameramovementtransisi.mp3: kasar"),
            "pop_a.wav": m("pop", gaya="editorial_halus"), "cymbal.wav": m("pop", gaya="terang_tajam")}}

    def test_pemilih_menyisihkan_olahan_dan_larangan(self):
        import turunkan_cue as tc
        pm = tc.Pemilih(self.kat(), {"kepadatan": {"berkas_sama_jeda_min_dtk": 1.0}})
        self.assertEqual(pm.kandidat(["whoosh"]), ["pull.wav"])
        self.assertEqual(pm.kandidat(["pop"]), ["cymbal.wav", "pop_a.wav"])

    def test_gaya_didahulukan(self):
        import turunkan_cue as tc
        pm = tc.Pemilih(self.kat(), {"kepadatan": {"berkas_sama_jeda_min_dtk": 1.0}}, gaya=["editorial_halus"])
        self.assertEqual(pm.kandidat(["pop"]), ["pop_a.wav"])

    def test_olahan_dipakai_cue_lain_ditolak(self):
        import turunkan_cue as tc
        cues = [{"id": "c-pb-ev-026", "berkas": "c-pb-ev-026.wav"}, {"id": "c-ev-014", "berkas": "c-pb-ev-026.wav"},
                {"id": "c-ev-009", "berkas": "olah.wav"}, {"id": "c-ev-020", "berkas": "pull.wav"}]
        err = tc.cek_olahan(cues, self.kat())
        self.assertEqual(len(err), 1); self.assertIn("c-ev-014", err[0]); self.assertIn("c-pb-ev-026", err[0])

    @unittest.skipUnless(os.environ.get("MG_UJI_R15_QC"), "butuh MG_UJI_R15_QC (folder qc R15 Tuntunly)")
    def test_r15_potongan_pembuka_dipakai_ulang(self):
        import turunkan_cue as tc
        q = os.environ["MG_UJI_R15_QC"]
        cues = json.load(open(os.path.join(q, "cues.json")))["cues"]; kat = json.load(open(os.path.join(q, "sfx_katalog.json")))
        self.assertEqual(sum(1 for c in cues if c["berkas"].startswith("c-pb-ev-")), 84)
        err = tc.cek_olahan(cues, kat)
        salah = sum(int(e.split(" dipakai ")[1].split(" cue")[0]) for e in err)
        self.assertGreaterEqual(len(err), 10); self.assertGreaterEqual(salah, 50)
        pm = tc.Pemilih(kat, {"kepadatan": {"berkas_sama_jeda_min_dtk": 1.0}})
        self.assertFalse([n for n in pm.kandidat(["whoosh", "pop", "swell", "geser", "klik", "tulis"]) if n.startswith("c-pb-ev-")])


def grid_kartu(n_kartu=20, jeda=2, h=180, w=320, pan=False):
    """frame gray: latar gelap, kartu terang 24x16 muncul satu per `jeda` frame di posisi grid; pan = tekstur bergeser tanpa kartu baru."""
    import numpy as np
    rng = np.random.default_rng(5); tex = rng.integers(40, 200, (h, w * 2)).astype(np.uint8)
    out = []
    for f in range(n_kartu * jeda + 12):
        if pan:
            out.append(tex[:, f * 3: f * 3 + w].copy()); continue
        g = np.full((h, w), 20, np.uint8)
        for k in range(min(n_kartu, f // jeda)):
            y, x = 10 + (k // 8) * 40, 10 + (k % 8) * 38
            g[y:y + 16, x:x + 24] = 200
        out.append(g)
    return out


@unittest.skipUnless(ADA_NP, "butuh numpy")
class OnsetPerObjek(unittest.TestCase):
    def test_kartu_beruntun_terhitung(self):
        import gerak_sfx as gs
        on = gs.onset_lokal(None, frames=grid_kartu(20, 3))
        self.assertGreaterEqual(sum(on), 16); self.assertLessEqual(sum(on), 24)

    def test_pan_tekstur_bukan_kemunculan(self):
        import gerak_sfx as gs
        self.assertLessEqual(sum(gs.onset_lokal(None, frames=grid_kartu(20, 3, pan=True))), 2)

    def test_rentang_rapat_dan_rasio(self):
        import gerak_sfx as gs
        e = [20.0] * 48; on = [0] * 48
        for i in range(24, 48, 1):
            on[i] = 2  # 48 kemunculan di detik kedua
        rows = gs.jendela_ukur(e, 24, [(1.5, 1.4, 1.6)], [], onset=on, onset_rapat=30)
        r = gs.rentang_rapat(rows)
        self.assertEqual(len(r), 1); self.assertEqual((r[0]["onset"], r[0]["cue"], r[0]["rasio"]), (48, 1, 48.0))
        self.assertFalse(rows[0]["rapat"])

    def test_events_klip_beruntun_berjarak(self):
        import events_klip as ek
        on = [0] * 10 + [1, 2, 1, 1, 3, 0, 1, 1] + [0] * 6
        ev = ek.beruntun(on, 24, [{"f": 10}], 0.08)
        f = [x["f"] for x in ev]
        self.assertNotIn(10, f); self.assertNotIn(11, f)
        self.assertTrue(all(b - a >= 2 for a, b in zip(f, f[1:])))
        self.assertGreaterEqual(len(ev), 3)

    @unittest.skipUnless(os.environ.get("MG_UJI_R15_KLIP"), "butuh MG_UJI_R15_KLIP (hf/assets/clips/produksi.mp4)")
    def test_r15_produksi_beruntun(self):
        import gerak_sfx as gs, events_klip as ek
        p = os.environ["MG_UJI_R15_KLIP"]
        on = gs.onset_lokal(p)
        isi = sum(on[int(0.45 * 24):int(2.0 * 24)]); luar = sum(on[int(2.5 * 24):])
        self.assertGreaterEqual(isi, 40); self.assertLessEqual(luar, 5)
        det = ek.deteksi(gs.energi_per_frame(p), 24)
        b = ek.beruntun(on, 24, det)
        self.assertGreaterEqual(len([x for x in b if 0.45 <= x["f"] / 24 <= 2.0]), 10)


class JedaMati(unittest.TestCase):
    def deret(self, *bag):
        out = [0.0]
        for nilai, n in bag:
            out += [nilai] * n
        return out

    def test_beku_di_antara_gerak_besar(self):
        import frame_statis as jm
        r = jm.cari_jeda_mati(self.deret((30, 8), (0.4, 9), (25, 8)), 24)
        self.assertEqual(len(r), 1); self.assertTrue(r[0]["mati"]); self.assertAlmostEqual(r[0]["dtk"], 9 / 24, places=3)  # frame 8..17 beku

    def test_besar_lalu_gerak_pelan_tetap_mati(self):
        import frame_statis as jm
        r = jm.cari_jeda_mati(self.deret((40, 6), (0.5, 6), (5, 4), (2, 4)), 24)
        self.assertTrue(r and r[0]["mati"])

    def test_drift_tidak_beku_bukan_jeda(self):
        import frame_statis as jm
        self.assertEqual(jm.cari_jeda_mati(self.deret((30, 8), (1.5, 9), (25, 8)), 24), [])

    def test_potong_satu_frame_bukan_gerak(self):
        import frame_statis as jm
        r = jm.cari_jeda_mati(self.deret((2, 8), (60, 1), (0.3, 9), (2, 8)), 24)
        self.assertFalse(any(x["mati"] for x in r))

    def test_tahan_panjang_bukan_jeda_mati(self):
        import frame_statis as jm
        self.assertFalse(any(x["mati"] for x in jm.cari_jeda_mati(self.deret((30, 8), (0.3, 48), (25, 8)), 24)))

    def test_peta_beat_tahan_disengaja(self):
        import frame_statis as jm
        self.assertEqual(jm.alasan_peta({"tahan": [{"t0": 0.3, "t1": 0.8, "alasan": "beat"}]}, 0.33, 0.75, porsi=jm.JEDA_PORSI_TAHAN), "beat")

    @unittest.skipUnless(os.environ.get("MG_UJI_R15") and ADA_NP and shutil.which("ffmpeg"), "butuh MG_UJI_R15 (render/r15.mp4)")
    def test_r15_pembuka(self):
        import frame_statis as jm
        from _indera_umum import probe
        p = os.environ["MG_UJI_R15"]
        r = [x for x in jm.cari_jeda_mati(jm.beda_per_frame(p), probe(p)["fps"]) if x["mati"]]
        awal = [x for x in r if x["t0"] < 3.0]
        self.assertEqual(len(awal), 2, awal)
        self.assertTrue(1.30 <= awal[0]["t0"] <= 1.45 and 1.75 <= awal[0]["t1"] <= 1.85, awal[0])
        self.assertTrue(2.10 <= awal[1]["t0"] <= 2.25 and 2.38 <= awal[1]["t1"] <= 2.50, awal[1])


@unittest.skipUnless(ADA_NP and ada("PIL"), "butuh numpy + Pillow")
class KunciBerkas(unittest.TestCase):
    def test_bgm_terkunci_berubah_ditolak_dan_dilaporkan(self):
        tmp = tempfile.mkdtemp()
        try:
            bgm = os.path.join(tmp, "audio", "bgm.wav"); os.makedirs(os.path.dirname(bgm)); open(bgm, "wb").write(b"instrumental")
            alat = os.path.join(MG, "scripts", "baseline_lock.py"); locks = os.path.join(tmp, "locks")
            r = subprocess.run([PY, alat, "approve-berkas", "bgm", "audio/bgm.wav", "--dir", locks, "--note", "D-16"], cwd=tmp,
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = subprocess.run([PY, alat, "check", "--dir", locks], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            open(bgm, "wb").write(b"bervokal")
            js = os.path.join(tmp, "cek.json")
            r = subprocess.run([PY, alat, "check", "--dir", locks, "--json", js], cwd="/", capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("berubah", r.stdout)
            self.assertEqual(json.load(open(js))["berubah"][0]["berkas"], os.path.join("audio", "bgm.wav"))
        finally:
            shutil.rmtree(tmp)


@unittest.skipUnless(ADA_NP and ada("PIL") and shutil.which("ffmpeg"), "butuh numpy + Pillow + ffmpeg")
class KunciPixDelta(unittest.TestCase):
    """--pix-delta: bawaan 24 (noise encode diabaikan, perilaku lama), 0 = uji determinisme ketat."""

    def test_beda_satu_nilai_lolos_bawaan_gagal_ketat(self):
        from PIL import Image
        tmp = tempfile.mkdtemp()
        try:
            a_, b_ = os.path.join(tmp, "a.png"), os.path.join(tmp, "b.png")
            Image.new("RGB", (64, 36), (100, 100, 100)).save(a_)
            Image.new("RGB", (64, 36), (101, 101, 101)).save(b_)
            alat = os.path.join(MG, "scripts", "baseline_lock.py"); locks = os.path.join(tmp, "locks")
            r = subprocess.run([PY, alat, "approve", a_, "S01", "0", "--dir", locks, "--note", "uji"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = subprocess.run([PY, alat, "check", b_, "--dir", locks], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("beda piksel > 24", r.stdout)
            r = subprocess.run([PY, alat, "check", b_, "--dir", locks, "--pix-delta", "0", "--tol", "0"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr); self.assertIn("FAIL S01", r.stdout)
            r = subprocess.run([PY, alat, "check", a_, "--dir", locks, "--pix-delta", "0", "--tol", "0"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        finally:
            shutil.rmtree(tmp)


class Konsolidasi(unittest.TestCase):
    """#35: dua alat dilebur ke alat yang sudah ada; rumah lama tidak boleh hidup lagi."""

    def test_script_lama_tidak_ada(self):
        self.assertFalse(os.path.exists(os.path.join(AUDIO, "pustaka_sfx.py")))
        self.assertFalse(os.path.exists(os.path.join(GERBANG, "jeda_mati.py")))

    def test_turunkan_cue_dan_doctor_memakai_katalog(self):
        tc = open(os.path.join(AUDIO, "turunkan_cue.py"), encoding="utf-8").read()
        self.assertNotIn("pustaka_sfx", tc); self.assertIn("import katalog_sfx", tc)
        doc = open(os.path.join(REPO, "tools", "doctor.sh"), encoding="utf-8").read()
        self.assertNotIn("pustaka_sfx.py", doc); self.assertNotIn("jeda_mati.py", doc)
        self.assertIn("katalog_sfx.py\" --status-pustaka", doc)

    def test_rujukan_aktif_tanpa_nama_lama(self):
        aktif = [os.path.join(MG, "SKILL.md"), os.path.join(REPO, "PETA.md")]
        for d in ("references", os.path.join("guide", "sfx")):
            aktif += [os.path.join(MG, d, f) for f in os.listdir(os.path.join(MG, d)) if f.endswith(".md")]
        for f in aktif:
            s = open(f, encoding="utf-8").read()
            self.assertNotIn("pustaka_sfx.py", s, f); self.assertNotIn("jeda_mati.py", s, f)

    @unittest.skipUnless(os.path.isdir(PUSTAKA_REPO), "repo tanpa Asset/musik")
    def test_status_pustaka_cli(self):
        env = {k: v for k, v in os.environ.items() if k != "MG_SFX_PUSTAKA"}
        r = subprocess.run([PY, os.path.join(AUDIO, "katalog_sfx.py"), "--status-pustaka"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        import re
        m = re.search(r"md5 cocok (\d+)/(\d+)", r.stdout)
        self.assertTrue(m and m.group(1) == m.group(2) and int(m.group(1)) >= 35, r.stdout)
        r = subprocess.run([PY, os.path.join(AUDIO, "katalog_sfx.py"), "--status-pustaka", "--json"], capture_output=True, text=True, env=env)
        self.assertEqual(json.loads(r.stdout)["manifest"]["beda"], [])

    @unittest.skipUnless(os.path.isdir(PUSTAKA_REPO), "repo tanpa Asset/musik")
    def test_asal_cli_tanpa_isi(self):
        r = subprocess.run([PY, os.path.join(AUDIO, "katalog_sfx.py"), "--asal", os.path.join(PUSTAKA_REPO, "Enter.mp3"), "--tanpa-isi"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('"jenis": "pustaka"', r.stdout); self.assertIn("Asset/musik/Enter.mp3", r.stdout)

    def test_katalog_tanpa_sumber_ditolak(self):
        r = subprocess.run([PY, os.path.join(AUDIO, "katalog_sfx.py"), "--keluar", os.devnull], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)


def video_jeda(path, pola, fps=24, W=640, H=360):
    """pola: daftar (gerak|beku, n frame). Latar bertekstur digeser 12 px/frame saat gerak, beku = frame sama."""
    import numpy as np, cv2
    rng = np.random.default_rng(4)
    latar = cv2.resize((rng.random((H // 8, W // 2, 3)) * 255).astype(np.uint8), (W * 4, H), interpolation=cv2.INTER_NEAREST)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", path], stdin=subprocess.PIPE)
    x = 0
    for jenis, n in pola:
        for _ in range(n):
            if jenis == "gerak":
                x += 12
            p.stdin.write(np.ascontiguousarray(latar[:, x:x + W]).tobytes())
    p.stdin.close(); p.wait()


@unittest.skipUnless(ADA_NP and ada("cv2") and shutil.which("ffmpeg"), "butuh numpy + cv2 + ffmpeg")
class FrameStatisJedaMati(unittest.TestCase):
    """laporan frame_statis memuat bagian jeda mati (dulu jeda_mati.py): angka sama, satu alat, satu JSON."""

    def jalan(self, mp4, *arg):
        js = mp4 + ".json"
        r = subprocess.run([PY, os.path.join(GERBANG, "frame_statis.py"), mp4, "--json", js, *arg], capture_output=True, text=True)
        return r, json.load(open(js))

    def test_beku_di_tengah_gerak_dilaporkan(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "jeda.mp4"); video_jeda(p, [("gerak", 24), ("beku", 10), ("gerak", 24)])
            r, js = self.jalan(p)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("jeda mati", r.stdout); self.assertIn("JEDA MATI", r.stdout)
            self.assertEqual(len(js["jeda_mati"]), 1, js["jeda_mati"]); self.assertEqual(js["rentang"], [])
            self.assertTrue(0.9 <= js["jeda_mati"][0]["t0"] <= 1.05 and 1.3 <= js["jeda_mati"][0]["t1"] <= 1.45, js["jeda_mati"])
            pb = os.path.join(d, "peta.json"); json.dump({"tahan": [{"t0": 0.95, "t1": 1.4, "alasan": "jeda baca"}]}, open(pb, "w"))
            r, js = self.jalan(p, "--peta-beat", pb)
            self.assertEqual(r.returncode, 0, r.stdout); self.assertEqual(js["jeda_mati"], [])

    def test_gerak_terus_tanpa_jeda(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "gerak.mp4"); video_jeda(p, [("gerak", 60)])
            r, js = self.jalan(p)
            self.assertEqual(r.returncode, 0, r.stdout); self.assertEqual(js["jeda_mati"], [])


if __name__ == "__main__":
    unittest.main()
