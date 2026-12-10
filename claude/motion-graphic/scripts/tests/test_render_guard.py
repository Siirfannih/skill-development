#!/usr/bin/env python3
"""render.sh dan tools/tunggu.sh: render tidak bisa hidup lebih lama dari sesinya. Semua tes memakai `npx` palsu di PATH (tanpa render sungguhan):
batas waktu mematikan seluruh grup proses, kunci proyek menyerialkan, INT/TERM/SIGKILL pada render.sh mematikan grup, sisa Chrome milik proyek
disapu (hanya path proyek itu), temp per job dihapus, dan `tunggu.sh hentikan` mematikan grup job. Bukti dengan Chrome nyata:
steward/changes/2026-11-27-render-yatim-lanjutan.md."""
import json, os, shutil, signal, subprocess, tempfile, time, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RENDER = REPO / "claude/motion-graphic/scripts/juri/render.sh"
TUNGGU = REPO / "tools/tunggu.sh"
GLOBAL_LOCK = "/tmp/remotion-heavy-render.lock"

NPX = r"""#!/bin/bash
# npx palsu: $1=remotion $2=bundle|still|render. Perilaku lewat FAKE_*.
m="$2"; echo "$(date +%s.%N) start $m $$" >> "$FAKE_LOG"
if [ "$m" = bundle ]; then
  for a in "$@"; do case "$a" in --out-dir=*) mkdir -p "${a#--out-dir=}";; esac; done
  sleep "${FAKE_BUNDLE_SLEEP:-0}"; echo "$(date +%s.%N) end $m $$" >> "$FAKE_LOG"; exit 0
fi
if [ -n "${FAKE_ESCAPE:-}" ]; then setsid sleep 300 </dev/null >/dev/null 2>&1 & echo $! > "$FAKE_ESCAPE"; fi
if [ "${FAKE_HANG:-}" = "$m" ]; then
  sleep 300 & echo $! > "$FAKE_CHILD"
  [ -z "${FAKE_IGNORE_TERM:-}" ] || trap '' TERM
  sleep 300
fi
echo "$TMPDIR" >> "$FAKE_LOG.tmp"
[ -z "${FAKE_DIE9:-}" ] || kill -KILL $$
sleep "${FAKE_RUN_SLEEP:-0}"; echo "$(date +%s.%N) end $m $$" >> "$FAKE_LOG"; exit 0
"""
PS_PALSU = """#!/bin/bash
cat "$FAKE_PS" 2>/dev/null
"""


def hidup(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    try:  # zombie (belum dituai) dianggap sudah mati
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


def tunggu_mati(pid, dtk=5):
    t = time.time()
    while time.time() - t < dtk:
        if not hidup(pid):
            return True
        time.sleep(0.1)
    return not hidup(pid)


def tunggu(syarat, dtk=5):
    t = time.time()
    while time.time() - t < dtk:
        if syarat():
            return True
        time.sleep(0.05)
    return syarat()


def tunggu_berkas(p, dtk=10):
    t = time.time()
    while time.time() - t < dtk and not Path(p).exists():
        time.sleep(0.05)
    return Path(p).exists()


class Dasar(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = Path(self.t.name)
        self.p = self.d / "proj"; (self.p / "remotion/src").mkdir(parents=True); (self.p / "remotion/src/a.ts").write_text("x")
        self.bin = self.d / "bin"; self.bin.mkdir()
        for nama, isi in (("npx", NPX), ("ps", PS_PALSU)):
            f = self.bin / nama; f.write_text(isi); f.chmod(0o755)
        self.log = self.d / "fake.log"; self.anak = self.d / "anak.pid"; self.fps = self.d / "ps.txt"
        self.env = dict(os.environ, PATH=f"{self.bin}:{os.environ['PATH']}", FAKE_LOG=str(self.log), FAKE_CHILD=str(self.anak),
                        FAKE_PS=str(self.fps), RENDER_PROFILE=str(self.d / "tidak-ada.json"), KILL_SETELAH_DTK="2")

    def tearDown(self):
        if self.anak.exists():
            try: os.kill(int(self.anak.read_text()), signal.SIGKILL)
            except (ProcessLookupError, ValueError): pass
        self.t.cleanup()

    def render(self, *a, env=None, timeout=60, **k):
        return subprocess.run(["bash", str(RENDER), str(self.p), *a], capture_output=True, text=True, env={**self.env, **(env or {})}, timeout=timeout, **k)

    def ledger(self):
        return [json.loads(x) for x in (self.p / "qc/jobs.jsonl").read_text().splitlines()]


class Sintaks(unittest.TestCase):
    def test_bash_n(self):
        for s in (RENDER, TUNGGU):
            r = subprocess.run(["bash", "-n", str(s)], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)

    def test_kunci_global_tidak_berubah(self):
        s = RENDER.read_text()
        self.assertEqual(s.count("/tmp/remotion-heavy-render.lock"), 1)
        self.assertIn("exec 9>/tmp/remotion-heavy-render.lock", s); self.assertIn("flock 9", s)

    def test_render_final_memakai_batas_final_yang_longgar(self):
        # render final terlama yang tercatat di PC ini 2248 dtk (behindwork-launch qc/jobs.jsonl); batas bersama 2700 dtk terlalu tipis untuk PC lambat
        s = RENDER.read_text()
        self.assertTrue('FINAL_MAKS="${FINAL_MAKS_DTK:-10800}"' in s)
        final = s[s.index("    heavy_lock\n    bundle; n="):]
        self.assertIn('jalankan "$FINAL_MAKS" "$COMP" npx remotion render', final.split(";;")[0])
        self.assertTrue("FINAL_MAKS_DTK" in s[s.index("jalankan() {"):s.index("proj_lock() {")])  # pesan habis waktu menyebut penggantinya

    def test_batas_job_tunggu_tidak_lebih_ketat_dari_render_final(self):
        s = TUNGGU.read_text()
        self.assertTrue("${MAKS_JOB_DTK:-14400}" in s)


class BatasWaktu(Dasar):
    def test_still_habis_waktu_rc_124_grup_mati_ledger_timeout(self):
        t0 = time.time()
        r = self.render("still", "Komp", "satu:1", env={"FAKE_HANG": "still", "STILL_MAKS_DTK": "1"})
        self.assertEqual(r.returncode, 124, r.stdout + r.stderr); self.assertLess(time.time() - t0, 35)
        self.assertIn("TIMEOUT still satu", r.stdout)
        baris = self.ledger()[-1]; self.assertEqual(baris["rc"], 124); self.assertIn("TIMEOUT still satu", baris["catatan"])
        anak = int(self.anak.read_text()); self.assertTrue(tunggu_mati(anak), "anak npx masih hidup")

    def test_abaikan_term_dimatikan_oleh_kill_after(self):
        r = self.render("still", "Komp", "satu:1", env={"FAKE_HANG": "still", "STILL_MAKS_DTK": "1", "FAKE_IGNORE_TERM": "1"})
        self.assertEqual(r.returncode, 124, r.stdout + r.stderr)
        self.assertTrue(tunggu_mati(int(self.anak.read_text())))

    def test_draft_dan_bundle_memakai_batas_render(self):
        r = self.render("draft", "Komp", env={"FAKE_HANG": "render", "RENDER_MAKS_DTK": "1"})
        self.assertEqual(r.returncode, 124, r.stdout + r.stderr); self.assertIn("TIMEOUT draft Komp", self.ledger()[-1]["catatan"])
        self.assertTrue(tunggu_mati(int(self.anak.read_text())))

    def test_lulus_tanpa_batas_rc_0_dan_ledger_tanpa_catatan(self):
        r = self.render("still", "Komp", "satu:1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("still satu (frame 1)", r.stdout)
        self.assertNotIn("catatan", self.ledger()[-1]); self.assertEqual(self.ledger()[-1]["rc"], 0)

    def test_anak_yang_lolos_dari_grup_tidak_menahan_pemanggil_tetapi_menahan_kunci(self):
        # Chrome dari Remotion dijalankan detached (grup sendiri). Bila ia yatim: render.sh tetap selesai (stdout pemanggil, fd 7,
        # tidak diwarisi), tetapi kunci proyek dan kunci global tetap tertahan selama ia hidup. Gagal aman: menunggu lebih baik
        # daripada dua render menulis .bundle yang sama (insiden EISDIR); begitu pula bila render.sh di-SIGKILL di tengah render.
        lolos = self.d / "lolos.pid"
        try:
            r = self.render("still", "Komp", "satu:1", env={"FAKE_ESCAPE": str(lolos)})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertTrue(tunggu_berkas(lolos)); self.assertTrue(hidup(int(lolos.read_text())))
            self.assertNotEqual(subprocess.run(["flock", "-n", str(self.p / "qc/.render.lock"), "true"]).returncode, 0)
            os.kill(int(lolos.read_text()), signal.SIGKILL)
            self.assertTrue(tunggu(lambda: subprocess.run(["flock", "-n", str(self.p / "qc/.render.lock"), "true"]).returncode == 0))
        finally:
            if lolos.exists():
                try: os.kill(int(lolos.read_text()), signal.SIGKILL)
                except (ProcessLookupError, ValueError): pass

    def test_kunci_proyek_lepas_setelah_habis_waktu(self):
        self.render("still", "Komp", "satu:1", env={"FAKE_HANG": "still", "STILL_MAKS_DTK": "1"})
        r = subprocess.run(["flock", "-n", str(self.p / "qc/.render.lock"), "true"]); self.assertEqual(r.returncode, 0)

    def test_kunci_global_lepas_setelah_habis_waktu(self):
        if subprocess.run(["flock", "-n", GLOBAL_LOCK, "true"]).returncode != 0:
            self.skipTest("kunci render global sedang dipegang proses lain")
        r = self.render("frames", "Komp", env={"FAKE_HANG": "render", "RENDER_MAKS_DTK": "1"})
        self.assertEqual(r.returncode, 124, r.stdout + r.stderr)
        self.assertEqual(subprocess.run(["flock", "-n", GLOBAL_LOCK, "true"]).returncode, 0)


class KunciProyek(Dasar):
    def test_dua_still_di_proyek_sama_berurutan(self):
        env = {**self.env, "FAKE_RUN_SLEEP": "2"}
        a = subprocess.Popen(["bash", str(RENDER), str(self.p), "still", "K", "a:1"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        time.sleep(0.7)
        b = subprocess.Popen(["bash", str(RENDER), str(self.p), "still", "K", "b:1"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        oa, ob = a.communicate(timeout=60)[0], b.communicate(timeout=60)[0]
        self.assertEqual((a.returncode, b.returncode), (0, 0), oa + ob)
        iv = {}
        for x in self.log.read_text().splitlines():
            t, ap, m, pid = x.split(); iv.setdefault(pid, {})[ap] = (float(t), m)
        sesi = sorted((v["start"][0], v["end"][0]) for v in iv.values() if v["start"][1] == "still")
        self.assertEqual(len(sesi), 2); self.assertGreaterEqual(sesi[1][0], sesi[0][1] - 0.01, "dua still tumpang tindih")
        self.assertIn("kunci proyek", ob)

    def test_bundle_tidak_dibuat_dua_kali_bersamaan(self):
        env = {**self.env, "FAKE_BUNDLE_SLEEP": "2"}
        ps = [subprocess.Popen(["bash", str(RENDER), str(self.p), "still", "K", f"{n}:1"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for n in "ab"]
        for x in ps: x.communicate(timeout=60)
        self.assertEqual([x.returncode for x in ps], [0, 0])
        self.assertEqual(sum(1 for l in self.log.read_text().splitlines() if " start bundle " in l), 1)


class Sinyal(Dasar):
    def test_term_mematikan_grup_dan_ledger_tetap_tertulis(self):
        env = {**self.env, "FAKE_HANG": "still"}
        pr = subprocess.Popen(["bash", str(RENDER), str(self.p), "still", "K", "a:1"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertTrue(tunggu_berkas(self.anak)); time.sleep(0.5)
        pr.send_signal(signal.SIGTERM); pr.communicate(timeout=30)
        self.assertEqual(pr.returncode, 143)
        self.assertTrue(tunggu_mati(int(self.anak.read_text())), "anak npx masih hidup sesudah TERM")
        self.assertEqual(self.ledger()[-1]["rc"], 143)

    def test_int_mematikan_grup(self):
        env = {**self.env, "FAKE_HANG": "still"}
        pr = subprocess.Popen(["bash", str(RENDER), str(self.p), "still", "K", "a:1"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertTrue(tunggu_berkas(self.anak)); time.sleep(0.5)
        pr.send_signal(signal.SIGINT); pr.communicate(timeout=30)
        self.assertEqual(pr.returncode, 130); self.assertTrue(tunggu_mati(int(self.anak.read_text())))


class ChromeYatim(Dasar):
    def chrome(self, proj):
        return f"{proj}/remotion/node_modules/.remotion/chrome-headless-shell/linux64/chrome-headless-shell --a"

    def test_peringatan_hanya_untuk_proyek_ini_tanpa_membunuh(self):
        self.fps.write_text(f"  901 {self.chrome(self.p)}\n  902 {self.chrome(self.p)}\n"
                            f"  903 {self.chrome(self.d / 'lain')}\n  904 /usr/bin/lain\n")
        r = self.render("still", "Komp", "satu:1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        baris = [x for x in r.stdout.splitlines() if x.startswith("PERINGATAN") and "proyek ini" in x]
        self.assertEqual(len(baris), 1); self.assertIn("2 proses", baris[0]); self.assertIn("xargs -r kill", baris[0]); self.assertIn(str(self.p), baris[0])

    def test_tanpa_sisa_proyek_tanpa_peringatan(self):
        self.fps.write_text(f"  903 {self.chrome(self.d / 'lain')}\n")
        r = self.render("still", "Komp", "satu:1"); self.assertNotIn("PERINGATAN", r.stdout)

    def test_rc_137_diberi_label_dan_chrome_proyek_disapu_proyek_lain_tidak(self):
        milik = subprocess.Popen(["sleep", "300"]); lain = subprocess.Popen(["sleep", "300"])
        try:
            self.fps.write_text(f"  {milik.pid} {self.chrome(self.p)}\n  {lain.pid} {self.chrome(self.d / 'lain')}\n")
            r = self.render("still", "Komp", "satu:1", env={"FAKE_DIE9": "1"}, timeout=90)
            self.assertIn("rc 137", r.stdout); self.assertIn("GAGAL still satu", r.stdout)
            self.assertIn("rc 137", self.ledger()[-1].get("catatan", ""))
            self.assertTrue(tunggu_mati(milik.pid, 5), "Chrome proyek ini tidak disapu"); self.assertIsNone(lain.poll())
        finally:
            for x in (milik, lain):
                x.kill(); x.wait()


class TempJob(Dasar):
    def test_tmpdir_per_job_di_qc_dan_dihapus(self):
        basi = self.p / "qc/.tmp/job.1"; basi.mkdir(parents=True); (basi / "sisa").write_text("x")
        r = self.render("still", "Komp", "satu:1"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        tmp = Path(str(self.log) + ".tmp").read_text().splitlines()
        self.assertTrue(tmp and all(t.startswith(str(self.p / "qc/.tmp/job.")) for t in tmp), tmp)
        self.assertFalse(basi.exists(), "sisa job lama tidak dihapus di awal"); self.assertEqual(list((self.p / "qc/.tmp").iterdir()), [])


class RenderShDibunuhKeras(Dasar):
    def test_sigkill_render_sh_anak_mati_kunci_lepas_temp_hilang(self):
        env = {**self.env, "FAKE_HANG": "still"}
        pr = subprocess.Popen(["bash", str(RENDER), str(self.p), "still", "K", "a:1"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
        self.assertTrue(tunggu_berkas(self.anak)); anak = int(self.anak.read_text()); time.sleep(0.5)
        self.assertTrue(hidup(anak)); pr.kill(); pr.communicate(timeout=10)
        self.assertTrue(tunggu_mati(anak, 15), "anak render hidup sesudah render.sh di-SIGKILL")
        self.assertTrue(tunggu(lambda: subprocess.run(["flock", "-n", str(self.p / "qc/.render.lock"), "true"]).returncode == 0, 15), "kunci tidak lepas")
        self.assertTrue(tunggu(lambda: not list((self.p / "qc/.tmp").iterdir()), 15), "temp job tidak dihapus")


class GerbangFinalUkur(Dasar):
    """Paket I2 (10 Des 2026): gerbang render = alat ukur. Butir di luar target dicetak "UKUR DI LUAR TARGET" dan dicatat di
    qc/ukur_render.jsonl (bukan "informasi" yang hilang); satu-satunya pemblokir penyerahan = mode `serah` (serah_gate.py)."""
    def final(self, ketat):
        (self.p / "audio").mkdir(); (self.p / "audio/ORDER.json").write_text("{}")
        env = {"PYTHON": os.sys.executable, "FINAL_MAKS_DTK": "30", **({"KETAT": "1"} if ketat else {})}
        return self.render("final", "Komp", str(self.p / "out.mp4"), env=env, timeout=120)

    def test_audio_order_di_luar_target_dicatat_dan_belum_diserahkan(self):
        if subprocess.run(["flock", "-n", GLOBAL_LOCK, "true"]).returncode != 0:
            self.skipTest("kunci render global sedang dipegang proses lain")
        r = self.final(False); out = r.stdout + r.stderr
        self.assertIn("UKUR DI LUAR TARGET: gerbang audio", out); self.assertNotIn("informasi", out)
        self.assertIn("final ", out); self.assertIn("UKUR gerbang final: DI LUAR TARGET", out)
        self.assertIn("BELUM DISERAHKAN", out); self.assertIn("serah", out); self.assertEqual(r.returncode, 0, out)
        ukur = [json.loads(x) for x in (self.p / "qc/ukur_render.jsonl").read_text().splitlines()]
        self.assertTrue(ukur and all(u["dalam_target"] is False for u in ukur), ukur)
        self.assertTrue(any("gerbang audio" in u["butir"] for u in ukur))

    def test_ringkasan_ukur_putaran_ini_dilampirkan_serah_gate(self):
        # F003 audit agy 10 Des: serah_gate --buat dulu hanya mencari ukur_*.json, sedangkan render.sh hanya menulis
        # ukur_render.jsonl -> temuan hilang dari manifest; melampirkan .jsonl membuat serah_gate crash (Extra data).
        if subprocess.run(["flock", "-n", GLOBAL_LOCK, "true"]).returncode != 0:
            self.skipTest("kunci render global sedang dipegang proses lain")
        (self.p / "qc").mkdir(exist_ok=True)
        (self.p / "qc/ukur_render.jsonl").write_text(json.dumps({"putaran": "lama", "butir": "putaran lama", "dalam_target": False}) + "\n")
        (self.p / "out.mp4").write_bytes(b"render-palsu" * 64); time.sleep(1.1)
        r = self.final(False); out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 0, out)
        ring = json.loads((self.p / "qc/ukur_render.json").read_text())
        self.assertEqual(ring["alat"], "render"); self.assertIs(ring["dalam_target"], False)
        self.assertTrue(any("gerbang audio" in b for b in ring["butir"]), ring)
        self.assertNotIn("putaran lama", ring["butir"])  # hanya butir putaran ini
        sg = str(REPO / "claude/motion-graphic/scripts/gerbang/serah_gate.py")
        r = subprocess.run(["python3", sg, str(self.p / "out.mp4"), "--buat", "--proyek", str(self.p)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        man = json.loads((self.p / "qc/bukti-indera.json").read_text())
        self.assertIn("render", [u["alat"] for u in man["ukur"]])
        r = subprocess.run(["python3", sg, str(self.p / "out.mp4")], capture_output=True, text=True); out = r.stdout + r.stderr
        self.assertNotIn("Traceback", out); self.assertIn("ukur render: DI LUAR TARGET", out)
        self.assertIn("SERAH: DITOLAK", out)  # bukti tonton/dengar belum ada: angka ukur saja tidak cukup untuk serah

    def test_ketat_menolak(self):
        r = self.final(True); out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 1, out); self.assertIn("Render penuh ditolak (KETAT=1, pilihan editor)", out)

    def test_folder_audio_tidak_ada_tetap_keluar_keras(self):
        r = self.render("final", "Komp", str(self.p / "out.mp4"), env={"PYTHON": os.sys.executable})
        self.assertEqual(r.returncode, 1); self.assertIn("gerbang audio", r.stdout + r.stderr)

    def test_serah_tanpa_manifest_ditolak(self):
        (self.p / "out.mp4").write_bytes(b"x" * 64)
        r = self.render("serah", str(self.p / "out.mp4")); out = r.stdout + r.stderr
        self.assertNotEqual(r.returncode, 0, out); self.assertIn("serah", (self.p / "qc/render.log").read_text())


class Perkakas(unittest.TestCase):
    """tools/sync.sh dan tools/doctor.sh diuji di folder sementara: HOME, CLAUDE_CONFIG_DIR, CODEX_CONFIG_DIR, ENTRY_DIR menunjuk ke temp (tidak menyentuh akun asli)."""
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = Path(self.t.name)
        self.repo = self.d / "repo"; (self.repo / "tools").mkdir(parents=True)
        shutil.copy(REPO / "tools/sync.sh", self.repo / "tools/sync.sh")
        for n in ("a", "b"): (self.repo / "claude" / n).mkdir(parents=True); (self.repo / "claude" / n / "SKILL.md").write_text("x")
        (self.repo / "archive/lama").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.env = dict(os.environ, HOME=str(self.d / "home"), CLAUDE_CONFIG_DIR=str(self.d / "cfg"), CODEX_CONFIG_DIR=str(self.d / "codex"), ENTRY_DIR=str(self.d / "tidak-ada"))
        self.env.pop("CODEX", None); (self.d / "home").mkdir()
        self.env["PC_HOST"] = "tidak-ada.invalid"  # probe cadangan server doctor.sh tidak pernah menyentuh server sungguhan

    def tearDown(self):
        self.t.cleanup()

    def sync(self, *a, env=None):
        return subprocess.run(["bash", str(self.repo / "tools/sync.sh"), *a], capture_output=True, text=True, env={**self.env, **(env or {})}, timeout=60)

    def test_sync_codex_tidak_bawaan(self):
        r = self.sync(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.d / "cfg/skills/a").is_symlink()); self.assertFalse((self.d / "codex").exists()); self.assertNotIn("Codex", r.stdout)

    def test_sync_codex_dengan_flag_atau_env(self):
        r = self.sync("--codex"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertTrue((self.d / "codex/skills/a").is_symlink())
        shutil.rmtree(self.d / "codex")
        r = self.sync(env={"CODEX": "1"}); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertTrue((self.d / "codex/skills/b").is_symlink())

    def test_sync_kepala_tanpa_triple_quote_agar_peta_membacanya(self):
        t = (REPO / "tools/sync.sh").read_text(); self.assertNotIn('"""', t)
        self.assertTrue(t.splitlines()[1].startswith("# Pasang skill aktif"))

    def doctor(self, *a, path=None):
        env = {**self.env, "SD_ALAT": str(self.d / "alat.md"), "XDG_CONFIG_HOME": str(self.d / "xdg")}
        if path is not None: env["PATH"] = path
        return subprocess.run(["bash", str(REPO / "tools/doctor.sh"), *a], capture_output=True, text=True, env=env, timeout=120)

    def test_doctor_kurang_dengan_path_minimal_dan_offline_diam(self):
        kecil = self.d / "kecil"; kecil.mkdir()
        for n in ("bash", "dirname", "basename", "ls", "wc", "tr", "date", "hostname", "mkdir", "git", "timeout", "readlink", "cat", "sed", "seq"):
            w = shutil.which(n)
            if w: (kecil / n).symlink_to(w)
        r = self.doctor("--offline", path=str(kecil)); out = r.stdout + r.stderr
        self.assertEqual(r.returncode, 1, out); self.assertIn("KURANG render frame", out); self.assertIn("KURANG pemecah video", out)
        self.assertNotIn("fetch", out); self.assertNotIn("/home/irfan", out.replace(str(REPO), ""))
        self.assertTrue((self.d / "alat.md").exists())

    def test_doctor_fetch_gagal_tidak_jadi_temuan(self):
        r = self.doctor(); self.assertNotIn("tidak bisa fetch", r.stdout)

    def path_server_palsu(self, token):
        """PATH minimal + `ssh` palsu (mencatat panggilan, mencetak token probe) + `uname` = Darwin: tanpa jaringan sungguhan."""
        kecil = self.d / "kecil-pc"; kecil.mkdir()
        for n in ("bash", "dirname", "basename", "ls", "wc", "tr", "date", "hostname", "mkdir", "git", "timeout", "readlink", "cat", "sed", "seq"):
            w = shutil.which(n)
            if w: (kecil / n).symlink_to(w)
        (kecil / "uname").write_text("#!/bin/sh\necho Darwin\n")
        log = self.d / "ssh.log"
        if token is None:
            badan = f'echo panggil >> {log}; exit 255\n'
        else:
            badan = f'echo panggil >> {log}\ncase "$*" in *"echo JALAN"*) printf "%s\\n" {token} ;; *) exit 1 ;; esac\n'
        (kecil / "ssh").write_text("#!/bin/sh\n" + badan)
        for n in ("uname", "ssh"): (kecil / n).chmod(0o755)
        return str(kecil), log

    def test_doctor_cadangan_server_satu_probe_bukan_kurang(self):
        """Alat indera yang tidak ada lokal tetapi siap di server dicatat 'siap (<host>)', bukan KURANG; satu panggilan ssh."""
        path, log = self.path_server_palsu("JALAN REPO PY EARSHOT CHROMIUM FFMPEG FFPROBE m:numpy m:PIL m:playwright m:soundfile m:faster_whisper m:demucs")
        env_lama = dict(self.env); self.env["PC_HOST"] = "pc-uji"
        try:
            r = self.doctor(path=path)
        finally:
            self.env = env_lama
        out = r.stdout + r.stderr
        for kata in ("render frame", "analisa gerak", "dengar", "transkrip"):
            self.assertNotIn(f"KURANG {kata}", out)
        self.assertIn("siap di pc-uji", out); self.assertIn("faster_whisper di pc-uji", out)
        self.assertIn("KURANG pemecah video", out)                     # ffmpeg lokal tetap kurang: cadangan hanya untuk alat yang ada di server
        self.assertEqual(r.returncode, 1, out)
        self.assertEqual(len(log.read_text().splitlines()), 1, "probe ssh harus satu kali per jalan")
        alat = (self.d / "alat.md").read_text()
        self.assertIn("siap (pc-uji)", alat); self.assertIn("earshot_aman.py", alat)

    def test_doctor_cadangan_server_offline_dan_tak_terjangkau(self):
        path, log = self.path_server_palsu(None)
        r = self.doctor("--offline", path=path)
        self.assertFalse(log.exists(), "--offline tidak boleh memanggil ssh")
        self.assertIn("KURANG render frame", r.stdout)
        r = self.doctor(path=path); out = r.stdout + r.stderr
        self.assertTrue(log.exists()); self.assertIn("KURANG render frame", out); self.assertIn("KURANG dengar", out)
        self.assertEqual(len(log.read_text().splitlines()), 1)


class Tunggu(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.d = Path(self.t.name)
        self.env = dict(os.environ, JOBS_DIR=str(self.d / "jobs"), KILL_SETELAH_DTK="2")
        self.anak = self.d / "anak.pid"

    def tearDown(self):
        if self.anak.exists():
            try: os.kill(int(self.anak.read_text()), signal.SIGKILL)
            except (ProcessLookupError, ValueError): pass
        self.t.cleanup()

    def sh(self, *a, env=None, timeout=40):
        return subprocess.run(["bash", str(TUNGGU), *a], capture_output=True, text=True, env={**self.env, **(env or {})}, timeout=timeout, cwd=self.d)

    def test_hentikan_mematikan_seluruh_grup(self):
        r = self.sh("jalan", "j1", "--", "bash", "-c", f"sleep 300 & echo $! > {self.anak}; sleep 300"); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(tunggu_berkas(self.anak)); anak = int(self.anak.read_text()); self.assertTrue(hidup(anak))
        self.assertTrue(tunggu_berkas(self.d / "jobs/j1/pgid"))
        r = self.sh("hentikan", "j1"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("dihentikan", r.stdout)
        self.assertTrue(tunggu_mati(anak), "anak job masih hidup")
        self.assertIn("j1 dihentikan", self.sh("status", "j1").stdout)
        self.assertTrue((self.d / "jobs/j1/rc").exists())

    def test_hentikan_memberi_waktu_job_membersihkan_sebelum_kill(self):
        tanda = self.d / "bersih.txt"
        self.sh("jalan", "j4", "--", "bash", "-c", f"trap 'sleep 4; echo ok > {tanda}; exit 143' TERM; sleep 300 & echo $! > {self.anak}; wait")
        self.assertTrue(tunggu_berkas(self.anak)); self.assertTrue(tunggu_berkas(self.d / "jobs/j4/pgid"))
        r = self.sh("hentikan", "j4"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(tanda.exists(), "job di-KILL sebelum selesai membersihkan")

    def test_jalan_tidak_menghapus_folder_job_yang_grupnya_masih_hidup(self):
        self.sh("jalan", "j5", "--", "bash", "-c", f"sleep 300 & echo $! > {self.anak}; sleep 300")
        self.assertTrue(tunggu_berkas(self.anak)); self.assertTrue(tunggu_berkas(self.d / "jobs/j5/pgid"))
        os.kill(int((self.d / "jobs/j5/pid").read_text()), signal.SIGKILL)  # penyelia mati, grup job masih hidup
        self.assertTrue(tunggu_mati(int((self.d / "jobs/j5/pid").read_text())))
        r = self.sh("jalan", "j5", "--", "true"); self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("masih hidup", r.stdout); self.assertTrue((self.d / "jobs/j5/pgid").exists()); self.assertTrue(hidup(int(self.anak.read_text())))
        self.sh("hentikan", "j5")

    def test_hentikan_job_tak_dikenal(self):
        self.assertNotEqual(self.sh("hentikan", "tidak-ada").returncode, 0)

    def test_job_habis_waktu_rc_124(self):
        self.sh("jalan", "j2", "--", "bash", "-c", f"sleep 300 & echo $! > {self.anak}; sleep 300", env={"MAKS_JOB_DTK": "1"})
        self.assertTrue(tunggu_berkas(self.d / "jobs/j2/rc", 30))  # `tunggu` tidur 10 dtk per putaran; menunggu rc dulu tidak mengubah yang diuji
        r = self.sh("tunggu", "j2", "30"); self.assertEqual(r.returncode, 124, r.stdout + r.stderr)
        self.assertTrue(tunggu_mati(int(self.anak.read_text())))
        self.assertIn("MAKS_JOB_DTK", r.stdout)  # baris TIMEOUT di log menyebut cara menaikkan batas

    def test_job_biasa_rc_dan_log_tidak_berubah(self):
        self.sh("jalan", "j3", "--", "bash", "-c", "echo halo; exit 7")
        self.assertTrue(tunggu_berkas(self.d / "jobs/j3/rc"))
        r = self.sh("tunggu", "j3", "30"); self.assertEqual(r.returncode, 7); self.assertIn("job j3 selesai rc=7", r.stdout); self.assertIn("halo", r.stdout)


if __name__ == "__main__":
    unittest.main()
