#!/usr/bin/env python3
"""Kunci komponen yang sudah disetujui pemilik (frame adegan, dan berkas non-visual seperti BGM/mix/posisi teks), lalu
laporkan setiap iterasi yang mengubahnya.

Kenapa berkas juga: drift antar-iterasi tidak selalu terlihat di frame. R15: BGM bervokal kembali karena brief iterasi
salah menunjuk berkas lama, dan posisi teks yang sudah divalidasi bergeser. Kunci berkas menyimpan md5 berkas yang sudah
disetujui (mis. audio/bgm.wav, audio/bgm_r14.json, data posisi teks); `check` mencetak setiap berkas terkunci yang
berubah/hilang, jadi brief yang salah ketahuan sebelum render, bukan di review.

Pakai:
  approve: simpan frame acuan satu adegan
    python3 baseline_lock.py approve render.mp4 S08 12.0,13.5,15.2 --dir locks --note "D-014"
  check: bandingkan render baru dengan semua adegan terkunci
    python3 baseline_lock.py check render_baru.mp4 --dir locks [--shift S08=+2.3] [--tol 0.5] [--pix-delta 24]
  uji determinisme ketat (setiap beda nilai piksel dihitung; mis. render --workers 1 vs 4):
    python3 baseline_lock.py check render_b.mp4 --dir locks --pix-delta 0 --tol 0
  approve-berkas: kunci berkas komponen (md5; path disimpan relatif ke folder induk --dir)
    python3 baseline_lock.py approve-berkas bgm audio/bgm_r14.wav,audio/bgm_r14.json --dir locks --note "D-016 BGM instrumental"
  check: juga memeriksa berkas terkunci (tanpa video: hanya berkas)
    python3 baseline_lock.py check [render_baru.mp4] --dir locks [--json locks_cek.json]
  unlock: lepas kunci adegan atau komponen berkas (hanya atas perintah Irfan)
    python3 baseline_lock.py unlock S08 --dir locks --note "D-020"
Setiap iterasi melaporkan keluaran `check` (atau --json-nya) di laporan iterasi: berapa kunci, mana yang berubah, dan
keputusan pemilik yang membuka kunci (references/revisi-orkestrasi.md "Kunci antar-iterasi").

Waktu disimpan absolut. Kalau adegan bergeser karena adegan lain diubah, pakai --shift ADEGAN=+detik.
Butuh ffmpeg, Pillow, numpy. Kode keluar 1 bila ada adegan terkunci yang berubah.
"""
import argparse, datetime, json, os, subprocess, sys, tempfile

import numpy as np
from PIL import Image

W, H = 960, 540   # cukup untuk menangkap perubahan layout, ringan untuk disimpan
PIX_DELTA = 24    # bawaan --pix-delta: beda nilai piksel (0–255) yang dianggap berubah; di bawah ini = noise encode


def grab(video, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                    "-vf", f"scale={W}:{H}", "-y", out], check=True)


def load(path):
    return np.asarray(Image.open(path).convert("L"), dtype=np.int16)


def manifest_path(d):
    return os.path.join(d, "locks.json")


def read_manifest(d):
    p = manifest_path(d)
    return json.load(open(p)) if os.path.exists(p) else {"scenes": {}, "history": []}


def write_manifest(d, m):
    json.dump(m, open(manifest_path(d), "w"), indent=2, ensure_ascii=False)


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def approve(a):
    os.makedirs(a.dir, exist_ok=True)
    m = read_manifest(a.dir)
    times = [float(x) for x in a.times.split(",")]
    frames = []
    for t in times:
        name = f"{a.scene}_{t:08.3f}.png"
        grab(a.video, t, os.path.join(a.dir, name))
        frames.append({"t": t, "file": name})
    m["scenes"][a.scene] = {"frames": frames, "source": os.path.basename(a.video), "approved_at": now(), "note": a.note}
    m["history"].append({"at": now(), "action": "approve", "scene": a.scene, "note": a.note})
    write_manifest(a.dir, m)
    print(f"KUNCI {a.scene}: {len(frames)} frame dari {os.path.basename(a.video)}")


def akar_proyek(d):
    return os.path.dirname(os.path.realpath(d))


def md5(path):
    import hashlib
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def approve_berkas(a):
    os.makedirs(a.dir, exist_ok=True)
    m = read_manifest(a.dir); akar = akar_proyek(a.dir)
    files = {}
    for p in [x.strip() for x in a.paths.split(",") if x.strip()]:
        ab = os.path.realpath(p)
        if not os.path.isfile(ab):
            sys.exit(f"{p} tidak ada")
        files[os.path.relpath(ab, akar)] = md5(ab)
    m.setdefault("berkas", {})[a.komponen] = {"files": files, "approved_at": now(), "note": a.note}
    m["history"].append({"at": now(), "action": "approve-berkas", "komponen": a.komponen, "note": a.note})
    write_manifest(a.dir, m)
    print(f"KUNCI {a.komponen}: {len(files)} berkas ({', '.join(files)})")


def cek_berkas(d):
    """-> daftar {komponen, berkas, status: sama|berubah|hilang, note}."""
    m = read_manifest(d); akar = akar_proyek(d); out = []
    for k, info in sorted(m.get("berkas", {}).items()):
        for rel, h in sorted(info["files"].items()):
            p = os.path.join(akar, rel)
            st = "hilang" if not os.path.isfile(p) else ("sama" if md5(p) == h else "berubah")
            out.append({"komponen": k, "berkas": rel, "status": st, "note": info.get("note")})
    return out


def check(a):
    m = read_manifest(a.dir)
    berkas = cek_berkas(a.dir)
    for b in berkas:
        print(f"{'PASS' if b['status'] == 'sama' else 'FAIL'} {b['komponen']}: {b['berkas']} {b['status']} (kunci: {b['note']})")
    bad_berkas = [b for b in berkas if b["status"] != "sama"]
    if not a.video:
        if a.json:
            json.dump({"adegan": [], "berkas": berkas, "berubah": bad_berkas}, open(a.json, "w"), indent=1, ensure_ascii=False)
        if bad_berkas:
            print("\nKomponen terkunci berubah. Kembalikan berkasnya, atau minta Irfan membuka kuncinya (unlock + keputusan)")
            sys.exit(1)
        return
    shift = {}
    for s in a.shift or []:
        k, v = s.split("=")
        shift[k] = float(v)
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        for scene, info in sorted(m["scenes"].items()):
            worst = 0.0
            for fr in info["frames"]:
                t = fr["t"] + shift.get(scene, 0.0)
                out = os.path.join(tmp, "now.png")
                grab(a.video, t, out)
                base, cur = load(os.path.join(a.dir, fr["file"])), load(out)
                changed = float((np.abs(base - cur) > a.pix_delta).mean() * 100)
                worst = max(worst, changed)
                if changed > a.tol:
                    failed.append((scene, t, changed))
            status = "PASS" if worst <= a.tol else "FAIL"
            print(f"{status} {scene}: perubahan terbesar {worst:.2f}% piksel (batas {a.tol}%, beda piksel > {a.pix_delta})")
    if a.json:
        json.dump({"adegan": [{"adegan": s_, "t": t, "persen": c} for s_, t, c in failed], "berkas": berkas, "berubah": bad_berkas},
                  open(a.json, "w"), indent=1, ensure_ascii=False)
    if bad_berkas:
        print("\nKomponen terkunci berubah. Kembalikan berkasnya, atau minta Irfan membuka kuncinya (unlock + keputusan)")
    if failed:
        print("\nAdegan terkunci berubah. Kembalikan, atau minta Irfan membuka kuncinya:")
        for scene, t, c in failed:
            print(f"  {scene} @ {t:.2f} dtk: {c:.2f}%")
        sys.exit(1)
    if bad_berkas:
        sys.exit(1)


def unlock(a):
    m = read_manifest(a.dir)
    if a.scene in m.get("berkas", {}):
        info = m["berkas"].pop(a.scene)
        m["history"].append({"at": now(), "action": "unlock-berkas", "komponen": a.scene, "note": a.note, "was": info["approved_at"]})
        write_manifest(a.dir, m)
        print(f"LEPAS {a.scene} (berkas)")
        return
    if a.scene not in m["scenes"]:
        sys.exit(f"{a.scene} tidak terkunci")
    info = m["scenes"].pop(a.scene)
    m["history"].append({"at": now(), "action": "unlock", "scene": a.scene, "note": a.note, "was": info["approved_at"]})
    write_manifest(a.dir, m)
    print(f"LEPAS {a.scene} (frame acuan tetap disimpan di {a.dir} untuk riwayat)")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("approve"); s.add_argument("video"); s.add_argument("scene"); s.add_argument("times")
    s.add_argument("--dir", default="locks"); s.add_argument("--note", required=True)
    s = sub.add_parser("approve-berkas"); s.add_argument("komponen"); s.add_argument("paths", help="berkas dipisah koma")
    s.add_argument("--dir", default="locks"); s.add_argument("--note", required=True)
    s = sub.add_parser("check"); s.add_argument("video", nargs="?"); s.add_argument("--dir", default="locks")
    s.add_argument("--shift", action="append"); s.add_argument("--tol", type=float, default=0.5); s.add_argument("--json")
    s.add_argument("--pix-delta", type=int, default=PIX_DELTA,
                   help=f"beda nilai piksel (0-255) yang dihitung berubah; bawaan {PIX_DELTA} (abaikan noise encode), 0 = ketat")
    s = sub.add_parser("unlock"); s.add_argument("scene"); s.add_argument("--dir", default="locks"); s.add_argument("--note", required=True)
    a = p.parse_args(argv)
    {"approve": approve, "approve-berkas": approve_berkas, "check": check, "unlock": unlock}[a.cmd](a)


if __name__ == "__main__":
    main()
