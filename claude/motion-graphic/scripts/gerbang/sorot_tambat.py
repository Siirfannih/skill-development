#!/usr/bin/env python3
"""Meteran sorot_tambat: kotak sorot (outline aksen jenuh) yang tidak menempel ke elemen yang disorot, di SELURUH render.

Sorot, seleksi, dan outline UI bekerja bila ia menempel ke tepi elemen target: mata membaca "yang ini". Sorot yang
diletakkan dengan koordinat tangan meleset beberapa piksel, memotong elemen, atau menyelimuti dua kartu sekaligus, dan
terbaca sebagai pekerjaan tempelan. Kasus asal: garis sorot kuning-hijau di 94,6 dtk Tuntunly R21 dan R22 (K30) memotong
kartu "Explainer" dan tetangganya; lolos dua putaran QC karena yang dicek hanya timestamp keluhan.

Cara ukur (per frame, skala asli):
  1. Sorot = komponen piksel jenuh (HSV S >= 140, V >= 140, rona apa pun kecuali --rona dibatasi) yang berbentuk
     garis keliling kotak: lebar >= 60 px, tinggi >= 30 px, isi <= 35 % kotak, keempat sisi terisi >= 60 %.
  2. Tepi UI = beda luma >= 6 level antar-piksel bertetangga (tepi UI terang-di-atas-terang memang halus), piksel sorot
     dan pendarnya dibuang.
  3. Garis memotong = tepi UI lurus dan tipis (<= 12 px; pita lebih lebar = tekstur gambar) yang melintang DI DALAM
     sorot sepanjang >= 70 % tinggi/lebar dalamnya: sorot menyelimuti batas dua elemen atau memotong satu elemen.
     Pengecualian: tepi elemen di dekat >= 3 sisi (<= 64 px) dengan jarak hampir sama (selisih <= 32 px) = sorot berjarak
     di sekitar SATU elemen (dicatat `bersarang`, garis di dalamnya milik elemen itu, tidak ditandai).
  4. Sisi "tertambat" bila ada tepi sejajar dalam +-N px (bawaan 14) sepanjang >= 50 % sisi. Garis sorot yang menimpa
     tepi elemen menyembunyikan tepi itu, jadi sisi tak tertambat hanya informasi pendukung.
  Ditandai bila ada garis memotong DAN >= 3 sisi lepas (sorot melintasi elemen tanpa menempel ke tepi mana pun). Garis
  di dalam sorot yang sisinya menempel (pil, bilah progres di dalam kartu yang disorot) adalah isi elemen, bukan potongan.
  Sorot yang menimpa persis tepi kartu menyembunyikan tepi itu (keempat sisi tampak lepas), jadi "sisi lepas" saja tidak
  menandai. Batas alat: sorot yang mengambang di bidang polos tanpa elemen di bawahnya tidak tertangkap; itu tugas mata.
  skor = garis memotong + sisi lepas.

Kalibrasi (pindai penuh 4 fps, Tuntunly R21 dan R22, 1920x1080, 429 frame; dicek 11 Des 2026): masing-masing 14 kotak
sorot terdeteksi (frame x kotak); tepat 1 rentang ditandai di keduanya: 94,50 dtk, bbox [704, 344, 588, 160], garis
memotong x=1202 dan x=1242 (celah antara kartu "Explainer" dan "Carousel"). 13 sorot lain (baris daftar 11,5 dtk, kartu
video 83,5 dtk, pil "head start" 87,5-88,25 dtk) menempel atau menyelimuti satu elemen dan tidak ditandai.
Fixture tes: scripts/tests/fixtures/satu_putaran/sorot_*.jpg.
Sorot yang sengaja lepas dari elemen (mis. lingkaran tangan bebas) diberi alasan di laporan; alat ini tidak menolak.
Pasangannya di sumber: adaptor/hyperframes/lint/sorot_koordinat.py (overlay sorot berkoordinat tetap).

Pakai:  python3 sorot_tambat.py render.mp4 [--fps 4] [--dari S --sampai S] [--out DIR] [--json out.json]
        python3 sorot_tambat.py frame1.png ...      (still)
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET (ada sorot lepas untuk dilihat) · 2 alat/masukan tidak ada.
"""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, probe, putusan, wajib_alat  # noqa: E402
from halo_teks import GAMBAR, gabung, tulis_crop  # noqa: E402


def cari_sorot(rgb, smin=140, vmin=140, rona=None):
    """-> ([{bbox, tebal, isi_sisi, _id}], label komponen) kotak outline jenuh di frame RGB."""
    np, cv2 = wajib_alat("numpy", "cv2")
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    m = (hsv[..., 1] >= smin) & (hsv[..., 2] >= vmin)
    if rona:
        h0, h1 = rona
        m &= (hsv[..., 0] >= h0) & (hsv[..., 0] <= h1)
    m = cv2.morphologyEx(m.astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    out = []
    for i in range(1, n):
        x, y, w, h, a = (int(v) for v in st[i])
        if w < 60 or h < 30 or a > 0.35 * w * h:
            continue
        c = lab[y:y + h, x:x + w] == i
        t = max(3, int(round(a / (2.0 * (w + h)))))
        b = t + 3
        isi = [float(c[:b].any(0).mean()), float(c[-b:].any(0).mean()), float(c[:, :b].any(1).mean()), float(c[:, -b:].any(1).mean())]
        if min(isi) < 0.6:
            continue
        out.append({"bbox": [x, y, w, h], "tebal": t, "isi_sisi": [round(v, 2) for v in isi], "_id": i})
    return out, lab


def periksa(rgb, s, lab, N=14, beda=6):
    """Tambatan satu sorot. -> dict {sisi: {atas: bool..}, memotong: [...], skor, lepas}."""
    np, cv2 = wajib_alat("numpy", "cv2")
    g = cv2.GaussianBlur(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (3, 3), 0).astype(np.int16)
    H, W = g.shape
    # hanya garis sorot ini + pendarnya yang dibuang; elemen jenuh lain (tombol biru, aksen) tetap tepi UI
    buang = cv2.dilate((lab == s["_id"]).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    ev = np.zeros((H, W), bool); eh = np.zeros((H, W), bool)
    ev[:, 1:-1] = np.abs(g[:, 2:] - g[:, :-2]) >= beda       # tepi tegak
    eh[1:-1, :] = np.abs(g[2:, :] - g[:-2, :]) >= beda       # tepi datar
    ev &= ~buang; eh &= ~buang
    x, y, w, h = s["bbox"]; t = s["tebal"]
    xa, xb = x + int(0.1 * w), x + int(0.9 * w)
    ya, yb = y + int(0.1 * h), y + int(0.9 * h)

    def baris(yy):
        return float(eh[yy - 1:yy + 2, xa:xb].any(0).mean()) if 1 <= yy < H - 1 else 0.0

    def kolom(xx):
        return float(ev[ya:yb, xx - 1:xx + 2].any(1).mean()) if 1 <= xx < W - 1 else 0.0

    pa, pb, pl, pk = y + t // 2, y + h - 1 - t // 2, x + t // 2, x + w - 1 - t // 2
    sej = {"atas": max(baris(pa + d) for d in range(-N, N + 1)), "bawah": max(baris(pb + d) for d in range(-N, N + 1)),
           "kiri": max(kolom(pl + d) for d in range(-N, N + 1)), "kanan": max(kolom(pk + d) for d in range(-N, N + 1))}
    i0, i1 = x + t + N + 2, x + w - t - N - 2
    j0, j1 = y + t + N + 2, y + h - t - N - 2
    vx = [xx for xx in range(max(i0, 1), min(i1, W - 1)) if ev[y + t + 2:y + h - t - 2, xx - 1:xx + 2].any(1).mean() >= 0.7]
    hy = [yy for yy in range(max(j0, 1), min(j1, H - 1)) if eh[yy - 1:yy + 2, x + t + 2:x + w - t - 2].any(0).mean() >= 0.7]
    garis = [("x", p) for p in runtun(vx)] + [("y", p) for p in runtun(hy)]
    # elemen bersarang: garis dekat keempat sisi dengan jarak (padding) hampir sama = sorot berjarak di sekitar SATU elemen
    dekat = {"kiri": [p for s_, p in garis if s_ == "x" and p - x <= 64], "kanan": [p for s_, p in garis if s_ == "x" and x + w - p <= 64],
             "atas": [p for s_, p in garis if s_ == "y" and p - y <= 64], "bawah": [p for s_, p in garis if s_ == "y" and y + h - p <= 64]}
    bersarang = None
    ada = {k: v for k, v in dekat.items() if v}
    if len(ada) >= 3:
        pad = {"kiri": min(dekat["kiri"]) - x if dekat["kiri"] else None,
               "kanan": x + w - max(dekat["kanan"]) if dekat["kanan"] else None,
               "atas": min(dekat["atas"]) - y if dekat["atas"] else None,
               "bawah": y + h - max(dekat["bawah"]) if dekat["bawah"] else None}
        nilai = [v for v in pad.values() if v is not None]
        if max(nilai) - min(nilai) <= 32:
            bersarang = pad
            garis = []  # semua garis di dalam milik elemen yang diselimuti
    memotong = [list(g_) for g_ in garis]
    lepas = [k for k, v in sej.items() if v < 0.5]
    return {"sisi_tertambat": {k: bool(v >= 0.5) for k, v in sej.items()}, "sejajar": {k: round(v, 2) for k, v in sej.items()},
            "bersarang": bersarang, "memotong": memotong, "skor": len(memotong) + len(lepas),
            "lepas": bool(memotong) and len(lepas) >= 3}


def runtun(pos, celah=3, lebar_maks=12):
    """Posisi garis berurutan -> pusat tiap runtun; runtun lebih lebar dari lebar_maks = tekstur, bukan tepi elemen."""
    out, mulai, akhir = [], None, None
    for p in pos + [None]:
        if p is not None and akhir is not None and p - akhir <= celah:
            akhir = p; continue
        if mulai is not None and akhir - mulai <= lebar_maks:
            out.append((mulai + akhir) // 2)
        mulai = akhir = p
    return out


def ukur_frame(rgb, rona=None, N=14):
    sorot, lab = cari_sorot(rgb, rona=rona)
    return [{**{k: v for k, v in s.items() if k != "_id"}, **periksa(rgb, s, lab, N=N)} for s in sorot]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("media", nargs="+", help="render.mp4, atau satu/lebih still (png/jpg)")
    ap.add_argument("--fps", type=float, default=4.0)
    ap.add_argument("--dari", type=float); ap.add_argument("--sampai", type=float)
    ap.add_argument("--rona", help="batasi rona sorot (OpenCV 0-179), mis. 25-45 untuk kuning-hijau")
    ap.add_argument("--toleransi", type=int, default=14, help="N px: tepi elemen sejajar dianggap tambatan")
    ap.add_argument("--out", help="folder crop 100 %% tiap rentang sorot lepas")
    ap.add_argument("--json")
    a = ap.parse_args()
    np, cv2 = wajib_alat("numpy", "cv2")
    for m in a.media:
        if not os.path.exists(m):
            print(f"GAGAL: {m} tidak ada"); sys.exit(2)
    rona = tuple(int(v) for v in a.rona.split("-")) if a.rona else None
    still = all(m.lower().endswith(GAMBAR) for m in a.media)
    if still:
        sumber = []
        for m in a.media:
            im = cv2.imread(m)
            if im is None:
                print(f"GAGAL: {m} bukan gambar"); sys.exit(2)
            sumber.append((m, cv2.cvtColor(im, cv2.COLOR_BGR2RGB)))
    else:
        info = probe(a.media[0])
        ss = a.dari or 0.0
        t = (a.sampai - ss) if a.sampai is not None else None
        sumber = ((ss + i / a.fps, f) for i, f in enumerate(
            baca_frame(a.media[0], info["lebar"], gray=False, ss=ss if a.dari else None, t=t, fps_keluar=a.fps)))
    temuan, frame_simpan, semua, n_sorot = [], {}, 0, 0
    for kunci, rgb in sumber:
        semua += 1
        for it in ukur_frame(rgb, rona, a.toleransi):
            n_sorot += 1
            if it["lepas"]:
                temuan.append((semua if still else kunci, {**it, "jenis": "lepas"}))
                frame_simpan.setdefault(semua if still else kunci, rgb)
    rentang = gabung(temuan, 0.5 if still else 1.0 / a.fps)
    for i, r in enumerate(rentang):
        k = r["t_maks"]
        if still:
            r["still"] = a.media[int(r["t0"]) - 1]; r["t0"] = r["t1"] = r["t_maks"] = None
        else:
            r["t0"], r["t1"], r["t_maks"] = (round(v, 3) for v in (r["t0"], r["t1"], r["t_maks"]))
        detail = next(it for tk, it in temuan if tk == k and it["bbox"] == r["bbox"])
        r.update({kk: detail[kk] for kk in ("sisi_tertambat", "memotong", "tebal")})
        if a.out:
            nama = (f"sorot_{i + 1:02d}_{os.path.basename(r['still'])}.jpg" if still else f"sorot_{i + 1:02d}_{k:07.2f}s.jpg")
            r["crop"] = os.path.join(a.out, nama)
            tulis_crop(frame_simpan[k], r["bbox"], r["crop"], pad=120)
    baris = [f"sorot_tambat {', '.join(a.media)}", f"  frame diperiksa: {semua}" + ("" if still else f" ({a.fps:g} fps)"),
             f"  sorot terdeteksi (frame x kotak): {n_sorot} · rentang sorot lepas: {len(rentang)}"]
    for r in rentang:
        lok = r.get("still") or f"{fmt_t(r['t0'])}-{fmt_t(r['t1'])} (puncak {r['t_maks']:.2f} dtk)"
        lepas = [k for k, v in r["sisi_tertambat"].items() if not v]
        mp = ", ".join(f"{s}={v}" for s, v in r["memotong"]) or "-"
        baris.append(f"  - {lok} · bbox {r['bbox']} · sisi tak tertambat: {', '.join(lepas) or '-'} · garis memotong: {mp}"
                     + (f" · crop {r['crop']}" if r.get("crop") else ""))
    saran = []
    if rentang:
        saran.append("Lihat crop 100 %. Sorot ditambatkan ke kotak batas elemen target di sumber (getBoundingClientRect "
                     "atau sorot sebagai anak elemen), bukan koordinat tangan; satu sorot = satu elemen.")
    data = {"media": a.media, "fps": None if still else a.fps, "frame": semua, "sorot": n_sorot, "butir": rentang}
    sys.exit(putusan("sorot_tambat", not rentang, baris, saran, a.json, data))


if __name__ == "__main__":
    main()
