#!/usr/bin/env python3
"""Alat ukur kedip: flash atau dip kecerahan 1-2 frame di SELURUH render (bukan hanya di timestamp keluhan).

Membaca MP4 final. Tiap frame diringkas jadi rata-rata luma (0-255) pada skala kecil. Sebuah frame (atau pasangan 2 frame)
ditandai bila kecerahannya melonjak dari KEDUA tetangganya lalu kembali:
  TERANG  luma[i] - max(luma[i-1], luma[i+1]) >= ambang       (flash putih/terang 1 frame)
  GELAP   min(luma[i-1], luma[i+1]) - luma[i] >= ambang       (dip gelap/inversi 1 frame)
  versi 2 frame: min(luma[i], luma[i+1]) vs max(luma[i-1], luma[i+2]) (dan kebalikannya).
Potong biasa (anak tangga: terang -> gelap lalu tetap) TIDAK ditandai karena frame sesudahnya tidak kembali.
Berbeda dengan tanda KEDIP di juri/frame_audit.py (yang mensyaratkan kedua tetangga mirip satu sama lain), flash yang
jatuh TEPAT di titik potong (142 > 188 > 64) tetap tertangkap.

Kenapa alat ini ada: keluhan K01 Tuntunly ("flash putih tiba-tiba, terasa glitch", 36,2 dtk) diperbaiki di titik itu saja;
dua flash sekelas (13,125 dtk +46 dan 69,5 dtk +58) tetap ada di R14 dan lolos G12 karena G12 hanya memeriksa timestamp.

Ambang dan sumbernya:
  --ambang 24  dikalibrasi pada R13/R14 Tuntunly (24 fps, skala 128 px): flash yang dikeluhkan pemilik = 30 level
               (K01, dip/inversi 1 f); anak tangga potong biasa yang tidak dikeluhkan = 16-18 level. 24 = tengahnya.
               ASUMSI satu proyek; kalibrasi ulang bila ada keluhan/penerimaan baru.
Kedip yang disengaja (mis. flash transisi bergaya yang disetujui) ditulis di peta_beat.json
`kedip`: [{"t": dtk, "alasan": "..."}] (cocok bila |t - t_kedip| <= 1 frame) dan dicatat sebagai beralasan.

Pakai:  python3 kedip.py render.mp4 [--peta-beat peta_beat.json] [--ambang 24] [--json out.json] [--strip dir]
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET · 2 alat/masukan tidak ada.
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, frame_di, probe, putusan, tulis_lembar, wajib_alat  # noqa: E402

LEBAR = 128


def luma_per_frame(mp4):
    (np,) = wajib_alat("numpy")
    return [float(np.mean(f)) for f in baca_frame(mp4, LEBAR)]


def cari_kedip(y, ambang):
    """Daftar {f, n, arah, beda}: n = 1 atau 2 frame. Pasangan 2 f yang tumpang-tindih dengan 1 f diabaikan."""
    hasil, dipakai = [], set()
    for i in range(1, len(y) - 1):
        naik = y[i] - max(y[i - 1], y[i + 1]); turun = min(y[i - 1], y[i + 1]) - y[i]
        if max(naik, turun) >= ambang:
            hasil.append({"f": i, "n": 1, "arah": "TERANG" if naik >= turun else "GELAP", "beda": round(max(naik, turun), 1)})
            dipakai.add(i)
    for i in range(1, len(y) - 2):
        if i in dipakai or i + 1 in dipakai:
            continue
        naik = min(y[i], y[i + 1]) - max(y[i - 1], y[i + 2]); turun = min(y[i - 1], y[i + 2]) - max(y[i], y[i + 1])
        if max(naik, turun) >= ambang:
            hasil.append({"f": i, "n": 2, "arah": "TERANG" if naik >= turun else "GELAP", "beda": round(max(naik, turun), 1)})
    return sorted(hasil, key=lambda k: k["f"])


def alasan_peta(peta, t, fps):
    for e in (peta or {}).get("kedip", []):
        if abs(float(e.get("t", -99)) - t) <= 1.0 / fps + 1e-6 and e.get("alasan"):
            return e["alasan"]
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--peta-beat")
    ap.add_argument("--ambang", type=float, default=24.0, help="beda luma rata-rata (level 0-255) dari kedua tetangga")
    ap.add_argument("--json")
    ap.add_argument("--strip", help="folder: tulis lembar frame sebelum/kedip/sesudah untuk tiap kedip di luar target")
    a = ap.parse_args()
    if not os.path.isfile(a.mp4):
        print(f"GAGAL: {a.mp4} tidak ada"); sys.exit(2)
    peta = json.load(open(a.peta_beat, encoding="utf-8")) if a.peta_beat else None
    info = probe(a.mp4); fps = info["fps"]
    y = luma_per_frame(a.mp4)
    if len(y) < 3:
        print(f"GAGAL: {a.mp4} hanya {len(y)} frame terbaca"); sys.exit(2)
    temuan = []
    for k in cari_kedip(y, a.ambang):
        t = k["f"] / fps
        temuan.append({**k, "t": round(t, 3), "luma": [round(v, 1) for v in y[k["f"] - 1:k["f"] + k["n"] + 1]],
                       "alasan_peta": alasan_peta(peta, t, fps)})
    luar = [x for x in temuan if not x["alasan_peta"]]
    baris = [f"kedip {a.mp4}",
             f"  fps {fps:g} (ffprobe) · {len(y)} frame dibaca · {info['durasi']:.2f} dtk · ambang {a.ambang:g} level luma",
             f"  kedip 1-2 frame: {len(temuan)} · beralasan di peta beat: {len(temuan) - len(luar)} · di luar target: {len(luar)}"]
    for x in temuan:
        st = f"beralasan: {x['alasan_peta']}" if x["alasan_peta"] else "DI LUAR TARGET"
        baris.append(f"    {fmt_t(x['t'])} f{x['f']} {x['arah']} {x['n']} f, beda {x['beda']:g} · luma {' > '.join(f'{v:g}' for v in x['luma'])} · {st}")
    saran = []
    for x in luar:
        saran.append(f"{fmt_t(x['t'])}: frame {x['arah'].lower()} {x['n']} f di antara dua frame yang {'lebih gelap' if x['arah'] == 'TERANG' else 'lebih terang'}. "
                     f"Penonton membacanya sebagai glitch (K01). Buang, ganti dengan potong bersih/gerak kamera, atau bila flash "
                     f"memang gaya yang disetujui tulis di peta_beat.json `kedip` beserta alasannya.")
        if a.strip:
            os.makedirs(a.strip, exist_ok=True)
            fs = range(x["f"] - 1, x["f"] + x["n"] + 1)
            p = os.path.join(a.strip, f"kedip_{x['t']:07.3f}.jpg")
            tulis_lembar([frame_di(a.mp4, f / fps, 480) for f in fs], [f"f{f} {fmt_t(f / fps)}" for f in fs], p, kolom=len(fs))
            x["strip"] = p; saran.append(f"  lihat {p}")
    sys.exit(putusan("kedip", not luar, baris, saran, a.json,
                     {"mp4": a.mp4, "fps": fps, "kedip": temuan, "ambang": a.ambang}))


if __name__ == "__main__":
    main()
