#!/usr/bin/env python3
"""Alat ukur frame diam: bingkai sama lebih dari N dtk, dan jeda mati (kamera beku sebentar di tengah gerak), tanpa alasan di peta beat.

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

Bagian kedua laporan: JEDA MATI di tengah gerak (dulu jeda_mati.py; dilebur ke sini, KEPUTUSAN #35: tanpa script baru).
Kamera berhenti TOTAL sebentar di antara dua gerak, lalu bergerak lagi. Jeda baca itu sah; yang terasa patah adalah kamera
yang mati: gerak besar berhenti mendadak, bingkai benar-benar beku (hanya kursor kecil yang bergerak), lalu gerak berikutnya
mulai dari nol. Penonton membacanya sebagai render tersendat, bukan napas (review R15: pembuka 1,42-1,79 dan 2,21-2,46 dtk).
Bagian pertama tidak melihatnya karena mencari bingkai sama >= 2 dtk; jeda mati umumnya 0,2-1 dtk dan diapit gerak.
  beda frame i = rata-rata |luma frame i - frame i-1| pada lebar 160 px (level 0-255; frame yang sama dengan bagian pertama)
  DIAM         = beda < --jeda-diam berturut-turut, panjang --jeda-min-dtk .. --jeda-maks-dtk
  sisi         = --jeda-sisi dtk sebelum dan sesudah rentang diam; "gerak besar" = >= 3 frame dengan beda >= --jeda-besar,
                 "gerak" = >= 3 frame dengan beda >= --jeda-gerak (3 frame: satu frame potong bukan gerak kamera)
  JEDA MATI    = rentang DIAM yang satu sisinya gerak besar dan sisi lainnya gerak (kamera berhenti di tengah gerak)
Rentang yang >= 50 % tertutup entri peta_beat.json `tahan` beralasan dicatat sebagai disengaja.
Titik awal dan sumbernya (dikalibrasi pada render R15 Tuntunly 1920x1080 24 fps; bukan ambang wajib):
  --jeda-diam 1.0      satu langkah kuantisasi luma 8-bit (sama dengan --lantai): R15 1,42-1,79 dtk = 0,2-0,7, kursor kecil
                       saja yang bergerak; talking head diam masih 1-3 (bibir, grain)
  --jeda-besar 10      gerak kamera di pembuka R15 memuncak 26-46 sebelum/sesudah jeda; jitter genggam < 5
  --jeda-gerak 3       gerak yang mulai lagi pelan (R15 2,6-2,8 dtk: 5-6)
  --jeda-min-dtk 0.15  < 4 frame @24 fps adalah titik balik easing, bukan jeda
  --jeda-maks-dtk 1.0  lebih lama dari 1 dtk = tahan (beat diam), wilayah bagian pertama dan peta_beat `tahan`
  --jeda-sisi 0.5      jendela gerak sebelum/sesudah

Pakai:  python3 frame_statis.py render.mp4 [--peta-beat peta_beat.json] [--min-dtk 2] [--json out.json] [--strip dir]
JSON: `rentang` (bingkai sama) dan `jeda_mati` (jeda mati yang tidak beralasan; semua rentang diam pendek di `jeda_rentang`).
Keluar: 0 DALAM TARGET (tidak ada bingkai sama dan tidak ada jeda mati tanpa alasan) · 1 DI LUAR TARGET (angka ukur;
serah_gate hanya melampirkan) · 2 alat/masukan tidak ada.
"""
import argparse, json, math, os, sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, frame_di, probe, putusan, tulis_lembar, wajib_alat  # noqa: E402

LEBAR = 160
JEDA_DIAM, JEDA_BESAR, JEDA_GERAK, JEDA_MIN_DTK, JEDA_MAKS_DTK, JEDA_SISI, JEDA_MIN_FRAME = 1.0, 10.0, 3.0, 0.15, 1.0, 0.5, 3
JEDA_PORSI_TAHAN = 0.5   # jeda mati: >= 50 % tertutup `tahan` = disengaja (bingkai sama: 90 %)


def tata_letak(np, cv2, g):
    return cv2.resize(cv2.GaussianBlur(g, (0, 0), 3), (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32)


def push(cv2, g, z):
    h, w = g.shape
    cw, ch = int(round(w / z)), int(round(h / z))
    x0, y0 = (w - cw) // 2, (h - ch) // 2
    return cv2.resize(g[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_AREA)


def ukur(mp4, jendela, zpush, lantai=1.0, beda=None):
    """Per frame i (>= K): (i, diam, beda_maks, ambang) untuk jendela [i-K, i]. Ambang = maks(beda push, lantai).
    beda (list) diisi beda frame berurutan untuk bagian jeda mati, dari frame yang sama (satu kali baca video)."""
    np, cv2 = wajib_alat("numpy", "cv2")
    info = probe(mp4)
    fps = info["fps"]; K = max(1, int(round(jendela * fps)))
    L, D, prev = [], [], None
    for g in baca_frame(mp4, LEBAR):
        L.append(tata_letak(np, cv2, g)); D.append(float(np.mean(np.abs(L[-1] - tata_letak(np, cv2, push(cv2, g, zpush))))))
        if beda is not None:
            gi = g.astype(np.int16)
            beda.append(0.0 if prev is None else float(np.abs(gi - prev).mean())); prev = gi
    per = []
    for i in range(K, len(L)):
        a = i - K
        m = max(float(np.mean(np.abs(L[j] - L[a]))) for j in range(a + 1, i + 1))
        amb = max(D[a], lantai)
        per.append((i, m < amb, m, amb))
    return info, K, per


def beda_per_frame(mp4=None, lebar=LEBAR, frames=None):
    """beda[i] = rata-rata |luma i - luma i-1|; beda[0] = 0. frames = iterable frame gray (uji)."""
    (np,) = wajib_alat("numpy")
    out, prev = [], None
    for f in (frames if frames is not None else baca_frame(mp4, lebar)):
        g = f.astype(np.int16)
        out.append(0.0 if prev is None else float(np.abs(g - prev).mean()))
        prev = g
    return out


def cari_jeda_mati(beda, fps, diam=JEDA_DIAM, besar=JEDA_BESAR, gerak=JEDA_GERAK, min_dtk=JEDA_MIN_DTK, maks_dtk=JEDA_MAKS_DTK,
                   sisi=JEDA_SISI, min_frame=JEDA_MIN_FRAME):
    """-> daftar rentang DIAM pendek berpengapit: {t0, t1, dtk, beda_maks, kiri_maks, kanan_maks, kiri, kanan, mati}."""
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


def alasan_peta(peta, t0, t1, porsi=0.9):
    """alasan entri `tahan` peta beat yang menutup >= porsi rentang [t0, t1] (bingkai sama 0,9; jeda mati 0,5)."""
    for e in (peta or {}).get("tahan", []) or []:
        if not (isinstance(e, dict) and "t0" in e and "t1" in e and str(e.get("alasan", "")).strip()):
            continue
        tutup = max(0.0, min(float(e["t1"]), t1) - max(float(e["t0"]), t0))
        if tutup >= porsi * (t1 - t0) - 1e-9:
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
    ap.add_argument("--jeda-diam", type=float, default=JEDA_DIAM); ap.add_argument("--jeda-besar", type=float, default=JEDA_BESAR)
    ap.add_argument("--jeda-gerak", type=float, default=JEDA_GERAK)
    ap.add_argument("--jeda-min-dtk", type=float, default=JEDA_MIN_DTK); ap.add_argument("--jeda-maks-dtk", type=float, default=JEDA_MAKS_DTK)
    ap.add_argument("--jeda-sisi", type=float, default=JEDA_SISI)
    a = ap.parse_args()
    if not os.path.exists(a.mp4):
        print(f"GAGAL: {a.mp4} tidak ada"); sys.exit(2)
    a.jendela = a.jendela or a.min_dtk
    peta = json.load(open(a.peta_beat, encoding="utf-8")) if a.peta_beat else None
    beda = []
    info, k, per = ukur(a.mp4, a.jendela, a.push, a.lantai, beda)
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
    # --- bagian 2: jeda mati di tengah gerak (rentang diam pendek yang diapit gerak)
    semua = cari_jeda_mati(beda, fps, a.jeda_diam, a.jeda_besar, a.jeda_gerak, a.jeda_min_dtk, a.jeda_maks_dtk, a.jeda_sisi)
    for x in semua:
        x["alasan_tahan"] = alasan_peta(peta, x["t0"], x["t1"], JEDA_PORSI_TAHAN) if x["mati"] else None
    mati = [x for x in semua if x["mati"] and not x["alasan_tahan"]]
    baris += [f"  jeda mati di tengah gerak: diam < {a.jeda_diam:g} level selama {a.jeda_min_dtk:g}-{a.jeda_maks_dtk:g} dtk, sisi "
              f"{a.jeda_sisi:g} dtk (gerak besar >= {a.jeda_besar:g}, gerak >= {a.jeda_gerak:g})",
              f"  rentang diam pendek: {len(semua)} · diapit gerak (jeda mati): {sum(x['mati'] for x in semua)} · disengaja: "
              f"{sum(1 for x in semua if x['mati'] and x['alasan_tahan'])}"]
    for x in semua:
        if x["mati"]:
            baris.append(f"    {fmt_t(x['t0'])}-{fmt_t(x['t1'])} ({x['dtk']:.2f} dtk, beda maks {x['beda_maks']:.2f}): sebelum {x['kiri']} "
                         f"(maks {x['kiri_maks']:g}) · sesudah {x['kanan']} (maks {x['kanan_maks']:g})"
                         + (f"  disengaja: {x['alasan_tahan']}" if x["alasan_tahan"] else "  JEDA MATI"))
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
    sys.exit(putusan("frame_statis", not luar and not mati, baris, saran, a.json,
                     {"mp4": a.mp4, "fps": fps, "rentang": temuan, "jeda_mati": mati, "jeda_rentang": semua, "ambang": vars(a)}))


if __name__ == "__main__":
    main()
