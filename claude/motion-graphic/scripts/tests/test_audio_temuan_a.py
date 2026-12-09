"""Temuan auditor A (bundle A-audio-kamera-gerbang, AUDIT-20261210-033456): reproduksi + regresi.

  F002  meteran --json wajib menulis render_md5 (md5 MP4 yang diukur), supaya serah_gate bisa mengikat laporan ke render
  F004  G1/G3 tidak boleh "dalam target" bila events.json menandai event wajib sebagai wajib_bunyi=false atau kosong;
        G4 punya tes negatif (cut keras tidak menonjol -> di luar target) + kontrol positif
  F007  meteran tunggal dengan stem parsial (--stem-vo saja untuk G7) berjalan; stem lengkap yang salah tetap ditolak
  F008  references/audio-editor.md tanpa rujukan mati (_laporan/, .bukti/)
  F009  parameter G10 satu sumber (spec/sfx-kelas.json ukur.g10_busur); ducking bawaan mix_cues.py dalam target G6
  F010  turunkan_cue tidak menolak cue buatannya sendiri saat t_mulai dijepit ke 0
  F011  G10 tanpa demucs / demucs gagal -> PASANG DULU (exit 2); REPET-SIM hanya dengan --izinkan-repet dan ditandai
  F012  kelas teks.subtitle (tak berbunyi, KEPUTUSAN #16 default) di spec dan panduan
  F014  mix_cues.py --sr bawaan = sample rate --vo

Jalankan (PC): python scripts/tests/test_audio_temuan_a.py -v   (unittest; data sintetis saja, tidak butuh data R13)
MG_UJI_SIMPAN=<dir> menyimpan keluaran (bukti).
"""
import hashlib, importlib, json, os, re, shutil, subprocess, sys, tempfile, unittest

SINI = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(SINI, "..", ".."))
sys.path.insert(0, SINI)
sys.path.insert(0, os.path.join(AKAR, "scripts", "audio"))
sys.path.insert(0, os.path.join(AKAR, "scripts", "gerbang"))
import test_audio_v3 as v3  # noqa: E402
import test_audio_v3b as v3b  # noqa: E402
import turunkan_cue as tc  # noqa: E402

PY = sys.executable
METER, MIXER, TURUNKAN = v3.METER, v3b.MIXER, v3.TURUNKAN
KELAS = os.path.join(AKAR, "spec", "sfx-kelas.json")
DOK = os.path.join(AKAR, "references", "audio-editor.md")
SR, FPS = v3b.SR, v3b.FPS
SIMPAN = os.environ.get("MG_UJI_SIMPAN")


def folder(nama):
    d = os.path.join(SIMPAN, nama) if SIMPAN else tempfile.mkdtemp(prefix=f"temuanA-{nama}-")
    os.makedirs(d, exist_ok=True)
    return d


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def jalan(cmd, log=None, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if log:
        with open(log, "w") as f:
            f.write("$ " + " ".join(cmd) + "\n" + r.stdout + r.stderr + f"\n[exit {r.returncode}]\n")
    return r


def video_abu(d, ev, audio, keluar):
    """video abu 160x90: tiap event mengubah gambar (cara test_audio_v3.sintesis_kasus) + audio."""
    import numpy as np
    H, W = 90, 160; nf = int(ev["durasi"] * FPS); yy, xx = np.mgrid[0:H, 0:W]
    ubah = {e["frame"]: e for e in ev["events"]}; terang, geser, blok = 60, 0, []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-i", audio, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                          "-c:a", "aac", "-b:a", "256k", "-shortest", keluar], stdin=subprocess.PIPE)
    for f in range(nf):
        if f in ubah:
            l = ubah[f]["lapis"]
            if l == "transisi":
                terang = 180 if terang == 60 else 60; geser += 7
            elif l == "kamera":
                geser += 5
            else:
                blok.append((len(blok) * 17 % 120 + 10, len(blok) * 11 % 60 + 10))
        img = terang + 40 * (((xx + geser) // 10 + yy // 10) % 2)
        for bx, by in blok:
            img[by:by + 14, bx:bx + 30] = 250
        p.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0


_RANTAI = {}


def rantai():
    """rantai sintetis resmi dengan aturan BAWAAN mixer: events -> katalog -> turunkan_cue -> mix_cues -> MP4. Dibuat sekali."""
    if _RANTAI:
        return _RANTAI
    d = folder("rantai")
    ev = v3b.siapkan_rantai(d)
    r = v3b.jalankan_mixer(d, log=f"{d}/mix_cues_bawaan.log")
    assert r.returncode == 0, r.stdout + r.stderr
    video_abu(d, ev, f"{d}/mix.wav", f"{d}/video.mp4")
    ra = {k: v for k, v in v3.REF_ANGKA.items()}
    json.dump(ra, open(f"{d}/ref_angka_lengkap.json", "w"), indent=1, ensure_ascii=False)
    _RANTAI.update(d=d, ev=ev, video=f"{d}/video.mp4", stems=f"{d}/stems", ref=f"{d}/ref_angka_lengkap.json")
    return _RANTAI


ADA = v3.ada_alat()


# =====================================================================================================================
@unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
class F002RenderMd5(unittest.TestCase):
    def test_json_memuat_render_md5_video_yang_diukur(self):
        R = rantai(); j = f"{R['d']}/ukur_g8.json"
        r = jalan([PY, METER, "g8", "--video", R["video"], "--stems-dir", R["stems"], "--json", j], f"{R['d']}/f002_g8.log")
        self.assertIn(r.returncode, (0, 1), r.stdout)
        d = json.load(open(j))
        self.assertEqual(d.get("render_md5"), md5(R["video"]), "kunci render_md5 harus md5 berkas --video")
        self.assertIn("dalam_target", d, "kunci atas dalam_target wajib (serah_gate membacanya; temuan A3-F002)")
        self.assertEqual(d["dalam_target"], all(v["dalam_target"] for v in d["hasil"].values()) and not d["tidak_terukur"])
        self.assertIn(md5(R["video"]), r.stdout)


# =====================================================================================================================
@unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
class F004WajibPalsu(unittest.TestCase):
    """events.json yang menyembunyikan event wajib (wajib_bunyi=false) atau kosong tidak boleh membuat G1/G3 'dalam target'."""

    @classmethod
    def setUpClass(cls):
        import numpy as np, soundfile as sf
        R = rantai(); cls.R = R; cls.d = folder("f004")
        st = f"{cls.d}/stems_sunyi"; os.makedirs(st, exist_ok=True)
        for k in ("vo", "music"):
            shutil.copy(f"{R['stems']}/stem_{k}.wav", f"{st}/stem_{k}.wav")
        x, _ = sf.read(f"{R['stems']}/stem_sfx.wav"); sf.write(f"{st}/stem_sfx.wav", np.zeros_like(x, dtype=np.float32), SR)
        cls.st = st
        ev = json.load(open(f"{R['d']}/events.json"))
        for e in ev["events"]:
            e["wajib_bunyi"] = False
        json.dump(ev, open(f"{cls.d}/events_wajib_palsu.json", "w"), indent=1)
        ev2 = dict(ev, events=[])
        json.dump(ev2, open(f"{cls.d}/events_kosong.json", "w"), indent=1)

    def ukur(self, g, ev, nama):
        return jalan([PY, METER, g, "--video", self.R["video"], "--events", ev, "--stems-dir", self.st, "--ref-angka", self.R["ref"],
                      "--korelasi-min", "0.5"], f"{self.d}/{nama}.log")

    def test_g1_wajib_palsu_di_luar_target(self):
        r = self.ukur("g1", f"{self.d}/events_wajib_palsu.json", "g1_wajib_palsu")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("wajib_bunyi=false", r.stdout)
        self.assertNotIn("UKUR AUDIO: dalam target", r.stdout)

    def test_g3_wajib_palsu_di_luar_target(self):
        r = self.ukur("g3", f"{self.d}/events_wajib_palsu.json", "g3_wajib_palsu")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertNotIn("UKUR AUDIO: dalam target", r.stdout)

    def test_g1_g3_events_kosong_tidak_terukur(self):
        for g in ("g1", "g3"):
            r = self.ukur(g, f"{self.d}/events_kosong.json", f"{g}_events_kosong")
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("tidak terukur", r.stdout)
            self.assertNotIn("UKUR AUDIO: dalam target", r.stdout)


@unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
class F004G4Negatif(unittest.TestCase):
    """bed padat ber-onset tiap 0,25 dtk; cut keras diletakkan tepat di antara dua onset tanpa hit -> tidak menonjol.
    Kontrol: kasus yang sama dengan hit tegas di tiap cut -> menonjol."""

    @classmethod
    def setUpClass(cls):
        cls.d = folder("f004_g4")

    def kasus(self, nama, dengan_hit):
        import numpy as np, soundfile as sf, scipy.signal as ss
        d = f"{self.d}/{nama}"; os.makedirs(f"{d}/stems", exist_ok=True)
        dur = 30.0; n = int(dur * SR); rng = np.random.default_rng(3)
        bed = np.zeros(n)
        nz = ss.sosfilt(ss.butter(4, [2000, 8000], "band", fs=SR, output="sos"), rng.standard_normal(n))
        for b in np.arange(0.0, dur, 0.25):  # onset rapat (hat) tiap 0,25 dtk
            i = int(b * SR); m = min(int(0.06 * SR), n - i); bed[i:i + m] += nz[i:i + m] * np.exp(-np.arange(m) / SR / 0.012)
        bed += 0.05 * ss.sosfilt(ss.butter(2, [200, 1000], "band", fs=SR, output="sos"), rng.standard_normal(n))
        cut_t = [2.125 + 2.0 * i for i in range(13)]  # tepat di antara dua onset bed
        sfx = np.zeros(n)
        if dengan_hit:
            for t in cut_t:
                i = int(t * SR); k = np.arange(int(0.3 * SR)) / SR
                sfx[i:i + len(k)] += 3.0 * (rng.standard_normal(len(k)) * np.exp(-k / 0.02) + np.sin(2 * np.pi * 90 * k) * np.exp(-k / 0.08))
        mus = np.stack([bed, bed], 1) * 0.2; sx = np.stack([sfx, sfx], 1) * 0.2; vo = np.zeros((n, 2))
        sf.write(f"{d}/stems/stem_music.wav", mus.astype(np.float32), SR)
        sf.write(f"{d}/stems/stem_sfx.wav", sx.astype(np.float32), SR)
        sf.write(f"{d}/stems/stem_vo.wav", vo.astype(np.float32), SR)
        mix = mus + sx; sf.write(f"{d}/mix.wav", (mix / np.max(np.abs(mix)) * 0.8).astype(np.float32), SR)
        v3b.video_hitam(f"{d}/video.mp4", f"{d}/mix.wav", dur)
        evs = [v3.ev(f"c{i:02d}", int(round(t * FPS)), "transisi.cut", "transisi", fps=FPS) for i, t in enumerate(cut_t)]
        json.dump({"fps": FPS, "durasi": dur, "segmen": [{"t0": 0.0, "t1": dur, "jenis": "motion_graphic"}], "events": evs},
                  open(f"{d}/events.json", "w"), indent=1)
        r = jalan([PY, METER, "g4", "--video", f"{d}/video.mp4", "--events", f"{d}/events.json", "--stems-dir", f"{d}/stems",
                   "--json", f"{d}/g4.json"], f"{d}/g4.log")
        print(f"\n[{nama}]\n" + r.stdout[-600:])
        return r

    def test_g4_cut_tanpa_hit_di_bed_padat_di_luar_target(self):
        r = self.kasus("tanpa_hit", False)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("UKUR: di luar target", r.stdout)

    def test_g4_kontrol_hit_tegas_dalam_target(self):
        r = self.kasus("dengan_hit", True)
        self.assertEqual(r.returncode, 0, r.stdout)


# =====================================================================================================================
@unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
class F007StemParsial(unittest.TestCase):
    def test_g7_dengan_stem_vo_saja_berjalan(self):
        R = rantai()
        r = jalan([PY, METER, "g7", "--video", R["video"], "--stem-vo", f"{R['stems']}/stem_vo.wav", "--ref-angka", R["ref"]],
                  f"{R['d']}/f007_g7_stem_vo.log")
        self.assertNotIn("korelasi rendah", r.stdout)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("stem parsial", r.stdout)

    def test_g6_tanpa_stem_sfx_berjalan(self):
        R = rantai()
        r = jalan([PY, METER, "g6", "--video", R["video"], "--stem-vo", f"{R['stems']}/stem_vo.wav",
                   "--stem-musik", f"{R['stems']}/stem_music.wav"], f"{R['d']}/f007_g6_vo_musik.log")
        self.assertNotIn("korelasi rendah", r.stdout)
        self.assertIn(r.returncode, (0, 1), r.stdout)

    def test_stem_lengkap_dari_audio_lain_tetap_ditolak(self):
        import numpy as np, soundfile as sf
        R = rantai(); d = folder("f007_salah"); rng = np.random.default_rng(1)
        x, _ = sf.read(f"{R['stems']}/stem_vo.wav")
        for k in ("vo", "music", "sfx"):
            sf.write(f"{d}/stem_{k}.wav", (0.05 * rng.standard_normal(x.shape)).astype(np.float32), SR)
        r = jalan([PY, METER, "g7", "--video", R["video"], "--stems-dir", d, "--ref-angka", R["ref"]], f"{d}/f007_salah.log")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("korelasi rendah", r.stdout)


# =====================================================================================================================
class F008Rujukan(unittest.TestCase):
    def test_audio_editor_tanpa_rujukan_mati(self):
        teks = open(DOK, encoding="utf-8").read()
        mati, lokal = [], []
        for p in re.findall(r"`([^`\s]+)`", teks):
            p = p.split("#")[0].rstrip(":,")
            if "/" not in p or p.startswith(("http", "-")) or "<" in p or "*" in p:
                continue
            if ".bukti" in p or "_laporan" in p:
                lokal.append(p); continue
            if p.startswith((".", "/")) and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(DOK), p))):
                mati.append(p)
        self.assertEqual(lokal, [], "rujukan ke folder lokal yang tidak dilacak git (.bukti/_laporan)")
        self.assertEqual(mati, [], "rujukan ke path yang tidak ada")


# =====================================================================================================================
class F009SatuSumberG10(unittest.TestCase):
    def test_spec_g10_busur_sama_dengan_parameter_meteran(self):
        import g01_g10_audio as g
        importlib.reload(g)
        s = json.load(open(KELAS))["ukur"]["g10_busur"]
        for lama in ("build_db_min", "build_bar_maks", "novelty_persentil", "batas_babak_min"):
            self.assertNotIn(lama, s, f"kunci G10 versi I1 '{lama}' masih ada di spec")
        for k, v in g.G10_P.items():
            if k != "sumber":
                self.assertEqual(s.get(k), v, k)

    @unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
    def test_g10_membaca_parameter_dari_spec(self):
        """spec dengan parameter lain dari blok ref -> meteran harus tahu (exit 2, minta g10-ref ulang), bukan diam."""
        d = folder("f009_param")
        video, st, ev = v3b.kasus_bgm(f"{d}/build", "build")
        json.dump(v3.REF_ANGKA, open(f"{d}/ref.json", "w"))
        sp = json.load(open(KELAS)); sp["ukur"]["g10_busur"]["makro_dtk"] = 12.0
        json.dump(sp, open(f"{d}/kelas_lain.json", "w"), indent=1, ensure_ascii=False)
        r = jalan([PY, METER, "g10", "--video", video, "--events", ev, "--stems-dir", st, "--ref-angka", f"{d}/ref.json",
                   "--kelas", f"{d}/kelas_lain.json"], f"{d}/g10_kelas_lain.log")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("makro_dtk", r.stdout)

    @unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
    def test_ducking_bawaan_mix_cues_dalam_target_g6(self):
        R = rantai()
        r = jalan([PY, METER, "g6", "--video", R["video"], "--stems-dir", R["stems"]], f"{R['d']}/f009_g6_bawaan.log")
        print(r.stdout[-900:])
        self.assertEqual(r.returncode, 0, r.stdout)


# =====================================================================================================================
class F010JepitNol(unittest.TestCase):
    def test_t_mulai_dijepit_nol_tidak_menolak_diri_sendiri(self):
        kat = {"versi": 1, "sr_ukur": 48000, "berkas": {
            f"h{i}.wav": {"path": f"/x/h{i}.wav", "kelas": "hit", "varian_grup": "hit", "puncak_ms": 500, "onset_ms": 480,
                          "durasi": 0.9, "lufs_s": -20.0, "isi_tengah_db": -4.0} for i in range(3)}}
        e = v3.events_uji([v3.ev(f"c{f}", f, "transisi.cut", "transisi") for f in (5, 12, 19, 30)])
        cues, err = tc.turunkan(e, kat, v3.SPEC)
        self.assertEqual(err, [])
        self.assertEqual(tc.periksa({"cues": cues}, e, kat, v3.SPEC), [])
        self.assertEqual(len(cues), 4)


# =====================================================================================================================
@unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
class F011TanpaDemucs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = folder("f011")
        cls.video, _, cls.ev = v3b.kasus_bgm(f"{cls.d}/build", "build", dur=40.0, engsel=24.0)
        json.dump(v3.REF_ANGKA, open(f"{cls.d}/ref.json", "w"))
        palsu = f"{cls.d}/demucs_palsu/demucs"; os.makedirs(palsu, exist_ok=True)
        open(f"{palsu}/__init__.py", "w").close()
        open(f"{palsu}/__main__.py", "w").write("import sys\nprint('demucs palsu: gagal', file=sys.stderr)\nsys.exit(1)\n")
        cls.env = dict(os.environ, PYTHONPATH=f"{cls.d}/demucs_palsu" + os.pathsep + os.environ.get("PYTHONPATH", ""))

    def g10(self, nama, *ekstra):
        return jalan([PY, METER, "g10", "--video", self.video, "--events", self.ev, "--ref-angka", f"{self.d}/ref.json",
                      "--cache-dir", tempfile.mkdtemp(prefix="g10cache-")] + list(ekstra), f"{self.d}/{nama}.log", env=self.env)

    def test_demucs_tidak_ada_pasang_dulu(self):
        import g01_g10_audio as g
        import importlib.util as iu
        asli = iu.find_spec
        iu.find_spec = lambda nama, *a, **k: None if nama == "demucs" else asli(nama, *a, **k)
        try:
            with self.assertRaises(g.Butuh) as cm:
                g.g10_muat_bgm(self.video, tempfile.mkdtemp(prefix="g10cache-"))
        finally:
            iu.find_spec = asli
        self.assertIn("PASANG DULU", str(cm.exception))

    def test_demucs_gagal_exit_2_tanpa_fallback_diam(self):
        r = self.g10("g10_demucs_gagal")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("demucs", r.stdout)
        self.assertNotIn("== G10 busur", r.stdout)

    def test_repet_hanya_dengan_izin_dan_ditandai(self):
        r = self.g10("g10_izinkan_repet", "--izinkan-repet")
        self.assertIn(r.returncode, (0, 1), r.stdout)
        self.assertIn("REPET-SIM", r.stdout)
        self.assertIn("kurang andal", r.stdout)


# =====================================================================================================================
class F012Subtitle(unittest.TestCase):
    def test_spec_kelas_subtitle_tak_berbunyi(self):
        s = json.load(open(KELAS))["kelas_event"]
        self.assertIn("teks.subtitle", s)
        p = s["teks.subtitle"]
        self.assertFalse(p["berbunyi"])
        self.assertEqual(p["segmen_wajib"], [])
        self.assertIn("84", p["alasan"])
        self.assertIn("#16", p["sumber"])

    def test_turunkan_menolak_subtitle_berbunyi(self):
        e = v3.events_uji([v3.ev("s1", 48, "teks.subtitle", "teks", wajib=True)])
        _, err = tc.turunkan(e, v3.katalog_uji(), v3.SPEC)
        self.assertTrue(any("tak berbunyi" in x for x in err), err)
        e = v3.events_uji([v3.ev("s1", 48, "teks.subtitle", "teks", wajib=False)])
        cues, err = tc.turunkan(e, v3.katalog_uji(), v3.SPEC)
        self.assertEqual((cues, err), ([], []))

    def test_panduan_menyebut_subtitle(self):
        teks = open(DOK, encoding="utf-8").read()
        self.assertRegex(teks, r"(?i)subtitle[^\n]*tidak berbunyi")
        self.assertIn("#16", teks)


# =====================================================================================================================
@unittest.skipUnless(ADA, "numpy/scipy/soundfile/ffmpeg belum terpasang")
class F014SrDariVo(unittest.TestCase):
    def test_sr_bawaan_dari_vo(self):
        import numpy as np, soundfile as sf, scipy.signal as ss
        R = rantai(); d = R["d"]
        x, s = sf.read(f"{d}/vo.wav")
        sf.write(f"{d}/vo44.wav", ss.resample_poly(x, 147, 160).astype(np.float32), 44100)
        r = jalan([PY, MIXER, f"{d}/cues.json", "--vo", f"{d}/vo44.wav", "--bgm", f"{d}/bgm.wav", "--out", f"{d}/mix44.wav",
                   "--events", f"{d}/events.json", "--ref-angka", f"{d}/ref_angka.json", "--ref-spec", v3b.REFSPEC],
                  f"{d}/f014_mix44.log")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(sf.info(f"{d}/mix44.wav").samplerate, 44100)


if __name__ == "__main__":
    unittest.main()
