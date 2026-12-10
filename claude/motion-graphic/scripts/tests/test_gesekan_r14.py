#!/usr/bin/env python3
"""Tes negatif gesekan R14 (LAPORAN-R14.md §6): tiap kelas di bawah gagal pada kode sebelum perbaikan dan lulus sesudahnya.

  #5  EventsWaktuKomposisi   events_export.js: waktu tween = waktu lokal timeline root terdaftar, bukan globalTimeline
  #6  EventsWaktuKomposisi   tween durasi 0 (tl.set) bukan event; tween di timeline bersarang terdaftar tidak ganda
  #4  EventsCliChrome        CLI tidak menunggu networkidle0: media yang terus dimuat tidak membuat ekspor habis waktu
  #7  DurasiCuePuncak        turunkan_cue: durasi cue mencakup puncak + ekor; --periksa menolak cue yang memotong puncak
  #7  MixerBatasGain         mix_cues: gain hitungan dibatasi +-24 dB dengan PERINGATAN per cue
  #8  MixerBerkasBass        katalog + mixer memperingatkan isi tengah < -12 dB (hit/whoosh); pita lebar tidak meledak
  #3  PasangBacaSaja         pasang.sh tidak menulis repo skill; bundel basi ditolak; --bundel eksplisit
  #10 EarshotAmbang          earshot_aman: ambang disk = kebutuhan panggilan, bukan 10 GB tetap
  #16 JejakGerbangLama       templat/pabrik/peta migrasi skill tidak mewajibkan audio_phone.py / mix_check.py / KONTRAK-WAJIB

Env (tes di-skip dengan alasan bila tidak ada): node (EventsWaktuKomposisi), MG_UJI_PUPPETEER + Chrome + gsap.min.js lokal
(EventsCliChrome; gsap dari MG_UJI_GSAP atau cache npx hyperframes@<adaptor/hyperframes/VERSI>), numpy/scipy/soundfile/pyloudnorm/jsonschema/ffmpeg
(Mixer*). Jalankan: python3 scripts/tests/test_gesekan_r14.py -v
"""
import glob, http.server, importlib, io, json, os, re, shutil, socketserver, stat, struct, subprocess, sys, tempfile, threading
import time, unittest, wave
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

SINI = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.normpath(os.path.join(SINI, "..", ".."))
sys.path.insert(0, os.path.join(AKAR, "scripts", "audio"))
import turunkan_cue as tc  # noqa: E402

EXPORT = os.path.join(AKAR, "adaptor", "hyperframes", "events_export.js")
PY = sys.executable
ADA_NODE = shutil.which("node") is not None


def ada_alat_audio():
    try:
        import numpy, scipy, soundfile, pyloudnorm, jsonschema  # noqa: F401
    except ImportError:
        return False
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))


# =====================================================================================================================
# #5 / #6 events_export.js di node (vm) dengan timeline tiruan berstruktur GSAP
# =====================================================================================================================
HARNESS = r"""
const vm = require("vm"), fs = require("fs");
function el(id, a) { return { id, className: "", tagName: "I", textContent: "", getAttribute: n => (n in a ? a[n] : null), hasAttribute: n => n in a }; }
const A = el("a", { "data-mg-kelas": "teks.blok_muncul" });                      // set di 0,5 + tween di 1,0
const B = el("b", { "data-mg-kelas": "objek.muncul" });                          // hanya set, tanpa data-start
const C = el("c", { "data-mg-kelas": "teks.blok_muncul", "data-start": "3" });   // hanya set, punya data-start
const D = el("d", { "data-mg-kelas": "objek.muncul" });                          // tween di timeline bersarang terdaftar
const glob = { parent: null, startTime: () => 0, timeScale: () => 1 };
function tl(parent, st) { return { parent, startTime: () => st, timeScale: () => 1, kids: [], getChildren() { return this.kids; } }; }
function tw(parent, st, d, target) { return { parent, startTime: () => st, duration: () => d, targets: () => [target], vars: { ease: "none" } }; }
const root = tl(glob, 0.167, null);           // root dibuat 0,167 dtk sesudah halaman dimuat (R14)
const sub = tl(root, 2.0);
const tD = tw(sub, 0.5, 0.4, D); sub.kids = [tD];
root.kids = [tw(root, 0.5, 0, A), tw(root, 1.0, 0.5, A), tw(root, 0.25, 0, B), tw(root, 0.25, 0, C), tD];
const ctx = { console, Set, Map };
ctx.window = ctx; ctx.self = ctx;
ctx.gsap = { parseEase: () => (x => x) };
ctx.__timelines = { main: root, adegan2: sub };
ctx.document = {
  querySelector: s => (s === "[data-composition-id]" ? { getAttribute: n => (n === "data-duration" ? "10" : null) } : null),
  querySelectorAll: s => (s === "[data-mg-kelas][data-start]" ? [C] : []),
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(process.argv[1], "utf8"), ctx);
process.stdout.write(JSON.stringify(ctx.MGEvents.kumpulkan({ fps: 24 })));
"""


@unittest.skipUnless(ADA_NODE, "node tidak ada")
class EventsWaktuKomposisi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = subprocess.run(["node", "-e", HARNESS, EXPORT], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise AssertionError(r.stderr)
        cls.out = json.loads(r.stdout)
        cls.ev = cls.out["events"]

    def per(self, el):
        return [e for e in self.ev if e["sumber"].endswith("#" + el)]

    def test_5_waktu_tween_dari_root_komposisi_bukan_global(self):
        a = self.per("a")
        self.assertEqual([(e["frame"], e["t"]) for e in a], [(24, 1.0)], a)  # bug: frame 28 (1,167 dtk)

    def test_5_timeline_bersarang_terdaftar_dihitung_ke_root(self):
        d = self.per("d")
        self.assertEqual([e["frame"] for e in d], [60], d)  # 2,0 + 0,5 dtk di root; bug: 64 dan ganda

    def test_6_set_durasi_0_bukan_event(self):
        self.assertEqual(self.per("b"), [])
        self.assertEqual(len(self.per("a")), 1)
        self.assertTrue(any("#b" in c and "durasi 0" in c for c in self.out["catatan_ekspor"]), self.out["catatan_ekspor"])

    def test_6_elemen_hanya_set_dengan_data_start_lewat_jalur_clip(self):
        c = [e for e in self.ev if e["sumber"] == "clip #c"]
        self.assertEqual([e["frame"] for e in c], [72], self.ev)
        self.assertEqual([e for e in self.ev if "tween" in e["sumber"] and e["sumber"].endswith("#c")], [])


# =====================================================================================================================
# #4 (+ #5/#6 di Chrome nyata): CLI events_export dengan GSAP asli
# =====================================================================================================================
def cari_gsap():
    if os.environ.get("MG_UJI_GSAP"):
        return os.environ["MG_UJI_GSAP"]
    c = sorted(glob.glob(os.path.expanduser("~/.npm/_npx/*/node_modules/hyperframes/dist/vendor/npm/gsap@3*/dist/gsap.min.js")))
    return c[-1] if c else None


class _Macet(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


class _H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # media yang "terus dimuat" (seperti ratusan MB video lokal): permintaan tidak pernah selesai
        time.sleep(150)

    def log_message(self, *a):
        pass


HALAMAN = """<html><body><div id="root" data-composition-id="main" data-duration="4" data-width="320" data-height="180">
<div id="a" data-mg-kelas="teks.blok_muncul">halo</div>{media}</div>
<script src="gsap.min.js"></script>
<script>
setTimeout(function () {{  // timeline dibuat 0,4 dtk sesudah muat: startTime root di globalTimeline >= 0,4
  var tl = gsap.timeline({{ paused: true }});
  tl.set("#a", {{ autoAlpha: 0 }}, 0);
  tl.to("#a", {{ x: 100, duration: 0.5, ease: "none" }}, 1.0);
  tl.set("#a", {{ autoAlpha: 1 }}, 1.0);
  window.__timelines["main"] = tl;
}}, 400);
</script></body></html>"""


@unittest.skipUnless(ADA_NODE and os.environ.get("MG_UJI_PUPPETEER") and cari_gsap(),
                     "butuh node + MG_UJI_PUPPETEER (Chrome via CHROME/CHROMIUM_PATH) + gsap.min.js lokal (MG_UJI_GSAP)")
class EventsCliChrome(unittest.TestCase):
    def ekspor(self, media=""):
        d = tempfile.mkdtemp(prefix="gesekan-ev-")
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(cari_gsap(), os.path.join(d, "gsap.min.js"))
        open(os.path.join(d, "index.html"), "w").write(HALAMAN.format(media=media))
        env = dict(os.environ, PUPPETEER_MODULE=os.environ["MG_UJI_PUPPETEER"])
        if not env.get("CHROME") and env.get("CHROMIUM_PATH"):
            env["CHROME"] = env["CHROMIUM_PATH"]
        t0 = time.time()
        r = subprocess.run(["node", EXPORT, os.path.join(d, "index.html"), "--fps", "24", "--out", os.path.join(d, "ev.json")],
                           capture_output=True, text=True, timeout=180, env=env)
        dt = time.time() - t0
        ev = json.load(open(os.path.join(d, "ev.json")))["events"] if r.returncode == 0 else None
        return r, ev, dt

    def test_5_6_gsap_asli_waktu_komposisi_dan_set_diabaikan(self):
        r, ev, _ = self.ekspor()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual([(e["frame"], e["durasi_gerak"]) for e in ev], [(24, 0.5)], ev)

    def test_4_media_terus_dimuat_tidak_habis_waktu(self):
        srv = _Macet(("127.0.0.1", 0), _H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown)
        port = srv.server_address[1]
        r, ev, dt = self.ekspor(f'<video src="http://127.0.0.1:{port}/besar.mp4" preload="auto" muted></video>')
        self.assertEqual(r.returncode, 0, f"{dt:.0f} dtk\n" + r.stdout + r.stderr)  # bug: GAGAL Navigation timeout 60000 ms
        self.assertLess(dt, 45, r.stderr)
        self.assertEqual([e["frame"] for e in ev], [24], ev)


# =====================================================================================================================
# #7 turunkan_cue: durasi cue mencakup puncak + ekor
# =====================================================================================================================
SPEC = tc.muat_kelas()


def katalog_puncak_telat():
    b = {}
    for i, d in enumerate((0.9, 1.0, 1.1)):  # whoosh dengan hening awal: puncak 600 ms, gerak hanya 0,3 dtk
        b[f"sapu{i}.wav"] = {"path": f"/x/sapu{i}.wav", "kelas": "whoosh", "varian_grup": "sapu", "puncak_ms": 600,
                             "onset_ms": 450, "durasi": d, "lufs_s": -20.0, "isi_tengah_db": -4.0}
    return {"versi": 1, "sr_ukur": 48000, "berkas": b}


def events_whip(t=96):
    return {"fps": 24, "durasi": 10.0, "segmen": [{"t0": 0, "t1": 10.0, "jenis": "motion_graphic"}],
            "events": [{"id": "g1", "frame": t, "t": t / 24, "kelas": "transisi.whip", "lapis": "transisi", "wajib_bunyi": True,
                        "sumber": "uji", "durasi_gerak": 0.3, "v_max_frame": t + 3}]}


class DurasiCuePuncak(unittest.TestCase):
    def test_7_durasi_mencakup_puncak_dan_ekor(self):
        cues, err = tc.turunkan(events_whip(), katalog_puncak_telat(), SPEC)
        self.assertEqual(err, [])
        c = cues[0]; ekor = SPEC["ukur"]["g3_terdengar"]["jendela_dtk"]
        puncak_dlm = c["puncak_ms"] / 1000 / c["pitch"] - c["mulai_dalam_berkas"]
        self.assertGreaterEqual(c["durasi"] + 1e-9, puncak_dlm + ekor, c)  # bug: 0,4 dtk < puncak 0,6 dtk

    def test_7_durasi_dari_aturan_kelas_tetap_bila_sudah_mencakup_puncak(self):
        kat = katalog_puncak_telat()
        for m in kat["berkas"].values():
            m["puncak_ms"] = 200
        cues, err = tc.turunkan(events_whip(), kat, SPEC)
        self.assertEqual(err, [])
        self.assertAlmostEqual(cues[0]["durasi"], 0.4, places=3)  # durasi_gerak + 0,1 sudah > 0,2 + 0,08

    def test_7_periksa_menolak_cue_yang_memotong_puncak(self):
        kat = katalog_puncak_telat(); ev = events_whip()
        cues, err = tc.turunkan(ev, kat, SPEC)
        self.assertEqual(err, [])
        cues[0]["durasi"] = 0.4  # keluaran turunkan_cue lama
        err = tc.periksa({"cues": cues}, ev, kat, SPEC)
        self.assertTrue(any("sebelum puncak" in x for x in err), err)


# =====================================================================================================================
# #7 / #8 mixer: batas gain, berkas bass
# =====================================================================================================================
SR = 48000


def siapkan_mix(d, berkas_sfx, kelas_sfx, events):
    """VO 4 dtk (derau pita bicara, -18 dBFS), BGM -45 dBFS, SFX -> katalog -> cues (turunkan_cue)."""
    import numpy as np, soundfile as sf, scipy.signal as ss
    rng = np.random.default_rng(3); n = int(4.0 * SR)
    vo = ss.sosfilt(ss.butter(4, [150, 3800], "band", fs=SR, output="sos"), rng.standard_normal(n))
    vo[: int(0.3 * SR)] = 0; vo *= 10 ** (-18 / 20) / np.sqrt(np.mean(vo[int(0.3 * SR):] ** 2))
    sf.write(f"{d}/vo.wav", vo.astype(np.float32), SR)
    sf.write(f"{d}/bgm.wav", (rng.standard_normal((n, 2)) * 10 ** (-45 / 20)).astype(np.float32), SR)
    os.makedirs(f"{d}/sfx", exist_ok=True)
    for nama, x in berkas_sfx.items():
        sf.write(f"{d}/sfx/{nama}", (x / np.max(np.abs(x)) * 0.7).astype(np.float32), SR)
    rk = subprocess.run([PY, os.path.join(AKAR, "scripts/audio/katalog_sfx.py"), "--keluar", f"{d}/kat.json",
                         f"{d}/sfx:{kelas_sfx}"], capture_output=True, text=True)
    assert rk.returncode == 0, rk.stdout + rk.stderr
    json.dump(events, open(f"{d}/events.json", "w"))
    rt = subprocess.run([PY, os.path.join(AKAR, "scripts/audio/turunkan_cue.py"), "--events", f"{d}/events.json", "--katalog",
                         f"{d}/kat.json", "--keluar", f"{d}/cues.json"], capture_output=True, text=True)
    assert rt.returncode == 0, rt.stdout + rt.stderr
    return rk


def jalankan_mix(d, cues="cues.json"):
    return subprocess.run([PY, os.path.join(AKAR, "scripts/audio/mix_cues.py"), f"{d}/{cues}", "--vo", f"{d}/vo.wav", "--bgm",
                           f"{d}/bgm.wav", "--out", f"{d}/mix.wav", "--stem-dir", f"{d}/stem", "--katalog", f"{d}/kat.json",
                           "--lufs", "-16", "--tp-maks", "-1", "--bed-vs-vo", "-12"], capture_output=True, text=True)


def gain_cue(stdout, cid):
    m = re.search(rf"^\s+{re.escape(cid)}\s.*gain\s+([+-][\d.]+) dB", stdout, re.M)
    assert m, stdout
    return float(m.group(1))


@unittest.skipUnless(ada_alat_audio(), "numpy/scipy/soundfile/pyloudnorm/jsonschema/ffmpeg belum terpasang (jalankan di PC)")
class MixerBatasGain(unittest.TestCase):
    def test_7_cue_terpotong_sebelum_puncak_gain_dibatasi_dan_diperingatkan(self):
        import numpy as np, scipy.signal as ss
        d = tempfile.mkdtemp(prefix="gesekan-mix7-"); self.addCleanup(shutil.rmtree, d, True)
        rng = np.random.default_rng(5); t = np.arange(int(1.0 * SR)) / SR
        env = np.where(t < 0.5, 1e-6, np.exp(-np.abs(t - 0.6) / 0.08))  # 0,5 dtk hampir sunyi lalu puncak di 0,6 dtk
        x = ss.sosfilt(ss.butter(4, [500, 5000], "band", fs=SR, output="sos"), rng.standard_normal(len(t))) * env
        siapkan_mix(d, {f"sapu{i}.wav": x * (1 + 0.01 * i) for i in range(3)}, "whoosh", events_whip(48))
        doc = json.load(open(f"{d}/cues.json")); doc["cues"][0]["durasi"] = 0.4  # potongan lama: berhenti sebelum puncak
        json.dump(doc, open(f"{d}/cues_lama.json", "w"))
        r = jalankan_mix(d, "cues_lama.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        g = gain_cue(r.stdout, doc["cues"][0]["id"])
        self.assertLessEqual(abs(g), 24.0 + 1e-6, r.stdout)  # bug: +80..+112 dB
        self.assertRegex(r.stdout, r"PERINGATAN cue c-g1 .*dibatasi")
        self.assertRegex(r.stdout, r"PERINGATAN cue c-g1 .*sebelum puncak")


@unittest.skipUnless(ada_alat_audio(), "numpy/scipy/soundfile/pyloudnorm/jsonschema/ffmpeg belum terpasang (jalankan di PC)")
class MixerBerkasBass(unittest.TestCase):
    def test_8_berkas_bass_diperingatkan_dan_pita_lebar_tidak_meledak(self):
        import numpy as np, soundfile as sf, scipy.signal as ss
        from mix_cues import bp
        d = tempfile.mkdtemp(prefix="gesekan-mix8-"); self.addCleanup(shutil.rmtree, d, True)
        rng = np.random.default_rng(9); t = np.arange(int(0.6 * SR)) / SR
        f = {}
        for i in range(3):  # impact sinematik: sub 50 Hz + sedikit isi tengah (~ -18 dB)
            sub = np.sin(2 * np.pi * (50 + 3 * i) * t) * np.exp(-t / 0.15)
            mid = ss.sosfilt(ss.butter(4, [400, 2000], "band", fs=SR, output="sos"), rng.standard_normal(len(t))) * np.exp(-t / 0.15)
            mid *= np.sqrt(np.mean(sub ** 2) / np.mean(mid ** 2)) * 10 ** (-18 / 20)
            f[f"impact{i}.wav"] = sub + mid
        ev = {"fps": 24, "durasi": 4.0, "segmen": [{"t0": 0, "t1": 4.0, "jenis": "motion_graphic"}],
              "events": [{"id": "h1", "frame": 48, "t": 2.0, "kelas": "transisi.cut_keras", "lapis": "transisi",
                          "wajib_bunyi": True, "sumber": "uji"}]}
        rk = siapkan_mix(d, f, "hit", ev)
        kat = json.load(open(f"{d}/kat.json"))["berkas"]
        self.assertTrue(all(m["isi_tengah_db"] < -12 for m in kat.values()), kat)
        self.assertIn("PERINGATAN impact", rk.stdout)  # katalog: bug = diam
        r = jalankan_mix(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"PERINGATAN cue c-h1 .*isi tengah")
        c = json.load(open(f"{d}/cues.json"))["cues"][0]
        sx, _ = sf.read(f"{d}/stem/stem_sfx.wav", always_2d=True); vo, _ = sf.read(f"{d}/stem/stem_vo.wav", always_2d=True)
        tp = tc.t_bunyi(c); w = SR * 0.08; i, j = int(tp * SR - w), int(tp * SR + w)
        lebar = 10 * np.log10(np.mean(sx[i:j] ** 2))
        vo_pita = 10 * np.log10(np.mean(bp(vo.mean(1), 300, 2500, SR)[int(0.3 * SR):] ** 2))
        # pita lebar SFX <= level pita VO + target + 12 dB (+1 dB toleransi); bug: + ~18 dB (didongkrak penuh dari pita tengah)
        self.assertLessEqual(lebar - vo_pita, c["level_target_db_vs_vo"] + 13.0, (lebar, vo_pita, r.stdout))


# =====================================================================================================================
# #3 pasang.sh: repo skill baca-saja
# =====================================================================================================================
class PasangBacaSaja(unittest.TestCase):
    def salin_skill(self):
        d = tempfile.mkdtemp(prefix="gesekan-pasang-"); self.addCleanup(self.bersih, d)
        for sub in ("adaptor", "spec"):
            shutil.copytree(os.path.join(AKAR, sub), os.path.join(d, sub))
        return d

    @staticmethod
    def bersih(d):
        for root, dirs, _ in os.walk(d):
            for x in dirs:
                os.chmod(os.path.join(root, x), 0o755)
        os.chmod(d, 0o755); shutil.rmtree(d, True)

    def pasang(self, skill, proyek, *flag):
        return subprocess.run(["bash", os.path.join(skill, "adaptor/hyperframes/pasang.sh"), *flag, proyek],
                              capture_output=True, text=True, timeout=60)

    @unittest.skipIf(os.geteuid() == 0, "root mengabaikan izin baca-saja")
    def test_3_repo_baca_saja_tetap_terpasang(self):
        s = self.salin_skill(); inti = os.path.join(s, "adaptor/inti")
        sebelum = os.stat(os.path.join(inti, "spec.gen.js")).st_mtime_ns
        os.chmod(os.path.join(inti, "spec.gen.js"), 0o444); os.chmod(inti, 0o555)
        p = os.path.join(s, "proyek")
        r = self.pasang(s, p)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)  # bug: PermissionError dari bundel_spec.py
        self.assertEqual(os.stat(os.path.join(inti, "spec.gen.js")).st_mtime_ns, sebelum)
        for f in ("spec.gen.js", "kamera_inti.js", "kamera.js", "events_export.js"):
            self.assertTrue(os.path.exists(os.path.join(p, "lib/mg", f)), f)

    def test_3_bundel_basi_ditolak_tanpa_menulis(self):
        s = self.salin_skill(); gen = os.path.join(s, "adaptor/inti/spec.gen.js")
        k = json.load(open(os.path.join(s, "spec/kurva.json"))); k["_uji_basi"] = 1
        json.dump(k, open(os.path.join(s, "spec/kurva.json"), "w"))
        lama = open(gen).read(); p = os.path.join(s, "proyek")
        r = self.pasang(s, p)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)  # bug: diam-diam menulis ulang spec.gen.js lalu keluar 0
        self.assertIn("basi", r.stderr)
        self.assertEqual(open(gen).read(), lama)
        self.assertFalse(os.path.exists(os.path.join(p, "lib/mg/spec.gen.js")))
        r = self.pasang(s, p, "--bundel")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("_uji_basi", open(os.path.join(p, "lib/mg/spec.gen.js")).read())

    def test_3_bundel_di_repo_sinkron(self):
        r = subprocess.run([PY, os.path.join(AKAR, "adaptor/inti/bundel_spec.py"), "--cek"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


# =====================================================================================================================
# #10 earshot_aman: ambang dari kebutuhan nyata
# =====================================================================================================================
def wav_sunyi(path, dtk, sr=48000):
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b"\0" * (int(dtk * sr) * 4))


class EarshotAmbang(unittest.TestCase):
    def jalan(self, bebas_gb, env=None):
        import earshot_aman
        d = tempfile.mkdtemp(prefix="gesekan-es-"); self.addCleanup(shutil.rmtree, d, True)
        f = os.path.join(d, "potong.wav"); wav_sunyi(f, 60)
        with mock.patch.dict(os.environ, env or {}, clear=False):
            if env is None:
                os.environ.pop("MG_MIN_FREE_GB", None)
            ea = importlib.reload(earshot_aman)
        err = io.StringIO()
        with mock.patch.object(ea, "real_exe", return_value="/x/earshot"), \
             mock.patch.object(ea, "decoded_dir", return_value=d), \
             mock.patch.object(ea, "free_gb", return_value=bebas_gb), \
             mock.patch.object(ea, "take_slot", return_value=mock.Mock()), \
             mock.patch.object(ea.subprocess, "call", return_value=0) as call, \
             mock.patch.object(sys, "argv", ["earshot_aman.py", "describe", f, "--json"]), redirect_stderr(err):
            rc = ea.main()
        importlib.reload(earshot_aman)
        return rc, err.getvalue(), call.called

    def test_10_disk_5gb_cukup_untuk_satu_menit_audio(self):
        rc, err, dipanggil = self.jalan(5.0)
        self.assertEqual(rc, 0, err)  # bug: FAIL disk 5,0 GB < 10 GB
        self.assertTrue(dipanggil)

    def test_10_disk_kurang_dari_kebutuhan_ditolak_dengan_angka(self):
        rc, err, dipanggil = self.jalan(0.5)
        self.assertEqual(rc, 3); self.assertFalse(dipanggil)
        self.assertIn("butuh", err); self.assertIn("MG_EARSHOT_CADANGAN_GB", err)

    def test_10_env_ambang_tetap_tetap_berlaku(self):
        rc, err, _ = self.jalan(5.0, {"MG_MIN_FREE_GB": "8"})
        self.assertEqual(rc, 3, err); self.assertIn("MG_MIN_FREE_GB=8", err)


# =====================================================================================================================
# #16 jejak gerbang lama di templat/scaffolding skill
# =====================================================================================================================
class JejakGerbangLama(unittest.TestCase):
    def test_16_templat_pabrik_migrasi_tidak_mewajibkan_gerbang_lama(self):
        mg = Path(AKAR); pola = re.compile(r"audio_phone|mix_check|KONTRAK-WAJIB")
        fs = [mg / "MIGRASI-LANTAI.md"] + [p for d in ("templates", "pabrik") for p in sorted((mg / d).rglob("*"))
                                           if p.is_file() and p.suffix in (".md", ".json", ".sh", ".py", ".ts", ".tsx", ".txt")]
        temuan = [f"{p.relative_to(mg)}:{i}: {pola.search(b).group(0)}" for p in fs
                  for i, b in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1) if pola.search(b)]
        self.assertEqual(temuan, [])


if __name__ == "__main__":
    unittest.main()
