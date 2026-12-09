#!/usr/bin/env python3
"""Alat ukur keterbacaan di HP: seberapa besar dan seberapa kontras teks yang terlihat di MP4 bila ditonton di HP.

Membaca MP4 final. Di setiap titik sampel (tiap --tiap dtk, ditambah --titik dan waktu tahan event teks.* dari
events.json) alat ini:
  1. mendeteksi baris teks yang tertanam di frame (tanpa OCR: tepi morfologis -> penutupan horizontal -> komponen;
     dua lintasan: tepi yang diam terhadap frame +-2 (teks overlay di atas footage bergerak) dan semua tepi
     (teks di dalam rekaman layar yang bergerak); disaring bentuk dan pola goresan);
  2. mengukur tinggi-x (median batas bawah - median batas atas tiap kolom huruf; tinggi kapital bila huruf besar
     semua/angka) sebagai % tinggi frame, lalu
     mengubahnya ke pt di HP (spec/hp-layar.json: lebar HP 390 pt; 16:9 di feed -> tinggi video 219 pt);
  3. mengukur kontras teks terhadap latar di kotak baris (rasio mirip WCAG);
  4. untuk tampilan vertikal: apakah baris teks masuk zona UI platform (TikTok/Reels/Shorts, asumsi di spec);
  5. menulis lembar kontak skala HP (1 px = 1 pt, lebar 390) dengan kotak merah/hijau untuk ditonton editor.

Ambang (spec/hp-layar.json, sumber/asumsi tertulis di sana):
  tinggi-x >= huruf.min_pt (11 pt, Apple HIG) x rasio_tinggi_x (0,52, asumsi) = 5,7 pt di HP
  kontras >= 4,5 (teks normal) / 3,0 (teks >= 18 pt) (WCAG 2.2 SC 1.4.3)
Keterbatasan (dicetak juga): deteksi tanpa OCR bisa melewatkan teks yang sedang bergerak/miring/tulisan tangan dan
bisa salah menandai pola kain/grafis sebagai teks. Lembar kontak adalah bukti utamanya; angka adalah penunjuk.

Pakai:  python3 keterbacaan_hp.py render.mp4 [--titik 88,90.5] [--events events.json] [--tiap 2]
                                  [--tampilan auto|feed|vertikal] [--platform tiktok,reels,shorts]
                                  [--lembar hp.jpg] [--json out.json]
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET · 2 alat/masukan tidak ada.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, probe, putusan, tulis_lembar, wajib_alat  # noqa: E402

AKAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC = os.path.join(AKAR, "spec", "hp-layar.json")
W_UKUR = 1280  # lebar analisis (px); hasil dinyatakan relatif tinggi frame, jadi tidak bergantung angka ini


def luminans(np, rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def baris_teks(np, cv2, fr):
    """fr: 5 frame RGB berurutan (t-2f..t+2f). Mengembalikan daftar baris {x,y,w,h,xh,kontras} pada frame tengah."""
    f = fr[len(fr) // 2]; H = f.shape[0]
    gs = [cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), (3, 3), 0) for x in fr]
    g = gs[len(gs) // 2]
    grad = cv2.morphologyEx(cv2.cvtColor(f, cv2.COLOR_RGB2GRAY), cv2.MORPH_GRADIENT,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    diam = np.max([cv2.absdiff(gs[0], g), cv2.absdiff(gs[-1], g)], axis=0) < 30
    tepi_semua = (grad > 45).astype(np.uint8)
    hasil = []
    for e in (tepi_semua & diam.astype(np.uint8), tepi_semua):
        cl = cv2.morphologyEx(e, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (11, 3)))
        n, _, st, _ = cv2.connectedComponentsWithStats(cl, 8)
        for i in range(1, n):
            x, y, w, h, _ = st[i]
            if not (0.012 * H <= h <= 0.15 * H and w >= 1.8 * h):
                continue
            if e[y:y + h, x:x + w].mean() < 0.12:
                continue
            roi = g[y:y + h, x:x + w]
            _, b = cv2.threshold(roi, 0, 1, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            tepi_kotak = np.concatenate([b[0], b[-1], b[:, 0], b[:, -1]]).mean()
            tx = b if tepi_kotak < 0.5 else 1 - b  # kelas teks = kelas yang jarang menyentuh tepi kotak
            prof = tx.mean(1)
            if prof.max() <= 0 or tx.mean() < 0.08 or tx.mean() > 0.7:
                continue
            # tinggi-x = median batas bawah kolom - median batas atas kolom: tangkai naik/turun (l, t, p, g) sempit,
            # jadi tidak menggeser median; untuk teks huruf besar/angka hasilnya tinggi kapital.
            kol = tx.any(0)
            if kol.sum() < 3:
                continue
            atas = np.argmax(tx[:, kol], axis=0); bawah = tx.shape[0] - 1 - np.argmax(tx[::-1, kol], axis=0)
            inti = int(np.median(bawah) - np.median(atas) + 1)
            tengah = tx[int(np.median(atas) + inti / 2)] if 0 <= int(np.median(atas) + inti / 2) < tx.shape[0] else tx[int(np.argmax(prof))]
            goresan = int(np.sum(np.diff(tengah.astype(int)) == 1)) / (w / max(inti, 1))
            if not 0.4 <= goresan <= 3.5 or inti < 3:
                continue
            # baris teks = beberapa glif berjajar; mata/alis/lipatan kain biasanya 1-2 bentuk
            ng, _, gst, _ = cv2.connectedComponentsWithStats(tx.astype(np.uint8), 8)
            if sum(1 for j in range(1, ng) if gst[j, 3] >= 0.5 * inti) < 3:
                continue
            rgb = f[y:y + h, x:x + w]
            lt, lb = float(np.median(luminans(np, rgb[tx > 0]))), float(np.median(luminans(np, rgb[tx == 0])))
            kr = (max(lt, lb) + 0.05) / (min(lt, lb) + 0.05)
            if kr < 1.3:
                continue  # tidak terlihat sebagai teks
            hasil.append({"x": int(x), "y": int(y), "w": int(w), "h": int(h), "xh": inti / H, "kontras": round(kr, 2)})
    # buang duplikat antar-lintasan (kotak yang sebagian besar menumpuk): simpan yang lebih kecil (lebih rapat ke teks)
    hasil.sort(key=lambda r: r["w"] * r["h"])
    simpan = []
    for r in hasil:
        dup = False
        for s in simpan:
            ix = max(0, min(r["x"] + r["w"], s["x"] + s["w"]) - max(r["x"], s["x"]))
            iy = max(0, min(r["y"] + r["h"], s["y"] + s["h"]) - max(r["y"], s["y"]))
            if ix * iy > 0.5 * min(r["w"] * r["h"], s["w"] * s["h"]):
                dup = True; break
        if not dup:
            simpan.append(r)
    return simpan


def titik_events(path):
    d = json.load(open(path, encoding="utf-8"))
    out = []
    for e in d.get("events", []):
        if str(e.get("kelas", "")).startswith("teks."):
            out.append(float(e["t"]) + float(e.get("durasi_gerak") or 0) + 0.2)  # saat teks sudah diam terbaca
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--titik", default="", help="dtk dipisah koma (mis. timestamp subtitle/teks kinetik)")
    ap.add_argument("--events", help="events.json (spec/schema/events.schema.json): sampel di tiap event teks.*")
    ap.add_argument("--tiap", type=float, default=2.0, help="sampel rata tiap N dtk (0 = mati)")
    ap.add_argument("--tampilan", default="auto", choices=["auto", "feed", "vertikal"])
    ap.add_argument("--platform", default="tiktok,reels,shorts")
    ap.add_argument("--spec", default=SPEC)
    ap.add_argument("--lembar", help="JPG lembar kontak skala HP (bawaan: <mp4>.hp.jpg)")
    ap.add_argument("--json")
    a = ap.parse_args()
    for p in (a.mp4, a.spec):
        if not os.path.exists(p):
            print(f"GAGAL: {p} tidak ada"); sys.exit(2)
    np, cv2 = wajib_alat("numpy", "cv2")
    wajib_alat("ffmpeg")
    sp = json.load(open(a.spec, encoding="utf-8"))
    info = probe(a.mp4); fps = info["fps"]; rasio = info["lebar"] / info["tinggi"]
    tampil = a.tampilan if a.tampilan != "auto" else ("vertikal" if rasio < 0.8 else "feed")
    lebar_pt = sp["hp"]["lebar_pt"]
    tinggi_video_pt = lebar_pt / rasio  # kedua tampilan: lebar video = lebar HP
    x_min_pt = sp["huruf"]["min_pt"] * sp["huruf"]["rasio_tinggi_x"]
    x_besar_pt = sp["huruf"]["besar_pt"] * sp["huruf"]["rasio_tinggi_x"]
    zona = {}
    if tampil == "vertikal":
        for p in [s.strip() for s in a.platform.split(",") if s.strip()]:
            if p not in sp["zona_ui_vertikal"]:
                print(f"GAGAL: platform {p} tidak ada di {a.spec}"); sys.exit(2)
            zona[p] = sp["zona_ui_vertikal"][p]
    ts = set()
    if a.tiap > 0:
        k = a.tiap / 2
        while k < info["durasi"] - 2 / fps:
            ts.add(round(k, 3)); k += a.tiap
    for s in [s for s in a.titik.split(",") if s.strip()]:
        ts.add(round(float(s), 3))
    if a.events:
        ts.update(round(t, 3) for t in titik_events(a.events))
    ts = sorted(t for t in ts if 2 / fps <= t <= info["durasi"] - 3 / fps)
    sampel, gambar, label = [], [], []
    for t in ts:
        fr = list(baca_frame(a.mp4, W_UKUR, gray=False, ss=t - 2 / fps, n_frame=5))
        if len(fr) < 5:
            continue
        H = fr[2].shape[0]
        brs = baris_teks(np, cv2, fr)
        for r in brs:
            r["xh_pt"] = round(r["xh"] * tinggi_video_pt, 2)
            r["xh_persen"] = round(100 * r["xh"], 2)
            besar = r["xh_pt"] >= x_besar_pt
            r["kontras_min"] = sp["kontras"]["besar"] if besar else sp["kontras"]["normal"]
            r["kecil"] = r["xh_pt"] < x_min_pt
            r["kontras_kurang"] = r["kontras"] < r["kontras_min"]
            r["zona_ui"] = []
            for p, z in zona.items():
                fx0, fx1 = r["x"] / W_UKUR, (r["x"] + r["w"]) / W_UKUR
                fy0, fy1 = r["y"] / H, (r["y"] + r["h"]) / H
                if fy0 < z["atas"] or fy1 > 1 - z["bawah"] or fx0 < z["kiri"] or fx1 > 1 - z["kanan"]:
                    r["zona_ui"].append(p)
            r["luar"] = r["kecil"] or r["kontras_kurang"] or bool(r["zona_ui"])
        sampel.append({"t": t, "baris": brs})
        # pratinjau skala HP: 1 px = 1 pt
        pw, ph = int(lebar_pt), int(round(tinggi_video_pt / 2) * 2)
        im = cv2.resize(fr[2], (pw, ph), interpolation=cv2.INTER_AREA).copy()
        s = pw / W_UKUR
        for p, z in zona.items():
            for (x0, y0, x1, y1) in ((0, 0, 1, z["atas"]), (0, 1 - z["bawah"], 1, 1), (1 - z["kanan"], 0, 1, 1)):
                ov = im.copy(); cv2.rectangle(ov, (int(x0 * pw), int(y0 * ph)), (int(x1 * pw), int(y1 * ph)), (90, 90, 90), -1)
                im = cv2.addWeighted(ov, 0.25, im, 0.75, 0)
        for r in brs:
            cv2.rectangle(im, (int(r["x"] * s), int(r["y"] * s)), (int((r["x"] + r["w"]) * s), int((r["y"] + r["h"]) * s)),
                          (255, 40, 40) if r["luar"] else (40, 220, 40), 1)
        gambar.append(im)
        kecil = min((r["xh_pt"] for r in brs), default=None)
        label.append(f"{fmt_t(t)} " + (f"x {kecil:.1f}pt" if kecil is not None else "-"))
    if not sampel:
        print("GAGAL: tidak ada titik sampel terbaca"); sys.exit(2)
    lembar = a.lembar or os.path.splitext(a.mp4)[0] + ".hp.jpg"
    tulis_lembar(gambar, label, lembar, kolom=4)
    semua = [dict(r, t=s["t"]) for s in sampel for r in s["baris"]]
    luar = [r for r in semua if r["luar"]]
    t_luar = sorted({r["t"] for r in luar})
    baris = [f"keterbacaan_hp {a.mp4}",
             f"  tampilan {tampil} · HP {lebar_pt} pt lebar -> tinggi video {tinggi_video_pt:.0f} pt · "
             f"{info['lebar']}x{info['tinggi']} {fps:g} fps (ffprobe)",
             f"  ambang: tinggi-x >= {x_min_pt:.2f} pt (= {100 * x_min_pt / tinggi_video_pt:.2f} % tinggi frame = "
             f"{x_min_pt / tinggi_video_pt * info['tinggi']:.0f} px pada {info['tinggi']} p) · kontras >= {sp['kontras']['normal']:g} "
             f"(>= {sp['kontras']['besar']:g} untuk teks >= {sp['huruf']['besar_pt']} pt)" + (f" · zona UI: {','.join(zona)}" if zona else ""),
             f"  sampel {len(sampel)} titik · baris teks terdeteksi {len(semua)} · di luar target {len(luar)} baris di {len(t_luar)} titik",
             f"  lembar kontak skala HP: {lembar}",
             "  keterbatasan: tanpa OCR; teks bergerak/miring/tulisan tangan bisa terlewat, pola grafis bisa salah terbaca teks."
             " Tonton lembarnya: kotak merah = di luar target, hijau = dalam target."]
    for s in sampel:
        for r in s["baris"]:
            if not r["luar"] and s["t"] not in t_luar:
                continue
            why = []
            if r["kecil"]: why.append(f"kecil ({r['xh_pt']:.1f} < {x_min_pt:.1f} pt)")
            if r["kontras_kurang"]: why.append(f"kontras {r['kontras']:.1f} < {r['kontras_min']:g}")
            if r["zona_ui"]: why.append("zona UI " + ",".join(r["zona_ui"]))
            pos = f"x{100 * r['x'] / W_UKUR:.0f}-{100 * (r['x'] + r['w']) / W_UKUR:.0f}% y{r['y'] * 100 // (W_UKUR / rasio):.0f}%"
            baris.append(f"    {fmt_t(s['t'])} {pos} tinggi-x {r['xh_persen']:.2f} %H = {r['xh_pt']:.1f} pt · kontras {r['kontras']:.1f}"
                         + (f" · DI LUAR: {'; '.join(why)}" if why else " · dalam"))
    saran = []
    if any(r["kecil"] for r in luar):
        px = x_min_pt / tinggi_video_pt * info["tinggi"]
        saran.append(f"Teks kecil: di HP tinggi-x di bawah {x_min_pt:.1f} pt. Perbesar sampai tinggi-x >= {px:.0f} px "
                     f"(font kira-kira {px / sp['huruf']['rasio_tinggi_x']:.0f} px pada {info['tinggi']} p), atau bila itu UI di rekaman "
                     f"layar, zoom/crop ke bagian yang dibicarakan (C02 push-in / C01 zoom mikro) supaya UI-nya ikut membesar.")
        saran.append("Teks yang memang tidak perlu dibaca (dekorasi, UI latar) boleh kecil: buat jelas sebagai latar "
                     "(blur/redup) supaya mata tidak mencoba membacanya.")
    if any(r["kontras_kurang"] for r in luar):
        saran.append(f"Kontras kurang: beri pelat gelap/terang di belakang teks, bayangan lembut, atau ganti warna sampai rasio "
                     f">= {sp['kontras']['normal']:g}. Garis tepi tipis sering hilang saat video dikompres platform.")
    if any(r["zona_ui"] for r in luar):
        saran.append("Teks masuk zona UI aplikasi: geser ke tengah frame, keluar dari pita atas/bawah dan kolom tombol kanan.")
    if not semua:
        saran.append("Tidak ada baris teks terdeteksi. Bila video memang berteks, tonton lembar kontak: detektor bisa melewatkannya.")
    sys.exit(putusan("keterbacaan_hp", not luar, baris, saran, a.json,
                     {"mp4": a.mp4, "tampilan": tampil, "tinggi_video_pt": tinggi_video_pt, "ambang_xh_pt": x_min_pt,
                      "lembar": lembar, "sampel": sampel, "titik_di_luar": t_luar}))


if __name__ == "__main__":
    main()
