#!/usr/bin/env python3
"""katalog_sfx.py: ukur sekali tiap berkas SFX lalu tulis sfx_katalog.json (spec/schema/sfx_katalog.schema.json).

Yang diukur per berkas (metode audit E, audit-e/analisa2.py):
  puncak_ms    puncak selubung RMS (hop 5 ms, jendela 10 ms) dari awal berkas
  onset_ms     titik pertama selubung >= puncak - 12 dB
  durasi       detik
  lufs_s       loudness terintegrasi ITU-R BS.1770 (pyloudnorm; berkas < 0,4 dtk diukur dengan blok = durasi)
  isi_tengah_db  energi pita 300-2500 Hz relatif pita lebar (pita yang di-carve di R13, E §3.3)
  ekor_ms      akhir ekor yang terdengar: titik terakhir selubung >= puncak - 40 dB (dari awal berkas)
  kepala, ekor pusat spektrum (Hz) + energi pita rendah < 400 / tengah 400-3000 / tinggi > 3000 Hz (dB relatif total) dan
               pita dominan, untuk KEPALA (onset .. onset + 60 ms) dan EKOR (100 ms terakhir sebelum ekor_ms).
               Dipakai mix_cues.py untuk memilih bentuk sambungan dua SFX yang bertumpuk (ekor tinggi vs kepala tinggi =
               pita sama = tabrakan bila tidak di-fade). Ini data indera, bukan aturan: editor yang memutuskan sambungan
               (references/audio-editor.md "Memahami bunyi").
Kenapa: cue harus ditempatkan dengan t_mulai = t_puncak - puncak_ms. Tanpa angka ini whoosh jatuh 0,2-1,0 dtk
terlambat (R13: median +168 ms, E §3.2).

Pemakaian:
  python katalog_sfx.py --keluar sfx_katalog.json DIR_ATAU_BERKAS:kelas[:varian_grup] [...]
  kelas salah satu dari spec/sfx-kelas.json "sfx_kelas" (hit, klik, whoosh, whoosh_pendek, thump, riser, swell, tick, gores, pluck, pop).
  varian_grup bawaan = nama folder. Berkas audio: .wav .flac .mp3 .ogg .m4a .aif .aiff (dibaca lewat ffmpeg).
  --sr 48000 (sample rate ukur; bukan sample rate mixer)
Keluar 0 bila semua berkas terukur; 1 bila ada berkas gagal/kosong/kelas tak dikenal; 2 bila alat belum terpasang.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys

AKAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
KELAS_JSON = os.path.join(AKAR, "spec", "sfx-kelas.json")
ISI_TENGAH_MIN_DB = -12.0  # sama dengan mix_cues.ISI_TENGAH_MIN_DB
PITA_HZ = {"rendah": (20.0, 400.0), "tengah": (400.0, 3000.0), "tinggi": (3000.0, 20000.0)}
KEPALA_DTK, EKOR_DTK, EKOR_TURUN_DB = 0.060, 0.100, 40.0
KELAS_ISI_TENGAH = ("hit", "whoosh", "whoosh_pendek")
EKST = (".wav", ".flac", ".mp3", ".ogg", ".m4a", ".aif", ".aiff")


def butuh():
    hilang = []
    try:
        import numpy, scipy.signal  # noqa: F401
    except ImportError:
        hilang.append("numpy scipy")
    try:
        import pyloudnorm  # noqa: F401
    except ImportError:
        hilang.append("pyloudnorm")
    if not shutil.which("ffmpeg"):
        hilang.append("ffmpeg")
    if hilang:
        print(f"PASANG DULU: pip install {' '.join(h for h in hilang if h != 'ffmpeg')}"
              + ("; apt/brew install ffmpeg" if "ffmpeg" in hilang else ""))
        sys.exit(2)


def baca_audio(path, sr):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode(errors="replace")[-300:])
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


def env_db(x, sr, hop=0.005, win=0.010):
    import numpy as np
    h, w = max(1, int(hop * sr)), max(1, int(win * sr))
    return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")[::h] + 1e-14))


def spektrum(seg, sr):
    """pusat spektrum + energi per pita (dB relatif total) + pita dominan dari satu potongan mono."""
    import numpy as np
    if len(seg) < 16 or np.max(np.abs(seg)) < 1e-7:
        return {"pusat_hz": 0.0, "pita": "sunyi", "pita_db": {k: -120.0 for k in PITA_HZ}}
    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / sr)
    tot = float(X.sum()) + 1e-20
    pdb = {k: round(float(10 * np.log10(X[(f >= a) & (f < b)].sum() / tot + 1e-12)), 1) for k, (a, b) in PITA_HZ.items()}
    return {"pusat_hz": round(float((f * X).sum() / tot), 1), "pita": max(pdb, key=pdb.get), "pita_db": pdb}


def kepala_ekor(x, sr, onset_ms=None):
    """-> (ekor_ms, kepala, ekor). Dipakai katalog dan mix_cues (katalog lama tanpa kolom ini)."""
    import numpy as np
    e = env_db(x, sr); pk = int(np.argmax(e))
    on = int(np.argmax(e >= e[pk] - 12.0)) if onset_ms is None else int(onset_ms / 5)
    di_atas = np.nonzero(e[pk:] >= e[pk] - EKOR_TURUN_DB)[0]
    ujung = min(len(x), int(round(((pk + int(di_atas[-1]) if len(di_atas) else pk) + 1) * 0.005 * sr)))
    i0 = int(on * 0.005 * sr)
    kep = spektrum(x[i0:i0 + int(KEPALA_DTK * sr)], sr)
    ek = spektrum(x[max(0, ujung - int(EKOR_DTK * sr)):ujung], sr)
    return int(round(ujung / sr * 1000)), kep, ek


def ukur(x, sr):
    """-> dict ukuran satu sinyal mono (dipakai juga oleh tes)."""
    import numpy as np, scipy.signal as ss, pyloudnorm as pyln
    if len(x) == 0 or np.max(np.abs(x)) < 1e-6:
        raise ValueError("berkas sunyi/kosong")
    e = env_db(x, sr)
    pk = int(np.argmax(e))
    on = int(np.argmax(e >= e[pk] - 12.0))
    dur = len(x) / sr
    blok = min(0.4, dur * 0.999)
    try:
        lufs = float(pyln.Meter(sr, block_size=blok).integrated_loudness(x))
    except Exception:
        lufs = float("nan")
    if not np.isfinite(lufs):
        lufs = float(10 * np.log10(np.mean(x ** 2) + 1e-14) - 0.691)
    bp = ss.butter(4, [300, 2500], "band", fs=sr, output="sos")
    tengah = float(10 * np.log10((np.mean(ss.sosfilt(bp, x) ** 2) + 1e-14) / (np.mean(x ** 2) + 1e-14)))
    ekor_ms, kep, ek = kepala_ekor(x, sr, on * 5)
    return {"puncak_ms": pk * 5, "onset_ms": on * 5, "durasi": round(dur, 4),
            "lufs_s": round(lufs, 1), "isi_tengah_db": round(tengah, 1), "ekor_ms": ekor_ms, "kepala": kep, "ekor": ek}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sumber", nargs="+", help="DIR_ATAU_BERKAS:kelas[:varian_grup]")
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--sr", type=int, default=48000)
    ap.add_argument("--kelas-json", default=KELAS_JSON)
    a = ap.parse_args(argv)
    butuh()
    kelas_sah = set(json.load(open(a.kelas_json))["sfx_kelas"])
    kat = {"versi": 1, "sr_ukur": a.sr,
           "metode": "selubung RMS hop 5 ms/win 10 ms; onset = puncak-12 dB; LUFS BS.1770; isi_tengah = 300-2500 Hz vs pita lebar; "
                     "ekor = puncak-40 dB; kepala 60 ms dari onset / ekor 100 ms terakhir: pusat spektrum + pita <400/400-3000/>3000 Hz",
           "berkas": {}}
    gagal = 0
    for s in a.sumber:
        bag = s.rsplit(":", 2) if s.count(":") >= 2 else s.rsplit(":", 1)
        if len(bag) < 2:
            print(f"GAGAL {s}: format DIR:kelas[:varian_grup]"); gagal += 1; continue
        p, kls = bag[0], bag[1]
        grup = bag[2] if len(bag) == 3 else None
        if kls not in kelas_sah:
            print(f"GAGAL {s}: kelas '{kls}' tidak ada di sfx_kelas ({', '.join(sorted(kelas_sah))})"); gagal += 1; continue
        daftar = ([os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(EKST)]
                  if os.path.isdir(p) else [p])
        if not daftar:
            print(f"GAGAL {p}: tidak ada berkas audio"); gagal += 1; continue
        for f in daftar:
            nama = os.path.basename(f)
            try:
                m = ukur(baca_audio(f, a.sr), a.sr)
            except Exception as ex:
                print(f"GAGAL {f}: {ex}"); gagal += 1; continue
            if nama in kat["berkas"]:
                print(f"GAGAL {f}: nama berkas ganda dengan {kat['berkas'][nama]['path']}"); gagal += 1; continue
            g = grup or os.path.basename(os.path.dirname(os.path.abspath(f)))
            kat["berkas"][nama] = {"path": os.path.abspath(f), "md5": md5(f), "kelas": kls, "varian_grup": g, **m}
            print(f"{nama:48s} {kls:13s} puncak {m['puncak_ms']:5d} ms  onset {m['onset_ms']:5d} ms  "
                  f"durasi {m['durasi']:.3f}  {m['lufs_s']:6.1f} LUFS  tengah {m['isi_tengah_db']:+.1f} dB  "
                  f"ekor {m['ekor_ms']} ms  kepala {m['kepala']['pita']} {m['kepala']['pusat_hz']:.0f} Hz / ekor {m['ekor']['pita']} "
                  f"{m['ekor']['pusat_hz']:.0f} Hz")
            if kls in KELAS_ISI_TENGAH and m["isi_tengah_db"] < ISI_TENGAH_MIN_DB:
                print(f"  PERINGATAN {nama}: isi tengah {m['isi_tengah_db']:+.1f} dB < {ISI_TENGAH_MIN_DB:+.0f} dB untuk kelas {kls} "
                      "(dominan bass/sub): tidak terbaca di pita VO 300-2500 Hz; mix_cues.py tidak mendongkraknya lebih dari berkas "
                      "ber-isi-tengah -12 dB, jadi G3 bisa kurang. Pilih berkas lain untuk kelas ini (thump untuk bunyi bass)")
            if kls not in ("riser", "swell") and m["puncak_ms"] > 1000:
                print(f"  PERINGATAN {nama}: puncak {m['puncak_ms']} ms > 1 dtk untuk kelas {kls}; potong berkas ke bagian yang "
                      "benar-benar diputar (scripts/audio/sfx_potong.py) lalu ukur ulang, karena katalog harus mengukur berkas yang dimainkan mixer")
    with open(a.keluar, "w") as fo:
        json.dump(kat, fo, indent=1, ensure_ascii=False)
    print(f"{len(kat['berkas'])} berkas -> {a.keluar}; gagal {gagal}")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.exit(main())
