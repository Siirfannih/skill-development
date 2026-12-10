"""Bantuan bersama alat ukur indera paket I2 (frame_statis, kedip, g12, keterbacaan_hp, serah_gate; juga dipakai lint adaptor adaptor/hyperframes/lint/g11_lapisan_duplikat.py).

Aturan yang dipegang semua alat ukur di sini:
- fps, ukuran, dan durasi dibaca dari media (ffprobe), tidak pernah di-hardcode;
- alat yang hilang -> keluar 2 dengan "PASANG DULU: <perintah>", bukan dilewati;
- hasil ditulis "UKUR <nama>: DALAM TARGET" hanya bila semua angka dalam target; selain itu "DI LUAR TARGET" dan keluar 1.
  Setiap angka dicetak, juga yang dalam target, disertai saran keputusan untuk editor.
"""
import hashlib, json, os, shutil, subprocess, sys

PASANG = {
    "ffmpeg": "sudo apt install ffmpeg   (macOS: brew install ffmpeg)",
    "ffprobe": "sudo apt install ffmpeg   (macOS: brew install ffmpeg)",
    "numpy": "<venv>/bin/pip install numpy",
    "cv2": "<venv>/bin/pip install opencv-python-headless",
    "PIL": "<venv>/bin/pip install pillow",
}


def wajib_alat(*nama):
    """Keluar 2 bila alat/modul tidak ada. Mengembalikan modul Python yang diminta (urut sesuai argumen)."""
    mod = []
    for n in nama:
        if n in ("ffmpeg", "ffprobe"):
            if not shutil.which(n):
                print(f"PASANG DULU: {PASANG[n]}  ({n} tidak ditemukan di PATH)")
                sys.exit(2)
            mod.append(None)
        else:
            try:
                mod.append(__import__(n))
            except ImportError:
                print(f"PASANG DULU: {PASANG.get(n, 'pip install ' + n)}  (modul {n} tidak ada di {sys.executable})")
                sys.exit(2)
    return mod


def md5(path, blok=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(blok), b""):
            h.update(b)
    return h.hexdigest()


def probe(mp4):
    """fps (float), lebar, tinggi, durasi (dtk), jumlah frame dari ffprobe."""
    wajib_alat("ffprobe")
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                          "-show_entries", "stream=r_frame_rate,width,height,nb_read_packets,duration:format=duration",
                          "-of", "json", mp4], capture_output=True, text=True)
    if out.returncode != 0:
        print(f"GAGAL baca media {mp4}: {out.stderr.strip()[:300]}")
        sys.exit(2)
    d = json.loads(out.stdout)
    s = d["streams"][0]
    a, b = s["r_frame_rate"].split("/")
    fps = float(a) / float(b)
    dur = float(s.get("duration") or d.get("format", {}).get("duration") or 0)
    n = int(s.get("nb_read_packets") or round(dur * fps))
    return {"fps": fps, "lebar": int(s["width"]), "tinggi": int(s["height"]), "durasi": dur, "frame": n}


def baca_frame(mp4, lebar, gray=True, ss=None, t=None, fps_keluar=None, n_frame=None):
    """Generator frame numpy (H, W) gray atau (H, W, 3) RGB, diskalakan ke `lebar` px (tinggi menjaga rasio, genap)."""
    (np,) = wajib_alat("numpy")
    info = probe(mp4)
    tinggi = int(round(info["tinggi"] * lebar / info["lebar"] / 2) * 2)
    vf = f"scale={lebar}:{tinggi}:flags=area" + (f",fps={fps_keluar}" if fps_keluar else "")
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", mp4] + \
          (["-t", str(t)] if t is not None else []) + (["-frames:v", str(n_frame)] if n_frame else []) + \
          ["-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray" if gray else "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    n = lebar * tinggi * (1 if gray else 3)
    try:
        while True:
            buf = p.stdout.read(n)
            if len(buf) < n:
                break
            a = np.frombuffer(buf, dtype=np.uint8)
            yield a.reshape(tinggi, lebar) if gray else a.reshape(tinggi, lebar, 3)
    finally:
        if p.poll() is None:
            p.kill()  # pemanggil berhenti lebih awal: hentikan ffmpeg tanpa pesan broken pipe
        p.stdout.close(); p.stderr.close(); p.wait()


def frame_di(mp4, t, lebar=None):
    """Satu frame RGB pada t dtk (ukuran asli bila lebar None)."""
    info = probe(mp4)
    lebar = lebar or info["lebar"]
    t = min(max(0.0, t), max(0.0, info["durasi"] - 1.0 / info["fps"]))
    for f in baca_frame(mp4, lebar, gray=False, ss=t, n_frame=1):
        return f
    raise RuntimeError(f"tidak ada frame di {mp4} pada {t:.3f} dtk")


def putusan(nama, dalam, angka_baris, saran_baris, json_out=None, data=None):
    """Cetak semua angka + saran, lalu putusan UKUR. Mengembalikan kode keluar (0 dalam target, 1 di luar)."""
    for b in angka_baris:
        print(b)
    if saran_baris:
        print("Saran keputusan editor:")
        for s in saran_baris:
            print(f"  - {s}")
    print(f"UKUR {nama}: {'DALAM TARGET' if dalam else 'DI LUAR TARGET'}")
    if json_out:
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump({**(data or {}), "alat": nama, "dalam_target": bool(dalam)}, f, ensure_ascii=False, indent=1)
    return 0 if dalam else 1


def fmt_t(t):
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:05.2f}"


def tulis_lembar(gambar, label, keluar, kolom=6):
    """Lembar kontak: daftar frame RGB (ukuran sama) + label tiap frame -> satu JPG (kolom x baris)."""
    np, cv2 = wajib_alat("numpy", "cv2")
    if not len(gambar):
        # 0 frame = tidak ada yang bisa ditonton; pemanggil wajib menangani (mis. g12: keluhan di luar durasi render)
        raise ValueError(f"lembar kontak {keluar}: 0 frame (tidak ada gambar untuk ditulis)")
    im = []
    for g, l in zip(gambar, label):
        g = np.ascontiguousarray(g).copy()
        s = max(0.4, g.shape[1] / 640)
        cv2.rectangle(g, (0, 0), (int(len(l) * 9 * s) + 8, int(24 * s)), (0, 0, 0), -1)
        cv2.putText(g, l, (4, int(17 * s)), cv2.FONT_HERSHEY_SIMPLEX, 0.5 * s, (255, 220, 0), 1, cv2.LINE_AA)
        im.append(g)
    kosong = np.zeros_like(im[0])
    baris = [np.hstack(im[j:j + kolom] + [kosong] * (kolom - len(im[j:j + kolom]))) for j in range(0, len(im), kolom)]
    os.makedirs(os.path.dirname(os.path.abspath(keluar)), exist_ok=True)
    cv2.imwrite(keluar, cv2.cvtColor(np.vstack(baris), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return keluar
