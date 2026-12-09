"""Shared helpers for the audio-skill-engine scripts: decoding, levels, VO activity, key, embeddings, loudness."""
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

import numpy as np

ENGINE = pathlib.Path(__file__).resolve().parents[1]
DATA = ENGINE / "data"
CATALOGS = DATA / "catalogs"
REF_CATALOG = CATALOGS / "audio_ref_catalog.json"
BGM_INDEX = CATALOGS / "bgm_index.json"
VECTORS = CATALOGS / "vectors"
SCHEMA = ENGINE / "schemas" / "audio_plan.schema.json"

AUDIO_EXT = {".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".opus", ".aif", ".aiff"}
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}

CLAP_MODEL = os.environ.get("ASE_CLAP_MODEL", "laion/larger_clap_music")
CLAP_SR = 48000


# ---------- io ----------

def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "x"


def file_id(path):
    """Stable id: slug of the stem plus a short content hash (survives moving the library; same-named files differ)."""
    p = pathlib.Path(path)
    h = hashlib.sha1(str(p.stat().st_size).encode())
    with open(p, "rb") as f:
        h.update(f.read(1 << 20))
    return f"{slug(p.stem)[:48]}-{h.hexdigest()[:6]}"


def need(tool):
    if shutil.which(tool) is None:
        raise SystemExit(f"{tool} tidak ada di PATH")


def decode(path, sr=44100, mono=False):
    """Decode any audio/video file to float32 [channels, samples] with ffmpeg."""
    need("ffmpeg")
    ch = 1 if mono else 2
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", str(ch), "-ar", str(sr),
           "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).T.copy()
    return x


def extract_wav(src, dst, sr=44100):
    need("ffmpeg")
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(src), "-vn", "-ac", "2", "-ar", str(sr),
                    "-c:a", "pcm_s16le", str(dst)], check=True)


def write_wav(path, x, sr, subtype="PCM_24"):
    import soundfile as sf
    x = np.atleast_2d(x)
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), x.T, sr, subtype=subtype)


def read_wav(path, sr=None, mono=False):
    """Read with soundfile when possible (exact samples), else ffmpeg."""
    import soundfile as sf
    try:
        x, fsr = sf.read(str(path), dtype="float32", always_2d=True)
        x = x.T
        if sr and fsr != sr:
            import librosa
            x = librosa.resample(x, orig_sr=fsr, target_sr=sr)
            fsr = sr
        if mono:
            x = x.mean(axis=0, keepdims=True)
        elif x.shape[0] == 1:
            x = np.vstack([x, x])
        return x.astype(np.float32), fsr
    except Exception:
        sr = sr or 44100
        return decode(path, sr=sr, mono=mono), sr


def load_json(path, default):
    p = pathlib.Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text())


def save_json(path, obj):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(p)


def rel_or_abs(path, base):
    try:
        return str(pathlib.Path(path).resolve().relative_to(pathlib.Path(base).resolve()))
    except ValueError:
        return str(pathlib.Path(path).resolve())


def resolve(path, base):
    p = pathlib.Path(path)
    return p if p.is_absolute() else (pathlib.Path(base) / p)


# ---------- levels ----------

def db(x, floor=-120.0):
    return np.maximum(20 * np.log10(np.maximum(np.abs(x), 1e-12)), floor)


def rms_curve(x, sr, hop_s=0.5, win_s=None):
    """RMS in dBFS per hop (mono mix). Returns (times, dB)."""
    m = np.atleast_2d(x).mean(axis=0)
    hop = max(1, int(round(hop_s * sr)))
    win = int(round((win_s or hop_s) * sr))
    n = max(1, int(np.ceil(len(m) / hop)))
    out = np.empty(n)
    for i in range(n):
        seg = m[i * hop:i * hop + win]
        out[i] = 10 * np.log10(np.mean(seg ** 2) + 1e-12) if len(seg) else -120.0
    return np.arange(n) * hop_s, np.maximum(out, -120.0)


def band_ratio(y, sr, lo=1000, hi=4000):
    """Share of spectral energy between lo and hi Hz (0..1)."""
    import librosa
    S = np.abs(librosa.stft(y, n_fft=4096, hop_length=2048)) ** 2
    f = librosa.fft_frequencies(sr=sr, n_fft=4096)
    tot = S[(f >= 40) & (f <= 16000)].sum() + 1e-12
    return float(S[(f >= lo) & (f <= hi)].sum() / tot)


def activity(x, sr, frame_s=0.01, rel_db=-30.0, abs_floor_db=-50.0, hold_s=0.2):
    """Binary speech/vo activity per frame. Threshold = max(abs floor, loud reference + rel_db), then hold."""
    m = np.atleast_2d(x).mean(axis=0)
    hop = max(1, int(round(frame_s * sr)))
    n = len(m) // hop
    if n == 0:
        return np.zeros(0, bool), hop
    fr = m[:n * hop].reshape(n, hop)
    lv = 10 * np.log10(np.mean(fr ** 2, axis=1) + 1e-12)
    ref = np.percentile(lv, 95)
    noise = np.percentile(lv, 10)
    thr = min(max(abs_floor_db, ref + rel_db, noise + 8), ref - 6)  # above the noise floor, under the speech
    on = lv > thr
    hold = int(round(hold_s / frame_s))
    if hold > 0 and on.any():
        idx = np.flatnonzero(on)
        out = np.zeros_like(on)
        for i in idx:
            out[i:i + hold + 1] = True
        on = out[:n]
    return on, hop


def smooth_gain(on, frame_s, attack_ms, release_ms):
    """One-pole attack/release follower on a 0/1 activity track -> 0..1 per frame."""
    a = np.exp(-frame_s / max(attack_ms / 1000, 1e-4))
    r = np.exp(-frame_s / max(release_ms / 1000, 1e-4))
    g = np.zeros(len(on))
    v = 0.0
    for i, t in enumerate(on.astype(float)):
        c = a if t > v else r
        v = c * v + (1 - c) * t
        g[i] = v
    return g


def frames_to_samples(curve, hop, n):
    """Linear-interpolate a per-frame curve to per-sample length n."""
    if len(curve) == 0:
        return np.zeros(n)
    xs = (np.arange(len(curve)) + 0.5) * hop
    return np.interp(np.arange(n), xs, curve)


# ---------- loudness ----------

def lufs(x, sr):
    import pyloudnorm as pyln
    m = pyln.Meter(sr)
    data = np.atleast_2d(x).T
    if data.shape[0] < int(0.4 * sr):
        return -70.0
    v = m.integrated_loudness(data)
    return float(v) if np.isfinite(v) else -70.0


def true_peak_db(x, sr, over=4):
    from scipy.signal import resample_poly
    y = resample_poly(np.atleast_2d(x), over, 1, axis=1)
    return float(db(np.max(np.abs(y)) + 1e-12))


def tp_limit(x, sr, ceiling_db=-1.0, lookahead_ms=5.0, release_ms=80.0):
    """Lookahead true-peak limiter (4x oversampled peak detection), no makeup gain.
    pedalboard.Limiter is not used: it adds makeup gain (threshold maps to 0 dBFS) and is sample-peak only."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    from scipy.signal import resample_poly
    x = np.atleast_2d(x).astype(np.float32)
    n = x.shape[1]
    ceil = 10 ** (ceiling_db / 20)
    up = np.abs(resample_poly(x, 4, 1, axis=1)).max(axis=0)
    up = np.pad(up, (0, max(0, 4 * n - len(up))))[:4 * n].reshape(n, 4).max(axis=1)
    pk = np.maximum(up, np.abs(x).max(axis=0))
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    if need.min() >= 1.0:
        return x
    la = max(1, int(lookahead_ms * sr / 1000))
    g1 = minimum_filter1d(need, size=2 * la + 1)
    g = np.minimum(uniform_filter1d(g1, size=la), uniform_filter1d(g1, size=max(la, int(release_ms * sr / 1000))))
    y = x * g.astype(np.float32)
    over = true_peak_db(y, sr) - ceiling_db
    if over > 0:
        y = y * np.float32(10 ** (-(over + 0.02) / 20))
    return y


def master_loudness(x, sr, target_lufs=-16.0, tp_db=-1.0, passes=4):
    """Gain to target LUFS, then true-peak limit. Repeats so limiting does not leave the level short."""
    x = np.atleast_2d(x).astype(np.float32)
    src = x
    gain_db = 0.0
    for _ in range(passes):
        cur = lufs(x, sr)
        if cur <= -69:
            break
        gain_db += target_lufs - cur
        x = tp_limit(src * np.float32(10 ** (gain_db / 20)), sr, tp_db)
        if abs(lufs(x, sr) - target_lufs) < 0.2:
            break
    return x, {"lufs": round(lufs(x, sr), 2), "true_peak_db": round(true_peak_db(x, sr), 2)}


# ---------- music descriptors ----------

_MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
_NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def estimate_key(y, sr):
    """Krumhansl-Schmuckler on mean CQT chroma. Returns (label, confidence)."""
    import librosa
    c = librosa.feature.chroma_cqt(y=y, sr=sr).mean(axis=1)
    best, score, scores = None, -2, []
    for i in range(12):
        for name, prof in (("major", _MAJ), ("minor", _MIN)):
            r = np.corrcoef(np.roll(prof, i), c)[0, 1]
            scores.append(r)
            if r > score:
                best, score = f"{_NOTES[i]} {name}", r
    s = sorted(scores, reverse=True)
    return best, round(float(s[0] - s[1]), 3)


def tempo(y, sr):
    import librosa
    t, beats = librosa.beat.beat_track(y=y, sr=sr)
    t = float(np.atleast_1d(t)[0])
    return round(t, 1), librosa.frames_to_time(beats, sr=sr)


def centroid(y, sr):
    import librosa
    return round(float(np.median(librosa.feature.spectral_centroid(y=y, sr=sr))), 1)


def segments_by_energy(times, curve_db, min_len_s=2.0):
    """Label each hop high/mid/low/silent relative to the track's own 90th percentile, merge runs."""
    if len(curve_db) == 0:
        return []
    from scipy.ndimage import median_filter
    c = median_filter(curve_db, size=5, mode="nearest")
    top = np.percentile(c, 90)
    lab = np.where(c < top - 30, "diam", np.where(c < top - 12, "rendah", np.where(c < top - 5, "sedang", "tinggi")))
    hop = times[1] - times[0] if len(times) > 1 else 0.5
    segs = []
    for i, l in enumerate(lab):
        if segs and segs[-1]["level"] == l:
            segs[-1]["end"] = round(times[i] + hop, 2)
        else:
            segs.append({"start": round(times[i], 2), "end": round(times[i] + hop, 2), "level": str(l)})
    merged = []
    for s in segs:
        if merged and (s["end"] - s["start"] < min_len_s):
            merged[-1]["end"] = s["end"]
        else:
            merged.append(s)
    out = []
    for s in merged:
        if out and out[-1]["level"] == s["level"]:
            out[-1]["end"] = s["end"]
        else:
            out.append(s)
    for s in out:
        i0, i1 = int(s["start"] / hop), max(int(s["start"] / hop) + 1, int(s["end"] / hop))
        s["db"] = round(float(np.mean(curve_db[i0:i1])), 1)
        s["rel_db"] = round(s["db"] - float(top), 1)
    return out


def find_drops(times, curve_db, min_drop_db=8.0, look_s=3.0, min_len_s=1.0, max_len_s=20.0):
    """Moments where the level falls >= min_drop_db under the median of the preceding look_s seconds and stays
    down >= min_len_s. kind: cut (to near silence), drop (comes back within max_len_s), step (never comes back:
    a lasting level change, e.g. loud intro then a quieter bed)."""
    from scipy.ndimage import median_filter
    if len(curve_db) < 4:
        return []
    hop = times[1] - times[0]
    c = median_filter(np.asarray(curve_db, float), size=3, mode="nearest")  # 1.5 s: ignores single SFX hits
    k, m = max(1, int(look_s / hop)), max(1, int(min_len_s / hop))
    drops, i = [], k
    while i < len(c) - m + 1:
        pre = float(np.median(c[i - k:i]))
        if pre - float(np.median(c[i:i + m])) >= min_drop_db:
            j = i
            while j < len(c) and c[j] < pre - min_drop_db / 2:
                j += 1
            if j - i < m:  # did not stay down
                i += 1
                continue
            back = j < len(c) and (j - i) * hop <= max_len_s
            low = float(np.median(c[i:max(j, i + m)]))
            kind = "cut" if low < -55 else "drop" if back else "step"
            drops.append({"t": round(float(times[i]), 2), "end": round(float(times[min(j, len(c) - 1)]), 2),
                          "drop_db": round(pre - low, 1), "kind": kind})
            i = j + 1
        else:
            i += 1
    return drops


# ---------- embeddings ----------

def _patch_pathlib():
    # Some __pycache__ dirs in the shared venv belong to another user (mode 700); importlib.metadata stats them
    # and raises PermissionError. Treat unreadable paths as absent; the venv itself is left untouched.
    _e = pathlib.Path.exists
    if getattr(pathlib.Path.exists, "_ase", False):
        return

    def _s(self, *a, **k):
        try:
            return _e(self, *a, **k)
        except PermissionError:
            return False
    _s._ase = True
    pathlib.Path.exists = _s


class Embedder:
    """backend 'clap' = LAION-CLAP via transformers (512-d), 'feat' = deterministic librosa feature vector.
    Vectors from different backends are never compared: catalogs record `embedding.model`."""

    def __init__(self, backend="auto"):
        self.backend = backend
        self.model = None
        if backend in ("auto", "clap"):
            try:
                self._load_clap()
                self.backend = "clap"
            except Exception as e:
                if backend == "clap":
                    raise SystemExit(f"CLAP gagal dimuat: {e}")
                self.backend = "feat"
        self.name = f"clap:{CLAP_MODEL}" if self.backend == "clap" else "feat:librosa-v1"

    def _load_clap(self):
        _patch_pathlib()
        os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
        import torch
        from transformers import ClapModel, ClapProcessor
        torch.set_num_threads(max(1, (os.cpu_count() or 2) - 1))
        self.proc = ClapProcessor.from_pretrained(CLAP_MODEL)
        self.model = ClapModel.from_pretrained(CLAP_MODEL).eval()
        self.torch = torch

    def embed_windows(self, y, sr, win_s=10.0, hop_s=10.0):
        """y mono at sr. Returns (starts_s, vectors[n, d]) L2-normalised, one per window."""
        import librosa
        want = CLAP_SR if self.backend == "clap" else 22050  # fixed rate: vectors stay comparable across sources
        if sr != want:
            y = librosa.resample(y, orig_sr=sr, target_sr=want)
            sr = want
        win, hop = int(win_s * sr), int(hop_s * sr)
        starts = list(range(0, max(1, len(y) - win + 1), hop)) or [0]
        chunks = [y[s:s + win] for s in starts]
        chunks = [c for c in chunks if len(c) > sr]
        if not chunks:
            chunks, starts = [y], [0]
        vecs = self._clap(chunks, sr) if self.backend == "clap" else np.stack([self._feat(c, sr) for c in chunks])
        vecs = vecs / (np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-9)
        return [round(s / sr, 2) for s in starts[:len(vecs)]], vecs.astype(np.float32)

    def _clap(self, chunks, sr):
        out = []
        for i in range(0, len(chunks), 8):
            inp = self.proc(audio=chunks[i:i + 8], sampling_rate=sr, return_tensors="pt")
            with self.torch.no_grad():
                v = self.model.get_audio_features(**inp)
            v = getattr(v, "pooler_output", v)
            out.append(v.cpu().numpy())
        return np.concatenate(out)

    @staticmethod
    def _feat(y, sr):
        import librosa
        mf = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=20)
        ch = librosa.feature.chroma_stft(y=y, sr=sr)
        sc = librosa.feature.spectral_contrast(y=y, sr=sr)
        on = librosa.onset.onset_strength(y=y, sr=sr)
        tg = librosa.feature.tempogram(onset_envelope=on, sr=sr, win_length=96).mean(axis=1)[1:33]
        # mfcc[0] is overall level: dropped so a quieter copy of the same music still matches
        v = np.concatenate([mf[1:].mean(1) / 50, mf[1:].std(1) / 30, ch.mean(1), sc.mean(1) / 30, sc.std(1) / 10,
                            tg / (tg.max() + 1e-9)])
        return v - v.mean()


def cosine(a, b):
    a = np.atleast_2d(a)
    b = np.atleast_2d(b)
    return (a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9)) @ \
        (b / (np.linalg.norm(b, axis=1, keepdims=True) + 1e-9)).T


def tmpdir(prefix="ase-"):
    return tempfile.mkdtemp(prefix=prefix)
