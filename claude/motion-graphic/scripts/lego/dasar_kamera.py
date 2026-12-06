#!/usr/bin/env python3
"""Cek 2 gerbang final (talking-head): kartu vs wajah dan kamera diam, diukur dari render lego, bukan dari rencana.

  python3 dasar_kamera.py lego.json --kamera-diam-maks 2.0 [--kartu "b*,kt_*" | --kartu "tidak ada"] [--kerja DIR] [--json keluaran.json]

Keluar 1 bila ada temuan (asal: projects/siirfan-claude-edit/lego/dasar_kamera.py periksa(), yang mencetak ok:false
tetapi keluar 0, mengukur ruang kartu dari lebar kanvas 1960 px alih-alih kotak kartu, dan mematikan temuan kamera
diam di timeline v3). Versi umum ini tidak membaca rencana kamera atau timemap proyek; ia mengukur:
  - wajah: dasar lego dirakit ulang (compose.build_cmd yang sama, tanpa lapisan) di setengah resolusi, 4 fps, lalu
    wajah_video.py (MediaPipe, interpreter PERSEPSI_PY) memberi kotak wajah per sampel;
  - kotak kartu: kanal alpha tiap lapisan (alpha > 50 %) di frame yang tampil pada waktu sampel, di posisi x/y/gerak
    lego.json. Lapisan kanvas penuh dengan kartu kecil diukur dari piksel kartunya, bukan dari ukuran kanvas;
  - --kartu: pola glob id lapisan yang wajib menjauh dari wajah (REF-SPEC `kartu_wajah`; bawaan "*"). "tidak ada" = kiblat
    sengaja membungkus wajah dengan teks/bubble, hanya kamera diam yang dicek. Semua lapisan tetap dihitung untuk "tertutup penuh";
  - kartu vs wajah GAGAL bila kartu (alpha > 50 %) masuk >= 4 px ke zona wajah (kotak wajah + 40 px tiap sisi, aturan
    asal) selama >= 1 dtk, dan zona itu tidak tertutup penuh (>= 95 %: panel layar penuh / PiP di dalam panel = lulus);
  - kamera diam GAGAL bila latar di luar orang tidak bergerak (zoom < 0,15 %/dtk dan geser < 1,5 px/dtk, bobot
    sama dengan asal) lebih lama dari --kamera-diam-maks selama dasar terlihat (< 90 % frame tertutup lapisan).
    Sampel dengan < 25 titik latar terlacak diukur ulang dengan acuan sumber: dasar yang sama dirakit tanpa kamera, lalu
    transformasi sumber->dasar pada detik yang sama dicari (ORB + RANSAC, >= 25 inlier). Wajah dan badan ikut dipakai karena
    keduanya frame di saat yang sama (gerak orang saling meniadakan); selisih transformasi k dan k+1 dtk = gerak kamera.
    Ini tetap ukuran render, bukan membaca rencana (asal: siirfan-claude-edit-ulang 6 Des 2026, split 1,6x di depan tembok
    polos tak terukur di 87 % sampel). Bila > 50 % sampel dasar terlihat tetap tak terukur, itu temuan.
Lingkungan: PERSEPSI_PY (bawaan ~/work/persepsi/.venv/bin/python), PERSEPSI_LIB (LD_LIBRARY_PATH untuk mediapipe),
PERSEPSI_MODEL (face_landmarker.task). Pelacak tidak ada = temuan, bukan dilewati.
"""
import argparse, json, math, os, subprocess, sys, tempfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose

HERE = os.path.dirname(os.path.abspath(__file__))
SFPS = 4            # sampel per detik
SKALA = 0.5         # resolusi sampel terhadap kanvas lego
MARGIN = 40         # px kanvas: jarak minimum kartu dari wajah (asal: lim = tepi kartu + 40)
MASUK_MIN = 4       # px kanvas: kartu yang masuk zona wajah >= ini = tabrakan (asal: toleransi 1 px; 4 px menyerap tepi antialias)
MIN_TABRAK_DTK = 1.0
DIAM_V = 0.15       # asal: v = zoom %/dtk + geser px/dtk / 10 < 0,15 = diam
TUTUP_PENUH = 0.90
PERSEPSI_PY = os.environ.get("PERSEPSI_PY", os.path.expanduser("~/work/persepsi/.venv/bin/python"))
PERSEPSI_LIB = os.environ.get("PERSEPSI_LIB", os.path.expanduser("~/work/persepsi/syslib/usr/lib/x86_64-linux-gnu"))
PERSEPSI_MODEL = os.environ.get("PERSEPSI_MODEL", os.path.expanduser("~/work/persepsi/models/face_landmarker.task"))


def mmss(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def sampel_dasar(L, base, kerja):
    """Dasar lego (dasar + kamera compose, tanpa lapisan) di setengah resolusi, 4 fps -> mp4."""
    w, h = int(L["w"] * SKALA) // 2 * 2, int(L["h"] * SKALA) // 2 * 2
    L2 = dict(L, w=w, h=h, lapisan=[]); L2.pop("audio", None)
    cmd, _ = compose.build_cmd(L2, base)
    fi = cmd.index("-filter_complex")
    cmd[fi + 1] = cmd[fi + 1].rsplit("[v]", 1)[0] + f",fps={SFPS}[v]"
    out = os.path.join(kerja, "dasar_sampel.mp4")
    cmd = cmd[:cmd.index("-map") + 2] + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out]
    cmd[cmd.index("-stats")] = "-nostats"
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        raise RuntimeError(f"rakit dasar sampel gagal: {r.stderr[-300:]}")
    return out, w, h


def lacak_wajah(video, kerja):
    out = os.path.join(kerja, "wajah_sampel.json")
    if not os.path.exists(PERSEPSI_PY) or not os.path.exists(PERSEPSI_MODEL):
        raise RuntimeError(f"pelacak wajah tidak ada (PERSEPSI_PY={PERSEPSI_PY}, PERSEPSI_MODEL={PERSEPSI_MODEL})")
    env = dict(os.environ, LD_LIBRARY_PATH=PERSEPSI_LIB + ":" + os.environ.get("LD_LIBRARY_PATH", ""))
    r = subprocess.run([PERSEPSI_PY, os.path.join(HERE, "wajah_video.py"), video, out, "--model", PERSEPSI_MODEL],
                       capture_output=True, text=True, env=env)
    if r.returncode or not os.path.exists(out):
        raise RuntimeError(f"wajah_video.py gagal: {(r.stderr or r.stdout)[-300:]}")
    return [d["kotak"] for d in json.load(open(out))["data"]]


def nilai_gerak(keys, dt, awal):
    if not keys: return awal
    k = sorted(keys)
    if dt <= k[0][0]: return k[0][1]
    for (t0, v0), (t1, v1) in zip(k, k[1:]):
        if dt < t1: return v0 + (v1 - v0) * (dt - t0) / max(1e-6, t1 - t0)
    return k[-1][1]


def info_lapisan(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,pix_fmt,nb_frames:format=duration",
                        "-of", "json", path], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}"); s = (d.get("streams") or [{}])[0]
    nb = int(s["nb_frames"]) if str(s.get("nb_frames", "")).isdigit() else None
    return s.get("width"), s.get("height"), s.get("pix_fmt", ""), nb, float(d.get("format", {}).get("duration") or 0)


def alfa_lapisan(L, base, n_sampel, w, h, wajah):
    """Per sampel: penutup gabungan (240x135 bool-ish) dan [(id, cakupan kotak wajah)] per lapisan."""
    fps = L["fps"]; s = w / L["w"]
    gab = np.zeros((n_sampel, h // 4, w // 4), np.uint8)   # % tertutup per blok 4x4, 0-255
    per = [[] for _ in range(n_sampel)]
    for l in L.get("lapisan", []):
        p = os.path.join(base, l["src"])
        lw, lh, pf, nb, dur = info_lapisan(p)
        if not lw or not compose_alfa(pf, p): continue
        nb = nb or round(dur * fps)
        t = float(l["t"])
        ks = [k for k in range(max(0, math.ceil(t * SFPS - 1e-9)), n_sampel) if 0 <= math.floor((k / SFPS - t) * fps + 1e-6) < nb]
        if not ks: continue
        idx = [math.floor((k / SFPS - t) * fps + 1e-6) for k in ks]
        sw, sh = max(2, round(lw * s)), max(2, round(lh * s))
        sel = "+".join(f"eq(n\\,{i})" for i in sorted(set(idx)))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={fps},select='{sel}',alphaextract,scale={sw}:{sh}:flags=area",
                              "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8)
        n_out = fr.size // (sw * sh)
        fr = fr[:n_out * sw * sh].reshape(n_out, sh, sw)
        urut = {v: j for j, v in enumerate(sorted(set(idx)))}
        if n_out != len(urut):   # tanpa passthrough ffmpeg menggandakan frame dan urutan sampel bergeser
            raise RuntimeError(f"lapisan {l.get('id')}: {n_out} frame terbaca, diminta {len(urut)}")
        g = l.get("gerak") or {}
        for k, i in zip(ks, idx):
            j = urut[i]
            if j >= n_out: continue
            dt = k / SFPS - t
            x = round(nilai_gerak(g.get("x"), dt, l.get("x", 0)) * s); y = round(nilai_gerak(g.get("y"), dt, l.get("y", 0)) * s)
            m = np.zeros((h, w), np.float32)
            xa, ya, xb, yb = max(0, x), max(0, y), min(w, x + sw), min(h, y + sh)
            if xb <= xa or yb <= ya: continue
            m[ya:yb, xa:xb] = fr[j][ya - y:yb - y, xa - x:xb - x] > 127
            blok = m[:h // 4 * 4, :w // 4 * 4].reshape(h // 4, 4, w // 4, 4).mean((1, 3))
            gab[k] = np.maximum(gab[k], (blok * 255).astype(np.uint8))
            b = kotak_lebar(wajah[k], w, h, s) if k < len(wajah) else None
            if b is not None:
                bx0, by0, bx1, by1 = b
                mb = m[by0:by1, bx0:bx1] > 0
                if mb.size and mb.any():   # kedalaman masuk = sisi pendek dari bagian kotak yang tertutup (px kanvas)
                    per[k].append((l["id"], float(mb.mean()), min(int(mb.any(0).sum()), int(mb.any(1).sum())) / s))
    return gab, per


def compose_alfa(pix_fmt, path):
    import cek_master
    return bool(cek_master.ALFA.search(pix_fmt or "")) or (cek_master.info_src(path) or {}).get("alfa", False)


def kotak_lebar(k, w, h, s):
    if not k: return None
    x, y, bw, bh = k; m = MARGIN * s
    return max(0, int(x - m)), max(0, int(y - m)), min(w, int(math.ceil(x + bw + m))), min(h, int(math.ceil(y + bh + m)))


def cakupan_wajah(gab_k, b):
    if b is None: return None
    x0, y0, x1, y1 = (v // 4 for v in b)
    x1, y1 = max(x1, x0 + 1), max(y1, y0 + 1)
    return float((gab_k[y0:y1, x0:x1] > 127).mean())


def gerak_kamera(video, wajah, w, h):
    """Kecepatan kamera per sampel (dari pasangan sampel k, k+SFPS = 1 dtk), diukur dari titik latar di luar orang."""
    import cv2
    cap = cv2.VideoCapture(video); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
    v = [None] * len(fr)
    s = 1 / SKALA
    for k in range(len(fr) - SFPS):
        a, b = fr[k], fr[k + SFPS]
        mask = np.full(a.shape, 255, np.uint8)
        f = wajah[k] if k < len(wajah) else None
        if f:
            x, y, bw, bh = f
            mask[max(0, int(y - 0.4 * bh)):, max(0, int(x - 0.8 * bw)):min(a.shape[1], int(x + 1.8 * bw))] = 0   # kepala + badan
        p0 = cv2.goodFeaturesToTrack(a, maxCorners=400, qualityLevel=0.01, minDistance=8, mask=mask)
        if p0 is None or len(p0) < 25: continue
        p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None, winSize=(21, 21), maxLevel=3)
        ok = st.ravel() == 1
        if ok.sum() < 25: continue
        M, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0)
        if M is None or inl is None or inl.sum() < 25: continue
        sk = math.hypot(M[0, 0], M[1, 0])
        c = np.array([a.shape[1] / 2, a.shape[0] / 2])
        geser = np.linalg.norm(M[:, :2] @ c + M[:, 2] - c) * s      # px kanvas per dtk (pasangan = 1 dtk)
        v[k] = abs(sk - 1) * 100 + geser / 10
    return v


def sampel_sumber(L, base, kerja):
    """Dasar lego TANPA kamera (sumber pada waktu yang sama), resolusi dan fps sama dengan sampel_dasar."""
    w, h = int(L["w"] * SKALA) // 2 * 2, int(L["h"] * SKALA) // 2 * 2
    L2 = dict(L, w=w, h=h, lapisan=[], dasar=[{k: v for k, v in c.items() if k != "kamera"} for c in L["dasar"]]); L2.pop("audio", None)
    cmd, _ = compose.build_cmd(L2, base)
    fi = cmd.index("-filter_complex")
    cmd[fi + 1] = cmd[fi + 1].rsplit("[v]", 1)[0] + f",fps={SFPS}[v]"
    out = os.path.join(kerja, "sumber_sampel.mp4")
    cmd = cmd[:cmd.index("-map") + 2] + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out]
    cmd[cmd.index("-stats")] = "-nostats"
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        raise RuntimeError(f"rakit sumber sampel gagal: {r.stderr[-300:]}")
    return out


def gerak_kamera_acuan(dasar, sumber, perlu):
    """Kecepatan kamera dari transformasi sumber->dasar pada detik yang sama (k dan k+SFPS), hanya untuk indeks `perlu`."""
    import cv2

    def baca(v):
        cap = cv2.VideoCapture(v); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
        return fr
    D, S = baca(dasar), baca(sumber)
    orb = cv2.ORB_create(2000); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True); memo = {}

    def tf(k):
        if k in memo: return memo[k]
        memo[k] = None
        if k >= min(len(D), len(S)): return None
        ka, da = orb.detectAndCompute(S[k], None); kb, db = orb.detectAndCompute(D[k], None)
        if da is None or db is None: return None
        m = bf.match(da, db)
        if len(m) < 25: return None
        p = np.float32([ka[x.queryIdx].pt for x in m]); q = np.float32([kb[x.trainIdx].pt for x in m])
        M, inl = cv2.estimateAffinePartial2D(p, q, method=cv2.RANSAC, ransacReprojThreshold=1.5)
        if M is None or inl is None or inl.sum() < 25: return None
        memo[k] = M; return M
    s = 1 / SKALA; out = {}
    for k in perlu:
        A, B = tf(k), tf(k + SFPS)
        if A is None or B is None: continue
        c = np.array([D[k].shape[1] / 2, D[k].shape[0] / 2])
        sk = math.hypot(B[0, 0], B[1, 0]) / math.hypot(A[0, 0], A[1, 0])
        geser = np.linalg.norm((B[:, :2] @ c + B[:, 2]) - (A[:, :2] @ c + A[:, 2])) * s
        out[k] = abs(sk - 1) * 100 + geser / 10
    return out


def rentang(mask, min_n):
    out, a = [], None
    for k, m in enumerate(list(mask) + [False]):
        if m and a is None: a = k
        if not m and a is not None:
            if k - a >= min_n: out.append((a, k))
            a = None
    return out


def periksa(L, base, diam_maks, kerja, pola_kartu=("*",)):
    """-> (temuan [{cek, t0, t1, pesan}], info)."""
    temuan, info = [], {}
    sampel, w, h = sampel_dasar(L, base, kerja)
    wajah = lacak_wajah(sampel, kerja)
    n = len(wajah)
    gab, per = alfa_lapisan(L, base, n, w, h, wajah)
    cak = [cakupan_wajah(gab[k], kotak_lebar(wajah[k], w, h, w / L["w"])) for k in range(n)]
    import fnmatch
    kartu = lambda i: pola_kartu is not None and any(fnmatch.fnmatch(i, p) for p in pola_kartu)
    per = [[x for x in p if kartu(x[0])] for p in per]
    sebagian = [c is not None and c < 0.95 and max((d for _, _, d in per[k]), default=0) >= MASUK_MIN for k, c in enumerate(cak)]
    info["sampel"] = n; info["wajah_terlihat"] = sum(1 for x in wajah if x)
    for a, b in rentang(sebagian, round(MIN_TABRAK_DTK * SFPS)):
        ids = {}
        for k in range(a, b):
            for i, _, d in per[k]: ids[i] = max(ids.get(i, 0), d)
        nama = ", ".join(f"{i} {d:.0f} px" for i, d in sorted(ids.items(), key=lambda x: -x[1]) if d >= MASUK_MIN) or "?"
        temuan.append(dict(cek="cek2-kartu-wajah", t0=a / SFPS, t1=b / SFPS,
                           pesan=f"kartu masuk zona wajah (kotak wajah + {MARGIN} px): {nama}; selama {(b - a) / SFPS:.1f} dtk"))
    tutup = [float((gab[k] > 127).mean()) for k in range(n)]
    v = gerak_kamera(sampel, wajah, w, h)
    terlihat = [tutup[k] < TUTUP_PENUH for k in range(n)]
    nilai = [k for k in range(n) if terlihat[k]]
    perlu = [k for k in nilai if k < len(v) - SFPS and v[k] is None]
    if perlu:
        acuan = gerak_kamera_acuan(sampel, sampel_sumber(L, base, kerja), perlu)
        for k, x in acuan.items(): v[k] = x
        info["kamera_acuan_sumber"] = len(acuan)
    tak = [k for k in nilai if v[k] is None]
    info["kamera_tak_terukur_pct"] = round(100 * len(tak) / max(1, len(nilai)), 1)
    diam = [terlihat[k] and v[k] is not None and v[k] < DIAM_V for k in range(n)]
    runs = rentang(diam, 1)
    info["diam_terpanjang_dtk"] = max([(b - a) / SFPS for a, b in runs], default=0.0)
    for a, b in runs:
        d = (b - a + SFPS) / SFPS      # sampel k mewakili jendela [k, k+1 dtk]
        if d > diam_maks:
            temuan.append(dict(cek="cek2-kamera-diam", t0=a / SFPS, t1=(b + SFPS) / SFPS,
                               pesan=f"kamera diam {d:.1f} dtk saat dasar terlihat (> {diam_maks:g} dtk REF-SPEC)"))
    if nilai and len(tak) > 0.5 * len(nilai):
        temuan.append(dict(cek="cek2-kamera-diam", t0=None, t1=None,
                           pesan=f"gerak kamera tak terukur di {info['kamera_tak_terukur_pct']} % sampel dasar terlihat (latar polos dan acuan sumber gagal); periksa manual"))
    return temuan, info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lego"); ap.add_argument("--kamera-diam-maks", type=float, required=True)
    ap.add_argument("--kartu", default="*", help='pola glob id lapisan kartu, dipisah koma; "tidak ada" = tidak dicek')
    ap.add_argument("--kerja"); ap.add_argument("--json")
    a = ap.parse_args()
    L = json.load(open(a.lego, encoding="utf-8")); base = os.path.dirname(os.path.abspath(a.lego))
    kerja = a.kerja or tempfile.mkdtemp(prefix="dasar_kamera_")
    os.makedirs(kerja, exist_ok=True)
    try:
        pola = None if a.kartu.strip().lower() in ("tidak ada", "-") else [p.strip() for p in a.kartu.split(",") if p.strip()]
        temuan, info = periksa(L, base, a.kamera_diam_maks, kerja, pola)
    except RuntimeError as e:
        print(f"FAIL: {e}"); sys.exit(1)
    for t in temuan:
        print("GAGAL " + (f"{mmss(t['t0'])}–{mmss(t['t1'])} " if t["t0"] is not None else "") + t["pesan"])
    print(json.dumps(info, ensure_ascii=False))
    print("PASS" if not temuan else f"FAIL ({len(temuan)} temuan)")
    if a.json: json.dump({"temuan": temuan, "info": info}, open(a.json, "w"), indent=1, ensure_ascii=False)
    sys.exit(1 if temuan else 0)


if __name__ == "__main__":
    main()
