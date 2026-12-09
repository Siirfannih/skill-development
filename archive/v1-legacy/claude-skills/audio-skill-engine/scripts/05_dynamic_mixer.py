#!/usr/bin/env python3
"""Modul D: eksekutor audio_plan.json — EQ carving dinamis, auto-ducking, drop/cut BGM, SFX per milidetik, master -16 LUFS / -1 dBTP.

  python 05_dynamic_mixer.py audio_plan.json            tulis mix + stem (stem_vo/stem_music/stem_sfx) + laporan .json
  python 05_dynamic_mixer.py audio_plan.json --check    hanya validasi plan terhadap schema dan cek file

Saat VO bicara (envelope vo_clean.wav, attack 150 ms / release 400 ms): BGM turun depth_db dan pita 1–3,5 kHz-nya
dipotong depth_db lagi (bandpass fase-nol, jadi tidak ada comb). Level dasar BGM diatur supaya saat VO bicara BGM
duduk target_below_vo_db di bawah VO (bawaan: rasio dari katalog referensi). Stem bisa langsung masuk kit QA
motion-graphic (mix_check.py, audio_phone.py).
"""
import argparse
import json
import pathlib
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ase_lib as L  # noqa: E402

FRAME = 0.01
GATE = (7.0, 11.0)  # motion-graphic mix_check wants music 6-12 dB under VO; 1 dB margin for meter differences
AUTO_DEFAULT = {"drop": (-18.0, 250), "cut": (-80.0, 15), "restore": (0.0, 400), "set": (0.0, 250)}


def validate(plan, base):
    import jsonschema
    schema = json.loads(L.SCHEMA.read_text())
    errs = sorted(jsonschema.Draft202012Validator(schema).iter_errors(plan), key=lambda e: list(e.path))
    probs = [f"{'/'.join(map(str, e.path)) or '(root)'}: {e.message}" for e in errs]
    for k in ("vo", "bgm"):
        path = (plan.get(k) or {}).get("path")
        if path and not L.resolve(path, base).exists():
            probs.append(f"{k}.path tidak ada: {path}")
    dur = plan.get("duration_s", float("inf"))
    for i, s in enumerate(plan.get("sfx") or []):
        if isinstance(s, dict) and s.get("file") and not sfx_path(s["file"], base).exists():
            probs.append(f"sfx[{i}].file tidak ada: {s['file']}")
        if isinstance(s, dict) and isinstance(s.get("t_s"), (int, float)) and s["t_s"] > dur:
            probs.append(f"sfx[{i}].t_s {s['t_s']} melewati duration_s")
    for i, a in enumerate(plan.get("bgm_automation") or []):
        if isinstance(a, dict) and isinstance(a.get("t_s"), (int, float)) and a["t_s"] > dur:
            probs.append(f"bgm_automation[{i}].t_s melewati duration_s")
    return probs


def sfx_path(f, base):
    p = L.resolve(f, base)
    return p if p.exists() else L.DATA / "sfx_library" / f


def fit(x, n, offset=0):
    out = np.zeros((2, n), np.float32)
    if x.shape[0] == 1:
        x = np.vstack([x, x])
    if offset < 0:
        x, offset = x[:, -offset:], 0
    m = max(0, min(n - offset, x.shape[1]))
    out[:, offset:offset + m] = x[:, :m]
    return out


def looped(x, n, sr, xfade_s=2.0):
    """Repeat x until n samples with equal-power crossfades."""
    if x.shape[1] >= n:
        return x[:, :n]
    xf = min(int(xfade_s * sr), x.shape[1] // 4)
    out = x.copy()
    ramp = np.linspace(0, np.pi / 2, xf, dtype=np.float32)
    fin, fout = np.sin(ramp), np.cos(ramp)
    while out.shape[1] < n:
        head = out[:, :-xf] if xf else out
        mid = out[:, -xf:] * fout + x[:, :xf] * fin if xf else np.zeros((2, 0), np.float32)
        out = np.concatenate([head, mid, x[:, xf:]], axis=1)
    return out[:, :n]


def automation_db(events, n, sr):
    env = np.zeros(n, np.float32)
    cur = 0.0
    for ev in sorted(events, key=lambda e: e["t_s"]):
        tgt, ramp = AUTO_DEFAULT[ev["action"]]
        if ev["action"] in ("drop", "set") and "gain_db" in ev:
            tgt = ev["gain_db"]
        ramp = ev.get("ramp_ms", ramp)
        i0 = min(n, int(round(ev["t_s"] * sr)))
        i1 = min(n, i0 + int(round(ramp / 1000 * sr)))
        if i1 > i0:
            env[i0:i1] = np.linspace(cur, tgt, i1 - i0, endpoint=False)
        env[i1:] = tgt
        cur = tgt
    amp = (10 ** (env / 20)).astype(np.float32)
    amp[env <= -79.9] = 0.0
    return env, amp


def place_sfx(s, base, n, sr):
    x, _ = L.read_wav(sfx_path(s["file"], base), sr=sr)
    if s.get("trim_s"):
        k = min(x.shape[1], int(s["trim_s"] * sr))
        x = x[:, :k].copy()
        f = min(k, int(0.03 * sr))
        x[:, k - f:] *= np.linspace(1, 0, f, dtype=np.float32)
    x = x * np.float32(10 ** (s.get("gain_db", -6) / 20))
    pan = s.get("pan", 0.0)
    th = (pan + 1) * np.pi / 4
    x = np.vstack([x[0] * np.cos(th) * np.sqrt(2), x[1] * np.sin(th) * np.sqrt(2)]).astype(np.float32)
    at = int(round(s["t_s"] * sr))
    if s.get("align") == "peak":
        at -= int(np.argmax(np.abs(x).max(axis=0)))
    return fit(x, n, at), at


def rms_db_where(x, mask):
    if not mask.any():
        return None
    m = np.atleast_2d(x).mean(axis=0)[mask]
    return float(10 * np.log10(np.mean(m ** 2) + 1e-12))


def mix(plan, base, args):
    from scipy.signal import butter, sosfiltfilt
    out_cfg = plan["output"]
    sr = out_cfg.get("sample_rate", 48000)
    n = int(round(plan["duration_s"] * sr))
    rep = {"plan": str(args.plan), "sample_rate": sr, "duration_s": plan["duration_s"]}

    vo_cfg = plan["vo"]
    vo, _ = L.read_wav(L.resolve(vo_cfg["path"], base), sr=sr)
    vo = fit(vo * np.float32(10 ** (vo_cfg.get("gain_db", 0) / 20)), n, int(round(vo_cfg.get("offset_s", 0) * sr)))

    b = plan["bgm"]
    bgm, _ = L.read_wav(L.resolve(b["path"], base), sr=sr)
    bgm = bgm[:, int(round(b.get("source_start_s", 0) * sr)):]
    short = bgm.shape[1] < n
    if short and not b.get("loop", False):
        raise SystemExit(f"BGM dari source_start_s hanya {bgm.shape[1] / sr:.1f} dtk < duration_s {plan['duration_s']}: "
                         "pilih segmen/track lain, atau set bgm.loop true dan sebut alasannya di rationale")
    rep["bgm_looped"] = bool(short)
    bgm = looped(bgm, n, sr) if short else bgm
    bgm = fit(bgm, n)
    fi, fo = int(b.get("fade_in_ms", 300) / 1000 * sr), int(b.get("fade_out_ms", 1500) / 1000 * sr)
    if fi:
        bgm[:, :fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    if fo:
        bgm[:, n - fo:] *= np.linspace(1, 0, fo, dtype=np.float32)

    on, hop = L.activity(vo, sr, FRAME)
    on_s = L.frames_to_samples(on.astype(float), hop, n) > 0.5
    duck = plan.get("ducking", {})
    g = L.smooth_gain(on, FRAME, duck.get("attack_ms", 150), duck.get("release_ms", 400))
    g_s = L.frames_to_samples(g, hop, n).astype(np.float32)

    carve = plan.get("eq_carving", {})
    if carve.get("enabled", True):
        lo, hi = carve.get("low_hz", 1000), carve.get("high_hz", 3500)
        sos = butter(2, [lo, hi], btype="bandpass", fs=sr, output="sos")
        band = sosfiltfilt(sos, bgm, axis=1).astype(np.float32)
        k = np.float32(10 ** (carve.get("depth_db", -4) / 20) - 1)
        bgm = bgm + k * g_s * band
        rep["eq_carving"] = {"band_hz": [lo, hi], "depth_db": carve.get("depth_db", -4)}

    if duck.get("enabled", True):
        bgm = bgm * (10 ** (duck.get("depth_db", -8) * g_s / 20)).astype(np.float32)
        rep["ducking"] = {"depth_db": duck.get("depth_db", -8), "attack_ms": duck.get("attack_ms", 150),
                          "release_ms": duck.get("release_ms", 400)}

    env_db, amp = automation_db(plan.get("bgm_automation", []), n, sr)
    bgm = bgm * amp

    target = b.get("target_below_vo_db")
    src = "plan"
    if target is None:
        cat = L.load_json(args.catalog, {"entries": []})
        e = next((x for x in cat["entries"] if x["id"] == plan["reference_id"]), None)
        target = (e or {}).get("mix", {}).get("vo_over_bgm_db")
        src = f"katalog {plan['reference_id']}" if target is not None else "bawaan"
        if target is not None and not GATE[0] <= target <= GATE[1]:
            src += f" ({target} dB dijepit ke rentang gerbang mix_check {GATE[0]}–{GATE[1]})"
        target = float(np.clip(target, *GATE)) if target is not None else 10.0
    speech = on_s & (env_db > -40)
    vo_db, bgm_db = rms_db_where(vo, speech), rms_db_where(bgm, speech)
    if vo_db is not None and bgm_db is not None and bgm_db > -100:
        base_gain = (vo_db - target) - bgm_db
    else:
        base_gain = -22.0 - L.lufs(bgm, sr)
    bgm = bgm * np.float32(10 ** (base_gain / 20))
    rep["bgm_level"] = {"target_below_vo_db": round(target, 1), "source": src, "base_gain_db": round(base_gain, 2)}
    if not GATE[0] <= target <= GATE[1]:
        rep["warning"] = f"target_below_vo_db {target} di luar {GATE[0]}–{GATE[1]}: mix_check akan GAGAL kecuali pemilik mengizinkan"
    rep["bgm_automation"] = sorted(plan.get("bgm_automation", []), key=lambda e: e["t_s"])

    sfx = np.zeros((2, n), np.float32)
    placed = []
    for s in plan.get("sfx", []):
        x, at = place_sfx(s, base, n, sr)
        sfx += x
        placed.append({"t_s": s["t_s"], "sample": at, "file": s["file"], "align": s.get("align", "start")})
    rep["sfx"] = placed

    pre = vo + bgm + sfx
    master, lv = L.master_loudness(pre, sr, out_cfg.get("target_lufs", -16), out_cfg.get("true_peak_db", -1))
    gain = np.float32(10 ** ((lv["lufs"] - L.lufs(pre, sr)) / 20))
    out = L.resolve(out_cfg["path"], base)
    stems = L.resolve(out_cfg.get("stems_dir", str(pathlib.Path(out_cfg["path"]).parent)), base)
    L.write_wav(out, master, sr)
    for name, x in (("stem_vo", vo), ("stem_music", bgm), ("stem_sfx", sfx)):
        L.write_wav(stems / f"{name}.wav", x * gain, sr)

    v, m = rms_db_where(vo, speech), rms_db_where(bgm, speech)
    gaps = (~on_s) & (env_db > -40)
    mg = rms_db_where(bgm, gaps)
    rep["measured"] = {**lv, "vo_over_bgm_db_in_speech": round(v - m, 1) if v is not None and m is not None else None,
                       "bgm_gap_minus_speech_db": round(mg - m, 1) if mg is not None and m is not None else None,
                       "vo_active_share": round(float(on_s.mean()), 3)}
    rep["output"] = str(out)
    rep["stems_dir"] = str(stems)

    if out_cfg.get("video"):
        vid = L.resolve(out_cfg["video"], base)
        vout = L.resolve(out_cfg.get("video_out", str(pathlib.Path(out_cfg["path"]).with_suffix(".mp4"))), base)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vid), "-i", str(out), "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", str(vout)], check=True)
        rep["video_out"] = str(vout)
    out.with_suffix(".json").write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n")
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--catalog", default=str(L.REF_CATALOG), help="untuk target_below_vo_db bawaan dari referensi")
    args = ap.parse_args()
    plan_p = pathlib.Path(args.plan).resolve()
    plan = json.loads(plan_p.read_text())
    base = plan_p.parent
    probs = validate(plan, base)
    if probs:
        print("PLAN DITOLAK:\n- " + "\n- ".join(probs))
        sys.exit(2)
    if args.check:
        print("plan OK")
        return
    print(json.dumps(mix(plan, base, args), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
