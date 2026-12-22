"""Regenerate only missing viewing sheets in a private staging area.

The caller archives the original report first, retries the gate once on the
candidate and sends the new sheets for actual review. No approval is inferred.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from _indera_umum import md5

GENERATOR = Path(__file__).with_name("lembar_tonton.py").resolve()
PREFIX = "tonton.lembar_tonton: "


def _stop(reason):
    return {"manifest": None, "actions": [reason]}


def _eligible(reasons):
    if len(reasons) != 1 or not reasons[0].startswith(PREFIX):
        return False
    text = reasons[0][len(PREFIX):]
    return (text.startswith("tidak ada (definisi tonton penuh") or
            text == "daftar lembar kosong" or
            " tidak ada (jalankan lembar_tonton.py " in text or
            " rusak (" in text or
            (text.startswith("lembar ") and text.endswith(" tidak ada")))


def _capacity(mp4, root):
    output = subprocess.check_output(
        ["ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0",
         "-show_entries", "format=duration,format_name:stream=width,height", "-of", "json", str(mp4)],
        timeout=10)
    meta = json.loads(output)
    stream = meta["streams"][0]
    w, h = stream["width"], stream["height"]
    duration = float(meta["format"]["duration"])
    # This is a local resource limit, never a creative acceptance criterion.
    if ("mp4" not in meta["format"]["format_name"].split(",") or
            not (0 < duration <= 60 and w > 0 and h > 0 and w*h <= 4096*2160 and h <= 2.5*w)):
        return False
    budget = (int(duration)+1) * 3 * (4*960*960*h/w + w*h)
    return shutil.disk_usage(root).free > budget + 1024**3


def _generate(mp4, target):
    cmd = [sys.executable, "-B", str(GENERATOR), str(mp4), "--out", str(target)]
    if hasattr(os, "sched_getaffinity") and shutil.which("taskset"):
        cores = sorted(os.sched_getaffinity(0))[:2]
        cmd = ["taskset", "-c", ",".join(map(str, cores))] + cmd
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               OPENCV_FOR_THREADS_NUM="1", MKL_NUM_THREADS="1")
    subprocess.run(cmd, check=True, timeout=120, env=env, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _rebase(data, base):
    """Preserve exactly the same referenced inputs across the new manifest path."""
    def rebase(ref, field="path"):
        if ref.get(field):
            ref[field] = str(base / ref[field])
    rebase(data["render"])
    watch = data["tonton"]
    for ref in [*watch["lembar_kontak"], watch["lembar_hp"], watch["catatan_editor"],
                *data["dengar"]["laporan_audio"], data["keluhan"]]:
        rebase(ref)
    rebase(data["keluhan"], "verdict_dir")
    for metric in data.get("ukur") or []:
        rebase(metric, "json")


def recover(mp4, manifest, root, reasons):
    """Return a new manifest path or a bounded diagnostic. Never modify inputs."""
    if not _eligible(reasons):
        return _stop("Periksa penyebab lain atau integritas sumber sebelum membuat ulang bukti.")
    try:
        mp4, manifest, root = map(lambda p: Path(p).absolute(), (mp4, manifest, root))
        if not mp4.is_file() or not manifest.is_file() or root.is_symlink():
            return _stop("Sumber atau direktori pemulihan tidak tersedia.")
        raw = manifest.read_bytes()
        data = json.loads(raw)
        expected = data["render"]["md5"]
        if md5(mp4) != expected:
            return _stop("Render berubah. Minta tinjauan baru.")
        ref = data["tonton"].get("lembar_tonton") or {}
        if ref.get("path"):
            path = manifest.parent / ref["path"]
            if path.is_file():
                try:
                    old = json.loads(path.read_bytes())
                except (ValueError, UnicodeError):
                    old = None
                if isinstance(old, dict) and old.get("render", {}).get("md5") != expected:
                    return _stop("Lembar menunjuk render lain. Periksa integritas sumber.")
        _rebase(data, manifest.parent)
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not _capacity(mp4, root):
            return _stop("Batas pemulihan lokal tercapai. Jadwalkan pembuatan lembar di mesin yang cukup.")
        target = Path(tempfile.mkdtemp(dir=root, prefix="sheets-"))
        _generate(mp4, target)
        sheet = target / "lembar_tonton.json"
        if (json.loads(sheet.read_bytes())["render"]["md5"] != expected or
                md5(mp4) != expected or manifest.read_bytes() != raw):
            return _stop("Sumber berubah selama pemulihan. Tinjau versi terbaru.")
        data["tonton"]["lembar_tonton"] = {"path": str(sheet)}
        candidate = target / "bukti-indera.json"
        with candidate.open("x", encoding="utf-8") as dest:
            json.dump(data, dest, ensure_ascii=False, indent=2)
        return {"manifest": str(candidate),
                "actions": ["Lembar baru dibuat dari render yang sama. Uji ulang dan tinjau lembar serta crop baru."]}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError,
            subprocess.SubprocessError) as exc:
        return _stop(f"Pemulihan lembar terhenti ({type(exc).__name__}). Periksa sumber, ffmpeg, numpy dan cv2.")
