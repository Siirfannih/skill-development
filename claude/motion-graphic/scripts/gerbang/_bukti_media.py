"""Check decodability and sample consistency. Never infer editorial review."""
import json
import subprocess

from PIL import Image, ImageChops, ImageStat


def gambar(path, label):
    try:
        with Image.open(path) as image:
            image.load()
    except (OSError, Image.DecompressionBombError, ValueError) as exc:
        return [f"{label}: gambar gagal didekode ({exc})"]
    return []


def media(path):
    args = ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height",
            "-of", "json", path]
    try:
        streams = json.loads(subprocess.check_output(args, timeout=30))["streams"]
        video = next(s for s in streams if s["codec_type"] == "video")
        return video["width"], video["height"], any(s["codec_type"] == "audio" for s in streams)
    except (ValueError, OSError, StopIteration, KeyError, subprocess.SubprocessError):
        return None


def sampel(path, track, *args):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-filter_threads", "1",
           "-i", path, "-map", track, "-threads", "1", *args, "-"]
    try:
        return subprocess.check_output(cmd, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return b""


def cek_audio(path, info, dengar):
    if not info:
        return ["render: trek video tidak dapat diverifikasi"]
    laporan = dengar.get("laporan_audio")
    hening = dengar.get("tanpa_trek")
    if not info[2]:
        if laporan != [] or not isinstance(hening, str) or not hening.strip():
            return ["dengar: tanpa trek audio, sebut acuan brief di tanpa_trek dan kosongkan laporan_audio"]
        return []
    if hening is not None or not laporan:
        return ["dengar.laporan_audio: trek audio ada, sertakan laporan dan hapus tanpa_trek"]
    if not sampel(path, "0:a:0", "-t", "1", "-f", "s16le", "-ac", "1", "-ar", "8000"):
        return ["dengar: sampel trek audio gagal didekode"]
    return []


def cek_sel(path, info, q, lebar, fps, sel, pertama):
    """Check grid capacity, compare the first sample below the timecode label."""
    if not info or not isinstance(lebar, int) or not isinstance(sel, int) or sel < 1:
        return ["metadata sel tidak lengkap"]
    tinggi = round(info[1] * lebar / info[0] / 2) * 2
    try:
        with Image.open(q) as image:
            if (tinggi <= 0 or image.width % lebar or image.height % tinggi or
                    image.width * image.height < lebar * tinggi * sel):
                return ["dimensi lembar tidak sesuai jumlah atau ukuran sel"]
            image.load()
            if not pertama:
                return []
            expected = image.crop((0, 0, lebar, tinggi)).convert("RGB")
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        return [f"lembar tidak bisa dibuka ({exc})"]
    raw = sampel(path, "0:v:0", "-vf", f"fps={fps},scale=64:64:flags=area",
                 "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo")
    if len(raw) != 64*64*3:
        return ["sampel video gagal didekode"]
    actual = Image.frombytes("RGB", (64, 64), raw)
    diff = ImageChops.difference(actual, expected.resize(actual.size))
    # Ignore the time label painted in the upper strip and allow JPEG rounding.
    if max(ImageStat.Stat(diff.crop((0, 10, 64, 64))).mean) > 15:
        return ["sampel awal lembar tidak cocok dengan render"]
    return []
