#!/usr/bin/env python3
"""mix_cues.py: mixer resmi. Memutar cues.json (keluaran turunkan_cue.py) di atas VO + BGM, menulis mix dan stem.

Waktu SFX hanya dari cues.json: berkas diputar mulai `t_mulai` (melewati `mulai_dalam_berkas`), pitch = varispeed,
dipotong di `durasi`, tanpa fade-in tambahan, sehingga puncak berkas jatuh di `t_puncak` (spec/schema/cues.schema.json).
Skrip ini tidak menerima angka waktu lain; editor tidak menulis literal waktu cue (E §6.2 "larangan struktural").

Yang dikerjakan, berurutan:
  1. validasi cues.json terhadap spec/schema/cues.schema.json; tiap `berkas` harus ada di katalog dan di disk (gagal = exit 1);
     dengan --events juga dicek turunkan_cue.periksa (cue yatim, t_mulai bukan turunan, kepadatan).
  2. BGM: level diatur supaya BGM - VO saat kata aktif = ref (`nonvokal_vokal_db` di --ref-angka, atau --bed-vs-vo);
     ducking mengikuti FRASA VO (kata dari --kata / events.json "kata", selain itu selubung VO; jeda antarkata < 300 ms
     tetap ter-duck) dan pulih di jeda. Bawaan (KEPUTUSAN #26, keluhan Irfan R14 "mendem"): duck pita lebar 6 dB
     secukupnya, TANPA carve pita VO per kata dan TANPA potong bass; attack 20 ms, release 120 ms. Carve pita VO
     300-2500 Hz dan potong bass 80-200 Hz (aturan lama E §6.3) hanya bila editor memintanya:
     --ducking "duck_db=6,bass_db=6,lebar_db=0,tahan_jeda_ms=0". Pita = bin STFT, definisi yang sama dengan meteran G6.
  3. SFX = suara asli: tanpa EQ; pitch hanya bila cue membawanya (turunkan_cue.py --variasi-pitch, keputusan editor).
     Level pita 300-2500 Hz = level VO di jendela puncak + `level_target_db_vs_vo` (peran cue: aksen -3..0, pengiring
     -8..-3 dB, spec `hierarki`), tidak di bawah BGM + (syarat G3 SFX-BGM + 4 dB), dan TIDAK DI ATAS VO
     (batas atas `hierarki.batas_atas_vs_vo_db` = 0 dB, --sfx-maks-vs-vo). Gerak beruntun sekelas (onset berjarak
     < 0,5 dtk) berselang-seling level (`hierarki.selang_db`, -2 dB tiap cue kedua) supaya tidak terdengar sama.
     Pan bergantian kiri/kanan (atau `pan` di cue), fade-out 10 ms di ujung potongan (atau `fade_out_ms`).
     Cue boleh membawa `gain_db` (keputusan editor, menimpa level hitungan; di atas VO dicetak PERINGATAN) dan `pan`.
  3b. SAMBUNGAN (pengganti batas kepadatan, KEPUTUSAN #23): bila ekor cue A masih terdengar (katalog ekor_ms)
     saat onset cue B, ekor A di-fade ease-out mulai onset B dan kepala B di-fade ease-in, sehingga keduanya bertumpuk
     tanpa tabrakan. Bentuk sambungan dari spektrum ekor A vs kepala B (katalog_sfx.py: pita rendah/tengah/tinggi):
     pita sama -> fade-out lebih cepat dan sampai sunyi; pita beda -> fade-out lebih panjang ke -12 dB lalu ekor tetap
     terdengar. Kepala hit/klik di-fade <= 3 ms supaya transien utuh. Angka bawaan = titik awal (lihat SAMBUNG_BAWAAN),
     editor menimpa per pasangan lewat `sambung` di cue B atau global lewat --sambung "kunci=nilai,...". Setiap pasangan
     dicatat (t, pita ekor/kepala, durasi fade, siapa yang memutuskan); --log-sambung menulis JSON untuk meteran
     scripts/gerbang/sambung_sfx.py.
     Ukuran level SFX = max(level pita, level pita lebar + ISI_TENGAH_MIN_DB): berkas dengan isi tengah normal
     (>= -12 dB) diukur di pita seperti G3; berkas dominan bass/sub (R14: impact isi tengah -18 dB) tidak didongkrak lebih
     dari berkas ber-isi-tengah -12 dB, jadi pita lebarnya tidak meledak dan limiter bersama tidak menekan VO.
     Gain hitungan dibatasi +-GAIN_MAKS_DB (bawaan 24, --gain-maks); tiap cue yang dibatasi, terpotong sebelum puncak,
     atau isi tengahnya < -12 dB dicetak sebagai PERINGATAN.
  4. loudness akhir relatif ref: target LUFS dari ref-spec (E18 "Master loudness") atau --lufs; true peak <= batas E18
     lewat limiter puncak yang kurva gainnya dipakai sama ke semua stem, sehingga stem_vo + stem_music + stem_sfx = mix.
Deterministik: tidak ada angka acak; masukan sama -> berkas keluaran sama (md5).

Pemakaian:
  python mix_cues.py cues.json --vo vo.wav --bgm bgm.wav --out mix.wav --stem-dir audio/mix \\
      --ref-angka ref.json --ref-spec ../../spec/ref-spec/<proyek>.json [--events events.json] [--kata kata.json] \\
      [--ducking "duck_db=6,bass_db=6,release_ms=120"] [--katalog sfx_katalog.json] [--lufs -14] [--bed-vs-vo -2.4] [--sr N]
      [--gain-maks 24] [--sambung "fade_out_sama_ms=10,..."] [--log-sambung sambung.json] [--sfx-maks-vs-vo 0]
  --ducking: JSON berkas atau "kunci=nilai,...": duck_db, pita_hz (mis. 300-2500), bass_db, bass_hz (80-200), attack_ms,
             release_ms (<= 250), lebar_db (duck pita lebar tambahan, bawaan 0).
  --sr: sample rate keluaran; bawaan = sample rate berkas --vo (dibaca dari media, tidak di-hardcode).
  --kata: JSON daftar kata [{"t0","t1"}] atau {"kata"|"words": [...]} ({"start","end"} juga diterima).
Keluar 0 = mix ditulis; 1 = cues/berkas ditolak (mix tidak ditulis); 2 = alat atau masukan belum ada.
"""
import argparse, json, math, os, re, shutil, subprocess, sys

AKAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SCHEMA = os.path.join(AKAR, "spec", "schema", "cues.schema.json")
KELAS_JSON = os.path.join(AKAR, "spec", "sfx-kelas.json")

GAIN_MAKS_DB = 24.0       # batas |gain| hitungan per cue (R14: potongan hampir sunyi -> +112 dB tanpa batas)
ISI_TENGAH_MIN_DB = -12.0  # di bawah ini berkas dianggap dominan bass/sub untuk ukuran level (katalog: isi_tengah_db)
KELAS_ISI_TENGAH = ("hit", "whoosh", "whoosh_pendek")  # kelas yang bunyinya harus terbaca di pita VO

ATURAN_BAWAAN = {"duck_db": 0.0, "pita_hz": [300.0, 2500.0], "bass_db": 0.0, "bass_hz": [80.0, 200.0],
                 "attack_ms": 20.0, "release_ms": 120.0, "lebar_db": 6.0, "tahan_jeda_ms": 300.0}
ATURAN_SUMBER = ("KEPUTUSAN #26, EQ dip BGM lewat ffmpeg #32 (keluhan Irfan R14: BGM di-carve per kata + bass dipotong = 'mendem'): duck pita lebar "
                 "6 dB per frasa (jeda antarkata < 300 ms tetap ter-duck), tanpa carve pita VO dan tanpa potong bass. 6 dB = "
                 "titik awal secukupnya: 5 dB hanya pulih +4,1 dB di rantai uji (syarat G6 >= 4 dB di pita 300-2500 Hz, "
                 "definisi G6 tidak diubah), 6 dB memberi ruang. "
                 "tahan 300 ms = jeda_min G6: jeda yang diukur G6 tetap pulih. Release 120 ms (<= 250 ms, E §6.3). Aturan lama "
                 "E §6.3 (duck_db=6 pita VO, bass_db=6, lebar_db=0, tahan_jeda_ms=0) tersedia lewat --ducking.")

# Sambungan SFX bertumpuk (KEPUTUSAN #23). TITIK AWAL, bukan ambang: editor menimpa per pasangan (cue.sambung) atau
# global (--sambung). Sumber:
#   fade_out_sama_ms 10 / fade_out_beda_ms 30  arahan pemilik review R14 ("selesai +-10-30 ms setelah onset cue-2"; pita sama
#                     lebih cepat). Bentuk fade tidak terukur dari mix referensi (ekor dan kepala bercampur) -> ASUMSI.
#   dalam_beda_db -12 ASUMSI: pita beda boleh tumpang lebih lama; -12 dB = ekor tetap terasa tetapi tidak bersaing.
#                     Referensi: ekor bunyi yang tertimpa sudah turun median 5,9 dB dari puncaknya saat bunyi berikut masuk
#                     (siirfannih Dgq7, 16 % pasangan bertumpuk) / 6,8 dB (editlobby, 1 %); pemisahan demucs + deteksi
#                     transien, bisa tercampur perkusi musik.
#   fade_in_ms 10 / fade_in_transien_ms 3  arahan Irfan ("+-5-20 ms; <= 5 ms untuk hit/klik supaya transien utuh").
#   jarak_beruntun_dtk 0,5  gerak beruntun = onset sekelas < 0,5 dtk; referensi: jarak onset SFX berdekatan median 0,155 dtk
#                     (Dgq7, p90 0,37) dan 0,205 dtk (editlobby, p90 0,38).
SAMBUNG_BAWAAN = {"fade_out_sama_ms": 10.0, "fade_out_beda_ms": 30.0, "dalam_sama_db": None, "dalam_beda_db": -12.0,
                  "fade_in_ms": 10.0, "fade_in_transien_ms": 3.0, "jarak_beruntun_dtk": 0.5, "mati": 0.0}
KELAS_TRANSIEN = ("hit", "tick", "pop", "klik")  # transien tajam: kepala di-fade <= 5 ms


class Tolak(Exception):
    """cues/berkas tidak sah -> exit 1."""


class Butuh(Exception):
    """alat/masukan belum ada -> exit 2."""


def butuh_alat():
    hilang = []
    for m in ("numpy", "scipy", "soundfile", "pyloudnorm", "jsonschema"):
        try:
            __import__(m)
        except ImportError:
            hilang.append(m)
    if hilang:
        raise Butuh(f"PASANG DULU: pip install {' '.join(hilang)}")
    if not shutil.which("ffmpeg"):
        raise Butuh("PASANG DULU: ffmpeg (apt/brew install ffmpeg)")


# ---------------------------------------------------------------- baca/tulis
def baca(path, sr, kanal=None):
    """berkas audio apa pun -> float64 (n, kanal) pada sr. WAV/FLAC lewat soundfile, lainnya lewat ffmpeg."""
    import numpy as np, soundfile as sf, scipy.signal as ss
    if path.lower().endswith((".wav", ".flac", ".aif", ".aiff")):
        x, s = sf.read(path, always_2d=True, dtype="float64")
        if s != sr:
            g = math.gcd(int(s), int(sr))
            x = ss.resample_poly(x, sr // g, s // g, axis=0)
    else:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                           capture_output=True)
        if r.returncode:
            raise Tolak(f"ffmpeg gagal membaca {path}: {r.stderr.decode(errors='replace')[-200:]}")
        x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
    if kanal == 1:
        return x.mean(1)
    if kanal == 2:
        return np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
    return x


def sr_media(path):
    """sample rate berkas audio: soundfile untuk WAV/FLAC/AIFF, ffprobe untuk lainnya."""
    try:
        import soundfile as sf
        return int(sf.info(path).samplerate)
    except Exception:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                            "-of", "csv=p=0", path], capture_output=True, text=True)
        if r.returncode or not r.stdout.strip():
            raise Butuh(f"sample rate {path} tidak terbaca (ffprobe: {r.stderr.strip()[-200:]}); beri --sr")
        return int(r.stdout.strip().split(",")[0])


def tulis(path, x, sr):
    """WAV float32 lewat scipy (libsndfile menulis chunk PEAK bertanda waktu, sehingga md5 berubah tiap jalan)."""
    import numpy as np, scipy.io.wavfile as wf
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wf.write(path, sr, np.asarray(x, dtype=np.float32))


# ---------------------------------------------------------------- sinyal
def bp(x, lo, hi, sr):
    """band-pass fase-nol (sosfiltfilt) supaya x - bp(x) merekonstruksi sisanya tepat."""
    import scipy.signal as ss
    return ss.sosfiltfilt(ss.butter(4, [lo, hi], "band", fs=sr, output="sos"), x, axis=0)


def db_rms(x):
    import numpy as np
    return float(10 * np.log10(np.mean(np.square(x)) + 1e-14)) if len(x) else -140.0


def mask_selubung(vo, sr, u):
    """kata aktif dari selubung VO (cara G6: selubung 20 ms, ambang RMS VO - 12 dB) per sampel."""
    import numpy as np
    w = max(1, int(u["selubung_kata_dtk"] * sr)); h = max(1, int(0.005 * sr))
    e = 10 * np.log10(np.convolve(vo ** 2, np.ones(w) / w, "same")[::h] + 1e-14)
    m = e > db_rms(vo) - u["kata_aktif_db_di_bawah_rms_vo"]
    idx = np.minimum(np.arange(len(vo)) // h, len(m) - 1)
    return m[idx]


def mask_kata(daftar, n, sr):
    import numpy as np
    m = np.zeros(n, bool)
    for w in daftar:
        a = w.get("t0", w.get("start")); b = w.get("t1", w.get("end"))
        if a is None or b is None:
            raise Tolak(f"kata tanpa t0/t1 (start/end): {w}")
        m[max(0, int(a * sr)):min(n, int(b * sr))] = True
    return m


# Pita duck didefinisikan sebagai bin STFT (pita tajam). Dipakai bersama oleh mixer (duck) dan meteran G6 (ukur pemulihan),
# sehingga "pita VO 300-2500 Hz" berarti hal yang sama di keduanya. Filter IIR bertepi landai membuat nada di dekat tepi pita
# hanya ter-duck sebagian (rantai sintetis: duck 6 dB terukur ~3 dB), sedangkan pita yang diukur ikut membawa nada di luar pita.
STFT_JENDELA_DTK = 0.04   # ~2048 sampel @ 48 kHz: resolusi ~23 Hz
STFT_HOP_BAGI = 4         # hop = jendela/4 (Hann 75 %: rekonstruksi sempurna saat gain 1)


def stft_param(sr):
    n = 1 << int(round(math.log2(STFT_JENDELA_DTK * sr)))
    return n, n // STFT_HOP_BAGI


def duck_stft(x2, sr, kontrol, aturan):
    """duck per pita di domain STFT. kontrol 0..1 per sampel (selubung kata). Pita VO: -duck_db, bass: -bass_db,
    semua bin: -lebar_db, masing-masing x kontrol. Gain 1 -> keluaran = masukan (istft Hann 75 %)."""
    import numpy as np, scipy.signal as ss
    n_fft, hop = stft_param(sr); n = len(x2)
    out = np.empty_like(x2)
    for c in range(x2.shape[1]):
        f, t, X = ss.stft(x2[:, c].astype(np.float32), fs=sr, window="hann", nperseg=n_fft, noverlap=n_fft - hop)
        k = np.interp(t, np.arange(n) / sr, kontrol).astype(np.float32)
        db_bin = np.full(len(f), aturan["lebar_db"], np.float32)
        db_bin[(f >= aturan["pita_hz"][0]) & (f <= aturan["pita_hz"][1])] += aturan["duck_db"]
        db_bin[(f >= aturan["bass_hz"][0]) & (f <= aturan["bass_hz"][1])] += aturan["bass_db"]
        X *= (10 ** (-db_bin[:, None] * k[None, :] / 20)).astype(np.float32)
        _, y = ss.istft(X, fs=sr, window="hann", nperseg=n_fft, noverlap=n_fft - hop)
        out[:, c] = np.concatenate([y[:n], np.zeros(max(0, n - len(y)))])
    return out


def tahan_jeda(mask, n):
    """jeda (False) lebih pendek dari n sampel yang diapit kata (True) diisi True: duck per frasa, bukan per kata."""
    import numpy as np
    m = np.asarray(mask, bool).copy()
    d = np.diff(m.astype(np.int8))
    mulai = np.flatnonzero(d == -1) + 1  # awal jeda
    akhir = np.flatnonzero(d == 1) + 1   # awal kata berikutnya
    for a0 in mulai:
        k = np.searchsorted(akhir, a0)
        if k < len(akhir) and akhir[k] - a0 < n:
            m[a0:akhir[k]] = True
    return m


def selubung_gain(mask, sr, attack_ms, release_ms):
    """mask 0/1 -> kontrol 0..1 dengan attack/release satu kutub, per blok 1 ms (deterministik)."""
    import numpy as np
    blok = max(1, int(sr / 1000)); nb = (len(mask) + blok - 1) // blok
    mb = np.array([mask[i * blok:(i + 1) * blok].any() for i in range(nb)], float)
    a = math.exp(-1.0 / max(attack_ms, 1e-3)); r = math.exp(-1.0 / max(release_ms, 1e-3))
    g = np.empty(nb); v = 0.0
    for i in range(nb):
        c = a if mb[i] > v else r
        v = c * v + (1 - c) * mb[i]; g[i] = v
    return np.repeat(g, blok)[:len(mask)]


def gain_limiter(total, sr, lim_db):
    """limiter puncak deterministik: satu kurva gain bersama (dipakai sama ke semua stem, jadi stem tetap = mix).
    Puncak dari oversampling 4x, lookahead/hold 2 ms, release 50 ms."""
    import numpy as np, scipy.signal as ss
    from scipy.ndimage import minimum_filter1d
    lim = 10 ** (lim_db / 20)
    y = ss.resample_poly(total, 4, 1, axis=0)
    n = len(total); pk = np.abs(y[:n * 4]).max(1).reshape(n, 4).max(1)
    req = np.minimum(1.0, lim / (pk + 1e-12))
    if req.min() >= 1.0:
        return np.ones(n)
    w = max(1, int(0.002 * sr)); req = minimum_filter1d(req, size=2 * w + 1)
    r = math.exp(-1.0 / (0.05 * sr)); g = np.empty(n); v = 1.0
    for i in range(n):
        q = req[i]
        v = q if q < v else r * v + (1 - r) * q
        g[i] = v
    return g


def true_peak_db(x, sr):
    import numpy as np, scipy.signal as ss
    y = ss.resample_poly(x, 4, 1, axis=0)
    return float(20 * np.log10(np.max(np.abs(y)) + 1e-14))


# ---------------------------------------------------------------- masukan
def aturan_sambung(s):
    """--sambung "fade_out_sama_ms=10,dalam_beda_db=-12" atau berkas JSON: menimpa SAMBUNG_BAWAAN untuk semua pasangan."""
    if not s:
        return {}
    d = json.load(open(s)) if os.path.exists(s) else {}
    if not d:
        for bagian in s.split(","):
            if not bagian.strip():
                continue
            if "=" not in bagian:
                raise Butuh(f"--sambung: '{bagian}' bukan kunci=nilai")
            k, v = (z.strip() for z in bagian.split("=", 1))
            d[k] = None if v.lower() in ("none", "null", "sunyi") else float(v)
    for k in d:
        if k not in SAMBUNG_BAWAAN:
            raise Butuh(f"--sambung: kunci tak dikenal '{k}' (kenal: {', '.join(SAMBUNG_BAWAAN)})")
    return d


def aturan_ducking(s):
    a = dict(ATURAN_BAWAAN)
    if not s:
        return a
    if os.path.exists(s):
        d = json.load(open(s))
    else:
        d = {}
        for bagian in s.split(","):
            if not bagian.strip():
                continue
            if "=" not in bagian:
                raise Butuh(f"--ducking: '{bagian}' bukan kunci=nilai")
            k, v = (z.strip() for z in bagian.split("=", 1))
            d[k] = [float(z) for z in v.split("-")] if k.endswith("_hz") else float(v)
    for k, v in d.items():
        if k not in a:
            raise Butuh(f"--ducking: kunci tak dikenal '{k}' (kenal: {', '.join(a)})")
        a[k] = v
    if a["release_ms"] > 250:
        print(f"catatan: release {a['release_ms']:.0f} ms > 250 ms (E §6.3); jeda pendek akan tertutup duck")
    return a


def target_ref_spec(path):
    """ref-spec proyek -> (lufs, batas true peak) dari butir aspek 'Master loudness' (E18)."""
    d = json.load(open(path))

    def jelajah(o):
        if isinstance(o, dict):
            if "loudness" in str(o.get("aspek", "")).lower() and "target" in o:
                yield o
            for v in o.values():
                yield from jelajah(v)
        elif isinstance(o, list):
            for v in o:
                yield from jelajah(v)
    for b in jelajah(d):
        m = re.search(r"(-?\d+(?:[.,]\d+)?)\s*LUFS", str(b["target"]))
        if m:
            tp = re.search(r"true peak[^-\d]*(-?\d+(?:[.,]\d+)?)", str(b.get("toleransi", "")), re.I)
            return (float(m.group(1).replace(",", ".")), float(tp.group(1).replace(",", ".")) if tp else -1.0,
                    f"{os.path.basename(path)} {b.get('id', '')} '{b['target']}' / '{b.get('toleransi', '')}'")
    raise Butuh(f"--ref-spec {path}: tidak ada butir 'Master loudness' dengan target LUFS")


def validasi(doc, kat_doc, ev=None):
    import jsonschema
    sch = json.load(open(SCHEMA))
    err = [f"schema: {'/'.join(str(p) for p in e.absolute_path) or '(akar)'}: {e.message}"
           for e in sorted(jsonschema.Draft202012Validator(sch).iter_errors(doc), key=lambda e: list(e.absolute_path))]
    if err:
        return err
    kat = kat_doc.get("berkas", {})
    for c in doc["cues"]:
        m = kat.get(c["berkas"])
        if not m:
            err.append(f"cue {c['id']}: berkas '{c['berkas']}' tidak ada di katalog")
        elif not m.get("path") or not os.path.exists(m["path"]):
            err.append(f"cue {c['id']}: berkas '{c['berkas']}' tidak ada di disk ({m.get('path')})")
        elif abs(c["puncak_ms"] - m["puncak_ms"]) > 1e-6:
            err.append(f"cue {c['id']}: puncak_ms {c['puncak_ms']} beda dengan katalog {m['puncak_ms']} (katalog berubah: turunkan ulang)")
    if ev is not None and not err:
        import turunkan_cue as tc
        err += [f"periksa: {x}" for x in tc.periksa(doc, ev, kat_doc, tc.muat_kelas(KELAS_JSON))]
    return err


# ---------------------------------------------------------------- mix
def mix(doc, kat_doc, vo_path, bgm_path, a, ev=None):
    import numpy as np, scipy.signal as ss, pyloudnorm as pyln
    spec = json.load(open(KELAS_JSON)); u6 = spec["ukur"]["g6_ducking"]; u3 = spec["ukur"]["g3_terdengar"]
    sr = a.sr; lap = []
    vo = baca(vo_path, sr, 1)
    bgm = baca(bgm_path, sr, 2)
    cues = sorted(doc["cues"], key=lambda c: (c["t_mulai"], c["id"]))
    akhir = max([len(vo) / sr] + [c["t_mulai"] + c["durasi"] / c.get("pitch", 1.0) for c in cues])
    n = int(math.ceil(akhir * sr))
    if len(bgm) < n:
        lap.append(f"catatan: BGM {len(bgm) / sr:.2f} dtk lebih pendek dari {n / sr:.2f} dtk; sisanya sunyi")
    vo = np.concatenate([vo, np.zeros(max(0, n - len(vo)))])[:n]
    bgm = np.vstack([bgm, np.zeros((max(0, n - len(bgm)), 2))])[:n]
    # --- kata aktif
    kata = None
    if a.kata:
        d = json.load(open(a.kata)); kata = d if isinstance(d, list) else d.get("kata", d.get("words"))
        sumber_kata = f"--kata {a.kata}"
    elif ev and (ev.get("kata") or ev.get("words")):
        kata = ev.get("kata") or ev.get("words"); sumber_kata = "events.json kata"
    if kata is not None:
        aktif = mask_kata(kata, n, sr)
    else:
        aktif = mask_selubung(vo, sr, u6); sumber_kata = "selubung VO (RMS - 12 dB, 20 ms)"
    # --- ducking BGM: pita VO dan bass dipotong saat kata, sisanya utuh; rekonstruksi tepat bila gain 1
    dk = a.aturan
    if dk.get("tahan_jeda_ms", 0) > 0:
        aktif = tahan_jeda(aktif, int(dk["tahan_jeda_ms"] * sr / 1000))
    g = selubung_gain(aktif, sr, dk["attack_ms"], dk["release_ms"])
    bgm_d = duck_stft(bgm, sr, g, dk)
    # --- level BGM relatif VO saat kata (ref)
    m_vo = aktif & (np.abs(vo) > 0) if aktif.any() else np.abs(vo) > 1e-6
    if m_vo.sum() < sr * 0.5:
        raise Butuh("VO aktif < 0,5 dtk: tidak bisa mengatur level BGM relatif VO")
    sel = db_rms(bgm_d.mean(1)[m_vo]) - db_rms(vo[m_vo])
    g_bgm = a.bed_vs_vo - sel
    bgm_d *= 10 ** (g_bgm / 20)
    lap.append(f"BGM: gain {g_bgm:+.1f} dB -> BGM - VO saat kata {a.bed_vs_vo:+.1f} dB ({a.bed_sumber}); kata dari {sumber_kata}; "
               f"duck {dk['duck_db']:.0f} dB pita {dk['pita_hz'][0]:.0f}-{dk['pita_hz'][1]:.0f} Hz, bass {dk['bass_db']:.0f} dB "
               f"{dk['bass_hz'][0]:.0f}-{dk['bass_hz'][1]:.0f} Hz, attack {dk['attack_ms']:.0f}/release {dk['release_ms']:.0f} ms")
    # --- SFX
    lo, hi = u3["pita_hz"]; w = u3["jendela_dtk"]
    vb = bp(vo, lo, hi, sr); mb = bp(bgm_d.mean(1), lo, hi, sr)
    vref = db_rms(vb[m_vo])
    kat = kat_doc["berkas"]; sfx = np.zeros((n, 2)); baris = []; peringatan = []
    gmaks = getattr(a, "gain_maks", GAIN_MAKS_DB)
    hier = spec.get("hierarki", {}); batas = float(getattr(a, "sfx_maks_vs_vo", None) if getattr(a, "sfx_maks_vs_vo", None) is not None
                                                  else hier.get("batas_atas_vs_vo_db", 0.0))
    sb = dict(SAMBUNG_BAWAAN); sb.update(getattr(a, "sambung_global", {}) or {})
    selang = float(hier.get("selang_db", 2.0))
    import katalog_sfx as ks
    item = []
    for ci, c in enumerate(cues):
        mk = kat[c["berkas"]]
        x0 = baca(mk["path"], sr, 1)
        pit = c.get("pitch", 1.0)
        if abs(pit - 1.0) > 1e-9:
            peringatan.append(f"catatan cue {c['id']}: pitch {pit:g} (variasi pitch pilihan editor; bawaan suara asli 1,0)")
            x0 = ss.resample(x0, max(1, int(round(len(x0) / pit))))
        if not all(k in mk for k in ("ekor_ms", "kepala", "ekor")):  # katalog lama: ukur di sini (data sama dengan katalog_sfx)
            em, kep, ek = ks.kepala_ekor(x0, sr, mk.get("onset_ms", 0) / pit)
        else:
            em, kep, ek = mk["ekor_ms"] / pit, mk["kepala"], mk["ekor"]
        dalam = c.get("mulai_dalam_berkas", 0.0)
        x = x0[int(round(dalam * sr)):][:int(round(c["durasi"] * sr))].copy()
        if not len(x):
            raise Tolak(f"cue {c['id']}: berkas kosong setelah mulai_dalam_berkas/durasi")
        fo = min(len(x), int(c.get("fade_out_ms", 10) * sr / 1000))
        if fo > 0:
            x[-fo:] *= np.linspace(1, 0, fo)
        fi = min(len(x), int(c.get("fade_in_ms", 0) * sr / 1000))
        if fi > 0:
            x[:fi] *= np.linspace(0, 1, fi)
        pk_dlm = c["puncak_ms"] / 1000 / pit - dalam  # puncak di dalam potongan
        tp = c["t_mulai"] + pk_dlm
        t_on = c["t_mulai"] + max(0.0, c.get("onset_ms", c["puncak_ms"]) / 1000 / pit - dalam)
        t_ekor = c["t_mulai"] + min(len(x) / sr, max(0.0, em / 1000 - dalam))
        if pk_dlm + w > len(x) / sr + 1e-6:
            peringatan.append(f"PERINGATAN cue {c['id']} ({c['berkas']}): potongan {len(x) / sr:.3f} dtk berakhir sebelum puncak + "
                              f"jendela ukur ({pk_dlm:.3f} + {w:.3f} dtk); turunkan ulang cue (turunkan_cue.py menjamin durasi)")
        it = mk.get("isi_tengah_db")
        if c.get("kelas_sfx") in KELAS_ISI_TENGAH and isinstance(it, (int, float)) and it < ISI_TENGAH_MIN_DB:
            peringatan.append(f"PERINGATAN cue {c['id']} ({c['berkas']}): isi tengah {it:+.1f} dB < {ISI_TENGAH_MIN_DB:+.0f} dB untuk kelas "
                              f"{c['kelas_sfx']} (dominan bass/sub): level diukur pita lebar - 12 dB, G3 di pita VO bisa kurang; "
                              "pilih berkas yang terbaca di 300-2500 Hz")
        i, j = int(max(0, tp - w) * sr), int((tp + w) * sr)
        vl = max(db_rms(vb[i:j]), vref)
        xb = bp(x, lo, hi, sr); k0 = int(round(max(0.0, pk_dlm) * sr)); wk = int(w * sr)
        sl_pita = 10 * np.log10(np.sum(xb[max(0, k0 - wk):k0 + wk] ** 2) / (2 * wk) + 1e-14)
        sl_lebar = 10 * np.log10(np.sum(x[max(0, k0 - wk):k0 + wk] ** 2) / (2 * wk) + 1e-14)
        sl = max(sl_pita, sl_lebar + ISI_TENGAH_MIN_DB)
        item.append({"c": c, "x": x, "i0": int(round(c["t_mulai"] * sr)), "tp": tp, "t_on": t_on, "t_ekor": t_ekor,
                     "kepala": kep, "ekor": ek, "vl": vl, "ml": db_rms(mb[i:j]), "sl": sl, "sl_pita": sl_pita, "sl_lebar": sl_lebar})
    # hierarki: gerak beruntun sekelas berselang-seling level (bukan untuk cue yang membawa gain_db = keputusan editor)
    urut = 0
    for k, it_ in enumerate(item):
        sebelum = item[k - 1] if k else None
        if sebelum and sebelum["c"].get("kelas_event") == it_["c"].get("kelas_event") and \
                it_["t_on"] - sebelum["t_on"] < sb["jarak_beruntun_dtk"]:
            urut += 1
        else:
            urut = 0
        it_["selang_db"] = -selang if urut % 2 else 0.0
    for ci, it_ in enumerate(item):
        c = it_["c"]; vl, ml, sl = it_["vl"], it_["ml"], it_["sl"]
        if "gain_db" in c:
            gain = float(c["gain_db"]); dasar = "gain_db cue (editor)"
            if abs(gain) > gmaks:
                peringatan.append(f"PERINGATAN cue {c['id']}: gain_db cue {gain:+.1f} dB melewati batas +-{gmaks:g} dB (tidak dibatasi: tulisan editor)")
            if sl + gain > vl + batas + 0.05:
                peringatan.append(f"PERINGATAN cue {c['id']}: gain_db editor membuat SFX {sl + gain - vl:+.1f} dB di atas VO "
                                  f"(batas atas bawaan {batas:+.0f} dB); keputusan editor dipakai apa adanya")
        else:
            t_vo = vl + c["level_target_db_vs_vo"] + it_["selang_db"]
            tgt = max(t_vo, ml + u3["sfx_minus_bgm_min_db"] + 4.0)
            dasar = f"VO{c['level_target_db_vs_vo']:+.0f}" + (f" selang{it_['selang_db']:+.0f}" if it_["selang_db"] else "") \
                + (f" peran {c['peran']}" if c.get("peran") else "") if tgt == t_vo else "BGM-2"
            if tgt > vl + batas:
                if tgt > t_vo:
                    peringatan.append(f"PERINGATAN cue {c['id']}: agar terdengar di atas BGM SFX harus {tgt - vl:+.1f} dB vs VO, "
                                      f"di atas batas {batas:+.0f} dB; dibatasi ke VO. BGM terlalu keras di titik ini (keputusan editor)")
                tgt = vl + batas; dasar += f", batas atas VO{batas:+.0f}"
            if it_["sl"] > it_["sl_pita"] + 1e-9:
                dasar += f", pita lebar{ISI_TENGAH_MIN_DB:+.0f} (isi tengah jendela {it_['sl_pita'] - it_['sl_lebar']:+.1f} dB)"
            gain = tgt - sl
            if abs(gain) > gmaks:
                g0 = gain; gain = math.copysign(gmaks, gain); dasar += f", DIBATASI dari {g0:+.1f}"
                peringatan.append(f"PERINGATAN cue {c['id']} ({c['berkas']}): gain hitungan {g0:+.1f} dB dibatasi ke {gain:+.1f} dB "
                                  f"(level pita di jendela puncak {it_['sl_pita']:.1f} dB: potongan hampir sunyi atau berkas salah; cek "
                                  "durasi cue vs puncak_ms dan isi berkas)")
        it_["x"] = it_["x"] * 10 ** (gain / 20); it_["gain"] = gain; it_["dasar"] = dasar
    # sambungan: ekor A yang masih terdengar saat onset B -> ekor A ease-out, kepala B ease-in
    sambungan = []
    for k in range(1, len(item)):
        A = None
        for q in range(k - 1, -1, -1):  # cue sebelumnya yang ekornya masih terdengar saat onset B
            if item[q]["t_on"] < item[k]["t_on"] and item[q]["t_ekor"] > item[k]["t_on"] + 1e-4:
                A = item[q]; break
        if A is None:
            continue
        B = item[k]; cb = B["c"]; ed = dict(cb.get("sambung") or {})
        sama = A["ekor"].get("pita") == B["kepala"].get("pita")
        mati = bool(ed.get("mati", sb["mati"]))
        fo = float(ed.get("fade_out_ms", sb["fade_out_sama_ms"] if sama else sb["fade_out_beda_ms"]))
        dd = ed.get("dalam_db", sb["dalam_sama_db"] if sama else sb["dalam_beda_db"])
        transien = cb.get("kelas_sfx") in KELAS_TRANSIEN
        fi = float(ed.get("fade_in_ms", sb["fade_in_transien_ms"] if transien else sb["fade_in_ms"]))
        if transien and fi > 5.0:
            peringatan.append(f"catatan sambung {cb['id']}: fade-in {fi:g} ms pada kelas {cb.get('kelas_sfx')} (transien bisa tumpul; keputusan editor)")
        if not mati:
            akhir_db = -120.0 if dd is None else float(dd)
            s0 = int(round((B["t_on"] - A["c"]["t_mulai"]) * sr)); n_fo = max(1, int(fo * sr / 1000))
            xa = A["x"]
            if 0 <= s0 < len(xa):
                u = np.linspace(0, 1, min(n_fo, len(xa) - s0))
                g_akhir = 10 ** (akhir_db / 20)
                kurva = g_akhir + (1 - g_akhir) * (1 - u) ** 2  # ease-out: turun cepat di awal, melandai
                xa[s0:s0 + len(u)] *= kurva[:, None] if xa.ndim > 1 else kurva
                xa[s0 + len(u):] *= g_akhir
            on_b = int(round((B["t_on"] - cb["t_mulai"]) * sr)); n_fi = int(fi * sr / 1000)
            if n_fi > 0 and on_b < len(B["x"]):
                u = np.linspace(0, 1, min(n_fi, len(B["x"]) - on_b)) ** 2  # ease-in
                B["x"][on_b:on_b + len(u)] *= u
        rec = {"a": A["c"]["id"], "b": cb["id"], "t": round(B["t_on"], 3), "tumpang_ms": round((A["t_ekor"] - B["t_on"]) * 1000),
               "ekor_a": {"pita": A["ekor"].get("pita"), "pusat_hz": A["ekor"].get("pusat_hz")},
               "kepala_b": {"pita": B["kepala"].get("pita"), "pusat_hz": B["kepala"].get("pusat_hz")}, "pita_sama": sama,
               "fade_out_ms": 0.0 if mati else fo, "dalam_db": None if mati else dd, "fade_in_ms": 0.0 if mati else fi,
               "keputusan": "editor (cue.sambung)" if ed else ("--sambung" if getattr(a, "sambung_global", None) else "bawaan")}
        sambungan.append(rec)
        lap.append(f"sambung {rec['a']} -> {rec['b']} @{rec['t']:.3f}: ekor {rec['ekor_a']['pita']} {rec['ekor_a']['pusat_hz']:.0f} Hz / "
                   f"kepala {rec['kepala_b']['pita']} {rec['kepala_b']['pusat_hz']:.0f} Hz ({'pita sama' if sama else 'pita beda'}), "
                   f"tumpang {rec['tumpang_ms']} ms -> " + ("TANPA fade (editor: mati)" if mati else
                   f"fade-out {fo:g} ms ke {'sunyi' if dd is None else f'{float(dd):+.0f} dB'}, fade-in {fi:g} ms") + f" [{rec['keputusan']}]")
    a._sambungan = sambungan
    for ci, it_ in enumerate(item):
        c = it_["c"]; x = it_["x"]
        pan = float(c["pan"]) if "pan" in c else (-0.4 if ci % 2 == 0 else 0.4)
        th = (pan + 1) * math.pi / 4  # pan hukum daya tetap
        kiri, kanan = math.cos(th) * math.sqrt(2), math.sin(th) * math.sqrt(2)
        i0 = it_["i0"]; x = x[:max(0, n - i0)]
        sfx[i0:i0 + len(x), 0] += x * kiri; sfx[i0:i0 + len(x), 1] += x * kanan
        baris.append(f"  {c['id']:18s} {c['berkas']:22s} t_mulai {c['t_mulai']:8.3f} puncak {it_['tp']:8.3f} gain {it_['gain']:+6.1f} dB ({it_['dasar']}) pan {pan:+.2f}")
    vo2 = np.stack([vo, vo], 1)
    total = vo2 + bgm_d + sfx
    # --- loudness relatif ref
    met = pyln.Meter(sr)
    gk = a.lufs - float(met.integrated_loudness(total)); gl = np.ones(n)
    for _ in range(3):  # gain loudness lalu limiter bersama; ulangi karena limiter menurunkan loudness sedikit
        gl = gain_limiter(total * 10 ** (gk / 20), sr, a.tp_maks - 0.3)
        lx = float(met.integrated_loudness(total * (10 ** (gk / 20) * gl)[:, None]))
        if abs(lx - a.lufs) < 0.05:
            break
        gk += a.lufs - lx
    s = (10 ** (gk / 20) * gl)[:, None]
    out = {"vo": vo2 * s, "music": bgm_d * s, "sfx": sfx * s}
    mixx = out["vo"] + out["music"] + out["sfx"]
    l1 = float(met.integrated_loudness(mixx)); tp1 = true_peak_db(mixx, sr)
    gr = -20 * np.log10(gl.min())
    lap.append(f"loudness: {l1:.1f} LUFS (target {a.lufs:.1f}, {a.lufs_sumber}); true peak {tp1:+.1f} dBTP (maks {a.tp_maks:+.1f}); "
               f"limiter bersama: reduksi maks {gr:.1f} dB, aktif {100 * np.mean(gl < 0.999):.1f} % sampel")
    lap.extend(peringatan)
    if gr > 6:
        lap.append("catatan: limiter menekan > 6 dB: puncak SFX/VO terlalu tajam untuk target loudness ini; turunkan level kelas hit "
                   "atau ubah target --lufs (keputusan editor)")
    return mixx, out, lap, baris


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cues")
    ap.add_argument("--vo", required=True); ap.add_argument("--bgm", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--stem-dir")
    ap.add_argument("--katalog", help="bawaan: cues.json sumber.katalog")
    ap.add_argument("--events", help="events.json: cek turunkan_cue.periksa + sumber kata")
    ap.add_argument("--kata"); ap.add_argument("--ducking")
    ap.add_argument("--ref-angka", help="JSON berisi nonvokal_vokal_db (G9 ref)")
    ap.add_argument("--ref-spec", help="ref-spec proyek: target LUFS dan true peak (E18)")
    ap.add_argument("--lufs", type=float); ap.add_argument("--tp-maks", type=float)
    ap.add_argument("--bed-vs-vo", type=float)
    ap.add_argument("--sr", type=int, help="bawaan: sample rate --vo")
    ap.add_argument("--gain-maks", type=float, default=GAIN_MAKS_DB, help=f"batas |gain| hitungan per cue, dB (bawaan {GAIN_MAKS_DB:g})")
    ap.add_argument("--sambung", help="keputusan sambungan global, kunci=nilai atau JSON (kunci: " + ", ".join(SAMBUNG_BAWAAN) + ")")
    ap.add_argument("--log-sambung", help="tulis catatan sambungan per pasangan (JSON) untuk scripts/gerbang/sambung_sfx.py")
    ap.add_argument("--sfx-maks-vs-vo", type=float, help="batas atas level SFX vs VO, dB (bawaan spec hierarki.batas_atas_vs_vo_db = 0)")
    a = ap.parse_args(argv)
    try:
        butuh_alat()
        a.aturan = aturan_ducking(a.ducking)
        a.sambung_global = aturan_sambung(a.sambung)
        if a.bed_vs_vo is not None:
            a.bed_sumber = "--bed-vs-vo"
        elif a.ref_angka:
            d = json.load(open(a.ref_angka)); d = d.get("audio", d)
            if "nonvokal_vokal_db" not in d:
                raise Butuh(f"--ref-angka {a.ref_angka} tanpa nonvokal_vokal_db")
            a.bed_vs_vo = float(d["nonvokal_vokal_db"]); a.bed_sumber = f"ref nonvokal_vokal_db ({os.path.basename(a.ref_angka)})"
        else:
            raise Butuh("BERI --ref-angka (nonvokal_vokal_db referensi) atau --bed-vs-vo")
        if a.ref_spec:
            lufs, tp, asal = target_ref_spec(a.ref_spec)
        elif a.lufs is None:
            raise Butuh("BERI --ref-spec (target loudness referensi, butir E18) atau --lufs")
        else:
            lufs, tp, asal = a.lufs, -1.0, "--lufs"
        if a.lufs is not None:
            asal = f"--lufs menimpa {asal}" if a.ref_spec else asal
            lufs = a.lufs
        a.lufs, a.lufs_sumber = lufs, asal
        a.tp_maks = a.tp_maks if a.tp_maks is not None else tp
        for p in (a.cues, a.vo, a.bgm):
            if not os.path.exists(p):
                raise Butuh(f"tidak ada: {p}")
        if a.sr is None:
            a.sr = sr_media(a.vo)
        doc = json.load(open(a.cues))
        kp = a.katalog or (doc.get("sumber") or {}).get("katalog")
        if not kp or not os.path.exists(kp):
            raise Tolak(f"katalog SFX tidak ditemukan ({kp}); beri --katalog")
        kat_doc = json.load(open(kp))
        ev = json.load(open(a.events)) if a.events else None
        err = validasi(doc, kat_doc, ev)
        if err:
            for x in err:
                print("TOLAK:", x)
            raise Tolak(f"{len(err)} masalah di {a.cues}; {a.out} TIDAK ditulis")
        m, st, lap, baris = mix(doc, kat_doc, a.vo, a.bgm, a, ev)
    except Butuh as ex:
        print(str(ex)); return 2
    except Tolak as ex:
        print("TOLAK:", ex); return 1
    tulis(a.out, m, a.sr)
    if a.stem_dir:
        for k, v in st.items():
            tulis(os.path.join(a.stem_dir, f"stem_{k}.wav"), v, a.sr)
    print(f"{len(baris)} cue dari {a.cues} -> {a.out} ({a.sr} Hz)" + (f"; stem di {a.stem_dir}/stem_{{vo,music,sfx}}.wav" if a.stem_dir else ""))
    for x in lap:
        print(x)
    for x in baris:
        print(x)
    if a.log_sambung:
        json.dump({"sumber": {"cues": a.cues, "mixer": "mix_cues.py"}, "bawaan": SAMBUNG_BAWAAN,
                   "global": a.sambung_global, "pasangan": getattr(a, "_sambungan", [])},
                  open(a.log_sambung, "w"), indent=1, ensure_ascii=False)
        print(f"log sambungan: {len(getattr(a, '_sambungan', []))} pasangan -> {a.log_sambung}")
    print(f"aturan ducking: {json.dumps(a.aturan)}; asal: {ATURAN_SUMBER}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
