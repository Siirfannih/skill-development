#!/usr/bin/env python3
"""earshot_aman.py — pembungkus `earshot` untuk semua skrip skill-development (orkestrasi.md §7 Disk).

Kenapa ada: earshot menyimpan tiap file yang di-decode sebagai float32 48 kHz stereo (±23 MB per menit audio) di
<EARSHOT_HOME>/decoded, tanpa batas dan tanpa pembersihan; kuncinya path+ukuran+mtime, jadi tiap potongan musik baru =
decode baru. 30 Nov 2026 (Tuntunly Canvas): 4 music_fit.py paralel atas puluhan potongan musik menulis ±21 GB dalam
±1 jam, disk PC penuh 100 %, render master crash dua kali.

Yang dilakukan (hanya stdlib, isi earshot tidak diubah):
  1. Gerbang disk: menolak jalan (keluar 3) bila ruang bebas < MG_MIN_FREE_GB (bawaan 10), setelah lebih dulu
     memangkas cache decoded lama.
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
MIN_FREE_GB = float(os.environ.get("MG_MIN_FREE_GB", "10"))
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
    if free_gb(probe) < MIN_FREE_GB:
        prune(dec, 0, min_age_s=600)  # cache lama boleh dibuang; yang < 10 menit mungkin sedang dibaca proses lain
    if free_gb(probe) < MIN_FREE_GB:
        print(f"FAIL disk: ruang bebas {free_gb(probe):.1f} GB < {MIN_FREE_GB:g} GB (MG_MIN_FREE_GB). earshot tidak dijalankan. "
              "Bersihkan cache/scratch milik proyekmu sendiri dulu (orkestrasi.md §7).", file=sys.stderr)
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
