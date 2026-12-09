#!/usr/bin/env python3
"""mix_check.py (DEPRECATED, bukan penentu serah: references/audio-editor.md §5; pakai scripts/gerbang/g01_g10_audio.py G3, G6-G9): gerbang audio lama berbasis stem.

Pakai: python3 mix_check.py --root <folder berisi stem_vo.wav stem_music.wav stem_sfx.wav mix.wav [cues.json]> [--izinkan-bed]
       python3 mix_check.py --selftest
Dipanggil juga oleh `audio_phone.py --gate`. Keluar 1 bila ada cek gagal.

Cek (angka di references/audio.md §14.10 & guide/audio/GUIDE.md):
  musik   tanpa peta beat: median selisih short-term LUFS (3 dtk) musik vs VO pada bagian bicara −12…−6 dB; lubang musik > 4 dtk gagal.
          Dengan peta_beat.json (di folder stem atau dua tingkat di atasnya, atau --peta): lubang musik yang disengaja diizinkan,
          tetapi batas keras musik tetap berlaku: median selisih musik vs VO saat bicara < −18 dB (musik tenggelam) tetap GAGAL.
  bising  di bagian VO diam (bukan diam digital hasil potong) RMS stem VO ≤ −55 dBFS (bila jeda tak terukur: lantai gerombol level 50 ms terendah, ±1 dB, ≥ 10 % jendela, yang sama ambang −55 dBFS); stem bed/ambien konstan tanpa izin gagal
          (nama file `bed|ambien|ruang`, atau stem SFX sepanjang durasi dengan RMS rata dan spektrum datar).
  sfx     tiap cue whoosh/swoosh/swish/whip (kind, peran, atau file): fade-in ≥ 30 ms, puncak ≤ puncak VO − 6 dB, dan ≥ puncak VO − 18 dB.
"""
import argparse, glob, json, os, re, sys
import numpy as np

LUFS_MUSIK = (-12.0, -6.0)
LUFS_MUSIK_MIN_PETA = -18.0   # batas keras guide/audio/GUIDE.md: >18 dB di bawah VO saat bicara = GAGAL walau ada peta_beat.json
LANTAI_DBFS = -55.0
LUBANG_DTK = 4.0
FADE_MIN_MS = 30.0
SFX_DI_BAWAH_VO_DB = 6.0      # satu angka dengan audio.md §14.3 (whoosh/swoosh/whip ≤ puncak VO −6 dB); median referensi −9…−10 ada di bawahnya
SFX_MIN_DI_BAWAH_VO_DB = 18.0 # whoosh/swoosh/whip tidak boleh terlalu pelan (< puncak VO − 18 dB)
WHOOSH = re.compile(r"whoosh|woosh|swoosh|swish|whip", re.I)   # sama dengan sfx_density.py; hanya bunyi whoosh; ting/cut/foto_ganti tidak ikut


def db(x):
    return 10 * np.log10(np.mean(np.square(x)) + 1e-14)


def short_term(x, sr, win=3.0, hop=1.0):
    """Short-term LUFS per jendela 3 dtk (hop 1 dtk). Mengembalikan (waktu_mulai, lufs)."""
    import pyloudnorm as pyln
    meter = pyln.Meter(sr)
    w, h = int(win * sr), int(hop * sr)
    ts, ls = [], []
    for i in range(0, max(1, len(x) - w + 1), h):
        seg = x[i:i + w]
        try:
            v = meter.integrated_loudness(seg) if len(seg) >= int(0.4 * sr) else -np.inf
        except Exception:
            v = -np.inf
        ts.append(i / sr); ls.append(v if np.isfinite(v) else -120.0)
    return np.array(ts), np.array(ls)


def cek_musik(vo, mu, sr):
    t, lv = short_term(vo, sr); _, lm = short_term(mu, sr)
    n = min(len(lv), len(lm)); t, lv, lm = t[:n], lv[:n], lm[:n]
    bicara = lv > (np.percentile(lv, 90) - 12)
    out = []
    if not bicara.any():
        return ["VO tidak terukur (tidak ada bagian bicara di stem_vo.wav)"], {}
    sel = float(np.median(lm[bicara] - lv[bicara]))
    info = {"selisih_musik_vs_vo_db": round(sel, 1)}
    if sel < LUFS_MUSIK[0]:
        out.append(f"musik tak terdengar: median {sel:.1f} dB di bawah VO (batas {LUFS_MUSIK[0]:.0f})")
    elif sel > LUFS_MUSIK[1]:
        out.append(f"musik menutup VO: median {sel:.1f} dB (batas {LUFS_MUSIK[1]:.0f})")
    f = int(0.5 * sr); r = np.array([db(mu[i:i + f]) for i in range(0, len(mu) - f, f)])
    if len(r) > 10 and np.isfinite(r).all():
        ada = r > -70.0
        ref = np.median(r[ada]) if ada.any() else -120.0
        rendah = r < ref - 20.0
        mulai, tengah = int(2 / 0.5), len(r) - int(2 / 0.5)
        run = best = 0
        for k in range(mulai, tengah):
            run = run + 1 if rendah[k] else 0; best = max(best, run)
        info["lubang_musik_dtk"] = best * 0.5
        if best * 0.5 > LUBANG_DTK:
            out.append(f"lubang musik {best * 0.5:.1f} dtk di tengah video (batas {LUBANG_DTK:.0f})")
    return out, info


def lantai_jeda(vo, sr, min_jeda=0.3, tepi=0.1):
    """Median level (dBFS, jendela 50 ms) hanya di jeda VO nyata: run ≥ 300 ms di bawah bicara−20 dB, tepi 100 ms dibuang
    (ekor kata dan awal kata tidak ikut), diam digital (< −90) tidak ikut. None bila tidak ada jeda."""
    f = int(0.05 * sr)
    r = np.array([db(vo[i:i + f]) for i in range(0, len(vo) - f, f)])
    if not len(r):
        return None
    rendah = r < np.percentile(r, 95) - 20.0
    n_min, n_tepi = int(round(min_jeda / 0.05)), int(round(tepi / 0.05))
    pakai, i = [], 0
    while i < len(r):
        if not rendah[i]:
            i += 1; continue
        j = i
        while j < len(r) and rendah[j]:
            j += 1
        if j - i >= n_min and j - i - 2 * n_tepi > 0:
            pakai.append(r[i + n_tepi:j - n_tepi])
        i = j
    if not pakai:
        return None
    v = np.concatenate(pakai); v = v[v > -90.0]
    return float(np.median(v)) if len(v) else None


def lantai_klaster(vo, sr, lebar=1.0, min_frac=0.10, min_jarak=3.0):
    """Cadangan bila lantai_jeda None (jeda < bicara−20 dB atau tak ada jeda ≥ 300 ms): lantai bising stasioner = kumpulan
    jendela 50 ms yang levelnya nyaris sama (±`lebar` dB, ≥ `min_frac` dari semua jendela dan ≥ 1 dtk) di dasar distribusi dan
    ≥ `min_jarak` dB di bawah persentil 95. Bising stasioner menggerombol rapat (simpangan ~0,2 dB); suku kata/jeda antar-kata
    menyebar. Mengembalikan median gerombol (dBFS) atau None bila tak ada gerombol."""
    f = int(0.05 * sr)
    r = np.array([db(vo[i:i + f]) for i in range(0, len(vo) - f, f)])
    r = r[r > -90.0]
    if len(r) < 20:
        return None
    pusat = float(np.median(np.sort(r)[:max(1, len(r) // 10)]))
    anggota = r[np.abs(r - pusat) <= lebar]
    if len(anggota) < max(int(min_frac * len(r)), int(round(1.0 / 0.05))):
        return None
    lantai = float(np.median(anggota))
    return lantai if lantai <= np.percentile(r, 95) - min_jarak else None


def cek_bising(vo, sfx, sr, root=None, izinkan_bed=False):
    out, info = [], {}
    lantai = lantai_jeda(vo, sr)
    if lantai is None:   # jeda lebih dangkal dari bicara−20 dB (bising keras) atau tak ada jeda ≥ 300 ms: cari gerombol lantai stasioner
        lantai = lantai_klaster(vo, sr)
    if lantai is not None:
        info["lantai_vo_dbfs"] = round(lantai, 1)
        if lantai > LANTAI_DBFS:
            out.append(f"lantai bising VO {lantai:.1f} dBFS > {LANTAI_DBFS:.0f}: beri peredam bising (§14.6), bukan loudness")
    if not izinkan_bed:
        if root:
            for p in glob.glob(os.path.join(root, "*")):
                if re.search(r"bed|ambien|ruang", os.path.basename(p), re.I) and p.lower().endswith((".wav", ".mp3", ".flac")):
                    out.append(f"stem bed/ambien tanpa izin pemilik: {os.path.basename(p)}")
        f1 = sr
        rs = np.array([db(sfx[i:i + f1]) for i in range(0, len(sfx) - f1, f1)])
        if len(rs) >= 8:
            med = np.median(rs); sepi = np.where(rs <= med + 0.5)[0]   # detik-detik paling sepi: bed ada di sini, whoosh tidak
            if rs[sepi].min() > -60.0 and (med - np.percentile(rs, 5)) < 3.0:
                from scipy.signal import welch
                _, pxx = welch(np.concatenate([sfx[i * f1:(i + 1) * f1] for i in sepi[:20]]), sr, nperseg=4096)
                pxx = pxx[1:] + 1e-20
                flat = float(np.exp(np.mean(np.log(pxx))) / np.mean(pxx))
                info["flatness_sfx"] = round(flat, 2)
                if flat > 0.2:
                    out.append(f"stem SFX berisi bed konstan sepanjang video (lantai {rs[sepi].min():.0f} dBFS, flatness {flat:.2f}) tanpa izin pemilik")
    return out, info


def cek_sfx(vo, sfx, sr, cues):
    out = []
    puncak_vo = 20 * np.log10(np.max(np.abs(vo)) + 1e-12)
    k = max(1, int(0.005 * sr)); kern = np.ones(k) / k
    for c in cues:
        label = " ".join(str(c.get(x, "")) for x in ("kind", "peran", "file"))   # bukan pilar/dengar: itu kategori, bukan jenis bunyi
        if not WHOOSH.search(label):
            continue
        t = float(c["t"]); i, j = int(max(0, t - 0.6) * sr), int(min(len(sfx) / sr, t + 0.8) * sr)
        seg = np.abs(sfx[i:j])
        if len(seg) < 4:
            continue
        env = np.convolve(seg, kern, "same"); pk = env.max()
        if pk < 1e-5:
            continue
        pk_db = 20 * np.log10(np.max(seg) + 1e-12)
        i10 = int(np.argmax(env >= 0.1 * pk)); i70 = int(np.argmax(env >= 0.7 * pk))   # naik dari −20 dB ke −3 dB puncak
        rise_ms = max(0, i70 - i10) / sr * 1000
        nama = f"{t:.2f}s {c.get('peran', c.get('kind', ''))}"
        if rise_ms < FADE_MIN_MS:
            out.append(f"whoosh {nama}: fade-in {rise_ms:.0f} ms < {FADE_MIN_MS:.0f} ms (terdengar mendadak)")
        if pk_db > puncak_vo - SFX_DI_BAWAH_VO_DB:
            out.append(f"whoosh {nama}: puncak {pk_db:.1f} dBFS > puncak VO {puncak_vo:.1f} − {SFX_DI_BAWAH_VO_DB:.0f} dB")
        if pk_db < puncak_vo - SFX_MIN_DI_BAWAH_VO_DB:
            out.append(f"whoosh {nama}: terlalu pelan {pk_db:.1f} dBFS < puncak VO {puncak_vo:.1f} − {SFX_MIN_DI_BAWAH_VO_DB:.0f} dB")
    return out


def _t_valid(t):
    return isinstance(t, (int, float)) and not isinstance(t, bool) and np.isfinite(t)


def baca(root):
    import soundfile as sf
    m = lambda x: x.mean(1) if x.ndim > 1 else x
    d = {}
    for k in ("vo", "music", "sfx", "mix"):
        x, sr = sf.read(os.path.join(root, f"stem_{k}.wav" if k != "mix" else "mix.wav")); d[k] = m(x)
    n = min(len(v) for v in d.values())
    vo, mu, fx, mix = (d[k][:n] for k in ("vo", "music", "sfx", "mix"))
    g = np.sqrt(np.mean(mix ** 2)) / np.sqrt(np.mean((vo + mu + fx) ** 2) + 1e-12)   # stem pra-master → level mix terkirim
    return vo * g, mu * g, fx * g, sr


def cari_peta(root, peta=None):
    calon = [peta] if peta else [os.path.join(root, *[".."] * k, "peta_beat.json") for k in range(3)]
    return next((os.path.normpath(c) for c in calon if c and os.path.exists(c)), None)


def jalankan(root, izinkan_bed=False, peta=None):
    hilang = [n for n in ("stem_vo.wav", "stem_music.wav", "stem_sfx.wav", "mix.wav") if not os.path.exists(os.path.join(root, n))]
    if hilang:
        print(f"GERBANG mix_check: GAGAL: berkas hilang di {root}: {', '.join(hilang)} (butuh stem_vo/stem_music/stem_sfx.wav dan mix.wav)")
        return 1
    vo, mu, fx, sr = baca(root)
    cp = os.path.join(root, "cues.json"); cues = []
    if os.path.exists(cp):
        cues = json.load(open(cp)); cues = (cues.get("cues") or cues.get("placed") or []) if isinstance(cues, dict) else cues
    gagal, info = [], {}
    for fn, args in ((cek_musik, (vo, mu, sr)), (cek_bising, (vo, fx, sr, root, izinkan_bed))):
        g, i = fn(*args); info.update(i)
        if fn is cek_musik and cari_peta(root, peta):
            info["musik_info_saja"] = g; info["peta_beat"] = cari_peta(root, peta)
            if i.get("selisih_musik_vs_vo_db") is not None and i["selisih_musik_vs_vo_db"] < LUFS_MUSIK_MIN_PETA:
                gagal.append(f"musik tenggelam (dengan peta_beat): median {i['selisih_musik_vs_vo_db']:.1f} dB di bawah VO (batas keras {LUFS_MUSIK_MIN_PETA:.0f} dB)")
            continue
        gagal += g
    cues_ok = [c for c in cues if isinstance(c, dict) and _t_valid(c.get("t"))]
    if len(cues_ok) < len(cues):
        gagal.append(f"{len(cues) - len(cues_ok)} cue di cues.json tanpa 't' berupa angka (waktu detik); tidak bisa dicek")
    gagal += cek_sfx(vo, fx, sr, cues_ok)
    print("mix_check:", json.dumps(info, ensure_ascii=False))
    print("GERBANG mix_check: " + ("GAGAL: " + "; ".join(gagal) if gagal else "LULUS (musik terdengar, lantai VO bersih, tanpa bed liar, whoosh halus)"))
    return 1 if gagal else 0


# ---- uji dengan sinyal sintetis --------------------------------------------------------------------------------------
def _sintetis(floor_db=-75.0, musik_db=-9.0, lubang=False, bed=False, whoosh_fade_ms=100.0, whoosh_db=-30.0, sr=16000, dur=40):
    rng = np.random.default_rng(1)
    t = np.arange(dur * sr) / sr
    gate = ((t % 1.0) < 0.6).astype(float)                      # bicara 0,6 dtk, diam 0,4 dtk
    vo = 0.8 * np.sin(2 * np.pi * 180 * t) * np.sin(2 * np.pi * 3 * t) ** 2 * gate
    vo += rng.standard_normal(len(t)) * 10 ** (floor_db / 20)
    mu = rng.standard_normal(len(t)); mu = np.convolve(mu, np.ones(8) / 8, "same")
    _, lv = short_term(vo, sr); _, lm = short_term(mu, sr)
    n = min(len(lv), len(lm)); b = lv[:n] > np.percentile(lv[:n], 90) - 12
    mu *= 10 ** ((np.median(lv[:n][b]) + musik_db - np.median(lm[:n][b])) / 20)
    if lubang:
        mu[int(12 * sr):int(21 * sr)] = 0
    fx = np.zeros_like(t)
    if bed:
        fx += rng.standard_normal(len(t)) * 0.01
    cues = []
    for tw in (8.0, 25.0):
        L = int(0.5 * sr); w = rng.standard_normal(L) * 10 ** (whoosh_db / 20)
        ramp = np.minimum(1.0, np.arange(L) / max(1, int(whoosh_fade_ms / 1000 * sr))); env = np.concatenate([ramp[:L // 2], ramp[:L // 2][::-1]])
        i0 = int((tw - 0.25) * sr); fx[i0:i0 + L] += w * env
        cues.append({"t": tw, "peran": "whoosh_transisi", "pilar": "transisi"})
    return vo, mu, fx, sr, cues


def selftest():
    ok = True
    def cek(nama, cond):
        nonlocal ok
        print(("  ok   " if cond else "  GAGAL ") + nama); ok &= bool(cond)
    vo, mu, fx, sr, cues = _sintetis()
    g1, _ = cek_musik(vo, mu, sr); g2, _ = cek_bising(vo, fx, sr); g3 = cek_sfx(vo, fx, sr, cues)
    cek("sinyal baik lulus ketiga cek", not (g1 or g2 or g3))
    vo, mu, fx, sr, cues = _sintetis(musik_db=-20.0)
    cek("musik 20 dB di bawah VO gagal", any("tak terdengar" in x for x in cek_musik(vo, mu, sr)[0]))
    vo, mu, fx, sr, cues = _sintetis(lubang=True)
    cek("lubang musik 9 dtk gagal", any("lubang" in x for x in cek_musik(vo, mu, sr)[0]))
    vo, mu, fx, sr, cues = _sintetis(floor_db=-40.0)
    cek("lantai bising −40 dBFS gagal", any("lantai bising" in x for x in cek_bising(vo, fx, sr)[0]))
    vo, mu, fx, sr, cues = _sintetis(bed=True)
    cek("bed konstan gagal tanpa izin", any("bed konstan" in x for x in cek_bising(vo, fx, sr)[0]))
    cek("bed konstan lulus dengan izin", not cek_bising(vo, fx, sr, izinkan_bed=True)[0])
    vo, mu, fx, sr, cues = _sintetis(whoosh_fade_ms=1.0)
    cek("whoosh tanpa fade-in gagal", any("fade-in" in x for x in cek_sfx(vo, fx, sr, cues)))
    vo, mu, fx, sr, cues = _sintetis(whoosh_db=-3.0)
    cek("whoosh lebih keras dari VO−6 gagal", any("puncak" in x for x in cek_sfx(vo, fx, sr, cues)))
    vo, mu, fx, sr, cues = _sintetis(whoosh_db=-40.0)
    cek("whoosh terlalu pelan gagal", any("terlalu pelan" in x for x in cek_sfx(vo, fx, sr, cues)))
    print("SELFTEST " + ("LULUS" if ok else "GAGAL"))
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root"); ap.add_argument("--izinkan-bed", action="store_true", help="pemilik meminta bed ambien untuk proyek ini")
    ap.add_argument("--selftest", action="store_true"); ap.add_argument("--peta", help="peta_beat.json proyek (bawaan: dicari dari --root)")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.root:
        sys.exit("FAIL: beri --root <folder stem> atau --selftest")
    sys.exit(jalankan(a.root, a.izinkan_bed, a.peta))
