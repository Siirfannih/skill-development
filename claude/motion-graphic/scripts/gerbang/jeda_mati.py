#!/usr/bin/env python3
"""Alat ukur jeda mati di tengah gerak: kamera berhenti TOTAL sebentar di antara dua gerak, lalu bergerak lagi.

Indera, bukan polisi. Jeda baca itu sah; yang terasa patah adalah kamera yang mati: gerak besar berhenti mendadak,
bingkai benar-benar beku (hanya kursor kecil yang bergerak), lalu gerak berikutnya mulai dari nol. Penonton membacanya
sebagai render tersendat, bukan napas (review R15: pembuka 1,42-1,79 dan 2,21-2,46 dtk). frame_statis.py tidak
melihatnya karena ia mencari bingkai sama >= 2 dtk; jeda mati umumnya 0,2-1 dtk dan diapit gerak.

Cara ukur (MP4 final):
  beda frame i = rata-rata |luma frame i - frame i-1| pada skala --lebar px (level 0-255)
  DIAM         = beda < --diam berturut-turut, panjang --min-dtk .. --maks-dtk
  sisi         = --sisi dtk sebelum dan sesudah rentang diam; "gerak besar" = >= 3 frame dengan beda >= --besar,
                 "gerak" = >= 3 frame dengan beda >= --gerak (3 frame: satu frame potong bukan gerak kamera)
  JEDA MATI    = rentang DIAM yang satu sisinya gerak besar dan sisi lainnya gerak (kamera berhenti di tengah gerak)
Rentang yang >= 50 % tertutup entri peta_beat.json `tahan` beralasan dicatat sebagai disengaja.

Titik awal dan sumbernya (dikalibrasi sendiri pada render R15 Tuntunly 1920x1080 24 fps; bukan ambang wajib):
  --diam 1.0      satu langkah kuantisasi luma 8-bit (sama dengan lantai frame_statis): R15 1,42-1,79 dtk = 0,2-0,7,
                  kursor kecil saja yang bergerak; talking head diam masih 1-3 (bibir, grain)
  --besar 10      gerak kamera di pembuka R15 memuncak 26-46 sebelum/sesudah jeda; jitter genggam < 5
  --gerak 3       gerak yang mulai lagi pelan (R15 2,6-2,8 dtk: 5-6)
  --min-dtk 0.15  < 4 frame @24 fps adalah titik balik easing, bukan jeda
  --maks-dtk 1.0  lebih lama dari 1 dtk = tahan (beat diam), wilayah frame_statis dan peta_beat `tahan`
  --sisi 0.5      jendela gerak sebelum/sesudah

Pakai:  python3 jeda_mati.py render.mp4 [--peta-beat peta_beat.json] [--json out.json] [--strip dir]
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET (angka ukur; serah_gate hanya melampirkan) · 2 alat/masukan tidak ada.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, frame_di, probe, putusan, tulis_lembar, wajib_alat  # noqa: E402

LEBAR, DIAM, BESAR, GERAK, MIN_DTK, MAKS_DTK, SISI, MIN_FRAME = 160, 1.0, 10.0, 3.0, 0.15, 1.0, 0.5, 3


def beda_per_frame(mp4=None, lebar=LEBAR, frames=None):
    """beda[i] = rata-rata |luma i - luma i-1|; beda[0] = 0. frames = iterable frame gray (uji)."""
    (np,) = wajib_alat("numpy")
    out, prev = [], None
    for f in (frames if frames is not None else baca_frame(mp4, lebar)):
        g = f.astype(np.int16)
        out.append(0.0 if prev is None else float(np.abs(g - prev).mean()))
        prev = g
    return out


def cari(beda, fps, diam=DIAM, besar=BESAR, gerak=GERAK, min_dtk=MIN_DTK, maks_dtk=MAKS_DTK, sisi=SISI, min_frame=MIN_FRAME):
    """-> daftar rentang DIAM berpengapit: {t0, t1, dtk, kiri_maks, kanan_maks, kiri, kanan, mati}."""
    n, out, i = len(beda), [], 1
    k = max(1, int(round(sisi * fps)))
    while i < n:
        if beda[i] >= diam:
            i += 1; continue
        j = i
        while j + 1 < n and beda[j + 1] < diam:
            j += 1
        t0, t1 = (i - 1) / fps, j / fps  # beda[i] = frame i-1 -> i: bingkai beku dari frame i-1 sampai j
        dur = t1 - t0
        if min_dtk - 1e-9 <= dur <= maks_dtk + 1e-9 and i > 1 and j < n - 1:
            kiri, kanan = beda[max(1, i - k):i], beda[j + 1:j + 1 + k]

            def kelas(xs):
                if sum(x >= besar for x in xs) >= min_frame:
                    return "besar"
                return "gerak" if sum(x >= gerak for x in xs) >= min_frame else "diam"
            ki, ka = kelas(kiri), kelas(kanan)
            mati = (ki == "besar" and ka in ("besar", "gerak")) or (ka == "besar" and ki == "gerak")
            out.append({"t0": round(t0, 3), "t1": round(t1, 3), "dtk": round(dur, 3), "beda_maks": round(max(beda[i:j + 1]), 2),
                        "kiri_maks": round(max(kiri), 1), "kanan_maks": round(max(kanan), 1), "kiri": ki, "kanan": ka, "mati": mati})
        i = j + 1
    return out


def alasan_tahan(peta, t0, t1):
    for e in (peta or {}).get("tahan", []):
        if isinstance(e, dict) and e.get("alasan") and "t0" in e and "t1" in e:
            if min(t1, float(e["t1"])) - max(t0, float(e["t0"])) >= 0.5 * (t1 - t0) - 1e-9:
                return e["alasan"]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--peta-beat")
    ap.add_argument("--diam", type=float, default=DIAM); ap.add_argument("--besar", type=float, default=BESAR)
    ap.add_argument("--gerak", type=float, default=GERAK)
    ap.add_argument("--min-dtk", type=float, default=MIN_DTK); ap.add_argument("--maks-dtk", type=float, default=MAKS_DTK)
    ap.add_argument("--sisi", type=float, default=SISI)
    ap.add_argument("--lebar", type=int, default=LEBAR)
    ap.add_argument("--json"); ap.add_argument("--strip", help="folder: lembar frame tiap jeda mati")
    a = ap.parse_args()
    if not os.path.isfile(a.mp4):
        print(f"GAGAL: {a.mp4} tidak ada"); sys.exit(2)
    peta = json.load(open(a.peta_beat, encoding="utf-8")) if a.peta_beat else None
    info = probe(a.mp4); fps = info["fps"]
    b = beda_per_frame(a.mp4, a.lebar)
    if len(b) < 3:
        print(f"GAGAL: {a.mp4} hanya {len(b)} frame terbaca"); sys.exit(2)
    semua = cari(b, fps, a.diam, a.besar, a.gerak, a.min_dtk, a.maks_dtk, a.sisi)
    for x in semua:
        x["alasan_tahan"] = alasan_tahan(peta, x["t0"], x["t1"]) if x["mati"] else None
    mati = [x for x in semua if x["mati"] and not x["alasan_tahan"]]
    baris = [f"jeda_mati {a.mp4}",
             f"  fps {fps:g} · {len(b)} frame · diam < {a.diam:g} level selama {a.min_dtk:g}-{a.maks_dtk:g} dtk · sisi {a.sisi:g} dtk "
             f"(gerak besar >= {a.besar:g}, gerak >= {a.gerak:g})",
             f"  rentang diam pendek: {len(semua)} · diapit gerak (jeda mati): {sum(x['mati'] for x in semua)} · disengaja: "
             f"{sum(1 for x in semua if x['mati'] and x['alasan_tahan'])}"]
    for x in semua:
        if x["mati"]:
            baris.append(f"    {fmt_t(x['t0'])}-{fmt_t(x['t1'])} ({x['dtk']:.2f} dtk, beda maks {x['beda_maks']:.2f}): sebelum {x['kiri']} "
                         f"(maks {x['kiri_maks']:g}) · sesudah {x['kanan']} (maks {x['kanan_maks']:g})"
                         + (f"  disengaja: {x['alasan_tahan']}" if x["alasan_tahan"] else "  JEDA MATI"))
    saran = []
    for x in mati:
        saran.append(f"{fmt_t(x['t0'])}-{fmt_t(x['t1'])}: kamera berhenti total {x['dtk']:.2f} dtk di antara dua gerak. Jeda baca boleh, "
                     "tetapi kamera tetap hidup: biarkan drift kecil (1-3 %) berjalan selama jeda dan sambungkan easing gerak "
                     "sebelum dan sesudahnya (ease-out yang mendarat ke drift, bukan ke nol) (references/kamera.md §1). Bila "
                     "beku itu memang beat, tulis di peta_beat.json `tahan` beserta alasannya.")
        if a.strip:
            os.makedirs(a.strip, exist_ok=True)
            ts = [max(0.0, x["t0"] - 0.25), x["t0"], (x["t0"] + x["t1"]) / 2, x["t1"], x["t1"] + 0.25]
            p = os.path.join(a.strip, f"jeda_mati_{x['t0']:07.3f}.jpg")
            tulis_lembar([frame_di(a.mp4, t, 480) for t in ts], [fmt_t(t) for t in ts], p, kolom=5)
            x["strip"] = p; saran.append(f"  lihat {p}")
    sys.exit(putusan("jeda_mati", not mati, baris, saran, a.json,
                     {"mp4": a.mp4, "fps": fps, "diam": a.diam, "besar": a.besar, "gerak": a.gerak, "min_dtk": a.min_dtk,
                      "maks_dtk": a.maks_dtk, "sisi": a.sisi, "rentang": semua, "jeda_mati": mati}))


if __name__ == "__main__":
    main()
