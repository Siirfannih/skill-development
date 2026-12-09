#!/usr/bin/env python3
"""Alat ukur frame statis: rentang render yang bingkainya sama lebih dari N dtk tanpa alasan di peta beat.

Membaca MP4 final (bukan kode engine). Tiap frame diringkas menjadi tata letak kasar (luma 32x18 setelah blur), lalu
untuk setiap jendela W dtk dicek apakah ADA frame di jendela itu yang berbeda dari frame awal jendela sebesar
perubahan yang dihasilkan push-in 10 % pada frame awal itu (ambang dikalibrasi sendiri per frame: frame datar
menghasilkan ambang kecil, frame bertekstur ambang besar). Tidak ada = jendela "bingkai sama". Jendela bingkai sama
digabung menjadi rentang; rentang >= --min-dtk adalah temuan. Yang memecah rentang: potong, flash, adegan/teks besar
baru, push/pan yang tegas. Yang TIDAK memecah: gerak bibir, subtitle kecil, jitter genggam, punch kecil yang kembali,
drift 1-3 % (drift C19 butuh alasan di peta beat, V1 kamera-gerak.md §Living frame).
Rentang yang >= 90 % tertutup entri `tahan` peta beat (peta_beat.json: {"tahan": [{"t0", "t1", "alasan"}]}) dicatat
sebagai disengaja, bukan di luar target.
Frame datar (layar hitam, kartu warna solid) tidak berubah oleh push, sehingga ambang kalibrasinya 0. Karena itu ambang
diberi lantai --lantai: perubahan rata-rata tata letak di bawah lantai = bingkai sama, apa pun ambang push-nya. Tanpa lantai
layar hitam beku 4 dtk lolos sebagai "berubah" (F001 audit agy 10 Des: perbandingan 0,0 < 0,0).

Ambang dan sumbernya:
  --min-dtk 2.0   V1 references/kamera-gerak.md B10 "Shots over 2 s get deliberate camera movement"
                  (batas keluhan editor 3 dtk dan batas audit hasil video 4 dtk lebih longgar; dipakai yang ketat)
  --jendela 2.0   = min-dtk: tiap 2 dtk harus ada perubahan tegas
  --push 1.10     V1 kamera-gerak.md B10 "move decisively: push >= 10 %, pan >= 1/2 frame, or zoom >= 2x"
                  (push 10 % adalah yang terkecil dari ketiganya, jadi dipakai sebagai ukuran perubahan tegas)
  --lantai 1.0    satu langkah kuantisasi luma 8-bit: beda rata-rata < 1 level pada tata letak 32x18 ter-blur tidak
                  terlihat sebagai perubahan (derau codec/grain hilang di blur); bukan angka selera, batas resolusi data

Pakai:  python3 frame_statis.py render.mp4 [--peta-beat peta_beat.json] [--min-dtk 2] [--json out.json] [--strip dir]
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET · 2 alat/masukan tidak ada.
"""
import argparse, json, math, os, sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, frame_di, probe, putusan, tulis_lembar, wajib_alat  # noqa: E402

LEBAR = 160


def tata_letak(np, cv2, g):
    return cv2.resize(cv2.GaussianBlur(g, (0, 0), 3), (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32)


def push(cv2, g, z):
    h, w = g.shape
    cw, ch = int(round(w / z)), int(round(h / z))
    x0, y0 = (w - cw) // 2, (h - ch) // 2
    return cv2.resize(g[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA)


def ukur(mp4, jendela, zpush, lantai=1.0):
    """Per frame i (>= K): (i, diam, beda_maks, ambang) untuk jendela [i-K, i]. Ambang = maks(beda push, lantai)."""
    np, cv2 = wajib_alat("numpy", "cv2")
    info = probe(mp4)
    fps = info["fps"]; K = max(1, int(round(jendela * fps)))
    L, D = [], []
    for g in baca_frame(mp4, LEBAR):
        L.append(tata_letak(np, cv2, g)); D.append(float(np.mean(np.abs(L[-1] - tata_letak(np, cv2, push(cv2, g, zpush))))))
    per = []
    for i in range(K, len(L)):
        a = i - K
        m = max(float(np.mean(np.abs(L[j] - L[a]))) for j in range(a + 1, i + 1))
        amb = max(D[a], lantai)
        per.append((i, m < amb, m, amb))
    return info, K, per


def rentang(per, k, fps):
    """Gabung jendela diam [i-k, i] menjadi rentang (frame awal, frame akhir)."""
    out = []
    for i, diam, *_ in per:
        if not diam:
            continue
        a, b = i - k, i
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(a / fps, b / fps) for a, b in out]


def alasan_peta(peta, t0, t1):
    if not peta:
        return None
    for e in peta.get("tahan", []) or []:
        a, b = float(e["t0"]), float(e["t1"])
        tutup = max(0.0, min(b, t1) - max(a, t0))
        if tutup >= 0.9 * (t1 - t0) and str(e.get("alasan", "")).strip():
            return e["alasan"]
    return None


def strip(mp4, t0, t1, keluar):
    n = max(2, min(12, int((t1 - t0) / 0.5) + 1))
    ts = [t0 + (t1 - t0) * j / (n - 1) for j in range(n)]
    return tulis_lembar([frame_di(mp4, t, 320) for t in ts], [fmt_t(t) for t in ts], keluar)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--peta-beat")
    ap.add_argument("--min-dtk", type=float, default=2.0)
    ap.add_argument("--jendela", type=float, default=None, help="dtk; bawaan = --min-dtk")
    ap.add_argument("--push", type=float, default=1.10, help="perubahan tegas = setara push-in ini (V1: >= 10 %%)")
    ap.add_argument("--lantai", type=float, default=1.0, help="ambang minimum (level luma 0-255) untuk frame datar")
    ap.add_argument("--json")
    ap.add_argument("--strip", help="folder: tulis lembar frame tiap rentang di luar target")
    ap.add_argument("--per-detik", action="store_true", help="cetak angka per detik (kalibrasi)")
    a = ap.parse_args()
    if not os.path.exists(a.mp4):
        print(f"GAGAL: {a.mp4} tidak ada"); sys.exit(2)
    a.jendela = a.jendela or a.min_dtk
    peta = json.load(open(a.peta_beat, encoding="utf-8")) if a.peta_beat else None
    info, k, per = ukur(a.mp4, a.jendela, a.push, a.lantai)
    fps = info["fps"]
    if a.per_detik:
        for d in range(int(info["durasi"]) + 1):
            xs = [p for p in per if int(p[0] / fps) == d]
            if xs:
                print(f"  dtk {d:4d}: jendela bingkai sama {sum(p[1] for p in xs):3d}/{len(xs)} · beda maks median "
                      f"{sorted(p[2] for p in xs)[len(xs) // 2]:6.1f} · ambang push median {sorted(p[3] for p in xs)[len(xs) // 2]:5.1f}")
    temuan = []
    for t0, t1 in rentang(per, k, fps):
        if t1 - t0 + 1e-9 < a.min_dtk:
            continue
        temuan.append({"t0": round(t0, 3), "t1": round(t1, 3), "durasi": round(t1 - t0, 3), "alasan_peta": alasan_peta(peta, t0, t1)})
    luar = [x for x in temuan if not x["alasan_peta"]]
    tot = sum(x["durasi"] for x in luar)
    baris = [f"frame_statis {a.mp4}",
             f"  fps {fps:g} (ffprobe) · {info['frame']} frame · {info['durasi']:.2f} dtk · jendela {a.jendela:g} dtk = {k} f",
             f"  ambang: perubahan setara push {100 * (a.push - 1):.0f} % per jendela (lantai {a.lantai:g} level luma) · rentang min {a.min_dtk:g} dtk",
             f"  jendela bingkai sama: {sum(p[1] for p in per)}/{len(per)} ({100 * sum(p[1] for p in per) / max(1, len(per)):.1f} %)",
             f"  rentang bingkai sama >= {a.min_dtk:g} dtk: {len(temuan)} · beralasan di peta beat: {len(temuan) - len(luar)} · "
             f"di luar target: {len(luar)} ({tot:.2f} dtk = {100 * tot / max(info['durasi'], 1e-9):.1f} % durasi)"]
    for x in temuan:
        st = f"beralasan: {x['alasan_peta']}" if x["alasan_peta"] else "DI LUAR TARGET"
        baris.append(f"    {fmt_t(x['t0'])}-{fmt_t(x['t1'])} ({x['durasi']:.2f} dtk) {st}")
    saran = []
    for x in luar:
        d = x["durasi"]
        saran.append(f"{fmt_t(x['t0'])}-{fmt_t(x['t1'])} ({d:.1f} dtk sama): cari kata yang menggeser fokus di rentang ini lalu "
                     f"beri kamera alasan bergerak tegas di kata itu (C02 push-in >= 10 % / pan ke objek yang disebut"
                     f"{' / potong ke sudut lain atau B-roll' if d > 4 else ''}). Bila tahan memang disengaja (penonton sedang membaca), "
                     f"tulis alasannya di peta_beat.json `tahan` dan biarkan C19 bernapas.")
        if a.strip:
            os.makedirs(a.strip, exist_ok=True)
            p = os.path.join(a.strip, f"statis_{x['t0']:07.2f}-{x['t1']:07.2f}.jpg"); strip(a.mp4, x["t0"], x["t1"], p); x["strip"] = p
            saran.append(f"  lihat {p}")
    sys.exit(putusan("frame_statis", not luar, baris, saran, a.json,
                     {"mp4": a.mp4, "fps": fps, "rentang": temuan, "ambang": vars(a)}))


if __name__ == "__main__":
    main()
