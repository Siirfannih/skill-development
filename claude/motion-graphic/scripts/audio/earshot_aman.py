#!/usr/bin/env python3
"""earshot_aman.py — pembungkus `earshot` untuk semua skrip skill-development (orkestrasi.md §7 Disk).

Kenapa ada: earshot menyimpan tiap file yang di-decode sebagai float32 48 kHz stereo (±23 MB per menit audio) di
<EARSHOT_HOME>/decoded, tanpa batas dan tanpa pembersihan; kuncinya path+ukuran+mtime, jadi tiap potongan musik baru =
decode baru. 30 Nov 2026 (Tuntunly Canvas): 4 music_fit.py paralel atas puluhan potongan musik menulis ±21 GB dalam
±1 jam, disk PC penuh 100 %, render master crash dua kali.

Yang dilakukan (hanya stdlib, isi earshot tidak diubah):
  1. Gerbang disk menurut kebutuhan NYATA panggilan ini: decode semua berkas audio/video di argumen (durasi lewat
     ffprobe x 384 000 B/dtk = float32 48 kHz stereo; tanpa ffprobe ditaksir dari ukuran berkas, dibulatkan ke atas)
     + cadangan MG_EARSHOT_CADANGAN_GB (bawaan 1) untuk model/embedding/berkas sementara. Bebas < kebutuhan -> cache
     decoded lama dipangkas dulu, masih kurang -> keluar 3 dengan angka kebutuhan. MG_MIN_FREE_GB menimpa dengan ambang
     tetap (dulu bawaan 10 GB: menolak uji yang hanya diberi ±5 GB walau satu panggilan butuh < 1 GB, R14).
  2. Batas bersamaan: paling banyak MG_EARSHOT_SLOTS (bawaan 2) proses earshot sekaligus (kunci file di /tmp);
     panggilan berikutnya menunggu, bukan menumpuk.
  3. Setelah tiap panggilan: cache decoded dipangkas ke MG_EARSHOT_DECODED_GB (bawaan 3), file terlama dulu.
     Model (hf/) dan embedding (emb/) tidak disentuh, jadi tidak ada unduhan ulang.

Pakai persis seperti earshot:  earshot_aman.py describe file.wav --json
Dari skrip Python:             from earshot_aman import AMAN; subprocess.run([AMAN, "rank", q, *files])
Lewati pembungkus hanya untuk uji alat: set EARSHOT=/path/earshot.
"""
import fcntl, os, shutil, subprocess, sys, time

AMAN = os.path.abspath(__file__)
MIN_FREE_GB = float(os.environ["MG_MIN_FREE_GB"]) if os.environ.get("MG_MIN_FREE_GB") else None  # None = hitung kebutuhan
CADANGAN_GB = float(os.environ.get("MG_EARSHOT_CADANGAN_GB", "1"))
B_PER_DTK = 48000 * 2 * 4      # cache decoded earshot: float32 48 kHz stereo (±23 MB/menit)
B_PER_DTK_TERKOMPRESI = 16000  # taksiran tanpa ffprobe: anggap 128 kbps (terburuk untuk mp3/m4a; WAV jadi ditaksir berlebih)
EKST_MEDIA = (".wav", ".flac", ".mp3", ".ogg", ".m4a", ".aac", ".aif", ".aiff", ".opus", ".mp4", ".mov", ".mkv", ".webm")
CAP_GB = float(os.environ.get("MG_EARSHOT_DECODED_GB", "3"))
SLOTS = max(1, int(os.environ.get("MG_EARSHOT_SLOTS", "2")))
LOCK_DIR = os.path.join(os.environ.get("TMPDIR", "/tmp"), "earshot-aman-locks")
GB = 1024 ** 3
BOOT = """import pathlib, sys
_e = pathlib.Path.exists
def _s(self, *a, **k):
    try:
        return _e(self, *a, **k)
    except PermissionError:
        return False
pathlib.Path.exists = _s
sys.argv[0] = "earshot"
from earshot.cli import main
sys.exit(main())
"""


def real_exe():
    for c in (os.environ.get("EARSHOT_REAL"), os.path.expanduser("~/work/mg-venv/bin/earshot"), shutil.which("earshot")):
        if c and os.path.exists(c) and os.path.realpath(c) != os.path.realpath(AMAN):
            return c
    return None


def earshot_ada():
    """True bila modul `earshot` bisa diimpor oleh interpreter yang dipakai pembungkus ini (bukan sekadar CLI di PATH)."""
    exe = real_exe()
    if not exe:
        return False
    py = os.path.join(os.path.dirname(exe), "python")
    try:
        return subprocess.run([py if os.path.exists(py) else sys.executable, "-c", "import earshot"],
                              capture_output=True, timeout=120).returncode == 0
    except Exception:
        return False


def decoded_dir(exe):
    if os.environ.get("EARSHOT_HOME"):
        return os.path.join(os.environ["EARSHOT_HOME"], "decoded")
    py = os.path.join(os.path.dirname(exe), "python")
    try:
        out = subprocess.run([py, "-c", "from earshot import config; print(config.DEC_CACHE)"],
                             capture_output=True, text=True, timeout=120).stdout.strip().splitlines()
        if out and out[-1].startswith("/"):
            return out[-1]
    except Exception:
        pass
    for c in (os.path.expanduser("~/work/skill-development/external/earshot/.cache/decoded"),
              os.path.expanduser("~/.cache/earshot/decoded")):
        if os.path.isdir(c):
            return c
    return None


def files_in(d):
    out = []
    for root, _, names in os.walk(d):
        for n in names:
            p = os.path.join(root, n)
            try:
                st = os.stat(p)
                out.append((max(st.st_atime, st.st_mtime), st.st_size, p))
            except OSError:
                pass
    return out


def prune(d, cap_bytes, min_age_s=0):
    """Hapus file decoded terlama sampai total <= cap_bytes. Mengembalikan byte yang dihapus."""
    if not d or not os.path.isdir(d):
        return 0
    fs = sorted(files_in(d))
    total = sum(s for _, s, _ in fs)
    freed, now = 0, time.time()
    for t, s, p in fs:
        if total <= cap_bytes:
            break
        if now - t < min_age_s:
            continue
        try:
            os.remove(p); total -= s; freed += s
        except OSError:
            pass
    return freed


def free_gb(path):
    while path and not os.path.exists(path):
        path = os.path.dirname(path)
    return shutil.disk_usage(path or "/").free / GB


def durasi_dtk(p):
    """durasi media (ffprobe); tanpa ffprobe/gagal -> taksiran dari ukuran berkas (ke atas)."""
    if shutil.which("ffprobe"):
        try:
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                               capture_output=True, text=True, timeout=60)
            return float(r.stdout.strip().splitlines()[0])
        except Exception:
            pass
    return os.path.getsize(p) / B_PER_DTK_TERKOMPRESI


def media_di(args):
    out = []
    for a in args:
        if os.path.isfile(a) and a.lower().endswith(EKST_MEDIA):
            out.append(a)
        elif os.path.isdir(a):
            for root, _, names in os.walk(a):
                out += [os.path.join(root, n) for n in names if n.lower().endswith(EKST_MEDIA)]
    return out


def kebutuhan_gb(args):
    """-> (ambang GB, penjelasan). MG_MIN_FREE_GB = ambang tetap; selain itu decode argumen + cadangan."""
    if MIN_FREE_GB is not None:
        return MIN_FREE_GB, f"MG_MIN_FREE_GB={MIN_FREE_GB:g}"
    fs = media_di(args); dur = sum(durasi_dtk(p) for p in fs)
    dec = dur * B_PER_DTK / GB
    return dec + CADANGAN_GB, (f"decode {len(fs)} berkas, {dur:.0f} dtk audio = {dec:.2f} GB (float32 48 kHz stereo) + "
                               f"cadangan {CADANGAN_GB:g} GB (MG_EARSHOT_CADANGAN_GB); MG_MIN_FREE_GB menimpa")


def take_slot():
    os.makedirs(LOCK_DIR, exist_ok=True)
    said = False
    while True:
        for i in range(SLOTS):
            f = open(os.path.join(LOCK_DIR, f"slot{i}.lock"), "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except OSError:
                f.close()
        if not said:
            print(f"earshot_aman: {SLOTS} proses earshot sedang jalan, menunggu giliran…", file=sys.stderr); said = True
        time.sleep(2)


def main():
    exe = real_exe()
    if not exe:
        print("FAIL: earshot tidak ditemukan (set EARSHOT_REAL=/path/earshot)", file=sys.stderr); return 127
    dec = decoded_dir(exe)
    probe = dec or os.path.expanduser("~")
    butuh, asal = kebutuhan_gb(sys.argv[1:])
    if free_gb(probe) < butuh:
        prune(dec, 0, min_age_s=600)  # cache lama boleh dibuang; yang < 10 menit mungkin sedang dibaca proses lain
    if free_gb(probe) < butuh:
        print(f"FAIL disk: ruang bebas {free_gb(probe):.1f} GB < butuh {butuh:.1f} GB ({asal}). earshot tidak dijalankan. "
              "Bersihkan cache/scratch milik proyekmu sendiri dulu (orkestrasi.md §7) atau kurangi berkas per panggilan.",
              file=sys.stderr)
        return 3
    slot = take_slot()
    try:
        # Beberapa __pycache__ di mg-venv milik user lain (mode 700): importlib.metadata men-stat-nya dan earshot gagal
        # (Errno 13). CLI earshot dijalankan lewat python venv dengan path tak terbaca dianggap tidak ada (venv tidak diubah).
        py = os.path.join(os.path.dirname(exe), "python")
        cmd = [py, "-c", BOOT, *sys.argv[1:]] if os.path.exists(py) else [exe, *sys.argv[1:]]
        rc = subprocess.call(cmd)
    finally:
        prune(dec, CAP_GB * GB)
        slot.close()
    return rc


if __name__ == "__main__":
    sys.exit(main())
