#!/usr/bin/env python3
"""ukur_grade.py: ukur footage (gambar atau satu frame video) lalu sarankan nilai awal `koreksi` untuk GradeFootage.

Panduan, bukan gerbang: angka keluaran hanya titik awal yang dinilai dengan mata. Tidak memblokir apa pun.

  python3 scripts/grade/ukur_grade.py <gambar|video> [--detik 10] [--wajah x0,y0,x1,y1]

Luma rata-rata dibawa ke sasaran lewat gamma (mengangkat bayangan tanpa membakar sorot); white balance dari area
di luar kotak wajah (gray-world), jadi dinding biru/kuning dinetralkan tanpa mengubah warna kulit terlalu jauh.
"""
import argparse, json, math, os, subprocess, sys, tempfile

from PIL import Image, ImageStat

SASARAN_LUMA = 0.40  # bawaan; bisa diganti --sasaran


def muat(path, detik):
    if os.path.splitext(path)[1].lower() in (".mp4", ".mov", ".webm", ".m4v", ".mkv"):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "f.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(detik), "-i", path, "-frames:v", "1", out], check=True)
            return Image.open(out).convert("RGB").copy()
    return Image.open(path).convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sumber")
    ap.add_argument("--detik", type=float, default=0.0)
    ap.add_argument("--wajah", help="kotak wajah 0..1: x0,y0,x1,y1")
    ap.add_argument("--sasaran", type=float, default=SASARAN_LUMA)
    a = ap.parse_args()

    im = muat(a.sumber, a.detik)
    im.thumbnail((480, 480))
    w, h = im.size
    r, g, b = [v / 255 for v in ImageStat.Stat(im).mean]
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b

    latar = im
    sorot = None
    if a.wajah:
        x0, y0, x1, y1 = [float(v) for v in a.wajah.split(",")]
        topeng = Image.new("L", im.size, 255)
        topeng.paste(0, (int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        lr, lg, lb = [v / 255 for v in ImageStat.Stat(im, topeng).mean]
        sorot = {"x": round((x0 + x1) / 2, 3), "y": round((y0 + y1) / 2, 3), "r": round(max(x1 - x0, y1 - y0) * 0.9, 3), "kekuatan": 0.6}
    else:
        lr, lg, lb = r, g, b

    # gamma: (luma)^gamma = sasaran  ->  gamma = ln(sasaran)/ln(luma), dibatasi agar tidak pucat
    gamma = math.log(a.sasaran) / math.log(max(1e-3, min(0.99, luma)))
    gamma = max(0.6, min(1.0, gamma))
    # suhu: selisih biru-merah di latar, dibagi kepekaan GradeFootage (0,08 per 1 unit), dibatasi -1..1
    suhu = max(-1.0, min(1.0, (lb - lr) / max(1e-3, (lr + lb) / 2) / 0.16))
    tint = max(-1.0, min(1.0, (lg - (lr + lb) / 2) / max(1e-3, lg) / 0.12))
    hasil = {
        "sumber": os.path.basename(a.sumber),
        "luma_rata": round(luma, 3),
        "latar_rgb": [round(lr, 3), round(lg, 3), round(lb, 3)],
        "koreksi": {"eksposur": 1.0, "gamma": round(gamma, 2), "suhu": round(suhu, 2), "tint": round(tint, 2), "saturasi": 0.92, "kontras": 1.04},
        "sorot": sorot,
        "vinyet": 0.35 if luma < 0.3 else 0.2,
        "catatan": "panduan, bukan aturan: nilai awal, nilai akhir ditentukan dengan mata",
    }
    json.dump(hasil, sys.stdout, ensure_ascii=False, indent=2)
    print()


if __name__ == "__main__":
    main()
