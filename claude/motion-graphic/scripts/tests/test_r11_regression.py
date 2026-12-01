#!/usr/bin/env python3
"""Tes regresi untuk temuan R11 (wajib GAGAL pada pola R11, wajib LULUS pada pola R12).

Berjalan mandiri di CI dengan fixture sintetis:
  python3 test_r11_regression.py

Atau menguji langsung file render & manifest nyata R11 vs R12:
  python3 test_r11_regression.py --r11-audio <dir> --r12-audio <dir> --r11-scenes <json> --r12-scenes <json> --words <words.json>
"""
import argparse, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
import numpy as np, soundfile as sf, scipy.signal as ss

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent
PHONE = SCRIPTS / "audio/audio_phone.py"
VO_SYNC = SCRIPTS / "gate/vo_scene_sync.py"
PRODUKSI = SCRIPTS / "juri/gerbang_produksi.sh"
RENDER = SCRIPTS / "juri/render.sh"
SR = 48000


def synth_voice(n, rng):
    x = ss.sosfilt(ss.butter(4, [300, 3000], "band", fs=SR, output="sos"), rng.standard_normal(n))
    x = 0.25 * x / (np.abs(x).max() + 1e-9)
    return x * (0.65 + 0.35 * np.sin(2 * np.pi * 3.0 * np.arange(n) / SR))


class R11RegressionGateTest(unittest.TestCase):
    def _write_audio_case(self, d, mu_amp, sfx_amp, mu_freq=440.0):
        rng = np.random.default_rng(7)
        n = SR * 6
        t = np.arange(n) / SR
        vo = synth_voice(n, rng)
        if mu_freq < 200.0:
            mu = mu_amp * np.sin(2 * np.pi * mu_freq * t)
        else:
            mu = mu_amp * (1.25 * np.sin(2 * np.pi * 130.0 * t) + 0.35 * np.sin(2 * np.pi * mu_freq * t) + 0.25 * np.sin(2 * np.pi * (mu_freq * 2.5) * t))
        fx = np.zeros(n)
        for sec in (1.0, 2.5, 4.0):
            i = int(sec * SR); w = int(0.35 * SR)
            fx[i:i + w] += sfx_amp * np.sin(2 * np.pi * 750 * t[:w]) * np.hanning(w)
        for name, sig in (("stem_vo", vo), ("stem_music", mu), ("stem_sfx", fx), ("mix", vo + mu + fx)):
            sf.write(f"{d}/{name}.wav", sig, SR)
        cues = [{"t": s, "peran": "transisi", "pilar": "transisi", "alasan": "gerak"} for s in (1.0, 2.5, 4.0)]
        json.dump(cues, open(f"{d}/cues.json", "w"))

    def test_audio_r11_bgm_hilang_dan_sfx_lebih_keras_gagal_r12_lulus(self):
        with tempfile.TemporaryDirectory() as d_r11, tempfile.TemporaryDirectory() as d_r12:
            # R11-like: musik terkubur (-18 dB rel VO) dan kalah keras dari SFX, plus sub-only (90 Hz)
            self._write_audio_case(d_r11, mu_amp=0.008, sfx_amp=0.14, mu_freq=90.0)
            r11 = subprocess.run([sys.executable, str(PHONE), "--root", d_r11, "--gate"], capture_output=True, text=True)
            self.assertEqual(r11.returncode, 1, r11.stdout + r11.stderr)
            self.assertIn("GAGAL", r11.stdout)

            # R12-like: BGM hadir musikal (~-9 dB rel VO), di pita dengar, dan di atas SFX
            self._write_audio_case(d_r12, mu_amp=0.036, sfx_amp=0.04, mu_freq=440.0)
            r12 = subprocess.run([sys.executable, str(PHONE), "--root", d_r12, "--gate"], capture_output=True, text=True)
            self.assertEqual(r12.returncode, 0, r12.stdout + r12.stderr)
            self.assertIn("LULUS", r12.stdout)

    def test_vo_scene_sync_r11_gagal_r12_lulus(self):
        with tempfile.TemporaryDirectory() as d:
            words = [
                {"word": "same", "start": 18.688, "end": 18.880},
                {"word": "language.", "start": 18.942, "end": 19.520},
            ]
            wf = Path(d) / "words.json"
            wf.write_text(json.dumps({"vo_start_frame": 24, "fps": 30, "words": words}))

            # R11: text_exit_frame f585.2 < "language." end f609.6
            s_r11 = Path(d) / "scenes_r11.json"
            s_r11.write_text(json.dumps([{"id": "V06-F08a", "label": "Your tools don't speak the same language.", "start_frame": 495, "end_frame": 618, "last_word": "language.", "text_exit_frame": 585.2}]))
            r11 = subprocess.run([sys.executable, str(VO_SYNC), "--words", str(wf), "--scenes", str(s_r11)], capture_output=True, text=True)
            self.assertEqual(r11.returncode, 1, r11.stdout + r11.stderr)
            self.assertIn("FAIL vo_scene_sync", r11.stdout)

            # R12: text_exit_frame f613.0 > "language." end f609.6
            s_r12 = Path(d) / "scenes_r12.json"
            s_r12.write_text(json.dumps([{"id": "V06-F08a", "label": "Your tools don't speak the same language.", "start_frame": 495, "end_frame": 618, "last_word": "language.", "text_exit_frame": 613.0}]))
            r12 = subprocess.run([sys.executable, str(VO_SYNC), "--words", str(wf), "--scenes", str(s_r12)], capture_output=True, text=True)
            self.assertEqual(r12.returncode, 0, r12.stdout + r12.stderr)
            self.assertIn("LULUS", r12.stdout)

    def test_gerbang_produksi_memindai_subfolder_audio_render_dan_memblokir(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "audio/render_r11").mkdir(parents=True)
            (p / "remotion/src/data").mkdir(parents=True)
            (p / "qc").mkdir(parents=True)
            self._write_audio_case(str(p / "audio/render_r11"), mu_amp=0.005, sfx_amp=0.14, mu_freq=90.0)
            r = subprocess.run(["bash", str(PRODUKSI), str(p), str(p / "audio"), sys.executable], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("GAGAL gerbang speaker HP / BGM", r.stdout)

    def test_render_sh_memblokir_bila_gerbang_produksi_gagal_walau_tanpa_ketat(self):
        s = RENDER.read_text(encoding="utf-8")
        self.assertIn("gagal_produksi=1", s)
        self.assertIn('if [ "$gagal_produksi" = 1 ]; then', s)



    def test_motion_lint_menolak_ppt_zoom_fade_dan_meloloskan_whip_pan(self):
        lint_script = SCRIPTS / "juri/motion_lint.py"
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "BadZoomFade.tsx"
            bad.write_text(
                "import { interpolate } from 'remotion';\n"
                "import { move } from '../lib/curves';\n"
                "const zoomThroughT = move(0, 52, 12, 'leave');\n"
                "const uiTransition = interpolate(0, [60, 64], [0, 1]);\n"
                "const openerScale = interpolate(zoomThroughT, [0, 1], [1, 4.2]);\n"
                "export const X = () => <div style={{ opacity: uiTransition }} />;\n"
            )
            r_bad = subprocess.run([sys.executable, str(lint_script), str(d), "--ketat"], capture_output=True, text=True)
            self.assertEqual(r_bad.returncode, 1, r_bad.stdout)
            self.assertIn("ppt zoom fade", r_bad.stdout)

            bad.unlink()
            good = Path(d) / "GoodWhip.tsx"
            good.write_text(
                "import { interpolate } from 'remotion';\n"
                "import { move } from '../lib/curves';\n"
                "const whipT = move(0, 52, 10, 'whip');\n"
                "const shiftX = interpolate(whipT, [0, 1], [0, -1920]);\n"
                "export const X = () => <div style={{ transform: `translateX(${shiftX}px)` }} />;\n"
            )
            r_good = subprocess.run([sys.executable, str(lint_script), str(d), "--ketat"], capture_output=True, text=True)
            self.assertEqual(r_good.returncode, 0, r_good.stdout)


def run_real_check(args):
    ok = True
    checks = [
        ("R11 audio_phone (wajib GAGAL)", [sys.executable, str(PHONE), "--root", args.r11_audio, "--gate"], 1),
        ("R12 audio_phone (wajib LULUS)", [sys.executable, str(PHONE), "--root", args.r12_audio, "--gate"], 0),
        ("R11 vo_scene_sync (wajib GAGAL)", [sys.executable, str(VO_SYNC), "--words", args.words, "--scenes", args.r11_scenes], 1),
        ("R12 vo_scene_sync (wajib LULUS)", [sys.executable, str(VO_SYNC), "--words", args.words, "--scenes", args.r12_scenes], 0),
    ]
    for title, cmd, expected_rc in checks:
        p = subprocess.run(cmd, capture_output=True, text=True)
        matched = (p.returncode == expected_rc)
        print(f"=== {title} | rc={p.returncode} (expected {expected_rc}) -> {'PASS' if matched else 'FAIL'} ===")
        print(p.stdout.strip())
        if p.stderr.strip():
            print("STDERR:", p.stderr.strip())
        if not matched:
            ok = False
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--r11-audio")
    ap.add_argument("--r12-audio")
    ap.add_argument("--r11-scenes")
    ap.add_argument("--r12-scenes")
    ap.add_argument("--words")
    known, rest = ap.parse_known_args()
    if all([known.r11_audio, known.r12_audio, known.r11_scenes, known.r12_scenes, known.words]):
        run_real_check(known)
    else:
        unittest.main(argv=[sys.argv[0]] + rest)
