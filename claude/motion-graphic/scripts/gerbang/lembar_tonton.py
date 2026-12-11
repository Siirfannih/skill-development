#!/usr/bin/env python3
"""lembar_tonton: definisi "tonton penuh" untuk model. Seluruh durasi render jadi lembar kontak rapat + crop 100 %.

Model tidak menonton video; ia melihat frame. Maka "tonton penuh" harus berarti sesuatu yang bisa diperiksa:
  - lembar kontak SELURUH durasi pada >= 4 fps (bawaan 4), tiap sel >= 960 px lebar (bawaan 960), dipecah jadi beberapa
    lembar (bawaan 2 kolom x 4 baris per lembar), label waktu di tiap sel;
  - crop 100 % (piksel asli, tanpa skala) wilayah teks/UI: baris teks dan wilayah bertepi tajam, diambil 1 x per detik
    (--crop-fps), wilayah yang sama di detik berikutnya tidak diulang bila isinya hampir sama;
  - manifest JSON: md5 render, durasi, fps lembar, lebar sel, cakupan detik awal-akhir, daftar berkas + md5-nya.
Pekerja R22 Tuntunly menonton pada 2 fps di 480 px; garis sorot yang meleset beberapa piksel (K30) dan plat subtitle (K29)
tidak terlihat di ukuran itu. serah_gate.py memverifikasi manifest ini (md5 cocok, cakupan = seluruh durasi, fps >= 4,
lebar sel >= 960) dan MENOLAK serah bila kurang; ia tidak menilai apa yang terlihat. Yang menilai: penonton steril
(`references/revisi-orkestrasi.md` §2), yang membuka SEMUA lembar dan crop.

Pakai:  python3 lembar_tonton.py render.mp4 --out DIR [--fps 4] [--lebar 960] [--kolom 2] [--baris 4] [--crop-fps 1]
Keluaran: DIR/lembar_NNN.jpg, DIR/crop/crop_<detik>_<n>.jpg, DIR/lembar_tonton.json
Keluar: 0 selesai · 2 alat/masukan tidak ada.
"""
import argparse, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, md5, probe, tulis_lembar, wajib_alat  # noqa: E402

FPS_MIN, LEBAR_MIN = 4.0, 960   # dibaca juga oleh serah_gate.py


def wilayah_crop(gray, maks=6):
    """Wilayah teks/UI bertepi tajam -> [(x, y, w, h)] skala asli, terbesar dulu."""
    np, cv2 = wajib_alat("numpy", "cv2")
    from halo_teks import wilayah_teks
    H, W = gray.shape
    kotak = wilayah_teks(gray)
    tepi = cv2.Canny(gray, 80, 200)
    tepi = cv2.morphologyEx(tepi, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9)))
    m = np.zeros_like(gray)
    for x, y, w, h in kotak:
        m[y:y + h, x:x + w] = 255
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_RECT, (61, 41)))
    n, _, st, _ = cv2.connectedComponentsWithStats(m)
    out = []
    for i in range(1, n):
        x, y, w, h, _ = (int(v) for v in st[i])
        if tepi[y:y + h, x:x + w].mean() < 8:  # nyaris tanpa tepi tajam: bukan teks/UI
            continue
        out.append((x, y, min(w, W - x), min(h, H - y)))
    return sorted(out, key=lambda k: -k[2] * k[3])[:maks]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--out", required=True)
    ap.add_argument("--fps", type=float, default=FPS_MIN)
    ap.add_argument("--lebar", type=int, default=LEBAR_MIN, help="lebar tiap sel lembar (px)")
    ap.add_argument("--kolom", type=int, default=2)
    ap.add_argument("--baris", type=int, default=4)
    ap.add_argument("--crop-fps", type=float, default=1.0, help="frame per detik untuk crop 100 %% (0 = tanpa crop)")
    a = ap.parse_args()
    if not os.path.exists(a.mp4):
        print(f"GAGAL: {a.mp4} tidak ada"); sys.exit(2)
    np, cv2 = wajib_alat("numpy", "cv2")
    info = probe(a.mp4)
    h = md5(a.mp4)
    os.makedirs(os.path.join(a.out, "crop"), exist_ok=True)
    per_lembar = a.kolom * a.baris
    sel, label, lembar, crop, waktu = [], [], [], [], []
    langkah_crop = int(round(a.fps / a.crop_fps)) if a.crop_fps > 0 else 0
    crop_lalu = {}

    def tutup():
        if not sel:
            return
        p = os.path.join(a.out, f"lembar_{len(lembar) + 1:03d}.jpg")
        tulis_lembar(sel, label, p, kolom=a.kolom)
        lembar.append({"path": os.path.relpath(p, a.out), "t0": round(waktu[-len(sel)], 3), "t1": round(waktu[-1], 3),
                       "sel": len(sel), "md5": md5(p)})
        sel.clear(); label.clear()

    # satu dekode skala asli: sel diskalakan di sini, crop diambil dari piksel asli
    for i, f in enumerate(baca_frame(a.mp4, info["lebar"], gray=False, fps_keluar=a.fps)):
        t = i / a.fps
        waktu.append(t)
        tinggi = int(round(info["tinggi"] * a.lebar / info["lebar"] / 2) * 2)
        sel.append(cv2.resize(f, (a.lebar, tinggi), interpolation=cv2.INTER_AREA if a.lebar < info["lebar"] else cv2.INTER_CUBIC))
        label.append(f"{fmt_t(t)}  f{int(round(t * info['fps']))}")
        if len(sel) == per_lembar:
            tutup()
        if langkah_crop and i % langkah_crop == 0:
            g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
            for j, (x, y, w, hh) in enumerate(wilayah_crop(g)):
                kecil = cv2.resize(g[y:y + hh, x:x + w], (32, 16), interpolation=cv2.INTER_AREA).astype(float)
                sama = [k for k, v in crop_lalu.items() if abs(k[0] - x) < 24 and abs(k[1] - y) < 24 and np.abs(v - kecil).mean() < 6]
                if sama:
                    continue
                crop_lalu[(x, y)] = kecil
                p = os.path.join(a.out, "crop", f"crop_{t:07.2f}s_{j + 1}.jpg")
                cv2.imwrite(p, cv2.cvtColor(f[y:y + hh, x:x + w], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
                crop.append({"path": os.path.relpath(p, a.out), "t": round(t, 3), "bbox": [x, y, w, hh]})
    tutup()
    if not waktu:
        print(f"GAGAL: 0 frame terbaca dari {a.mp4}"); sys.exit(2)
    d = {"alat": "lembar_tonton", "versi": 1, "dibuat": datetime.datetime.now().isoformat(timespec="seconds"),
         "render": {"path": os.path.abspath(a.mp4), "md5": h, "durasi": round(info["durasi"], 3), "fps": info["fps"],
                    "lebar": info["lebar"], "tinggi": info["tinggi"]},
         "fps": a.fps, "lebar_sel": a.lebar, "cakupan": {"awal": round(waktu[0], 3), "akhir": round(waktu[-1], 3), "frame": len(waktu)},
         "lembar": lembar, "crop": crop}
    mp = os.path.join(a.out, "lembar_tonton.json")
    json.dump(d, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"lembar_tonton {a.mp4}\n  md5 {h} · durasi {info['durasi']:.2f} dtk")
    print(f"  {len(waktu)} frame @ {a.fps:g} fps, sel {a.lebar} px -> {len(lembar)} lembar · {len(crop)} crop 100 %")
    print(f"  cakupan {fmt_t(waktu[0])}-{fmt_t(waktu[-1])} · manifest {mp}")
    print("  Buka SEMUA lembar berurutan, lalu semua crop. Catat timestamp tiap cacat yang terlihat.")


if __name__ == "__main__":
    main()
