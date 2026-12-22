#!/usr/bin/env python3
"""Temuan auditor putaran 2 (bundle-impl A2 + B2, AUDIT-20261210-042219): reproduksi + regresi.

  A2-F001 / B2-F001  serah_gate menerima keluhan tanpa strip.jpg, atau strip basi (render lain). Strip wajib ada, JPEG,
                     lebih baru dari render, dan terikat md5 render lewat strip.json (ditulis g12_regresi_keluhan.py).
  A2-F002            korelasi stem<->MP4 NaN (stem/audio sunyi) tidak boleh lolos; G4 tidak boleh "dalam target" bila
                     non-vokal sunyi (p70 = 0 membuat cut sunyi "menonjol").
  A2-F003            g3 dengan stem demucs + --stem-musik: Butuh (exit 2) yang jelas, bukan KeyError.
  A2-F004            g12: keluhan di luar durasi render = tidak terukur / di luar target (exit 1), bukan IndexError.
  A2-F005 / B2-F002  dokumen aktif tidak lagi mewajibkan mix_check.py / audio_phone.py --gate / uji speaker HP; SKILL.md
                     dan delivery-gate.md sesuai keluaran serah_gate (SERAH: DITERIMA / DITOLAK).
  A2-F006 / B2-F003  pustaka tanpa rujukan ke .bukti/ (tidak ikut git); indeks.py cek menolaknya.
  B2-F004            alat/ekspor/_sampel_kamera.js meneruskan tinggi comp (drift 9:16 sama dengan adaptor).
  B2-F005            doctor.sh --pc memeriksa cv2 + pyloudnorm + node >= 22; tl_dump.js/events_export.js menyebut versi node
                     bila puppeteer-core tidak bisa dimuat karena node terlalu tua.
  (B2-F006 ke_otio pratinjau 9:16 ada di test_ekspor.py: butuh opentimelineio.)

Jalankan (PC): ~/work/mg-venv/bin/python scripts/tests/test_temuan_r2.py -v
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path

SINI = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(SINI, "..", ".."))          # claude/motion-graphic
ROOT = os.path.normpath(os.path.join(AKAR, "..", ".."))          # repo
G = os.path.join(AKAR, "scripts", "gerbang")
PY = sys.executable
sys.path.insert(0, SINI)
sys.path.insert(0, G)
import test_indera_v3 as iv3  # noqa: E402

METER = os.path.join(G, "g01_g10_audio.py")
G12 = os.path.join(G, "g12_regresi_keluhan.py")
SERAH = os.path.join(G, "serah_gate.py")
SR, FPS = 48000, 24


def jalan(*arg, env=None, cwd=None):
    return subprocess.run([PY, *arg], capture_output=True, text=True, env=env, cwd=cwd)


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def ada_modul(*m):
    try:
        for x in m:
            __import__(x)
        return True
    except ImportError:
        return False


ADA_AUDIO = ada_modul("numpy", "scipy", "soundfile") and bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
ADA_MEDIA = ada_modul("numpy", "cv2") and bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
ADA_NODE = shutil.which("node") is not None
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 64 + b"\xff\xd9"


# =====================================================================================================================
# A2-F001 / B2-F001 serah_gate: strip keluhan wajib ada, segar, dan terikat md5 render
# =====================================================================================================================
class SerahGateStripKeluhan(unittest.TestCase):
    def proyek(self, d):
        mp4, mp = iv3.bukti_sintetis(d)
        h = json.load(open(mp))["render"]["md5"]
        vd = os.path.join(d, "qc", "keluhan", "K01_0001.00s")
        return mp4, mp, h, vd

    def tulis_strip(self, vd, h, isi=JPEG, frame=24):
        sp = os.path.join(vd, "strip.jpg")
        if isi is not JPEG:
            open(sp, "wb").write(isi)
        else:
            from PIL import Image
            Image.new("RGB", (64, 64)).save(sp)
        json.dump({"render_md5": h, "strip_md5": md5(sp), "frame": frame, "t0": 0.0, "t1": 2.0, "fps": 24},
                  open(os.path.join(vd, "strip.json"), "w"))
        return sp

    def serah(self, mp4, mp):
        r = jalan(SERAH, mp4, "--manifest", mp)
        self.assertNotIn("Traceback", r.stdout + r.stderr)
        return r

    def test_strip_hilang_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h, vd = self.proyek(d)
            for n in ("strip.jpg", "strip.json"):
                if os.path.exists(os.path.join(vd, n)):
                    os.remove(os.path.join(vd, n))
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("SERAH: DITOLAK", r.stdout)
            self.assertIn("strip.jpg", r.stdout)

    def test_strip_lebih_tua_dari_render_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h, vd = self.proyek(d)
            sp = self.tulis_strip(vd, h)
            t = os.path.getmtime(mp4) - 120
            os.utime(sp, (t, t))
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("strip.jpg", r.stdout); self.assertIn("lebih tua dari render", r.stdout)

    def test_strip_dari_render_lain_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h, vd = self.proyek(d)
            self.tulis_strip(vd, "0" * 32)
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("strip", r.stdout); self.assertIn("bukan md5 render ini", r.stdout)

    def test_strip_diganti_tanpa_g12_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h, vd = self.proyek(d)
            sp = self.tulis_strip(vd, h)
            open(sp, "wb").write(JPEG + b"lain")                 # strip ditimpa, strip.json tidak cocok lagi
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("strip_md5", r.stdout)

    def test_strip_bukan_jpeg_atau_nol_frame_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h, vd = self.proyek(d)
            self.tulis_strip(vd, h, isi=b"bukan jpg")
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("bukan JPEG", r.stdout)
            self.tulis_strip(vd, h, frame=0)
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("0 frame", r.stdout)

    def test_kontrol_strip_segar_terikat_diterima(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h, vd = self.proyek(d)
            self.tulis_strip(vd, h)
            r = self.serah(mp4, mp)
            self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("SERAH: DITERIMA", r.stdout)


@unittest.skipUnless(ADA_MEDIA, "butuh ffmpeg + numpy + cv2")
class G12StripTerikat(unittest.TestCase):
    def test_g12_menulis_strip_json_terikat_render(self):
        with tempfile.TemporaryDirectory() as d:
            mp4 = os.path.join(d, "r.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=24:duration=3",
                            "-pix_fmt", "yuv420p", mp4], check=True)
            kel = os.path.join(d, "keluhan.json")
            json.dump({"versi": 1, "keluhan": [{"id": "K01", "t": 1.5, "teks": "flash", "rentang_dtk": 0.25}]}, open(kel, "w"))
            r = jalan(G12, mp4, "--keluhan", kel, "--keluar", os.path.join(d, "qc", "keluhan"))
            self.assertEqual(r.returncode, 1, r.stdout)
            vd = os.path.join(d, "qc", "keluhan", "K01_0001.50s")
            j = json.load(open(os.path.join(vd, "strip.json")))
            self.assertEqual(j["render_md5"], md5(mp4))
            self.assertEqual(j["strip_md5"], md5(os.path.join(vd, "strip.jpg")))
            self.assertGreater(j["frame"], 0)


# =====================================================================================================================
# A2-F004 g12: keluhan di luar durasi render
# =====================================================================================================================
@unittest.skipUnless(ADA_MEDIA, "butuh ffmpeg + numpy + cv2")
class G12DiLuarDurasi(unittest.TestCase):
    def test_keluhan_setelah_akhir_render_tidak_terukur_tanpa_crash(self):
        with tempfile.TemporaryDirectory() as d:
            mp4 = os.path.join(d, "r.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=24:duration=3",
                            "-pix_fmt", "yuv420p", mp4], check=True)
            kel = os.path.join(d, "keluhan.json")
            json.dump({"versi": 1, "keluhan": [{"id": "K01", "t": 10.0, "teks": "flash di akhir", "rentang_dtk": 0.5},
                                              {"id": "K02", "t": 3.4, "teks": "tepat setelah akhir", "rentang_dtk": 0.25},
                                              {"id": "K03", "t": 1.0, "teks": "di dalam"}]}, open(kel, "w"))
            j = os.path.join(d, "g12.json")
            r = jalan(G12, mp4, "--keluhan", kel, "--keluar", os.path.join(d, "qc", "keluhan"), "--json", j)
            self.assertNotIn("Traceback", r.stdout + r.stderr)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("UKUR g12_regresi_keluhan: DI LUAR TARGET", r.stdout)
            self.assertRegex(r.stdout, r"K01 @ 0:10\.00 .*DI LUAR DURASI")
            self.assertRegex(r.stdout, r"K02 @ 0:03\.40 .*DI LUAR DURASI")
            hasil = {x["id"]: x for x in json.load(open(j))["keluhan"]}
            self.assertEqual(hasil["K01"]["status"], "di_luar_durasi")
            self.assertEqual(hasil["K03"]["status"], "kosong")
            self.assertFalse(os.path.exists(os.path.join(d, "qc", "keluhan", "K01_0010.00s", "strip.jpg")))

    def test_tulis_lembar_tanpa_gambar_galat_jelas(self):
        import _indera_umum
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                _indera_umum.tulis_lembar([], [], os.path.join(d, "x.jpg"))


# =====================================================================================================================
# A2-F002 korelasi NaN + G4 non-vokal sunyi; A2-F003 g3 demucs + --stem-musik
# =====================================================================================================================
def tulis_kasus(d, vo, mus, sfx, mix, cut_t, dur):
    import numpy as np, soundfile as sf
    import test_audio_v3 as v3, test_audio_v3b as v3b
    os.makedirs(f"{d}/stems", exist_ok=True)
    st = lambda x: np.stack([x, x], 1).astype(np.float32)
    sf.write(f"{d}/stems/stem_vo.wav", st(vo), SR); sf.write(f"{d}/stems/stem_music.wav", st(mus), SR)
    sf.write(f"{d}/stems/stem_sfx.wav", st(sfx), SR); sf.write(f"{d}/mix.wav", st(mix), SR)
    v3b.video_hitam(f"{d}/video.mp4", f"{d}/mix.wav", dur)
    evs = [v3.ev(f"c{i:02d}", int(round(t * FPS)), "transisi.cut", "transisi", fps=FPS) for i, t in enumerate(cut_t)]
    json.dump({"fps": FPS, "durasi": dur, "segmen": [{"t0": 0.0, "t1": dur, "jenis": "motion_graphic"}], "events": evs},
              open(f"{d}/events.json", "w"), indent=1)


def suara(n, seed):
    """sinyal mirip ucapan: derau pita 200-3000 Hz bermodulasi suku kata 4 Hz."""
    import numpy as np, scipy.signal as ss
    rng = np.random.default_rng(seed); t = np.arange(n) / SR
    x = ss.sosfilt(ss.butter(4, [200, 3000], "band", fs=SR, output="sos"), rng.standard_normal(n))
    return 0.2 * x * (0.5 + 0.5 * np.sin(2 * np.pi * 4 * t)) ** 2


@unittest.skipUnless(ADA_AUDIO, "numpy/scipy/soundfile/ffmpeg belum terpasang")
class MeteranAudioR2(unittest.TestCase):
    DUR = 30.0

    def test_korelasi_nan_stem_sunyi_tidak_lolos(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as d:
            n = int(self.DUR * SR); z = np.zeros(n); mix = suara(n, 1)
            tulis_kasus(d, z, z, z, mix, [2.125 + 2.0 * i for i in range(13)], self.DUR)
            for g in ("g4", "g5"):
                r = jalan(METER, g, "--video", f"{d}/video.mp4", "--events", f"{d}/events.json", "--stems-dir", f"{d}/stems")
                self.assertNotIn("Traceback", r.stdout + r.stderr)
                self.assertEqual(r.returncode, 2, g + "\n" + r.stdout)
                self.assertIn("ikatan stem<->MP4 tidak terukur", r.stdout)
                self.assertNotIn("dalam target", r.stdout)

    def test_g4_non_vokal_sunyi_tidak_menonjol(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as d:
            n = int(self.DUR * SR); z = np.zeros(n); vo = suara(n, 2)
            tulis_kasus(d, vo, z, z, vo, [2.125 + 2.0 * i for i in range(13)], self.DUR)
            r = jalan(METER, "g4", "--video", f"{d}/video.mp4", "--events", f"{d}/events.json", "--stems-dir", f"{d}/stems",
                      "--json", f"{d}/g4.json")
            self.assertNotIn("Traceback", r.stdout + r.stderr)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("UKUR: di luar target", r.stdout)
            self.assertIn("0/13", r.stdout)

    def test_g3_demucs_dan_stem_musik_butuh_stem_sfx(self):
        import numpy as np, soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            n = int(self.DUR * SR); vo = suara(n, 3); rng = np.random.default_rng(4)
            mus = 0.05 * rng.standard_normal(n)
            tulis_kasus(d, vo, mus, np.zeros(n), vo + mus, [2.125 + 2.0 * i for i in range(13)], self.DUR)
            dm = f"{d}/demucs"; os.makedirs(dm)
            st = lambda x: np.stack([x, x], 1).astype(np.float32)
            sf.write(f"{dm}/vocals.wav", st(vo), SR)
            for k in ("drums", "bass"):
                sf.write(f"{dm}/{k}.wav", st(np.zeros(n)), SR)
            sf.write(f"{dm}/other.wav", st(mus), SR)
            r = jalan(METER, "g3", "--video", f"{d}/video.mp4", "--events", f"{d}/events.json", "--stems-dir", dm,
                      "--stem-musik", f"{d}/stems/stem_music.wav", "--korelasi-min", "-1")
            self.assertNotIn("Traceback", r.stdout + r.stderr)
            self.assertNotIn("KeyError", r.stdout + r.stderr)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("stem SFX terpisah", r.stdout)


# =====================================================================================================================
# A2-F005 / B2-F002 dokumen aktif konsisten
# =====================================================================================================================
def dok_aktif():
    mg = Path(AKAR)
    fs = [mg / "SKILL.md"] + sorted((mg / "references").rglob("*.md")) + sorted((mg / "templates").rglob("*.md")) + \
        sorted((mg / "guide").rglob("*.md")) + [p for p in sorted((mg / "cookbook").rglob("*.md")) if "_vault" not in p.parts]
    return [p for p in fs if p.name != "audio-editor.md"]  # audio-editor.md §5 = daftar alat deprecated (sengaja menyebutnya)


class DokumenAktifR2(unittest.TestCase):
    def test_tidak_ada_kewajiban_mix_check_audio_phone_speaker_hp(self):
        temuan = []
        pola = re.compile(r"mix_check|audio_phone|(?:uji|lulus|lolos|diuji)\s+(?:di\s+)?speaker HP")
        for p in dok_aktif():
            for i, baris in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                if pola.search(baris):
                    temuan.append(f"{p.relative_to(AKAR)}:{i}: {pola.search(baris).group(0)}")
        self.assertEqual(temuan, [])

    def test_meteran_audio_dirujuk_g01_g10(self):
        for rel in ("references/kontrak-wajib.md", "references/audio-workflow.md"):
            self.assertIn("scripts/gerbang/g01_g10_audio.py", Path(AKAR, rel).read_text(encoding="utf-8"), rel)

    def test_skill_dan_delivery_gate_sesuai_keluaran_serah_gate(self):
        sg = Path(SERAH).read_text(encoding="utf-8")
        self.assertIn("SERAH: DITERIMA", sg); self.assertNotIn('"LULUS', sg); self.assertNotIn("PASANG DULU", sg)
        for rel in ("SKILL.md", "references/delivery-gate.md"):
            t = Path(AKAR, rel).read_text(encoding="utf-8")
            kal = [k for k in re.split(r"(?<=[.;])\s", t) if "serah_gate" in k or "Kata \"LULUS\"" in k]
            for k in kal:
                self.assertNotIn("LULUS", k, f"{rel}: {k[:160]}")
                self.assertNotRegex(k, r"serah_gate[^.]*PASANG DULU", f"{rel}: {k[:160]}")
            self.assertIn("SERAH: DITERIMA", t, rel)

    def test_tahap_mix_tanpa_uji_speaker_hp_dan_hp_visual(self):
        t = Path(AKAR, "templates/TAHAP.md").read_text(encoding="utf-8")
        self.assertNotIn("speaker HP", t)
        self.assertIn("keterbacaan_hp.py", t)


# =====================================================================================================================
# A2-F006 / B2-F003 pustaka tanpa rujukan .bukti/
# =====================================================================================================================
class PustakaTanpaBukti(unittest.TestCase):
    def test_preset_dan_index_tanpa_rujukan_bukti(self):
        berkas = sorted(Path(AKAR, "pustaka", "preset").glob("*.json")) + [Path(AKAR, "pustaka", "INDEX.json")]
        kena = [str(p.relative_to(AKAR)) for p in berkas if ".bukti/" in p.read_text(encoding="utf-8")]
        self.assertEqual(kena, [])

    def test_log_demo_dan_r2h_ada_di_repo(self):
        hilang = []
        for p in sorted(Path(AKAR, "pustaka", "preset").glob("*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            for k, v in (("demo.log", (d.get("demo") or {}).get("log")), ("r2h_lint.log", (d.get("r2h_lint") or {}).get("log"))):
                if v and not Path(AKAR, v).is_file():
                    hilang.append(f"{p.stem}: {k} {v}")
        self.assertEqual(hilang, [])

    @unittest.skipUnless(ada_modul("jsonschema"), "PASANG DULU: jsonschema")
    def test_indeks_cek_menolak_rujukan_bukti_dan_log_hilang(self):
        import copy
        import jsonschema
        sys.path.insert(0, os.path.join(AKAR, "pustaka"))
        import indeks
        K, kam = indeks.Kelas(), json.load(open(os.path.join(AKAR, "spec", "kamera-preset.json")))
        ev = jsonschema.Draft202012Validator(json.load(open(os.path.join(AKAR, "spec", "schema", "events.schema.json"))))
        pre = {d["id"]: d for _, d in indeks.semua_preset()}
        cek = lambda d: indeks.cek_preset(d, K, kam, jsonschema, ev)
        dasar = pre["kamera-th-push-halus"]
        self.assertEqual(cek(dasar), [])
        d = copy.deepcopy(dasar); d["demo"]["log"] = ".bukti/I5/demo-kamera-th-push-halus.log"
        self.assertTrue(any(".bukti/" in e for e in cek(d)), cek(d))
        d = copy.deepcopy(dasar); d["demo"]["log"] = "pustaka/bukti/demo/tidak-ada.log"
        self.assertTrue(any("demo.log tidak ada" in e for e in cek(d)), cek(d))
        r2 = next(x for x in pre.values() if x.get("r2h_lint"))
        d = copy.deepcopy(r2); d["r2h_lint"]["log"] = ".bukti/I5/r2h-lint/X.json"
        self.assertTrue(any(".bukti/" in e for e in cek(d)), cek(d))
        d = copy.deepcopy(r2); d["r2h_lint"]["log"] = "pustaka/bukti/r2h-lint/tidak-ada.json"
        self.assertTrue(any("r2h_lint.log tidak ada" in e for e in cek(d)), cek(d))
        if r2.get("diff"):
            d = copy.deepcopy(r2); d["diff"]["log"] = ".bukti/I5/x.summary.json"
            self.assertTrue(any(".bukti/" in e for e in cek(d)), cek(d))


# =====================================================================================================================
# B2-F004 _sampel_kamera.js meneruskan tinggi
# =====================================================================================================================
@unittest.skipUnless(ADA_NODE, "node tidak ada")
class SampelKameraTinggi(unittest.TestCase):
    def test_drift_9_16_sama_dengan_kamera_inti_bertinggi(self):
        with tempfile.TemporaryDirectory() as d:
            for W, H in ((1080, 1920), (1920, 1080), (1080, 1350)):
                a = os.path.join(d, f"a{W}x{H}.json")
                json.dump({"lebar": W, "tinggi": H, "fps": 24, "durasi": 20, "kamera": {"drift": {"amp": 10, "seed": 1}}},
                          open(a, "w"))
                r = subprocess.run(["node", os.path.join(AKAR, "alat", "ekspor", "_sampel_kamera.js"), a],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                C = [f["C"] for f in json.loads(r.stdout)["frame"]]
                js = f"""
const path=require('path'),K=require(path.join(process.cwd(),'adaptor/inti/kamera_inti.js'));
const S=JSON.parse(require('fs').readFileSync('spec/kamera-preset.json')),Ku=JSON.parse(require('fs').readFileSync('spec/kurva.json'));
const j=K.buatJalur(S,Ku,{{}},{{lebar:{W},tinggi:{H},drift:{{amp:10,seed:1}}}});const out=[];
for(let f=0;f<=480;f++){{out.push(K.kamera(j.keadaan(f/24),{W},{H},j).C);}}console.log(JSON.stringify(out));"""
                ref = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd=AKAR, check=True).stdout)
                selisih = max(abs(a_ - b_) for c, rr in zip(C, ref) for a_, b_ in zip(c, rr))
                self.assertLess(selisih, 1e-6, (W, H, selisih))


# =====================================================================================================================
# B2-F005 doctor.sh --pc: cv2, pyloudnorm, node >= 22; pesan versi node di tl_dump.js / events_export.js
# =====================================================================================================================
class DoctorDanNode(unittest.TestCase):
    def test_doctor_pc_memeriksa_cv2_pyloudnorm_dan_node(self):
        d = Path(ROOT, "tools", "doctor.sh").read_text(encoding="utf-8")
        pasangan = re.search(r"for pair in ([^;]+); do", d).group(1).split()
        for p in ("cv2:opencv-python-headless", "pyloudnorm:pyloudnorm"):
            self.assertIn(p, pasangan)
        pip = re.search(r"venv server tidak ada.*?pip install ([^'\"]+)", d).group(1)
        for p in ("opencv-python-headless", "pyloudnorm"):
            self.assertIn(p, pip)
        self.assertRegex(d, r"node[^\n]*22")

    @unittest.skipUnless(ADA_NODE, "node tidak ada")
    def test_puppeteer_butuh_node_baru_pesan_menyebut_versi(self):
        with tempfile.TemporaryDirectory() as d:
            m = os.path.join(d, "puppeteer-core"); os.makedirs(m)
            json.dump({"name": "puppeteer-core", "version": "99.0.0", "main": "index.js", "engines": {"node": ">=99.1.0"}},
                      open(os.path.join(m, "package.json"), "w"))
            open(os.path.join(m, "index.js"), "w").write("throw new SyntaxError('Unexpected token (modul untuk node baru)');\n")
            html = os.path.join(d, "x.html"); open(html, "w").write("<html></html>")
            env = dict(os.environ, PUPPETEER_MODULE=m)
            for js, arg in (("adaptor/hyperframes/lint/tl_dump.js", [html]), ("adaptor/hyperframes/events_export.js", [html, "--fps", "24"])):
                r = subprocess.run(["node", os.path.join(AKAR, js), *arg], capture_output=True, text=True, env=env)
                self.assertEqual(r.returncode, 2, js + r.stderr)
                self.assertIn("PASANG DULU: node >=99.1.0", r.stderr, js)
                self.assertIn(f"node {subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip()}", r.stderr, js)

    def test_node_lama_nyata_bila_ada(self):
        lama = os.environ.get("MG_UJI_NODE_LAMA") or "/usr/bin/node"
        pp = os.environ.get("MG_UJI_PUPPETEER")
        if not (os.path.exists(lama) and pp and os.path.isdir(pp)):
            self.skipTest("MG_UJI_NODE_LAMA (node < 22) atau MG_UJI_PUPPETEER tidak ada")
        v = subprocess.run([lama, "--version"], capture_output=True, text=True).stdout.strip()
        if int(v.lstrip("v").split(".")[0]) >= 22:
            self.skipTest(f"{lama} = {v}, bukan node lama")
        with tempfile.TemporaryDirectory() as d:
            html = os.path.join(d, "x.html"); open(html, "w").write("<html></html>")
            r = subprocess.run([lama, os.path.join(AKAR, "adaptor/hyperframes/lint/tl_dump.js"), html], capture_output=True,
                               text=True, env=dict(os.environ, PUPPETEER_MODULE=pp))
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(f"node {v}", r.stderr)
            self.assertNotIn("PASANG DULU: puppeteer-core (atau set", r.stderr)


if __name__ == "__main__":
    unittest.main()
