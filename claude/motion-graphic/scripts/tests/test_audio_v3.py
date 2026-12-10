"""Paket I1 audio v3: turunkan_cue (unit), meteran G1-G10 negatif pada R13 nyata, positif pada kasus sintetis.

Jalankan (PC): python -m pytest -q scripts/tests/test_audio_v3.py   atau   python scripts/tests/test_audio_v3.py -v
Data uji nyata lewat env (tes di-skip jelas bila tidak ada):
  MG_UJI_R13         render R13 (default ~/work/tuntunly-3-bulan-hf/r7/render/tuntunly_3bulan_r13.mp4)
  MG_UJI_R13_STEMS   folder stem_{vo,music,sfx}.wav R13 (default ~/work/tuntunly-3-bulan-hf/r7/audio/mix)
  MG_UJI_AUDITE      data audit E (default ~/work/audit-e): events_r13.json, out/talkinghead.json
  MG_UJI_SIMPAN      opsional: folder untuk menyimpan events_r13.json, keluaran meteran, dan kasus sintetis

events.json R13 di sini dibuat oleh EKSTRAKTOR SEMENTARA (ekstrak_events_r13) dari daftar kurasi audit E
(events_r13.json: 53 transisi/kamera dengan baris index.html) + talkinghead.json (12 blok teks di segmen talking head).
Ekspor resmi dari timeline adalah adaptor/hyperframes/events_export.js (paket I2).
"""
import json, math, os, re, shutil, subprocess, sys, tempfile, unittest

SINI = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(SINI, "..", ".."))
sys.path.insert(0, os.path.join(AKAR, "scripts", "audio"))
sys.path.insert(0, os.path.join(AKAR, "scripts", "gerbang"))
import turunkan_cue as tc  # noqa: E402

METER = os.path.join(AKAR, "scripts", "gerbang", "g01_g10_audio.py")
KATALOG = os.path.join(AKAR, "scripts", "audio", "katalog_sfx.py")
TURUNKAN = os.path.join(AKAR, "scripts", "audio", "turunkan_cue.py")
SPEC = tc.muat_kelas()

HOME = os.path.expanduser("~")
R13 = os.environ.get("MG_UJI_R13", f"{HOME}/work/tuntunly-3-bulan-hf/r7/render/tuntunly_3bulan_r13.mp4")
R13_STEMS = os.environ.get("MG_UJI_R13_STEMS", f"{HOME}/work/tuntunly-3-bulan-hf/r7/audio/mix")
AUDITE = os.environ.get("MG_UJI_AUDITE", f"{HOME}/work/audit-e")
SIMPAN = os.environ.get("MG_UJI_SIMPAN")

# Angka referensi Dgq7 dari E-sound-transisi.md §3.4 (statistik.json): sub 20-60 Hz -8,9 dB, 60-150 Hz -5,8 dB relatif total;
# non-vokal - vokal -2,4 dB.
REF_ANGKA = {"sub_db": -8.9, "badan_db": -5.8, "nonvokal_vokal_db": -2.4, "_sumber": "E-sound-transisi.md §3.4"}
# G10 (paket I8) butuh blok bgm_busur yang diturunkan dari ref (g10-ref); disimpan sebagai fixture agar tes tidak bergantung data PC.
REF_ANGKA["bgm_busur"] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "ref_bgm_busur_dgq7.json")))["bgm_busur"]


def ada_alat():
    try:
        import numpy, scipy, soundfile  # noqa: F401
    except ImportError:
        return False
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


# =====================================================================================================================
# Unit: turunkan_cue
# =====================================================================================================================
def katalog_uji(**tambah):
    b = {}
    def f(nama, kelas, puncak, onset, durasi, grup):
        b[nama] = {"path": f"/x/{nama}", "kelas": kelas, "varian_grup": grup, "puncak_ms": puncak, "onset_ms": onset,
                   "durasi": durasi, "lufs_s": -20.0, "isi_tengah_db": -4.0}
    for i in range(3):
        f(f"hit{i}.wav", "hit", 20, 5, 0.5, "hit")
        f(f"wp{i}.wav", "whoosh_pendek", 120, 40, 0.3, "wp")
        f(f"pop{i}.wav", "pop", 10, 2, 0.2, "pop")
    for i, d in enumerate((0.35, 0.5, 0.7)):
        f(f"wh{i}.wav", "whoosh", 345, 175, d, "whA")
    f("whB.wav", "whoosh", 200, 100, 0.5, "whB")
    for i in range(4):
        f(f"tick{i}.wav", "tick", 15, 5, 0.1, "tick")
    f("pluck0.wav", "pluck", 25, 5, 0.2, "pluck")
    for i in range(2):
        f(f"swell{i}.wav", "swell", 300, 100, 0.8, "swell")
        f(f"riser{i}.wav", "riser", 590, 300, 0.6, "riser")
    for k, v in tambah.items():
        b[k] = v
    return {"versi": 1, "sr_ukur": 48000, "berkas": b}


def ev(id_, frame, kelas, lapis, wajib=True, fps=24, **kw):
    return {"id": id_, "frame": frame, "t": frame / fps, "kelas": kelas, "lapis": lapis, "wajib_bunyi": wajib, "sumber": "uji", **kw}


def events_uji(evs, segmen=None, fps=24, durasi=40.0):
    return {"fps": fps, "durasi": durasi, "segmen": segmen or [{"t0": 0, "t1": 20, "jenis": "talking_head"},
                                                               {"t0": 20, "t1": durasi, "jenis": "motion_graphic"}],
            "events": evs}


class TurunkanCue(unittest.TestCase):
    def test_offset_puncak_whoosh_dan_hit(self):
        e = events_uji([ev("g1", 120, "transisi.slide", "transisi", v_max_frame=126, durasi_gerak=0.4),
                        ev("c1", 240, "transisi.cut", "transisi")])
        cues, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertEqual(err, [])
        g = next(c for c in cues if c["event"] == "g1"); c = next(c for c in cues if c["event"] == "c1")
        # whoosh: puncak di v_max (126/24 = 5.25), keluarga whA (3 berkas), panjang terdekat 0.4+0.1 -> wh1 (0.5)
        self.assertAlmostEqual(g["t_puncak"], 5.25, places=3)
        self.assertEqual(g["berkas"], "wh1.wav")
        self.assertAlmostEqual(g["t_mulai"], 5.25 - 0.345, places=3)
        # hit: puncak di frame + 0.5 f (tengah jendela 0..+1 f), t_mulai = t_puncak - 20 ms / pitch
        self.assertAlmostEqual(c["t_puncak"], 10.0 + 0.5 / 24, places=3)
        self.assertAlmostEqual(c["t_mulai"], c["t_puncak"] - 0.020 / c["pitch"], places=3)

    def test_onset_teks_satu_setengah_frame(self):
        e = events_uji([ev("t1", 48, "teks.blok_muncul", "teks")])
        cues, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertEqual(err, [])
        self.assertAlmostEqual(cues[0]["t_puncak"], 2.0 + 1.5 / 24, places=3)
        self.assertAlmostEqual(cues[0]["t_mulai"], cues[0]["t_puncak"] - 0.005 / cues[0]["pitch"], places=3)

    def test_t_mulai_negatif_dipotong_di_awal_berkas(self):
        e = events_uji([ev("g0", 2, "transisi.whip", "transisi", durasi_gerak=0.3)])
        cues, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertEqual(err, [])
        self.assertEqual(cues[0]["t_mulai"], 0.0)
        self.assertGreater(cues[0]["mulai_dalam_berkas"], 0.2)

    def test_tolak_cue_yatim(self):
        e = events_uji([ev("c1", 240, "transisi.cut", "transisi")])
        cues, _ = tc.turunkan(e, katalog_uji(), SPEC)
        cues.append(dict(cues[0], id="liar", event="tidak-ada"))
        err = tc.periksa({"cues": cues}, e, katalog_uji(), SPEC)
        self.assertTrue(any("YATIM" in x for x in err), err)

    def test_tolak_dua_cue_satu_event(self):
        e = events_uji([ev("c1", 240, "transisi.cut", "transisi")])
        kat = katalog_uji()
        cues, _ = tc.turunkan(e, kat, SPEC)
        kedua = dict(cues[0], id="lapis2", berkas="hit2.wav", t_mulai=cues[0]["t_puncak"] - 0.020 / cues[0]["pitch"])
        err = tc.periksa({"cues": cues + [kedua]}, e, kat, SPEC)
        self.assertTrue(any("2 cue untuk satu event" in x for x in err), err)

    def test_zoom_through_riser_diizinkan(self):
        e = events_uji([ev("z1", 240, "transisi.zoom_through", "transisi", durasi_gerak=0.6)])
        cues, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertEqual(err, [])
        self.assertEqual(sorted(c["bagian"] for c in cues), ["riser", "utama"])
        r = next(c for c in cues if c["bagian"] == "riser")
        self.assertAlmostEqual(r["t_mulai"] + 0.6, 10.0, places=3)  # ujung riser di frame potong

    def test_tolak_t_mulai_tulis_tangan(self):
        e = events_uji([ev("c1", 240, "transisi.cut", "transisi")])
        cues, _ = tc.turunkan(e, katalog_uji(), SPEC)
        cues[0]["t_mulai"] = cues[0]["t_puncak"]  # awal berkas di titik event (cara R13: t = awal file)
        err = tc.periksa({"cues": cues}, e, katalog_uji(), SPEC)
        self.assertTrue(any("bukan diturunkan" in x for x in err), err)

    # Kepadatan: dulu menolak (E §6.3 batas kepadatan). Diubah 10 Des (review R14, KEPUTUSAN #23 usulan "one frame, one
    # shot"): editor R14 mengurangi gerak demi batas ini. Angka kepadatan kini PERINGATAN untuk editor, cue tetap turun;
    # satu-satunya penolak adalah batas fisik berkas sama pada frame yang sama.
    def test_kepadatan_talking_head_jadi_peringatan(self):
        # 5 punch dalam 2 dtk di TH (angka informasi: 4)
        e = events_uji([ev(f"p{i}", 48 + 10 * i, "kamera.punch", "kamera") for i in range(5)])
        kat = katalog_uji(**{f"wpx{i}.wav": {"path": "/x", "kelas": "whoosh_pendek", "varian_grup": "wp", "puncak_ms": 120,
                                              "onset_ms": 40, "durasi": 0.3, "lufs_s": -20, "isi_tengah_db": -4} for i in range(4)})
        info = []
        cues, err = tc.turunkan(e, kat, SPEC, peringatan=info)
        self.assertEqual(err, [])
        self.assertEqual(len(cues), 5)
        self.assertTrue(any("cue dalam 2 dtk" in x and "talking_head" in x for x in info), info)
        self.assertTrue(any("whoosh" in x for x in info), info)  # whoosh_pendek > 1/dtk: informasi

    def test_kepadatan_100ms_jadi_peringatan(self):
        e = events_uji([ev("a", 480, "objek.muncul", "objek"), ev("b", 481, "objek.muncul", "objek"),
                        ev("c", 482, "objek.muncul", "objek")], segmen=[{"t0": 0, "t1": 40, "jenis": "motion_graphic"}])
        info = []
        cues, err = tc.turunkan(e, katalog_uji(), SPEC, peringatan=info)
        self.assertEqual(err, [])
        self.assertEqual(len(cues), 3)
        self.assertTrue(any("dalam 100 ms" in x for x in info), info)

    def test_berkas_sama_di_frame_sama_batas_fisik(self):
        e = events_uji([ev("a", 480, "objek.muncul", "objek"), ev("b", 480, "objek.muncul", "objek")],
                       segmen=[{"t0": 0, "t1": 40, "jenis": "motion_graphic"}])
        kat = katalog_uji(); cues, err = tc.turunkan(e, kat, SPEC)
        self.assertEqual(err, [])
        self.assertNotEqual(cues[0]["berkas"], cues[1]["berkas"])  # pemilih memakai varian lain
        cues[1] = dict(cues[1], berkas=cues[0]["berkas"])
        err = tc.periksa({"cues": cues}, e, kat, SPEC)
        self.assertTrue(any(x.startswith("fisik:") for x in err), err)

    def test_varian_habis_berkas_diulang_bukan_ditolak(self):
        # 1 berkas pop, 3 objek dalam 1 dtk: dulu TOLAK (jeda berkas sama >= 1 dtk), kini diulang + peringatan varian
        kat = katalog_uji(); kat["berkas"] = {k: v for k, v in kat["berkas"].items() if not k.startswith("pop") or k == "pop0.wav"}
        e = events_uji([ev(f"o{i}", 480 + 6 * i, "objek.muncul", "objek") for i in range(3)],
                       segmen=[{"t0": 0, "t1": 40, "jenis": "motion_graphic"}])
        info = []; cues, err = tc.turunkan(e, kat, SPEC, peringatan=info)
        self.assertEqual(err, [])
        self.assertEqual(len(cues), 3)
        self.assertTrue(any(x.startswith("varian: berkas pop0.wav") for x in info), info)

    def test_wajib_bunyi_palsu_ditolak(self):
        e = events_uji([ev("t1", 48, "teks.blok_muncul", "teks", wajib=False)])
        _, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertTrue(any("WAJIB berbunyi" in x for x in err), err)

    def test_drift_tidak_berbunyi(self):
        e = events_uji([ev("d1", 48, "kamera.drift", "kamera", wajib=True)])
        _, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertTrue(any("tak berbunyi" in x for x in err), err)

    def test_rotasi_varian_tidak_berturut(self):
        e = events_uji([ev(f"p{i}", 48 + 36 * i, "kamera.punch", "kamera", skala=[1.0, 1.1]) for i in range(6)])
        cues, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertEqual(err, [])
        b = [c["berkas"] for c in sorted(cues, key=lambda c: c["t_mulai"])]
        self.assertTrue(all(x != y for x, y in zip(b, b[1:])), b)
        self.assertGreaterEqual(len(set(b)), 3)

    def test_pitch_bawaan_satu_suara_asli(self):
        # KEPUTUSAN #26 usulan: SFX suara asli; R14 memakai pitch 0,95-1,12 dari rentang kelas
        e = events_uji([ev("a", 48, "kamera.punch", "kamera", skala=[1.0, 1.3]), ev("b", 96, "teks.blok_muncul", "teks"),
                        ev("c", 528, "objek.muncul", "objek", urutan_grid=5), ev("d", 600, "transisi.cut", "transisi")])
        cues, err = tc.turunkan(e, katalog_uji(), SPEC)
        self.assertEqual(err, [])
        self.assertEqual({c["pitch"] for c in cues}, {1.0})

    def test_pitch_punch_menurut_skala_bila_editor_memilih_variasi(self):
        e = events_uji([ev("a", 48, "kamera.punch", "kamera", skala=[1.0, 1.02]),
                        ev("b", 96, "kamera.punch", "kamera", skala=[1.0, 1.30])])
        cues, err = tc.turunkan(e, katalog_uji(), SPEC, variasi_pitch=True)
        self.assertEqual(err, [])
        pa, pb = (next(c["pitch"] for c in cues if c["event"] == x) for x in ("a", "b"))
        self.assertGreater(pa, pb)  # punch lebih besar = pitch lebih rendah

    def test_varian_kurang_jadi_peringatan(self):
        # dulu TOLAK; 10 Des (arahan Irfan: alat = indera, bukan polisi) jadi peringatan yang tetap tercetak
        kat = katalog_uji(); kat["berkas"] = {k: v for k, v in kat["berkas"].items() if not k.startswith("hit") or k == "hit0.wav"}
        e = events_uji([ev(f"c{i}", 48 + 48 * i, "transisi.cut", "transisi") for i in range(4)])
        info = []; cues, err = tc.turunkan(e, kat, SPEC, peringatan=info)
        self.assertEqual(err, []); self.assertEqual(len(cues), 4)
        self.assertTrue(any("varian" in x and "transisi.cut_keras" in x for x in info), info)

    def test_cli_menolak_dan_tidak_menulis(self):
        d = tempfile.mkdtemp()
        e = events_uji([ev("t1", 48, "teks.blok_muncul", "teks", wajib=False)])
        json.dump(e, open(f"{d}/ev.json", "w")); json.dump(katalog_uji(), open(f"{d}/kat.json", "w"))
        r = subprocess.run([sys.executable, TURUNKAN, "--events", f"{d}/ev.json", "--katalog", f"{d}/kat.json",
                            "--keluar", f"{d}/cues.json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertFalse(os.path.exists(f"{d}/cues.json"))


# =====================================================================================================================
# Ekstraktor sementara events.json R13 (ekspor resmi: adaptor/hyperframes/events_export.js, paket I2)
# =====================================================================================================================
TH_R13 = [(0.0, 5.05), (9.46, 10.44), (12.30, 13.10), (23.12, 25.80), (27.44, 29.80), (34.96, 38.40), (45.14, 46.40),
          (67.10, 69.50), (78.30, 82.36), (94.90, 107.333)]  # E §2.5


def kelas_r13(jenis):
    j = jenis.lower()
    if "neg" in j or "flash" in j or j.startswith("cut"):
        return "transisi.cut_keras", "transisi"
    if j in ("zoom-through", "zoom-out+cut", "zoom-in+cut"):
        return "transisi.zoom_through", "transisi"
    if j in ("punch", "jump-zoom"):
        return "kamera.punch", "kamera"
    if j == "push":
        return "kamera.push_halus", "kamera"
    return "transisi.gerak", "transisi"


def ekstrak_events_r13(audite=AUDITE, fps=24, durasi=107.333):
    """daftar kurasi audit E -> events.json (format spec/schema/events.schema.json)."""
    raw = json.load(open(f"{audite}/events_r13.json"))
    th = json.load(open(f"{audite}/out/talkinghead.json"))
    seg, t = [], 0.0
    for a, b in TH_R13:
        if a > t + 1e-6:
            seg.append({"t0": t, "t1": a, "jenis": "motion_graphic"})
        seg.append({"t0": a, "t1": b, "jenis": "talking_head"}); t = b
    out = []
    for i, (tt, jenis, ket, baris) in enumerate(raw):
        kk, lap = kelas_r13(jenis)
        f = int(math.ceil(tt * fps - 1e-6))
        e = {"id": f"r13-{i:02d}", "frame": f, "t": f / fps, "kelas": kk, "lapis": lap, "wajib_bunyi": True,
             "sumber": f"index.html:{baris}", "catatan": f"{jenis}: {ket}"}
        m = re.search(r"\((\d+\.\d+)", ket)
        if m:
            e["durasi_gerak"] = float(m.group(1))
        s = re.search(r"(\d\.\d+)->(\d\.\d+)", ket)
        if s:
            e["skala"] = [float(s.group(1)), float(s.group(2))]
        out.append(e)
    for j, r in enumerate(x for x in th["rinci"] if x["jenis"] == "teks_blok"):
        f = int(math.ceil(r["t"] * fps - 1e-6))
        out.append({"id": f"r13-tx{j:02d}", "frame": f, "t": f / fps, "kelas": "teks.blok_muncul", "lapis": "teks",
                    "wajib_bunyi": True, "sumber": f"talkinghead.json seg {r['seg']}"})
    return {"fps": fps, "durasi": durasi, "sumber_ekspor": "ekstraktor sementara test_audio_v3.py (audit-e/events_r13.json + talkinghead.json)",
            "segmen": seg,
            "struktur": {"babak_batas": [46.40, 82.36, 100.86], "engsel": [36.21, 100.86],
                         "sumber": "build_mix_v3.py:6,129-130 (babak 1 / workflow / Canvas / penutup) dan :477-480 MACRO; "
                                   "engsel = stop-down 'sangat gak memungkinkan' 36,21 dan resolusi '3 bulan' 100,86 (docstring :8)"},
            "events": sorted(out, key=lambda e: (e["t"], e["id"]))}


def jalankan_meter(args, simpan_log=None):
    r = subprocess.run([sys.executable, METER] + args, capture_output=True, text=True)
    if simpan_log:
        with open(simpan_log, "w") as f:
            f.write("$ " + " ".join([sys.executable, METER] + args) + "\n" + r.stdout + r.stderr + f"\n[exit {r.returncode}]\n")
    return r


@unittest.skipUnless(ada_alat() and os.path.exists(R13) and os.path.isdir(R13_STEMS)
                     and os.path.exists(f"{AUDITE}/events_r13.json"),
                     f"data R13 tidak ada (MG_UJI_R13={R13}, MG_UJI_R13_STEMS={R13_STEMS}, MG_UJI_AUDITE={AUDITE}) atau ffmpeg/numpy belum ada")
class NegatifR13(unittest.TestCase):
    """R13 punya cacat yang diketahui (E §1-§3): meteran HARUS mengukurnya di luar target."""

    @classmethod
    def setUpClass(cls):
        cls.d = SIMPAN or tempfile.mkdtemp()
        os.makedirs(cls.d, exist_ok=True)
        cls.ev = ekstrak_events_r13()
        json.dump(cls.ev, open(f"{cls.d}/events_r13.json", "w"), indent=1, ensure_ascii=False)
        json.dump(REF_ANGKA, open(f"{cls.d}/ref_angka_dgq7.json", "w"), indent=1)
        cls.r = jalankan_meter(["semua", "--video", R13, "--events", f"{cls.d}/events_r13.json", "--stems-dir", R13_STEMS,
                                "--ref-angka", f"{cls.d}/ref_angka_dgq7.json", "--json", f"{cls.d}/ukur_r13.json"],
                               f"{cls.d}/ukur_r13.log")
        print(cls.r.stdout[-6000:])
        cls.h = json.load(open(f"{cls.d}/ukur_r13.json"))["hasil"] if os.path.exists(f"{cls.d}/ukur_r13.json") else {}

    def test_events_valid_menurut_spec(self):
        self.assertEqual(tc.validasi_events(self.ev, SPEC), [])

    def test_keluar_1_tanpa_dalam_target(self):
        self.assertEqual(self.r.returncode, 1, self.r.stdout[-2000:])
        self.assertIn("UKUR AUDIO: di luar target", self.r.stdout)
        self.assertNotIn("UKUR AUDIO: dalam target", self.r.stdout)
        self.assertNotIn("LULUS", self.r.stdout)

    def test_g1_event_tanpa_sfx(self):
        self.assertFalse(self.h["G1"]["dalam_target"])
        self.assertGreater(len(self.h["G1"]["data"]["tanpa_sfx"]), 0)
        # 1:34-1:46: jump-zoom tanpa SFX harus tertangkap
        self.assertTrue(any(94.9 <= x["t"] <= 107.4 and x["kelas"] == "kamera.punch" for x in self.h["G1"]["data"]["tanpa_sfx"]))

    def test_g3_sfx_tenggelam(self):
        self.assertFalse(self.h["G3"]["dalam_target"])

    def test_g6_duck_global(self):
        self.assertFalse(self.h["G6"]["dalam_target"])

    def test_g7_sub_hilang(self):
        self.assertFalse(self.h["G7"]["dalam_target"])

    def test_g8_nyaris_mono(self):
        self.assertFalse(self.h["G8"]["dalam_target"])
        self.assertLess(self.h["G8"]["data"]["mix"], -16)

    def test_g2_puncak_terlambat(self):
        self.assertFalse(self.h["G2"]["dalam_target"])

    def test_g9_bed_terlalu_rendah(self):
        self.assertFalse(self.h["G9"]["dalam_target"])


# =====================================================================================================================
# Positif: kasus sintetis yang dirancang dalam target (events -> katalog -> cues -> mix -> MP4 -> meteran)
# =====================================================================================================================
SR = 48000; FPS = 24; DUR = 32.0


def _np():
    import numpy as np
    return np


def sintesis_sfx(d):
    """berkas SFX sintetis per kelas -> (DIR:kelas) untuk katalog_sfx.py."""
    np = _np(); import soundfile as sf, scipy.signal as ss
    rng = np.random.default_rng(7)
    def tulis(sub, nama, x):
        os.makedirs(f"{d}/{sub}", exist_ok=True)
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.7
        sf.write(f"{d}/{sub}/{nama}.wav", x.astype(np.float32), SR)
    def bp(x, lo, hi):
        return ss.sosfilt(ss.butter(4, [lo, hi], "band", fs=SR, output="sos"), x)
    t = lambda dur: np.arange(int(dur * SR)) / SR
    for i in range(3):  # hit: transien + body, puncak di awal
        tt = t(0.45); x = bp(rng.standard_normal(len(tt)), 400 + 150 * i, 3000) * np.exp(-tt / 0.05) \
            + 0.8 * np.sin(2 * np.pi * (110 - 10 * i) * tt) * np.exp(-tt / 0.08)
        tulis("hit", f"hit{i}", x)
    for i in range(4):  # tick: 40 ms di pita tengah
        tt = t(0.06); x = bp(rng.standard_normal(len(tt)), 900 + 200 * i, 2400) * np.exp(-tt / 0.012)
        tulis("tick", f"tick{i}", x)
    tt = t(0.2); tulis("pluck", "pluck0", np.sin(2 * np.pi * 660 * tt) * np.exp(-tt / 0.05) + 0.4 * np.sin(2 * np.pi * 1320 * tt) * np.exp(-tt / 0.03))
    for i, dur in enumerate((0.35, 0.5, 0.7)):  # whoosh: naik ke puncak di 60 % lalu turun
        tt = t(dur); env = np.where(tt < 0.6 * dur, (tt / (0.6 * dur)) ** 2, ((dur - tt) / (0.4 * dur)) ** 1.5)
        tulis("whoosh", f"whoosh{i}", bp(rng.standard_normal(len(tt)), 500, 5000) * env)
    for i, dur in enumerate((0.22, 0.26, 0.3)):
        tt = t(dur); env = np.where(tt < 0.5 * dur, tt / (0.5 * dur), (dur - tt) / (0.5 * dur)) ** 2
        tulis("whoosh_pendek", f"wp{i}", bp(rng.standard_normal(len(tt)), 400 + 100 * i, 4000) * env)
    for i in range(2):
        tt = t(0.7); env = np.sin(np.pi * tt / 0.7) ** 2
        tulis("swell", f"swell{i}", bp(rng.standard_normal(len(tt)), 300, 3000 + 1000 * i) * env)
    for i in range(3):
        tt = t(0.12); f0 = 900 + 120 * i
        tulis("pop", f"pop{i}", np.sin(2 * np.pi * (f0 * tt - 2000 * tt ** 2)) * np.exp(-tt / 0.025))
    return [f"{d}/hit:hit", f"{d}/tick:tick", f"{d}/pluck:pluck", f"{d}/whoosh:whoosh", f"{d}/whoosh_pendek:whoosh_pendek",
            f"{d}/swell:swell", f"{d}/pop:pop"]


EVENTS_POSITIF = [  # (frame, kelas, lapis, ekstra)
    (48, "transisi.cut", "transisi", {}), (96, "kamera.punch", "kamera", {"skala": [1.0, 1.15]}),
    (132, "teks.blok_muncul", "teks", {}), (192, "transisi.slide", "transisi", {"durasi_gerak": 0.4, "v_max_frame": 194}),
    (240, "teks.blok_muncul", "teks", {"kata_kunci": True}), (288, "kamera.punch", "kamera", {"skala": [1.0, 1.25]}),
    (348, "transisi.cut", "transisi", {}), (384, "transisi.flash", "transisi", {}),
    (420, "objek.muncul", "objek", {}), (456, "transisi.whip", "transisi", {"durasi_gerak": 0.3}),
    (492, "objek.muncul", "objek", {}), (528, "teks.blok_muncul", "teks", {}),
    (576, "kamera.punch", "kamera", {"skala": [1.0, 1.1]}), (624, "transisi.cut", "transisi", {}),
    (672, "kamera.push_halus", "kamera", {"durasi_gerak": 0.6, "v_max_frame": 679}), (720, "transisi.cut", "transisi", {}),
]


def sintesis_kasus(d):
    """-> (video.mp4, stems_dir, events.json, ref_angka.json, cues.json). Mixer mini mengikuti cues.json apa adanya."""
    np = _np(); import soundfile as sf, scipy.signal as ss
    rng = np.random.default_rng(11); n = int(DUR * SR); tt = np.arange(n) / SR
    # --- events
    evs = [dict(ev(f"p{i:02d}", f, k, l, fps=FPS), **x) for i, (f, k, l, x) in enumerate(EVENTS_POSITIF)]
    evdoc = {"fps": FPS, "durasi": DUR, "sumber_ekspor": "sintetis test_audio_v3.py",
             "segmen": [{"t0": 0.0, "t1": 16.0, "jenis": "talking_head"}, {"t0": 16.0, "t1": DUR, "jenis": "motion_graphic"}],
             "struktur": {"babak_batas": [16.0], "engsel": [12.0], "sumber": "rancangan kasus sintetis"}, "events": evs}
    json.dump(evdoc, open(f"{d}/events.json", "w"), indent=1)
    # --- katalog + cues lewat CLI sungguhan
    src = sintesis_sfx(f"{d}/sfx")
    r = subprocess.run([sys.executable, KATALOG, "--keluar", f"{d}/sfx_katalog.json"] + src, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    r = subprocess.run([sys.executable, TURUNKAN, "--events", f"{d}/events.json", "--katalog", f"{d}/sfx_katalog.json",
                        "--keluar", f"{d}/cues.json"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    kat = json.load(open(f"{d}/sfx_katalog.json"))["berkas"]; cues = json.load(open(f"{d}/cues.json"))["cues"]
    bp = lambda x, lo, hi: ss.sosfilt(ss.butter(4, [lo, hi], "band", fs=SR, output="sos"), x)
    # --- VO mono: frasa 2,2 dtk (kata 0,35 dtk, sela 0,08) lalu jeda 0,8 dtk; montase tanpa VO 6,0-12,5 dtk (build ke engsel)
    vo = np.zeros(n); t0 = 0.3
    while t0 < DUR - 1:
        t1 = min(t0 + 2.2, DUR - 0.5); w = t0
        if t1 > 6.0 and t0 < 12.5:
            t0 = 12.5; continue
        while w + 0.35 < t1:
            i, j = int(w * SR), int((w + 0.35) * SR); k_ = np.arange(j - i) / SR
            vo[i:j] += bp(rng.standard_normal(j - i), 150, 3800) * np.sin(np.pi * k_ / 0.35) ** 0.6 * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * k_) ** 2)
            w += 0.43
        t0 = t1 + 0.8
    vo *= 10 ** (-18 / 20) / (np.sqrt(np.mean(vo[np.abs(vo) > 1e-4] ** 2)) + 1e-9)
    # --- musik stereo 120 BPM: kick + bass mono, pad lebar; akor A sebelum 16 dtk, akor B sesudahnya; build ke engsel 12 dtk
    kick = np.zeros(n)
    for b in np.arange(0, DUR, 0.5):
        i = int(b * SR); k_ = np.arange(int(0.25 * SR)) / SR; seg = np.sin(2 * np.pi * (45 + 40 * np.exp(-k_ / 0.03)) * k_) * np.exp(-k_ / 0.09)
        kick[i:i + len(seg)] += seg[:n - i]
    bass = 0.25 * np.sin(2 * np.pi * 41.2 * tt) + 0.3 * np.sin(2 * np.pi * 82.4 * tt)
    akorA, akorB = (261.6, 329.6, 392.0), (370.0, 466.2, 554.4)
    pad = np.zeros((n, 2))
    for ch in range(2):
        for fA, fB in zip(akorA, akorB):
            ph = rng.uniform(0, 2 * np.pi)
            f = np.where(tt < 16.0, fA, fB) * (1 + 0.003 * (ch - 0.5))
            pad[:, ch] += np.sin(2 * np.pi * np.cumsum(f) / SR + ph)
        pad[:, ch] += 0.6 * bp(rng.standard_normal(n), 3000, 8000)
    level = np.ones(n); bld = (tt >= 6.0) & (tt < 12.0); level[bld] = 10 ** ((-12 + 12 * (tt[bld] - 6.0) / 6.0) / 20)
    level[tt < 6.0] = 10 ** (-12 / 20)
    # resolusi sesudah engsel (busur ref: puncak di engsel lalu mereda), supaya G10 versi I8 punya bentuk busur yang sah
    res = tt >= 12.0; level[res] = 10 ** ((-8 * (tt[res] - 12.0) / (DUR - 12.0)) / 20)
    mus = np.stack([kick * 0.9 + bass] * 2, 1) * 0.55 + pad * 0.10
    mus *= level[:, None]
    # duck per kata: -9 dB saat VO aktif, attack 20 ms, release 150 ms
    e = np.sqrt(np.convolve(vo ** 2, np.ones(960) / 960, "same")); akt = (20 * np.log10(e + 1e-9) > 20 * np.log10(np.sqrt(np.mean(vo ** 2))) - 12).astype(float)
    g = np.zeros(n); v = 0.0; a_, r_ = np.exp(-1 / (SR * 0.02)), np.exp(-1 / (SR * 0.15))
    for i in range(0, n, 48):
        c = a_ if akt[i] > v else r_; c = c ** 48; v = c * v + (1 - c) * akt[i]; g[i:i + 48] = v
    mus *= (10 ** (-9 * g / 20))[:, None]
    mus *= 10 ** (-17 / 20) / (np.sqrt(np.mean(mus ** 2)) + 1e-9)
    # --- SFX mengikuti cues.json: t_mulai, mulai_dalam_berkas, pitch (varispeed), level target vs VO di pita 300-2500 Hz
    sfx = np.zeros((n, 2)); vb = bp(vo, 300, 2500); mb = bp(mus.mean(1), 300, 2500)
    vref = 10 * np.log10(np.mean(vb[np.abs(vo) > 1e-4] ** 2) + 1e-14)
    for ci, c in enumerate(cues):
        x, s = sf.read(kat[c["berkas"]]["path"], dtype="float64")
        x = ss.resample(x, int(round(len(x) / c["pitch"])))
        x = x[int(c.get("mulai_dalam_berkas", 0) * SR):][:int(c["durasi"] * SR)]
        fo = min(len(x), int(0.01 * SR)); x[-fo:] *= np.linspace(1, 0, fo)
        tp = c["t_mulai"] - c.get("mulai_dalam_berkas", 0) + c["puncak_ms"] / 1000 / c["pitch"]
        i = int(max(0, tp - 0.08) * SR); j = int((tp + 0.08) * SR)
        vl = 10 * np.log10(np.mean(vb[i:j] ** 2) + 1e-14); vl = max(vl, vref)
        ml = 10 * np.log10(np.mean(mb[i:j] ** 2) + 1e-14)
        tgt = max(vl + c["level_target_db_vs_vo"], ml - 2.0)  # mixer: level kelas vs VO, dan tidak di bawah BGM - 3 dB
        pk = int(c["puncak_ms"] / 1000 / c["pitch"] * SR); xb = bp(x, 300, 2500)
        w8 = int(0.08 * SR)  # energi dibagi jendela penuh 160 ms (sama dengan meteran), bukan panjang berkas
        sl = 10 * np.log10(np.sum(xb[max(0, pk - w8):pk + w8] ** 2) / (2 * w8) + 1e-14)
        x *= 10 ** ((tgt - sl) / 20)
        i0 = int(c["t_mulai"] * SR); x = x[:n - i0]
        pan = 0.25 if ci % 2 else 0.75
        x = x / ((math.sqrt(1 - pan) + math.sqrt(pan)) / 2)  # kompensasi pan: level mono tetap sesuai target
        sfx[i0:i0 + len(x), 0] += x * math.sqrt(1 - pan); sfx[i0:i0 + len(x), 1] += x * math.sqrt(pan)
    st = f"{d}/stems"; os.makedirs(st, exist_ok=True)
    sf.write(f"{st}/stem_vo.wav", np.stack([vo, vo], 1).astype(np.float32), SR)
    sf.write(f"{st}/stem_music.wav", mus.astype(np.float32), SR)
    sf.write(f"{st}/stem_sfx.wav", sfx.astype(np.float32), SR)
    mix = np.stack([vo, vo], 1) + mus + sfx; mix *= 0.5 / np.max(np.abs(mix))
    sf.write(f"{d}/mix.wav", mix.astype(np.float32), SR)
    # --- video abu 160x90: tiap event mengubah gambar (cut: terang/gelap; kamera/gerak: pola geser; teks/objek: blok baru)
    H, W = 90, 160; nf = int(DUR * FPS); yy, xx = np.mgrid[0:H, 0:W]
    ubah = {e["frame"]: e for e in evs}; terang, geser, blok = 60, 0, []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", f"{d}/mix.wav", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "256k",
                          "-shortest", f"{d}/video.mp4"], stdin=subprocess.PIPE)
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
    # angka referensi kasus sintetis = angka yang dirancang (bukan dari meteran): diukur dari stem sebelum encode
    json.dump(REF_ANGKA, open(f"{d}/ref_angka.json", "w"))
    return f"{d}/video.mp4", st, f"{d}/events.json", f"{d}/ref_angka.json", f"{d}/cues.json"


@unittest.skipUnless(ada_alat(), "numpy/scipy/soundfile/ffmpeg belum terpasang")
class PositifSintetis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = os.path.join(SIMPAN, "sintetis") if SIMPAN else tempfile.mkdtemp()
        os.makedirs(cls.d, exist_ok=True)
        cls.video, cls.st, cls.ev, cls.ref, cls.cues = sintesis_kasus(cls.d)
        cls.r = jalankan_meter(["semua", "--video", cls.video, "--events", cls.ev, "--stems-dir", cls.st,
                                "--ref-angka", cls.ref, "--json", f"{cls.d}/ukur.json"], f"{cls.d}/ukur_sintetis.log")
        print(cls.r.stdout[-6000:])

    def test_semua_dalam_target(self):
        self.assertEqual(self.r.returncode, 0, self.r.stdout[-4000:])
        self.assertIn("UKUR AUDIO: dalam target (G1, G2, G3, G4, G5, G6, G7, G8, G9, G10)", self.r.stdout)

    def test_cues_lolos_periksa(self):
        r = subprocess.run([sys.executable, TURUNKAN, "--periksa", self.cues, "--events", self.ev,
                            "--katalog", f"{self.d}/sfx_katalog.json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_sfx_dihapus_g1_di_luar_target(self):
        """kontrol: kasus yang sama tanpa stem SFX -> G1 harus di luar target (meteran tidak selalu 'dalam target')."""
        np = _np(); import soundfile as sf
        d2 = f"{self.d}/tanpa_sfx"; os.makedirs(d2, exist_ok=True)
        for k in ("vo", "music"):
            shutil.copy(f"{self.st}/stem_{k}.wav", f"{d2}/stem_{k}.wav")
        x, _ = sf.read(f"{self.st}/stem_sfx.wav"); sf.write(f"{d2}/stem_sfx.wav", np.zeros_like(x, dtype=np.float32), SR)
        r = jalankan_meter(["g1", "--video", self.video, "--events", self.ev, "--stems-dir", d2, "--korelasi-min", "0.5"])
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("UKUR: di luar target", r.stdout)


if __name__ == "__main__":
    unittest.main()
