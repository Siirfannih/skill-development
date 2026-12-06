#!/usr/bin/env python3
"""Uji ujung-ke-ujung audio-skill-engine dengan audio sintetis (tanpa Demucs/CLAP, embedding 'feat'): indexer, bedah, matcher, VO master, mixer.

  ~/work/mg-venv/bin/python scripts/tests/test_engine.py     (atau pytest)
"""
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
SCRIPTS = HERE.parent
sys.path.insert(0, str(SCRIPTS))
import ase_lib as L  # noqa: E402

SR = 48000
RNG = np.random.default_rng(7)


def run(*a):
    r = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
    assert r.returncode == 0, f"{a[0]} gagal:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}"
    return r.stdout


def last_json(txt):
    return json.loads(txt[txt.index("{"):])


def music(dur, bpm, root_hz, minor=False, bright=0.0):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    beat = 60 / bpm
    for k in np.arange(0, dur, beat):
        i = int(k * SR)
        seg = t[:int(0.25 * SR)]
        kick = np.sin(2 * np.pi * 55 * seg) * np.exp(-seg * 18)
        y[i:i + len(seg)] += 0.6 * kick[:len(y) - i]
        j = int((k + beat / 2) * SR)
        hat = RNG.standard_normal(int(0.03 * SR)) * np.exp(-np.arange(int(0.03 * SR)) / 300)
        y[j:j + len(hat)] += 0.08 * hat[:max(0, len(y) - j)]
    third = 1.189 if minor else 1.26
    for f in (root_hz, root_hz * third, root_hz * 1.498):
        for h in range(1, 6):
            y += (0.12 / h) * np.sin(2 * np.pi * f * h * t)
    if bright:
        y += bright * np.sin(2 * np.pi * 2200 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t))
    y = y / np.max(np.abs(y)) * 0.5
    return np.vstack([y, y]).astype(np.float32)


def voice(dur, noise_db=-48):
    t = np.arange(int(dur * SR)) / SR
    y = np.zeros_like(t)
    pos = 0.5
    while pos < dur - 1:
        ln = RNG.uniform(0.6, 1.6)
        i0, i1 = int(pos * SR), int(min(dur, pos + ln) * SR)
        tt = t[i0:i1] - pos
        f0 = 140 + 20 * np.sin(2 * np.pi * 2 * tt)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        s = sum((1 / h) * np.sin(h * ph) * (1.6 if 5 <= h <= 7 or 18 <= h <= 22 else 1) for h in range(1, 30))
        env = np.sin(np.pi * np.linspace(0, 1, len(tt))) ** 0.5
        y[i0:i1] += 0.25 * s / 8 * env
        pos += ln + RNG.uniform(0.3, 0.9)
    y += RNG.standard_normal(len(y)) * 10 ** (noise_db / 20)
    return y[None].astype(np.float32)


def click():
    x = np.zeros(int(0.2 * SR), np.float32)
    x[0] = 0.9
    x[1:240] = 0.5 * np.exp(-np.arange(239) / 40)
    return np.vstack([x, x])


def test_engine():
    d = pathlib.Path(tempfile.mkdtemp(prefix="ase-test-"))
    lib, cat_dir = d / "lib", d / "catalogs"
    lib.mkdir()
    a = music(40, 120, 261.6)
    L.write_wav(lib / "a_match_120.wav", a, SR)
    L.write_wav(lib / "b_dark_90.wav", music(40, 90, 110, minor=True), SR)
    L.write_wav(lib / "c_bright_120.wav", music(40, 120, 330, bright=0.4), SR)
    L.write_wav(lib / "d_half_60.wav", music(40, 60, 261.6), SR)

    # 02 indexer
    out = run(SCRIPTS / "02_bgm_indexer.py", "--library", lib, "--index", cat_dir / "bgm_index.json", "--embed", "feat")
    assert last_json(out.splitlines()[-1])["tracks"] == 4
    out = run(SCRIPTS / "02_bgm_indexer.py", "--library", lib, "--index", cat_dir / "bgm_index.json", "--embed", "feat")
    assert last_json(out.splitlines()[-1])["skipped"] == 4, "indexer harus inkremental"

    # reference: VO over music, BGM dropped -20 dB at 10-16 s
    vo = voice(30)
    bgm = music(30, 120, 261.6) * 0.3
    bgm[:, 10 * SR:16 * SR] *= 0.1
    ref_dir = d / "ref"
    ref_dir.mkdir()
    L.write_wav(ref_dir / "vocals.wav", np.vstack([vo, vo]), SR)
    L.write_wav(ref_dir / "bgm.wav", bgm, SR)
    L.write_wav(ref_dir / "ref_video.wav", np.vstack([vo, vo]) + bgm, SR)
    out = run(SCRIPTS / "01_ref_deconstructor.py", ref_dir / "ref_video.wav", "--stems", ref_dir / "vocals.wav",
              ref_dir / "bgm.wav", "--catalog", cat_dir / "audio_ref_catalog.json", "--work", d / "work",
              "--embed", "feat")
    cat = json.loads((cat_dir / "audio_ref_catalog.json").read_text())
    e = cat["entries"][0]
    assert abs(e["bgm"]["bpm"] - 120) < 3, e["bgm"]["bpm"]
    assert any(9 <= dr["t"] <= 11 and dr["drop_db"] >= 15 for dr in e["dynamics"]["drops"]), e["dynamics"]["drops"]
    assert e["vo"]["present"] and e["mix"]["vo_over_bgm_db"] is not None
    assert e["notes"], "catatan dinamika kosong"

    # 03 matcher
    out = run(SCRIPTS / "03_bgm_matcher.py", "--ref", e["id"], "--catalog", cat_dir / "audio_ref_catalog.json",
              "--index", cat_dir / "bgm_index.json", "--duration", 20)
    m = last_json(out)
    titles = [c["title"] for c in m["candidates"]]
    assert titles[0] == "a_match_120", titles
    assert "b_dark_90" not in titles, "90 bpm harus gugur di filter ±12 %"
    half = next(c for c in m["candidates"] if c["title"] == "d_half_60")
    assert half["tempo_relation"] == "0.5x"
    c = next(c for c in m["candidates"] if c["title"] == "c_bright_120")
    if m["vo_heavy"]:
        assert c["mid_penalty"] > 0, "track padat 1–4 kHz harus kena penalti"

    # 04 VO master
    raw = voice(20, noise_db=-42) * 0.3
    L.write_wav(d / "vo_raw.wav", raw, SR)
    rep = last_json(run(SCRIPTS / "04_vo_studio_master.py", d / "vo_raw.wav", "--out", d / "vo_clean.wav",
                        "--denoise", "spectral"))
    assert abs(rep["output_lufs"] + 16) <= 0.5, rep
    assert rep["output_true_peak_db"] <= -0.9, rep
    gain = rep["output_lufs"] - rep["input_lufs"]
    assert rep["output_noise_floor_db"] - gain < rep["input_noise_floor_db"] - 6, "denoise harus menurunkan lantai bising"

    # 05 mixer (VO with a 3 s pause at 6-9 s so ducking release is measurable)
    vc, _ = L.read_wav(d / "vo_clean.wav", mono=True)
    vc[:, 6 * SR:9 * SR] = 0
    L.write_wav(d / "vo_gap.wav", vc, SR)
    L.write_wav(d / "click.wav", click(), SR)
    plan = {
        "version": "1.0", "project": "uji", "reference_id": e["id"], "duration_s": 20,
        "rationale": "uji sintetis: drop di 10 dtk meniru referensi, click di 12.345",
        "output": {"path": "out/mix.wav", "target_lufs": -16, "true_peak_db": -1},
        "vo": {"path": "vo_gap.wav"},
        "bgm": {"path": str(lib / "a_match_120.wav"), "source_start_s": 2.0, "target_below_vo_db": 12},
        "ducking": {"depth_db": -8},
        "eq_carving": {"depth_db": -4},
        "bgm_automation": [{"t_s": 14, "action": "cut", "reason": "hening sebelum punchline"},
                           {"t_s": 16, "action": "restore", "reason": "kembali"}],
        "sfx": [{"t_s": 12.345, "file": "click.wav", "gain_db": -3, "reason": "klik UI"}],
    }
    (d / "plan.json").write_text(json.dumps(plan))
    bad = dict(plan, sfx=[{"t_s": 1, "file": "nope.wav", "reason": "file hilang"}])
    (d / "bad.json").write_text(json.dumps(bad))
    r = subprocess.run([sys.executable, SCRIPTS / "05_dynamic_mixer.py", d / "bad.json", "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "nope.wav" in r.stdout
    rep = last_json(run(SCRIPTS / "05_dynamic_mixer.py", d / "plan.json"))
    ms = rep["measured"]
    assert abs(ms["lufs"] + 16) <= 0.5 and ms["true_peak_db"] <= -0.9, ms
    assert abs(ms["vo_over_bgm_db_in_speech"] - 12) <= 1.0, ms
    assert ms["bgm_gap_minus_speech_db"] > 0, ms
    sfx, _ = L.read_wav(d / "out" / "stem_sfx.wav")
    onset = int(np.argmax(np.abs(sfx[0]) > 1e-4))
    assert abs(onset - round(12.345 * SR)) <= 1, onset
    mus, _ = L.read_wav(d / "out" / "stem_music.wav")
    cut = mus[:, int(14.1 * SR):int(15.9 * SR)]
    assert np.max(np.abs(cut)) < 1e-4, "BGM harus senyap di area cut"
    _, cm = L.rms_curve(mus[:, int(7.5 * SR):int(8.9 * SR)], SR, 1.4)
    vmask = L.frames_to_samples(L.activity(vc, SR)[0].astype(float), int(0.01 * SR), mus.shape[1]) > 0.5
    vmask[int(14 * SR):int(16.5 * SR)] = False
    speech_db = 10 * np.log10(np.mean(mus.mean(0)[vmask] ** 2))
    assert cm[0] - speech_db > 6, (cm[0], speech_db)  # -8 dB duck released in the long pause
    print(f"OK  {d}")


if __name__ == "__main__":
    test_engine()
