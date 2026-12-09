"""Paket I8 audio v3b: G10 busur BGM relatif referensi (4 kasus), mixer resmi mix_cues.py, rantai lengkap
events -> turunkan_cue -> mix_cues -> MP4 -> G1-G10.

Jalankan (PC): python scripts/tests/test_audio_v3b.py -v   (pytest tidak ada di mg-venv; tes memakai unittest)
Data nyata lewat env (tes di-skip jelas bila tidak ada):
  MG_UJI_R13          render R13 (default ~/work/tuntunly-3-bulan-hf/r7/render/tuntunly_3bulan_r13.mp4)
  MG_UJI_R13_STEMS    stem_{vo,music,sfx}.wav R13 (default ~/work/tuntunly-3-bulan-hf/r7/audio/mix)
  MG_UJI_AUDITE       audit E (default ~/work/audit-e): events_r13.json, out/talkinghead.json
  MG_UJI_REF          ref Dgq7 MP4 (default ~/work/tuntunly-3-bulan-hf/r7/ref_Dgq7.mp4)
  MG_UJI_REF_STEMS    demucs ref Dgq7 {drums,bass,other,vocals}.wav (default ~/work/audit-e/demucs/htdemucs/ref)
  MG_UJI_SEGENRE      folder demucs ref segenre dipisah ':' (default ~/work/audit-skill-20261210/spec/stems/htdemucs/{rel,edl,alb})
  MG_UJI_SIMPAN       opsional: folder untuk menyimpan keluaran (bukti)
Engsel ref Dgq7 = 17,6 dtk: awal puncak "THE LEAP" 17,6-22,5 dtk (E-sound-transisi.md §4).
"""
import hashlib, json, math, os, shutil, subprocess, sys, tempfile, unittest

SINI = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(SINI, "..", ".."))
sys.path.insert(0, SINI)
sys.path.insert(0, os.path.join(AKAR, "scripts", "audio"))
import test_audio_v3 as v3  # noqa: E402  (sintesis SFX, EVENTS_POSITIF, ekstraktor R13)
import turunkan_cue as tc  # noqa: E402

METER = v3.METER; KATALOG = v3.KATALOG; TURUNKAN = v3.TURUNKAN
MIXER = os.path.join(AKAR, "scripts", "audio", "mix_cues.py")
REFSPEC = os.path.join(AKAR, "spec", "ref-spec", "tuntunly.json")
HOME = os.path.expanduser("~")
REF = os.environ.get("MG_UJI_REF", f"{HOME}/work/tuntunly-3-bulan-hf/r7/ref_Dgq7.mp4")
REF_STEMS = os.environ.get("MG_UJI_REF_STEMS", f"{HOME}/work/audit-e/demucs/htdemucs/ref")
_S = f"{HOME}/work/audit-skill-20261210/spec/stems/htdemucs"
SEGENRE = [p for p in os.environ.get("MG_UJI_SEGENRE", f"{_S}/rel:{_S}/edl:{_S}/alb").split(":") if p]
REF_ENGSEL = 17.6
SIMPAN = os.environ.get("MG_UJI_SIMPAN")
SR = 48000; FPS = 24
PY = sys.executable


def ada_ref():
    return os.path.exists(REF) and all(os.path.exists(f"{REF_STEMS}/{k}.wav") for k in ("drums", "bass", "other", "vocals")) \
        and SEGENRE and all(os.path.isdir(p) for p in SEGENRE)


def jalan(cmd, log=None):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if log:
        with open(log, "w") as f:
            f.write("$ " + " ".join(cmd) + "\n" + r.stdout + r.stderr + f"\n[exit {r.returncode}]\n")
    return r


def folder(nama):
    d = os.path.join(SIMPAN, nama) if SIMPAN else tempfile.mkdtemp(prefix=f"v3b-{nama}-")
    os.makedirs(d, exist_ok=True)
    return d


# =====================================================================================================================
# BGM sintetis
# =====================================================================================================================
def bgm_sintetis(jenis, dur, engsel, sr=SR, seed=5):
    """stereo 120 BPM. 'statis': satu loop, satu akor, level rata (cacat R13 yang diperbesar).
    'build': intro tipis -> lapisan masuk bertahap + level naik ke engsel -> resolusi mereda -> ekor; akor ganti tiap 16 dtk."""
    import numpy as np, scipy.signal as ss
    rng = np.random.default_rng(seed); n = int(dur * sr); t = np.arange(n) / sr
    bp = lambda x, lo, hi: ss.sosfilt(ss.butter(4, [lo, hi], "band", fs=sr, output="sos"), x)
    # timbre = musik sintetis test_audio_v3.sintesis_kasus (kick + bass 41/82 Hz mono, pad lebar + desis 3-8 kHz per kanal),
    # yang sudah terbukti memenuhi G6-G9; yang berbeda hanya susunan busurnya.
    kick = np.zeros(n)
    for b in np.arange(0, dur, 0.5):
        i = int(b * sr); k = np.arange(int(0.25 * sr)) / sr
        s = np.sin(2 * np.pi * (45 + 40 * np.exp(-k / 0.03)) * k) * np.exp(-k / 0.09); kick[i:i + len(s)] += s[:n - i]
    bass = 0.12 * np.sin(2 * np.pi * 41.2 * t) + 0.3 * np.sin(2 * np.pi * 82.4 * t)  # sub lebih tipis dari I1: sub ref Dgq7 -8,9 dB
    hat = np.zeros((n, 2))
    for ch in range(2):
        nz = bp(rng.standard_normal(n), 5000, 10000)
        for b in np.arange(0.25, dur, 0.5):
            i = int(b * sr); m = min(int(0.05 * sr), n - i); hat[i:i + m, ch] += nz[i:i + m] * np.exp(-np.arange(m) / sr / 0.015)
    akor = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (349.2, 440.0, 523.3), (392.0, 493.9, 587.3)]
    sec = np.zeros(n, int) if jenis == "statis" else np.minimum((t // 16).astype(int), 3)
    pad = np.zeros((n, 2))
    for ch in range(2):
        for j in range(3):
            f = np.array([a_[j] for a_ in akor])[sec] * (1 + 0.003 * (ch - 0.5))
            pad[:, ch] += np.sin(2 * np.pi * np.cumsum(f) / sr + rng.uniform(0, 2 * np.pi))
        pad[:, ch] += 0.6 * bp(rng.standard_normal(n), 3000, 8000)
    if jenis == "statis":
        x = np.stack([kick * 0.9 + bass] * 2, 1) * 0.55 + pad * 0.10 + hat * 0.15
    else:
        r = np.clip(t / engsel, 0, 1); sesudah = t > engsel; dec = np.clip((t - engsel) / (dur - engsel), 0, 1)
        gk = np.where(sesudah, 1 - 0.5 * dec, np.clip(0.3 + (r - 0.25) / 0.3, 0.3, 1))
        gb = np.where(sesudah, 1 - 0.4 * dec, np.clip(0.3 + (r - 0.4) / 0.3, 0.3, 1))
        gh = np.where(sesudah, np.clip(1 - 2 * dec, 0, 1), np.clip((r - 0.7) / 0.15, 0, 1))
        lev = np.where(sesudah, 10 ** (-12 * dec / 20), 10 ** ((-12 + 12 * r) / 20))
        x = (np.stack([kick * 0.9 * gk + bass * gb] * 2, 1) * 0.55 + pad * 0.10 + hat * 0.15 * gh[:, None]) * lev[:, None]
    return x / np.sqrt(np.mean(x ** 2)) * 10 ** (-20 / 20)


def video_hitam(path, audio, dur, w=64, h=36):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:r={FPS}:d={dur}", "-i", audio,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", path], capture_output=True)
    assert r.returncode == 0, r.stderr


def kasus_bgm(d, jenis, dur=60.0, engsel=36.0):
    """MP4 + stem mixer (VO dan SFX sunyi) + events.json berstruktur untuk G10."""
    import numpy as np, soundfile as sf
    os.makedirs(f"{d}/stems", exist_ok=True)
    x = bgm_sintetis(jenis, dur, engsel)
    sf.write(f"{d}/stems/stem_music.wav", x.astype(np.float32), SR)
    for k in ("vo", "sfx"):
        sf.write(f"{d}/stems/stem_{k}.wav", np.zeros_like(x, dtype=np.float32), SR)
    sf.write(f"{d}/mix.wav", x.astype(np.float32), SR)
    video_hitam(f"{d}/video.mp4", f"{d}/mix.wav", dur)
    json.dump({"fps": FPS, "durasi": dur, "segmen": [{"t0": 0.0, "t1": dur, "jenis": "motion_graphic"}], "events": [],
               "struktur": {"babak_batas": [16.0, 32.0], "engsel": [engsel], "sumber": f"kasus sintetis {jenis}"}},
              open(f"{d}/events.json", "w"))
    return f"{d}/video.mp4", f"{d}/stems", f"{d}/events.json"


_REF_JSON = {}


def ref_angka_busur(d):
    """REF_ANGKA (E §3.4) + blok bgm_busur dari ref Dgq7 nyata (utama) dan ref segenre."""
    if "p" in _REF_JSON:
        return _REF_JSON["p"]
    p = f"{d}/ref_angka_dgq7_busur.json"
    json.dump({k: v for k, v in v3.REF_ANGKA.items() if k != "bgm_busur"}, open(f"{d}/ref_angka_dgq7.json", "w"), indent=1)
    r = jalan([PY, METER, "g10-ref", "--ref-bgm", REF_STEMS, "--ref-engsel", str(REF_ENGSEL), "--ref-segenre"] + SEGENRE
              + ["--ref-angka", f"{d}/ref_angka_dgq7.json", "--keluar", p], f"{d}/g10_ref.log")
    assert r.returncode == 0, r.stdout + r.stderr
    _REF_JSON["p"] = p
    return p


def g10_json(r_json):
    return json.load(open(r_json))["hasil"]["G10"]


# =====================================================================================================================
# G10: empat kasus
# =====================================================================================================================
@unittest.skipUnless(v3.ada_alat() and ada_ref(), f"ref Dgq7/demucs/segenre tidak ada (MG_UJI_REF={REF}, MG_UJI_REF_STEMS={REF_STEMS}, "
                     f"MG_UJI_SEGENRE={SEGENRE}) atau ffmpeg/numpy belum ada")
class G10Busur(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = folder("g10")
        cls.ref = ref_angka_busur(cls.d)

    def ukur(self, nama, video, ev, stems):
        j = f"{self.d}/g10_{nama}.json"
        r = jalan([PY, METER, "g10", "--video", video, "--events", ev, "--stems-dir", stems, "--ref-angka", self.ref, "--json", j],
                  f"{self.d}/g10_{nama}.log")
        print(f"\n[{nama}]\n" + r.stdout[-1800:])
        return r, (g10_json(j) if os.path.exists(j) else None)

    def test_target_diturunkan_dari_ref(self):
        b = json.load(open(self.ref))["bgm_busur"]
        for k, v in b["target"].items():
            self.assertIn("terendah di antara ref", v["asal"], k)
        self.assertAlmostEqual(b["utama"]["metrik"]["busur_r"], 1.0, places=3)

    @unittest.skipUnless(os.path.exists(v3.R13) and os.path.isdir(v3.R13_STEMS) and os.path.exists(f"{v3.AUDITE}/events_r13.json"),
                         "data R13 tidak ada")
    def test_r13_di_luar_target(self):
        ev = f"{self.d}/events_r13.json"; json.dump(v3.ekstrak_events_r13(), open(ev, "w"), indent=1, ensure_ascii=False)
        r, h = self.ukur("r13", v3.R13, ev, v3.R13_STEMS)
        self.assertEqual(r.returncode, 1, r.stdout[-1500:])
        self.assertFalse(h["dalam_target"])
        t = h["data"]["target"]
        self.assertLess(h["data"]["busur_r"], t["busur_r_min"]["nilai"])       # tidak berbusur
        self.assertLess(h["data"]["porsi_lambat"], t["porsi_lambat_min"]["nilai"])  # lompatan per bar, bukan gerak makro
        self.assertNotIn("LULUS", r.stdout)

    def test_ref_terhadap_dirinya_dalam_target(self):
        ev = f"{self.d}/events_ref.json"
        json.dump({"fps": FPS, "durasi": 35.547, "segmen": [{"t0": 0.0, "t1": 35.547, "jenis": "talking_head"}], "events": [],
                   "struktur": {"babak_batas": [], "engsel": [REF_ENGSEL], "sumber": "E §4"}}, open(ev, "w"))
        r, h = self.ukur("ref", REF, ev, REF_STEMS)
        self.assertEqual(r.returncode, 0, r.stdout[-1500:])
        self.assertGreater(h["data"]["busur_r"], 0.99)

    def test_bgm_statis_sintetis_di_luar_target(self):
        video, st, ev = kasus_bgm(f"{self.d}/statis", "statis")
        r, h = self.ukur("statis", video, ev, st)
        self.assertEqual(r.returncode, 1, r.stdout[-1500:])
        self.assertLess(h["data"]["rentang_makro_db"], h["data"]["target"]["rentang_makro_min_db"]["nilai"])

    def test_bgm_build_ke_engsel_dalam_target(self):
        video, st, ev = kasus_bgm(f"{self.d}/build", "build")
        r, h = self.ukur("build", video, ev, st)
        self.assertEqual(r.returncode, 0, r.stdout[-1500:])

    def test_tanpa_blok_ref_exit_2(self):
        video, st, ev = kasus_bgm(f"{self.d}/build", "build")
        r = jalan([PY, METER, "g10", "--video", video, "--events", ev, "--stems-dir", st,
                   "--ref-angka", f"{self.d}/ref_angka_dgq7.json"])
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("bgm_busur", r.stdout)


# =====================================================================================================================
# Mixer + rantai lengkap (sintetis)
# =====================================================================================================================
DUR = 32.0; ENGSEL = 19.0
# Aturan ducking rantai = BAWAAN mixer (E §6.3: duck hanya di pita VO 300-2500 Hz + bass 80-200 Hz). G6 mengukur pemulihan di
# pita yang sama (spec ukur.g6_ducking.pita_hz; temuan auditor A F009), jadi rantai bawaan harus dalam target tanpa penimpaan.


def vo_sintetis(n, rng):
    """VO mono: frasa 2,2 dtk (kata 0,35 dtk, sela 0,08), jeda 0,8 dtk; montase tanpa VO 6,0-12,5 dtk. -> (vo, kata)."""
    import numpy as np, scipy.signal as ss
    bp = lambda x, lo, hi: ss.sosfilt(ss.butter(4, [lo, hi], "band", fs=SR, output="sos"), x)
    vo = np.zeros(n); kata = []; t0 = 0.3
    while t0 < DUR - 1:
        t1 = min(t0 + 2.2, DUR - 0.5); w = t0
        if t1 > 6.0 and t0 < 12.5:
            t0 = 12.5; continue
        while w + 0.35 < t1:
            i, j = int(w * SR), int((w + 0.35) * SR); k = np.arange(j - i) / SR
            vo[i:j] += bp(rng.standard_normal(j - i), 150, 3800) * np.sin(np.pi * k / 0.35) ** 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * k) ** 2)
            kata.append({"t0": round(w, 4), "t1": round(w + 0.35, 4)}); w += 0.43
        t0 = t1 + 0.8
    vo *= 10 ** (-18 / 20) / (np.sqrt(np.mean(vo[np.abs(vo) > 1e-4] ** 2)) + 1e-9)
    return vo, kata


def siapkan_rantai(d):
    """events.json (+kata) -> katalog_sfx -> turunkan_cue -> cues.json; VO + BGM WAV."""
    import numpy as np, soundfile as sf
    rng = np.random.default_rng(11); n = int(DUR * SR)
    evs = [dict(v3.ev(f"p{i:02d}", f, k, l, fps=FPS), **x) for i, (f, k, l, x) in enumerate(v3.EVENTS_POSITIF)]
    vo, kata = vo_sintetis(n, rng)
    evdoc = {"fps": FPS, "durasi": DUR, "sumber_ekspor": "sintetis test_audio_v3b.py",
             "segmen": [{"t0": 0.0, "t1": 16.0, "jenis": "talking_head"}, {"t0": 16.0, "t1": DUR, "jenis": "motion_graphic"}],
             "struktur": {"babak_batas": [16.0], "engsel": [ENGSEL], "sumber": "rancangan kasus sintetis"},
             "kata": kata, "events": evs}
    json.dump(evdoc, open(f"{d}/events.json", "w"), indent=1)
    src = v3.sintesis_sfx(f"{d}/sfx")
    r = jalan([PY, KATALOG, "--keluar", f"{d}/sfx_katalog.json"] + src); assert r.returncode == 0, r.stdout + r.stderr
    r = jalan([PY, TURUNKAN, "--events", f"{d}/events.json", "--katalog", f"{d}/sfx_katalog.json", "--keluar", f"{d}/cues.json"])
    assert r.returncode == 0, r.stdout + r.stderr
    sf.write(f"{d}/vo.wav", vo.astype(np.float32), SR)
    sf.write(f"{d}/bgm.wav", bgm_sintetis("build", DUR, ENGSEL).astype(np.float32), SR)
    json.dump({k: v for k, v in v3.REF_ANGKA.items() if k != "bgm_busur"}, open(f"{d}/ref_angka.json", "w"), indent=1)
    return evdoc


def jalankan_mixer(d, out="mix.wav", stem="stems", cues="cues.json", ekstra=(), log=None):
    return jalan([PY, MIXER, f"{d}/{cues}", "--vo", f"{d}/vo.wav", "--bgm", f"{d}/bgm.wav", "--out", f"{d}/{out}",
                  "--stem-dir", f"{d}/{stem}", "--events", f"{d}/events.json", "--ref-angka", f"{d}/ref_angka.json",
                  "--ref-spec", REFSPEC] + list(ekstra), log)


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


@unittest.skipUnless(v3.ada_alat(), "numpy/scipy/soundfile/ffmpeg belum terpasang")
class MixCues(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = folder("mixer")
        cls.ev = siapkan_rantai(cls.d)
        cls.r = jalankan_mixer(cls.d, log=f"{cls.d}/mix_cues.log")
        print(cls.r.stdout[-3000:])
        cls.cues = json.load(open(f"{cls.d}/cues.json"))["cues"]

    def baca(self, nama):
        import soundfile as sf
        x, s = sf.read(f"{self.d}/{nama}", always_2d=True); self.assertEqual(s, SR)
        return x

    def test_mixer_keluar_0_dan_stem_sama_dengan_mix(self):
        import numpy as np
        self.assertEqual(self.r.returncode, 0, self.r.stdout + self.r.stderr)
        m = self.baca("mix.wav"); s = sum(self.baca(f"stems/stem_{k}.wav") for k in ("vo", "music", "sfx"))
        self.assertLess(float(np.max(np.abs(m - s))), 1e-5)

    def test_sfx_di_posisi_cue_satu_frame(self):
        """puncak tiap cue terdeteksi di stem SFX pada t_bunyi (t_mulai + puncak_ms/pitch) +-1 frame."""
        import numpy as np, scipy.signal as ss
        x = self.baca("stems/stem_sfx.wav").mean(1)
        hop = 0.005; w = int(0.010 * SR); h = int(hop * SR)
        e = 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")[::h] + 1e-14))
        pk, _ = ss.find_peaks(e, prominence=6.0, height=-60, distance=int(0.06 / hop))
        tp = pk * hop; meleset = []
        for c in self.cues:
            t = tc.t_bunyi(c)
            if not np.any(np.abs(tp - t) <= 1.0 / FPS):
                meleset.append((c["id"], round(t, 3), [round(float(z), 3) for z in tp[np.abs(tp - t) < 0.3]]))
        self.assertEqual(meleset, [], meleset)
        self.assertGreaterEqual(len(self.cues), 16)

    def test_ducking_saat_kata_pulih_di_jeda(self):
        import numpy as np
        from mix_cues import bp
        m = bp(self.baca("stems/stem_music.wav").mean(1), 300, 2500, SR)
        aktif = np.zeros(len(m), bool)
        for k in self.ev["kata"]:
            aktif[int((k["t0"] + 0.05) * SR):int((k["t1"] - 0.05) * SR)] = True
        bebas = np.ones(len(m), bool)
        for k in self.ev["kata"]:
            bebas[max(0, int((k["t0"] - 0.05) * SR)):int((k["t1"] + 0.3) * SR)] = False
        # bandingkan di bagian bertempo sama (12,5-16 dtk dan 22-30 dtk: kata dan jeda bergantian)
        zona = np.zeros(len(m), bool); zona[int(12.5 * SR):int(16 * SR)] = True; zona[int(22 * SR):int(30 * SR)] = True
        da = 10 * np.log10(np.mean(m[aktif & zona] ** 2)); db_ = 10 * np.log10(np.mean(m[bebas & zona] ** 2))
        print(f"BGM pita VO: saat kata {da:.1f} dB, di jeda {db_:.1f} dB, selisih {db_ - da:.1f} dB")
        self.assertGreater(db_ - da, 4.0)

    def test_loudness_relatif_ref_spec(self):
        import pyloudnorm as pyln
        x = self.baca("mix.wav"); l = pyln.Meter(SR).integrated_loudness(x)
        self.assertTrue(-14.5 <= l <= -13.5 or "gain diturunkan" in self.r.stdout, (l, self.r.stdout[-800:]))

    def test_deterministik(self):
        r = jalankan_mixer(self.d, out="mix2.wav", stem="stems2")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(md5(f"{self.d}/mix.wav"), md5(f"{self.d}/mix2.wav"))
        for k in ("vo", "music", "sfx"):
            self.assertEqual(md5(f"{self.d}/stems/stem_{k}.wav"), md5(f"{self.d}/stems2/stem_{k}.wav"))

    def tolak(self, doc, nama, kata_kunci):
        json.dump(doc, open(f"{self.d}/{nama}.json", "w"))
        r = jalankan_mixer(self.d, out=f"{nama}.wav", stem=f"stems_{nama}", cues=f"{nama}.json")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(kata_kunci, r.stdout)
        self.assertFalse(os.path.exists(f"{self.d}/{nama}.wav"))
        return r

    def test_negatif_cue_rusak_schema(self):
        doc = json.load(open(f"{self.d}/cues.json")); del doc["cues"][0]["t_mulai"]
        self.tolak(doc, "rusak_schema", "schema")

    def test_negatif_t_mulai_tulis_tangan(self):
        doc = json.load(open(f"{self.d}/cues.json")); doc["cues"][0]["t_mulai"] = round(doc["cues"][0]["t_mulai"] + 0.15, 4)
        self.tolak(doc, "rusak_waktu", "bukan diturunkan")

    def test_negatif_berkas_hilang(self):
        kat = json.load(open(f"{self.d}/sfx_katalog.json"))
        c0 = json.load(open(f"{self.d}/cues.json"))["cues"][0]["berkas"]
        kat["berkas"][c0]["path"] = f"{self.d}/tidak_ada.wav"
        json.dump(kat, open(f"{self.d}/kat_hilang.json", "w"))
        doc = json.load(open(f"{self.d}/cues.json")); doc["sumber"]["katalog"] = f"{self.d}/kat_hilang.json"
        r = self.tolak(doc, "hilang_disk", "tidak ada di disk")
        self.assertIn(c0, r.stdout)

    def test_negatif_berkas_bukan_katalog(self):
        doc = json.load(open(f"{self.d}/cues.json")); doc["cues"][0]["berkas"] = "liar.wav"
        self.tolak(doc, "bukan_katalog", "tidak ada di katalog")


@unittest.skipUnless(v3.ada_alat(), "numpy/scipy/soundfile/ffmpeg belum terpasang")
class RantaiLengkap(unittest.TestCase):
    """events -> turunkan_cue -> mix_cues -> MP4 -> G1-G10: harus dalam target."""

    @classmethod
    def setUpClass(cls):
        import numpy as np
        cls.d = folder("rantai")
        ev = siapkan_rantai(cls.d)
        r = jalankan_mixer(cls.d, log=f"{cls.d}/mix_cues.log")
        assert r.returncode == 0, r.stdout + r.stderr
        # video abu: tiap event mengubah gambar (cara test_audio_v3.sintesis_kasus)
        H, W = 90, 160; nf = int(DUR * FPS); yy, xx = np.mgrid[0:H, 0:W]
        ubah = {e["frame"]: e for e in ev["events"]}; terang, geser, blok = 60, 0, []
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-i", f"{cls.d}/mix.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                              "-c:a", "aac", "-b:a", "256k", "-shortest", f"{cls.d}/video.mp4"], stdin=subprocess.PIPE)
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
        if ada_ref():
            ra = json.load(open(ref_angka_busur(folder("g10")))); cls.asal_ref = "ref Dgq7 nyata + segenre"
        else:  # cadangan tanpa data nyata: blok ref dari BGM sintetis build (utama) + varian seed lain (segenre)
            import soundfile as sf
            for nm, sd in (("ref_utama", 5), ("ref_segenre", 9)):
                sf.write(f"{cls.d}/{nm}.wav", bgm_sintetis("build", 36.0, 21.0, seed=sd).astype(np.float32), SR)
            r = jalan([PY, METER, "g10-ref", "--ref-bgm", f"{cls.d}/ref_utama.wav", "--ref-engsel", "21.0",
                       "--ref-segenre", f"{cls.d}/ref_segenre.wav", "--keluar", f"{cls.d}/ref_busur_sintetis.json"])
            assert r.returncode == 0, r.stdout
            ra = json.load(open(f"{cls.d}/ref_busur_sintetis.json")); cls.asal_ref = "cadangan sintetis (data ref tidak ada)"
        ra.update({k: v for k, v in v3.REF_ANGKA.items() if k != "bgm_busur"})
        json.dump(ra, open(f"{cls.d}/ref_angka_lengkap.json", "w"), indent=1, ensure_ascii=False)
        cls.r = jalan([PY, METER, "semua", "--video", f"{cls.d}/video.mp4", "--events", f"{cls.d}/events.json",
                       "--stems-dir", f"{cls.d}/stems", "--ref-angka", f"{cls.d}/ref_angka_lengkap.json",
                       "--json", f"{cls.d}/ukur.json"], f"{cls.d}/ukur_rantai.log")
        print(f"[ref G10: {cls.asal_ref}]\n" + cls.r.stdout[-7000:])

    def test_g1_g10_dalam_target(self):
        self.assertEqual(self.r.returncode, 0, self.r.stdout[-5000:])
        self.assertIn("UKUR AUDIO: dalam target (G1, G2, G3, G4, G5, G6, G7, G8, G9, G10)", self.r.stdout)

    def test_cues_lolos_periksa(self):
        r = jalan([PY, TURUNKAN, "--periksa", f"{self.d}/cues.json", "--events", f"{self.d}/events.json",
                   "--katalog", f"{self.d}/sfx_katalog.json"])
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
