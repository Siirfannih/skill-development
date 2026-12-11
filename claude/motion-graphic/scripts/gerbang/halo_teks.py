#!/usr/bin/env python3
"""Meteran halo_teks: plat atau halo di belakang teks layar (subtitle, judul, label), di SELURUH render.

NEGATIF #6 ("tanpa halo") dan NEGATIF #10 (halo di belakang teks = sidik jari slop). Kontras yang dinaikkan dengan plat
lokal membuat meteran keterbacaan naik, tetapi hasilnya terbaca murah: R22 Tuntunly menambah plat gelap
(`rgba(14,14,16,0.68)` + `box-shadow 0 0 22px 12px`) di sembilan cue subtitle, keterbacaan HP membaik (24 -> 17 titik),
gerbang DITERIMA, dan pemilik menolaknya (K29). Alat ini memberi angka dan lokasi supaya mata yang memutuskan.

Cara ukur (per frame, skala asli):
  1. Wilayah teks: goresan huruf (top-hat + black-hat 21 px, beda >= 60 level), garis panjang dibuang (buka 41x1 dan
     1x15), glyph dirapatkan per baris. Baris teks = komponen lebar >= 2,5 x tinggi, tinggi 18-160 px.
  2. Plat = pita tepat di luar kotak teks (10 px) diubah SERAGAM terhadap latar yang sama 50 px lebih jauh. Pasangan
     titik di keliling kotak (tiap 4 px): plat gelap = banyak pasangan (dalam+5)/(luar+5) < 0,8 DAN rata-rata dalam jauh
     di bawah rata-rata luar; plat terang sama dengan (260-luma).
     skor = fraksi pasangan berubah x (1 - rasio rata-rata dalam/luar)   (0 = tidak ada, ~0,5 = plat pekat).
  3. Pinggir lembut: profil 10->50 px per pasangan dan per sisi; tajam = lompatan 2 px terbesar / perubahan total.
     Plat ber-box-shadow dan halo bergradasi (tajam <= 0,20); kartu, tombol, atau pil UI yang kebetulan berada di
     belakang teks bertepi tajam (>= 0,28) dan tidak ditandai.
  4. Kemunculan berturut-turut di kotak yang sama (IoU >= 0,3) digabung jadi satu rentang + crop 100 %.

Kalibrasi (pindai penuh 4 fps, Tuntunly R21 vs R22, 1920x1080, 429 frame masing-masing; dicek 11 Des 2026):
  - R22: 10 dari 10 cue subtitle berplat (`r22-plat-g` sub-8/9/10/12/13/30/31/37/39 + plat terang sub-21) ditandai,
    skor 0,35-0,52, tajam 0,11-0,17.
  - R21 (cue yang sama, tanpa plat): 0 ditandai di jendela cue itu.
  - Ditandai di KEDUA render (isi sama, perlu dilihat mata): 12,0 dtk, 16,75 dtk (teks atas), 71,0-71,75 dtk (pita gelap
    di belakang subtitle), 76,0 dtk. R21 total 5 rentang, R22 18 rentang.
  - Tanpa syarat pinggir lembut (langkah 3) kartu/pil UI ikut tertandai: R21 69 dan R22 77 rentang, hampir semua sama di
    kedua render; dengan syarat itu tersisa angka di atas.
  --ambang 0,20 dan --ambang-tajam 0,20: ASUMSI dua render satu proyek; kalibrasi ulang bila ada keluhan/penerimaan baru.
  Fixture tes: scripts/tests/fixtures/satu_putaran/sub_r2{1,2}_*.jpg.
Plat yang disengaja dan disetujui (mis. lower third bermerek) ditulis alasannya di laporan; alat ini tidak menolak.

Pakai:  python3 halo_teks.py render.mp4 [--fps 4] [--dari S --sampai S] [--out DIR] [--json out.json]
        python3 halo_teks.py frame1.png frame2.jpg ...   (still: tiap berkas satu "frame", t = null)
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET (ada plat/halo untuk dilihat) · 2 alat/masukan tidak ada.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, probe, putusan, wajib_alat  # noqa: E402

GAMBAR = (".png", ".jpg", ".jpeg", ".webp", ".bmp")


def wilayah_teks(gray, min_lebar=0):
    """Kotak baris teks [(x, y, w, h)] dari citra gray (uint8)."""
    np, cv2 = wajib_alat("numpy", "cv2")
    H, W = gray.shape
    R = lambda w, h: cv2.getStructuringElement(cv2.MORPH_RECT, (w, h))
    k = R(21, 21)
    s = cv2.max(cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, k), cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, k))
    _, b = cv2.threshold(s, 60, 255, cv2.THRESH_BINARY)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, R(25, 5))
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, R(41, 1))   # buang garis tegak/miring tipis (tepi kartu)
    b = cv2.morphologyEx(b, cv2.MORPH_OPEN, R(1, 15))   # buang garis datar tipis
    n, _, st, _ = cv2.connectedComponentsWithStats(b)
    out = []
    for i in range(1, n):
        x, y, w, h, a = (int(v) for v in st[i])
        if w >= 2.5 * h and 18 <= h <= 160 and w < 0.9 * W and a > 0.4 * w * h and w >= min_lebar:
            out.append((x, y, w, h))
    return out


def skor_plat(gray, kotak, di=10, do=50, langkah=4):
    """-> dict skor plat untuk satu kotak teks, atau None bila keliling tidak cukup terukur (dekat tepi frame).

    Profil diambil tegak lurus tiap sisi dari di ke do px di luar kotak. `tajam` = median (lompatan 2 px terbesar /
    perubahan total) pada pasangan yang berubah: plat ber-box-shadow dan halo berpinggir lembut (tajam rendah), sedangkan
    kartu/tombol UI yang kebetulan berada di belakang teks berpinggir tajam (tajam tinggi)."""
    (np,) = wajib_alat("numpy")
    H, W = gray.shape
    x, y, w, h = kotak
    d = np.arange(di, do + 1, 2)
    titik = []  # (y0, x0, dy, dx)
    titik += [(y, xx, -1, 0) for xx in range(x, x + w, langkah)] + [(y + h - 1, xx, 1, 0) for xx in range(x, x + w, langkah)]
    titik += [(yy, x, 0, -1) for yy in range(y, y + h, langkah)] + [(yy, x + w - 1, 0, 1) for yy in range(y, y + h, langkah)]
    t = np.array(titik)
    sisi = np.array([0] * (len(titik) and len(range(x, x + w, langkah))) + [1] * len(range(x, x + w, langkah))
                    + [2] * len(range(y, y + h, langkah)) + [3] * len(range(y, y + h, langkah)))
    ys = t[:, :1] + t[:, 2:3] * d[None, :]
    xs = t[:, 1:2] + t[:, 3:4] * d[None, :]
    ok = ((ys >= 0) & (ys < H) & (xs >= 0) & (xs < W)).all(1)
    if ok.sum() < 20:
        return None
    pr = gray[ys[ok], xs[ok]].astype(float)  # (n, len(d))
    a, b = pr[:, 0], pr[:, -1]
    g_ubah = (a + 5) / (b + 5) < 0.8
    t_ubah = (260 - a) / (260 - b) < 0.8
    r_gelap = (a.mean() + 5) / (b.mean() + 5)
    r_terang = (260 - a.mean()) / (260 - b.mean())
    s_gelap = float(g_ubah.mean()) * max(0.0, 1 - r_gelap)
    s_terang = float(t_ubah.mean()) * max(0.0, 1 - r_terang)
    jenis, ubah = ("gelap", g_ubah) if s_gelap >= s_terang else ("terang", t_ubah)
    tajam = tajam2 = None
    if ubah.sum() >= 5:
        p = pr[ubah]
        tajam = float(np.median(np.abs(np.diff(p, axis=1)).max(1) / np.maximum(np.abs(p[:, -1] - p[:, 0]), 1)))
        ss = sisi[ok][ubah]; ts = []
        for k in range(4):
            if (ss == k).sum() >= 3:
                m = p[ss == k].mean(0)
                ts.append(float(np.abs(np.diff(m)).max() / max(abs(m[-1] - m[0]), 1)))
        tajam2 = float(np.median(ts)) if ts else None
    return {"skor": round(max(s_gelap, s_terang), 3), "jenis": jenis, "fraksi": round(float(ubah.mean()), 2),
            "tajam_titik": None if tajam is None else round(tajam, 2), "tajam_sisi": None if tajam2 is None else round(tajam2, 2),
            "luma_dalam": round(float(a.mean()), 1), "luma_luar": round(float(b.mean()), 1), "pasangan": int(ok.sum())}


def ukur_frame(rgb, ambang, min_lebar, ambang_tajam=0.20):
    np, cv2 = wajib_alat("numpy", "cv2")
    g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (5, 5), 0)
    hasil = []
    for k in wilayah_teks(g, min_lebar):
        s = skor_plat(g, k)
        if s:
            tj = min([v for v in (s["tajam_titik"], s["tajam_sisi"]) if v is not None], default=None)
            hasil.append({"bbox": list(k), **s, "tajam": tj,
                          "plat": s["skor"] >= ambang and tj is not None and tj <= ambang_tajam})
    return hasil


def iou(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    ix = max(0, min(ax + aw, bx + bw) - max(ax, bx)); iy = max(0, min(ay + ah, by + bh) - max(ay, by))
    u = aw * ah + bw * bh - ix * iy
    return ix * iy / u if u else 0.0


def gabung(temuan, dt):
    """Temuan per frame [(t, item)] -> rentang [{t0, t1, bbox, skor_maks, ...}] (kotak sama, frame berurutan)."""
    rentang = []
    for t, it in temuan:
        for r in rentang:
            if r["_akhir"] is not None and t is not None and t - r["_akhir"] <= dt * 1.5 and iou(r["bbox"], it["bbox"]) >= 0.3:
                r["t1"] = t; r["_akhir"] = t; r["n"] += 1
                if it["skor"] > r["skor_maks"]:
                    r.update(skor_maks=it["skor"], bbox=it["bbox"], t_maks=t, jenis=it["jenis"], tajam=it.get("tajam"))
                break
        else:
            rentang.append({"t0": t, "t1": t, "t_maks": t, "_akhir": t, "bbox": it["bbox"], "skor_maks": it["skor"],
                            "jenis": it["jenis"], "tajam": it.get("tajam"), "n": 1})
    for r in rentang:
        r.pop("_akhir")
    return rentang


def tulis_crop(rgb, bbox, keluar, pad=90):
    np, cv2 = wajib_alat("numpy", "cv2")
    x, y, w, h = bbox
    H, W = rgb.shape[:2]
    c = rgb[max(0, y - pad):min(H, y + h + pad), max(0, x - pad):min(W, x + w + pad)].copy()
    os.makedirs(os.path.dirname(os.path.abspath(keluar)), exist_ok=True)
    cv2.imwrite(keluar, cv2.cvtColor(c, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])  # crop 100 %


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("media", nargs="+", help="render.mp4, atau satu/lebih still (png/jpg)")
    ap.add_argument("--fps", type=float, default=4.0, help="frame per detik yang diperiksa (bawaan 4)")
    ap.add_argument("--dari", type=float); ap.add_argument("--sampai", type=float)
    ap.add_argument("--ambang", type=float, default=0.20, help="skor plat (kalibrasi R21/R22: 0,15 vs >= 0,29)")
    ap.add_argument("--ambang-tajam", type=float, default=0.20,
                    help="pinggir plat/halo lembut bila tajam <= ini (kartu/tombol UI di belakang teks: >= 0,28)")
    ap.add_argument("--min-lebar", type=int, default=150, help="abaikan baris teks lebih sempit (px skala asli)")
    ap.add_argument("--out", help="folder crop 100 %% tiap rentang plat")
    ap.add_argument("--json")
    a = ap.parse_args()
    np, cv2 = wajib_alat("numpy", "cv2")
    for m in a.media:
        if not os.path.exists(m):
            print(f"GAGAL: {m} tidak ada"); sys.exit(2)
    temuan, semua, frame_simpan = [], 0, {}
    still = all(m.lower().endswith(GAMBAR) for m in a.media)
    if still:
        sumber = []
        for i, m in enumerate(a.media):
            im = cv2.imread(m)
            if im is None:
                print(f"GAGAL: {m} bukan gambar"); sys.exit(2)
            sumber.append((m, cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
        dt = 1.0
    else:
        info = probe(a.media[0])
        ss = a.dari or 0.0
        t = (a.sampai - ss) if a.sampai is not None else None
        sumber = ((ss + i / a.fps, f) for i, f in enumerate(
            baca_frame(a.media[0], info["lebar"], gray=False, ss=ss if a.dari else None, t=t, fps_keluar=a.fps)))
        dt = 1.0 / a.fps
    for kunci, rgb in sumber:
        semua += 1
        for it in ukur_frame(rgb, a.ambang, a.min_lebar, a.ambang_tajam):
            if it["plat"]:
                tk = kunci if not still else None
                temuan.append((tk if tk is not None else semua, {**it, "sumber": kunci}))
                frame_simpan.setdefault(kunci, rgb)
    rentang = gabung(temuan, dt if not still else 0.5)
    for i, r in enumerate(rentang):
        if still:
            r["still"] = a.media[int(r["t0"]) - 1]; r["t0"] = r["t1"] = r["t_maks"] = None
        else:
            r["t0"], r["t1"], r["t_maks"] = (round(v, 3) for v in (r["t0"], r["t1"], r["t_maks"]))
        if a.out:
            kunci = r.get("still") or next(k for k in frame_simpan if isinstance(k, float) and abs(k - r["t_maks"]) < 1e-3)
            nama = f"plat_{i + 1:02d}_{(r['t_maks'] or 0):07.2f}s.jpg" if not still else f"plat_{i + 1:02d}_{os.path.basename(r['still'])}.jpg"
            r["crop"] = os.path.join(a.out, nama)
            tulis_crop(frame_simpan[kunci], r["bbox"], r["crop"])
    baris = [f"halo_teks {', '.join(a.media)}", f"  frame diperiksa: {semua}" + ("" if still else f" ({a.fps:g} fps)"),
             f"  rentang plat/halo (skor >= {a.ambang:g}): {len(rentang)}"]
    for r in rentang:
        lok = r.get("still") or f"{fmt_t(r['t0'])}-{fmt_t(r['t1'])} (puncak {r['t_maks']:.2f} dtk)"
        baris.append(f"  - {lok} · plat {r['jenis']} · skor {r['skor_maks']:.2f} · tajam {r['tajam']:.2f} · bbox {r['bbox']}"
                     + (f" · crop {r['crop']}" if r.get("crop") else ""))
    saran = []
    if rentang:
        saran.append("Lihat crop-nya. Plat/halo di belakang teks melanggar NEGATIF #6 kecuali bagian sistem merek yang "
                     "disetujui; teks yang kalah latar diperbaiki di komposisi (posisi, ukuran, latar yang ditenangkan, "
                     "satu gaya subtitle yang tahan di semua latar), bukan dengan plat lokal.")
    data = {"media": a.media, "fps": None if still else a.fps, "frame": semua, "ambang": a.ambang, "butir": rentang}
    sys.exit(putusan("halo_teks", not rentang, baris, saran, a.json, data))


if __name__ == "__main__":
    main()
