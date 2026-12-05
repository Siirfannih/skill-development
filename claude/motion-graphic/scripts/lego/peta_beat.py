#!/usr/bin/env python3
"""Peta beat proyek (`peta_beat.json`) dan cek gerbang yang memeriksanya: 4a-4d (musik + fokus visual) dan 6 (isi kotak).

Metode (cara menentukan angkanya) ada di references/peta-beat.md; di sini tidak ada angka kiblat. Batas 4a dan
toleransi 4b/4d ditulis sesi di peta, diturunkan dari pengukuran proyek itu sendiri. Konstanta di bawah adalah definisi
teknis pengukuran (apa yang dihitung "bergerak", "terlihat", "kotak"), bukan selera.

Skema (versi 1; templat: templates/peta_beat.json):
  beat   : [{t, sebab, niat?}]                         sebab = kata/aksi di VO yang memicu beat
  musik  : {kejernihan_min_db, kejernihan_dasar, toleransi_dtk, toleransi_db,
            cue: [{t0, t1, berkas, niat: naik|turun|tahan|diam, hit?: [t], loop?: "<alasan>"}]}   (wajib bila musik: ya)
  visual : {toleransi_dtk, fokus: [{t, elemen, aksi: masuk|bergerak|tahan|diam|keluar, sebab, kotak?: [x,y,w,h]}]}

Cek:
  4a kejernihan : di pita 1-4 kHz, saat VO aktif, p10 (VO - musik) per cue >= musik.kejernihan_min_db
  4b terwujud   : tiap batas cue dan hit punya peristiwa musik terukur (batas bagian / drop-out / swell, music_map) dalam
                  toleransi; cue `naik`/`turun` bergerak ke arah itu >= toleransi_db; `diam` = musik drop-out
  4c loop       : cue di rencana mix lebih panjang dari sisa berkasnya = loop; sah hanya bila cue peta menulis `loop: alasan`
  4d fokus      : (lego) tiap `masuk|bergerak|keluar` punya gerak/kemunculan terukur di lapisan itu dalam toleransi;
                  `diam|tahan` tidak bergerak sampai baris berikutnya elemen itu; gerak lapisan yang tidak jatuh di dekat
                  sebab di peta (baris fokus elemen itu atau `beat[].t`) = gerak tanpa sebab
  6  isi kotak  : (lego) kartu/jendela opak (komponen alpha >= 1 % frame, mengisi >= 90 % kotaknya) yang isinya hampir
                  seragam (< ISI_MIN piksel berbeda dari warna dasarnya) selama >= 1 dtk = kotak kosong / gagal render
"""
import fnmatch, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "audio"))

# definisi pengukuran (teknis)
UKUR_FPS, UKUR_SKALA = 10, 0.25      # lapisan dibaca 10 fps, seperempat resolusi
GERAK_MIN = 0.5                      # rata-rata |beda| piksel antar sampel (0-255) di atas ini = bergerak (di bawah = derau kodek)
GERAK_SATU = 0.3                     # dtk: gerak yang terpisah < ini dihitung satu gerakan
TERLIHAT_MIN = 0.01                  # fraksi alpha > 50 % di kotak elemen: elemen terlihat
KARTU_MIN, KARTU_PENUH = 0.01, 0.90  # kartu = komponen alpha >= 1 % frame yang mengisi >= 90 % kotak pembatasnya
ISI_MIN = 0.012                      # fraksi piksel kartu yang berbeda (> ISI_BEDA) dari warna dasarnya: di bawah ini = kosong
ISI_BEDA, ISI_DTK = 24, 1.0
PITA = (1000, 4000)                  # pita kejernihan VO
AKSI, NIAT = {"masuk", "bergerak", "tahan", "diam", "keluar"}, {"naik", "turun", "tahan", "diam"}


def T(cek, pesan, t0=None, t1=None):
    return dict(cek=cek, t0=t0, t1=t1, pesan=pesan)


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and np.isfinite(x)


# ---------- validator ----------
def baca(path, musik):
    """-> (peta | None, temuan). Skema salah = temuan bernama (bukan dilewati)."""
    if not path or not os.path.exists(path):
        return None, [T("cek4b-peta", f"nyatakan peta beat: {path or '(REF-SPEC `peta_beat` kosong)'} tidak ada. Tulis peta_beat.json dari transkrip "
                                      "sebelum membangun visual dan musik (references/peta-beat.md; templat templates/peta_beat.json)")]
    try:
        with open(path, encoding="utf-8") as f: P = json.load(f)
    except (OSError, ValueError) as e:
        return None, [T("cek4b-peta", f"peta beat {path} tidak terbaca: {e}")]
    s = []
    salah = lambda m: s.append(T("cek4b-peta", f"peta beat {os.path.basename(path)}: {m}"))
    if not isinstance(P, dict):
        return None, [T("cek4b-peta", f"peta beat {path}: bukan objek JSON")]
    beat = P.get("beat")
    if not isinstance(beat, list) or not beat:
        salah("`beat` wajib: daftar {t, sebab} dari transkrip")
    else:
        for i, b in enumerate(beat):
            if not (isinstance(b, dict) and _num(b.get("t")) and isinstance(b.get("sebab"), str) and b["sebab"].strip()):
                salah(f"beat[{i}] butuh `t` (dtk) dan `sebab` (kata/aksi di VO)")
    M = P.get("musik")
    if musik:
        if not isinstance(M, dict):
            salah("`musik` wajib bila REF-SPEC musik: ya")
        else:
            for k in ("kejernihan_min_db", "toleransi_dtk", "toleransi_db"):
                if not _num(M.get(k)) or (k != "kejernihan_min_db" and M[k] <= 0):
                    salah(f"musik.`{k}` wajib angka{' > 0' if k != 'kejernihan_min_db' else ''} (diturunkan dari ukuran proyek, references/peta-beat.md)")
            if not (isinstance(M.get("kejernihan_dasar"), str) and M["kejernihan_dasar"].strip()):
                salah("musik.`kejernihan_dasar` wajib: ukuran VO yang mendasari batas kejernihan")
            cue = M.get("cue")
            if not isinstance(cue, list) or not cue:
                salah("musik.`cue` wajib: [{t0, t1, berkas, niat}]")
            else:
                for i, c in enumerate(cue):
                    if not (isinstance(c, dict) and _num(c.get("t0")) and _num(c.get("t1")) and c["t1"] > c["t0"] and c.get("niat") in NIAT):
                        salah(f"musik.cue[{i}] butuh t0 < t1 dan niat {'|'.join(sorted(NIAT))}")
                    elif not isinstance(c.get("hit", []), list) or not all(_num(h) for h in c.get("hit", [])):
                        salah(f"musik.cue[{i}].hit harus daftar detik")
                    elif "loop" in c and not (isinstance(c["loop"], str) and c["loop"].strip()):
                        salah(f"musik.cue[{i}].loop harus alasan (teks), bukan true/false")
    V = P.get("visual")
    if V is not None:
        if not isinstance(V, dict) or not _num(V.get("toleransi_dtk")) or V["toleransi_dtk"] <= 0:
            salah("visual.`toleransi_dtk` wajib angka > 0")
        f = (V or {}).get("fokus") if isinstance(V, dict) else None
        if not isinstance(f, list):
            salah("visual.`fokus` wajib daftar {t, elemen, aksi, sebab}")
        else:
            for i, r in enumerate(f):
                ok = isinstance(r, dict) and _num(r.get("t")) and isinstance(r.get("elemen"), str) and r.get("aksi") in AKSI \
                    and isinstance(r.get("sebab"), str) and r["sebab"].strip()
                k = r.get("kotak") if isinstance(r, dict) else None
                if not ok:
                    salah(f"visual.fokus[{i}] butuh t, elemen (id lapisan/pola), aksi {'|'.join(sorted(AKSI))}, sebab")
                elif k is not None and not (isinstance(k, list) and len(k) == 4 and all(_num(v) for v in k) and k[2] > 0 and k[3] > 0):
                    salah(f"visual.fokus[{i}].kotak harus [x, y, w, h] px kanvas")
    return (None if s else P), s


# ---------- audio ----------
def _pita_db(path, sr=22050, hop_s=0.1):
    import librosa
    y, _ = librosa.load(path, sr=sr, mono=True)
    hop = int(hop_s * sr)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)) ** 2
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    e = S[(f >= PITA[0]) & (f <= PITA[1])].sum(0)
    return 10 * np.log10(np.maximum(e, 1e-12))


def ukur_vo(vo, musik=None):
    """Bahan metode batas kejernihan: sebaran level VO di pita 1-4 kHz saat bicara (dB relatif); dengan stem musik
    (mis. kiblat, atau mix sendiri) juga p10/p50 (VO - musik) saat bicara, angka yang dibaca cek 4a."""
    v = _pita_db(vo)
    aktif = v > np.percentile(v, 95) - 20
    p = [round(float(np.percentile(v[aktif], q) - np.percentile(v[aktif], 50)), 1) for q in (10, 50, 90)]
    r = {"pita_hz": PITA, "bicara_pct": round(100 * float(aktif.mean()), 1), "vo_p10_p50_p90_relatif_median_db": p}
    if musik:
        m = _pita_db(musik); n = min(len(v), len(m)); d = (v[:n] - m[:n])[aktif[:n]]
        r["vo_minus_musik_p10_p50_db"] = [round(float(np.percentile(d, q)), 1) for q in (10, 50)]
    return r


def cek_kejernihan(P, vo, musik_stem):
    M = P["musik"]; batas = float(M["kejernihan_min_db"])
    v, m = _pita_db(vo), _pita_db(musik_stem)
    n = min(len(v), len(m)); v, m = v[:n], m[:n]
    aktif = v > np.percentile(v, 95) - 20
    t = np.arange(n) * 0.1
    out = []
    for c in M["cue"]:
        sel = aktif & (t >= c["t0"]) & (t < c["t1"])
        if sel.sum() < 10: continue
        p10 = float(np.percentile((v - m)[sel], 10))
        if p10 < batas:
            out.append(T("cek4a-kejernihan", f"musik di bawah VO saat bicara p10 {p10:.1f} dB < batas peta {batas:g} dB (pita {PITA[0]}-{PITA[1]} Hz; "
                                             f"dasar: {M['kejernihan_dasar'][:80]}); turunkan/duck musik di cue ini", c["t0"], c["t1"]))
    return out


def _durasi(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return None


def cek_loop(P, rencana):
    """4c: tiap cue di rencana mix vs panjang berkasnya. P boleh None (tanpa peta = tidak ada loop yang dinyatakan)."""
    d = json.load(open(rencana, encoding="utf-8"))
    cues = d if isinstance(d, list) else (d.get("cues") or d.get("tracks") or [])
    sah = [c for c in ((P or {}).get("musik") or {}).get("cue", []) if c.get("loop")]
    out = []
    for c in cues:
        f = c.get("file") or c.get("berkas")
        if not f or c.get("t0") is None or c.get("t1") is None: continue
        f = f if os.path.isabs(f) else os.path.normpath(os.path.join(os.path.dirname(rencana), f))
        L = _durasi(f) if os.path.exists(f) else None
        if L is None:
            out.append(T("cek4c-loop", f"berkas musik tidak terbaca: {f}", c["t0"], c["t1"])); continue
        pakai, sisa = float(c["t1"]) - float(c["t0"]), L - float(c.get("src_start") or 0)
        if pakai > sisa + 0.5 and not any(s["t0"] <= c["t0"] + 1 and s["t1"] >= c["t1"] - 1 for s in sah):
            out.append(T("cek4c-loop", f"{os.path.basename(f)} dipakai {pakai:.0f} dtk dari sisa berkas {sisa:.0f} dtk = loop diam-diam; "
                                       "potong/sambung bagian musik per cue, atau tulis `loop: <alasan>` di cue peta", c["t0"], c["t1"]))
    return out


def cek_terwujud(P, musik_stem):
    import music_map
    M = P["musik"]; tol, tdb = float(M["toleransi_dtk"]), float(M["toleransi_db"])
    mp = music_map.peta(musik_stem)
    lv = mp.pop("_level"); t = np.arange(len(lv)) * 0.1
    ev = np.array(mp["cue_batas"] + [d[0] for d in mp["dropout"]] + [d[0] + d[1] for d in mp["dropout"]] + mp["swell"] or [-1e9])
    out = []
    titik = []
    for i, c in enumerate(M["cue"]):
        if i and c["t0"] > 0.5: titik.append((c["t0"], f"batas cue {i}"))
        titik += [(h, f"hit cue {i}") for h in c.get("hit", [])]
    for tt, nama in titik:
        if np.min(np.abs(ev - tt)) > tol:
            out.append(T("cek4b-terwujud", f"{nama} {tt:.1f} dtk tanpa peristiwa musik terukur (batas bagian/drop-out/swell) dalam ±{tol:g} dtk", tt, tt))
    for c in M["cue"]:
        sel = (t >= c["t0"]) & (t < c["t1"])
        if sel.sum() < 20: continue
        x = lv[sel]; q = max(1, len(x) // 4)
        d = float(np.median(x[-q:]) - np.median(x[:q]))
        if c["niat"] == "naik" and d < tdb or c["niat"] == "turun" and d > -tdb:
            out.append(T("cek4b-terwujud", f"cue berniat {c['niat']} bergerak {d:+.1f} dB (toleransi peta {tdb:g} dB)", c["t0"], c["t1"]))
        if c["niat"] == "diam" and float(np.median(x)) > float(np.median(lv)) - 15:
            out.append(T("cek4b-terwujud", "cue berniat diam tetapi musik terdengar (bukan drop-out)", c["t0"], c["t1"]))
    return out


# ---------- lapisan (4d + 6) ----------
def baca_lapisan(L, base, fps=UKUR_FPS, skala=UKUR_SKALA):
    """yield (lapisan, t_awal, frames uint8 (n,h,w,4)) per lapisan beralpha, seperempat resolusi, `fps` sampel/dtk."""
    w, h = int(L["w"] * skala), int(L["h"] * skala)
    for l in L.get("lapisan", []):
        src = l["src"] if os.path.isabs(l["src"]) else os.path.join(base, l["src"])
        if not os.path.exists(src): continue
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps={fps},scale={w}:{h}:flags=area,format=rgba",
                            "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True)
        a = np.frombuffer(r.stdout, np.uint8)
        n = a.size // (w * h * 4)
        if n: yield l, float(l.get("t", 0)), a[: n * w * h * 4].reshape(n, h, w, 4)


def _potong(fr, kotak, L, skala):
    if not kotak: return fr
    x, y, w, h = [int(round(v * skala)) for v in kotak]
    return fr[:, max(0, y):y + max(1, h), max(0, x):x + max(1, w)]


def aktivitas(fr):
    """-> (gerak[n], terlihat[n]); gerak[i] = rata-rata |beda| RGB premultiplied + alpha terhadap sampel sebelumnya."""
    f = fr.astype(np.float32); a = f[..., 3:4] / 255
    pm = np.concatenate([f[..., :3] * a, f[..., 3:4]], -1)
    g = np.r_[0.0, np.abs(np.diff(pm, axis=0)).mean(axis=(1, 2, 3))]
    vis = (fr[..., 3] > 127).mean(axis=(1, 2))
    return g, vis


def _jalan(mask):
    out, i = [], 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]: j += 1
            out.append((i, j)); i = j
        else: i += 1
    return out


def cek_visual(P, L, base):
    """Satu lintasan baca lapisan: 4d (bila P punya visual) + 6. -> (temuan_4d, temuan_6)."""
    V = (P or {}).get("visual")
    t4 = [] if (P is None or V) else [T("cek4d-fokus", "peta beat tanpa `visual.fokus`: nyatakan kapan tiap elemen masuk/bergerak/diam/keluar (references/peta-beat.md)")]
    t6 = []
    for l, t0, fr in baca_lapisan(L, base):
        if V: t4 += cek_fokus(P, l["id"], t0, fr)
        t6 += cek_isi(l["id"], t0, fr)
    return t4, t6


def cek_fokus(P, lid, t0, fr):
    V = P["visual"]; tol = float(V["toleransi_dtk"]); sebab_beat = [b["t"] for b in P.get("beat", [])]
    rows = V["fokus"]; out = []
    if True:
        mine = sorted([r for r in rows if fnmatch.fnmatch(lid, r["elemen"])], key=lambda r: r["t"])
        g, vis = aktivitas(fr)
        tt = t0 + np.arange(len(g)) / UKUR_FPS
        # gerak tanpa sebab: awal tiap gerakan harus dekat baris fokus elemen ini atau beat
        sebab = np.array([r["t"] for r in mine if r["aksi"] in ("masuk", "bergerak", "keluar")] + sebab_beat or [-1e9])
        gab = []
        for i, j in _jalan(g > GERAK_MIN):
            if gab and tt[i] - tt[gab[-1][1] - 1] < GERAK_SATU: gab[-1] = (gab[-1][0], j)   # satu gerakan
            else: gab.append((i, j))
        for i, j in gab:
            if np.min(np.abs(sebab - tt[i])) > tol:
                out.append(T("cek4d-fokus", f"{lid}: gerak tanpa sebab di peta (tidak ada baris fokus/beat dalam ±{tol:g} dtk)", float(tt[i]), float(tt[j - 1])))
        for n, r in enumerate(mine):
            sub = _potong(fr, r.get("kotak"), None, UKUR_SKALA)
            gr, vr = aktivitas(sub) if r.get("kotak") else (g, vis)
            dekat = np.abs(tt - r["t"]) <= tol
            if r["aksi"] == "masuk":
                lihat = np.where(vr > TERLIHAT_MIN)[0]
                if not len(lihat) or abs(tt[lihat[0]] - r["t"]) > tol:
                    out.append(T("cek4d-fokus", f"{lid}: `masuk` pada {r['t']:.2f} ({r['sebab']}) tetapi terlihat mulai "
                                                f"{'tidak pernah' if not len(lihat) else f'{tt[lihat[0]]:.2f}'}", r["t"], r["t"]))
            elif r["aksi"] == "bergerak":
                if not (dekat & (gr > GERAK_MIN)).any():
                    out.append(T("cek4d-fokus", f"{lid}{' ' + str(r['kotak']) if r.get('kotak') else ''}: `bergerak` pada {r['t']:.2f} "
                                                f"({r['sebab']}) tetapi tidak ada gerak terukur dalam ±{tol:g} dtk", r["t"], r["t"]))
            elif r["aksi"] == "keluar":
                lihat = np.where(vr > TERLIHAT_MIN)[0]
                if len(lihat) and abs(tt[lihat[-1]] - r["t"]) > tol and tt[lihat[-1]] < tt[-1] - 1 / UKUR_FPS:
                    out.append(T("cek4d-fokus", f"{lid}: `keluar` pada {r['t']:.2f} tetapi terlihat sampai {tt[lihat[-1]]:.2f}", r["t"], r["t"]))
            else:  # diam / tahan: tidak bergerak sampai baris berikutnya elemen ini
                akhir = mine[n + 1]["t"] if n + 1 < len(mine) else tt[-1]
                sel = (tt > r["t"] + tol) & (tt < akhir - tol)
                if (sel & (gr > GERAK_MIN)).any():
                    k = np.where(sel & (gr > GERAK_MIN))[0][0]
                    out.append(T("cek4d-fokus", f"{lid}: ditandai `{r['aksi']}` ({r['sebab']}) tetapi bergerak", float(tt[k]), float(akhir)))
    return out


def cek_isi(lid, t0, fr):
    """6: kartu/jendela opak dengan isi hampir seragam >= ISI_DTK."""
    from scipy import ndimage
    out = []
    if True:
        kosong = np.zeros(len(fr), bool); info = [""] * len(fr)
        for i in range(0, len(fr), 2):           # 5 sampel/dtk cukup untuk >= 1 dtk
            op = fr[i, ..., 3] > 230
            if op.mean() < KARTU_MIN: continue
            lab, nlab = ndimage.label(op)
            for k, sl in enumerate(ndimage.find_objects(lab), 1):
                kom = lab[sl] == k; A = kom.sum()
                if A < KARTU_MIN * op.size or A < KARTU_PENUH * kom.size: continue
                rgb = fr[i][sl][..., :3][kom].astype(np.int16)
                isi = float((np.abs(rgb - np.median(rgb, 0)).max(1) > ISI_BEDA).mean())
                if isi < ISI_MIN:
                    kosong[i] = True
                    if i + 1 < len(fr): kosong[i + 1] = True
                    y, x = sl[0].start / UKUR_SKALA, sl[1].start / UKUR_SKALA
                    info[i] = f"kotak {int(x)},{int(y)} {int((sl[1].stop - sl[1].start) / UKUR_SKALA)}x{int((sl[0].stop - sl[0].start) / UKUR_SKALA)} isi {isi * 100:.2f} %"
        for i, j in _jalan(kosong):
            if (j - i) / UKUR_FPS >= ISI_DTK:
                out.append(T("cek6-isi", f"{lid}: kartu/jendela kosong ({next((s for s in info[i:j] if s), '')}; < {ISI_MIN * 100:g} % piksel berisi) "
                                         "= placeholder atau gagal render (NEGATIF 4)", t0 + i / UKUR_FPS, t0 + j / UKUR_FPS))
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("perintah", choices=["ukur-vo", "validasi"]); ap.add_argument("berkas")
    ap.add_argument("--musik", action="store_true", help="validasi: REF-SPEC musik: ya")
    ap.add_argument("--stem-musik", help="ukur-vo: stem musik pasangan VO itu (kiblat atau mix sendiri)")
    a = ap.parse_args()
    if a.perintah == "ukur-vo":
        print(json.dumps(ukur_vo(a.berkas, a.stem_musik)))
    else:
        P, t = baca(a.berkas, a.musik)
        for x in t: print("GAGAL", x["pesan"])
        print("LULUS" if P else "GAGAL"); sys.exit(0 if P else 1)
