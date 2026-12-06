#!/usr/bin/env python3
"""Modul C: studio voice enhancer — VO mentah (mic biasa, ruang bergema) -> vo_clean.wav yang bersih, hangat, stabil, -16 LUFS / -1 dBTP.

  python 04_vo_studio_master.py vo_mentah.wav                       -> vo_mentah_clean.wav + laporan .json
  python 04_vo_studio_master.py rekaman.mp4 --out vo_clean.wav --denoise spectral
  python 04_vo_studio_master.py vo.wav --plan audio_plan.json       pakai override di blok "vo_master"

Rantai: denoise/dereverb AI (DeepFilterNet3 atau Resemble Enhance bila terpasang; cadangan: spectral gating bawaan)
-> pedalboard: HPF 80 Hz, dip 300–400 Hz, presence +2 dB 3–5 kHz, kompresor 3:1 @ -18 dB, pitch (opsional)
-> gate jeda (expander -15 dB, lookahead 30 ms) supaya lantai bising di jeda <= -55 dBFS
-> pyloudnorm -16 LUFS + limiter true-peak -1 dBTP. Bawaan spectral tidak menghapus gema; untuk dereverb pasang DeepFilterNet/Resemble.
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ase_lib as L  # noqa: E402

SR = 48000
DEFAULTS = {"denoise": "auto", "hpf_hz": 80, "mud_hz": 350, "mud_db": -2.5, "presence_hz": 4000, "presence_db": 2.0,
            "comp_threshold_db": -18, "comp_ratio": 3.0, "pitch_semitones": 0, "gate_db": 15, "target_lufs": -16.0}


def have_deepfilter():
    if shutil.which("deepFilter"):
        return True
    try:
        import df.enhance  # noqa: F401
        return True
    except Exception:
        return False


def denoise_deepfilter(x, work):
    src, outdir = work / "dn_in.wav", work / "dn_out"
    L.write_wav(src, x, SR, "PCM_16")
    outdir.mkdir(exist_ok=True)
    cmd = ["deepFilter"] if shutil.which("deepFilter") else [sys.executable, "-m", "df.enhance"]
    subprocess.run(cmd + [str(src), "-o", str(outdir)], check=True, capture_output=True)
    got = sorted(outdir.glob("*.wav"))
    if not got:
        raise RuntimeError("DeepFilterNet tidak menulis output")
    return L.read_wav(got[0], sr=SR, mono=True)[0]


def denoise_resemble(x, work):
    ind, outd = work / "re_in", work / "re_out"
    ind.mkdir(exist_ok=True)
    outd.mkdir(exist_ok=True)
    L.write_wav(ind / "vo.wav", x, SR, "PCM_16")
    subprocess.run(["resemble-enhance", str(ind), str(outd), "--device", "cpu"], check=True, capture_output=True)
    return L.read_wav(outd / "vo.wav", sr=SR, mono=True)[0]


def denoise_spectral(x, reduce_db=18.0):
    """Spectral gating: per-bin threshold = 95th percentile of the quietest 10 % of frames; bins under it are
    pulled down reduce_db, bins at 2x the threshold pass; mask smoothed over 3 bins x 5 frames against warble."""
    from scipy.ndimage import uniform_filter
    from scipy.signal import istft, stft
    y = x[0]
    f, t, Z = stft(y, SR, nperseg=2048, noverlap=1536)
    mag = np.abs(Z)
    e = mag.mean(axis=0)
    quiet = e <= np.percentile(e, 10)
    ref = mag[:, quiet] if quiet.sum() >= 5 else mag
    thr = np.percentile(ref, 95, axis=1, keepdims=True)
    floor = 10 ** (-reduce_db / 20)
    mask = np.clip(mag / (thr + 1e-12) - 1.0, 0.0, 1.0)
    mask = np.maximum(uniform_filter(mask, size=(3, 5)), floor)
    _, out = istft(Z * mask, SR, nperseg=2048, noverlap=1536)
    out = out[:len(y)]
    if len(out) < len(y):
        out = np.pad(out, (0, len(y) - len(out)))
    return out[None].astype(np.float32)


def gap_gate(x, depth_db):
    """Downward expander for pauses: anything under speech-20 dB (the QA kit's pause definition) is pulled down
    depth_db; 30 ms lookahead keeps consonant onsets, 150 ms hold + 120 ms release keep word tails."""
    if depth_db <= 0:
        return x
    on, hop = L.activity(x, SR, 0.01, rel_db=-20.0, hold_s=0.15)
    on = on | np.concatenate([on[3:], np.zeros(3, bool)])
    g = L.smooth_gain(on, 0.01, attack_ms=5, release_ms=120)
    fl = 10 ** (-depth_db / 20)
    return x * (fl + (1 - fl) * L.frames_to_samples(g, hop, x.shape[1])).astype(np.float32)


def pause_floor_db(x):
    """Same measure as motion-graphic mix_check (lantai_jeda): median 50 ms level in runs >= 300 ms under p95-20 dB,
    100 ms edges dropped, digital silence ignored. The QA gate fails above -55 dBFS."""
    m = x.mean(axis=0)
    f = int(0.05 * SR)
    r = np.array([10 * np.log10(np.mean(m[i:i + f] ** 2) + 1e-20) for i in range(0, len(m) - f, f)])
    if not len(r):
        return None
    low = r < np.percentile(r, 95) - 20
    vals, i = [], 0
    while i < len(r):
        if not low[i]:
            i += 1
            continue
        j = i
        while j < len(r) and low[j]:
            j += 1
        if j - i >= 6 and j - i - 4 > 0:
            vals.append(r[i + 2:j - 2])
        i = j
    if not vals:
        return None
    v = np.concatenate(vals)
    v = v[v > -90]
    return round(float(np.median(v)), 1) if len(v) else None


def noise_floor_db(x):
    _, c = L.rms_curve(x, SR, 0.05)
    return round(float(np.percentile(c, 10)), 1)


def run(src, out, p, work):
    import pedalboard as pb
    x = L.decode(src, sr=SR, mono=True)
    rep = {"input": str(src), "input_lufs": round(L.lufs(x, SR), 1), "input_noise_floor_db": noise_floor_db(x)}

    mode = p["denoise"]
    if mode == "auto":
        mode = "deepfilternet" if have_deepfilter() else "resemble" if shutil.which("resemble-enhance") else "spectral"
    if mode == "deepfilternet":
        x = denoise_deepfilter(x, work)
    elif mode == "resemble":
        x = denoise_resemble(x, work)
    elif mode == "spectral":
        x = denoise_spectral(x)
    rep["denoise"] = mode

    # Pre-gain to -20 LUFS so the compressor threshold means the same thing for every recording.
    cur = L.lufs(x, SR)
    if cur > -69:
        x = x * np.float32(10 ** ((-20 - cur) / 20))
    chain = [pb.HighpassFilter(cutoff_frequency_hz=p["hpf_hz"]),
             pb.PeakFilter(cutoff_frequency_hz=p["mud_hz"], gain_db=p["mud_db"], q=1.2),
             pb.PeakFilter(cutoff_frequency_hz=p["presence_hz"], gain_db=p["presence_db"], q=0.8),
             pb.Compressor(threshold_db=p["comp_threshold_db"], ratio=p["comp_ratio"], attack_ms=8, release_ms=120)]
    if p["pitch_semitones"]:
        chain.append(pb.PitchShift(semitones=p["pitch_semitones"]))
    x = pb.Pedalboard(chain)(x.astype(np.float32), SR)
    x = gap_gate(x, p["gate_db"])
    x, lv = L.master_loudness(x, SR, p["target_lufs"], -1.0)
    L.write_wav(out, x, SR)
    rep.update({"output": str(out), "output_lufs": lv["lufs"], "output_true_peak_db": lv["true_peak_db"],
                "output_noise_floor_db": noise_floor_db(x), "output_pause_floor_db": pause_floor_db(x), "params": p})
    if rep["output_pause_floor_db"] is not None and rep["output_pause_floor_db"] > -55:
        rep["warning"] = "lantai jeda > -55 dBFS: naikkan gate_db atau pakai --denoise deepfilternet"
    pathlib.Path(out).with_suffix(".json").write_text(json.dumps(rep, indent=2) + "\n")
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--out")
    ap.add_argument("--plan", help="audio_plan.json; blok vo_master menimpa bawaan")
    ap.add_argument("--denoise", choices=["auto", "deepfilternet", "resemble", "spectral", "none"])
    ap.add_argument("--pitch", type=float, help="semitone")
    ap.add_argument("--target-lufs", type=float)
    args = ap.parse_args()

    p = dict(DEFAULTS)
    if args.plan:
        p.update(json.loads(pathlib.Path(args.plan).read_text()).get("vo_master", {}))
    for k, v in (("denoise", args.denoise), ("pitch_semitones", args.pitch), ("target_lufs", args.target_lufs)):
        if v is not None:
            p[k] = v
    src = pathlib.Path(args.input)
    out = pathlib.Path(args.out) if args.out else src.with_name(src.stem + "_clean.wav")
    work = pathlib.Path(L.tmpdir("ase-vo-"))
    try:
        rep = run(src, out, p, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
