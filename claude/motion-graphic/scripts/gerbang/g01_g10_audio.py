#!/usr/bin/env python3
"""g01_g10_audio.py: meteran audio G1-G10 untuk editor (seperti loudness meter). Membaca MP4 final (+ stem WAV + events.json).

Dipakai editor saat bekerja: setiap angka dicetak bersama targetnya dan saran keputusan. Meteran jujur:
keluar 1 bila ada angka di luar target, 0 hanya bila semua dalam target, 2 bila alat/masukan belum ada.
Bukan pemblokir serah (pemblokir satu-satunya: serah_gate, paket I2).

  G1 cakupan event      tiap event wajib berbunyi punya bunyi SFX; event terlihat di render (selisih frame ±1 f)
  G2 offset puncak      puncak (atau onset) SFX vs frame/v_max event, per kelas
  G3 terdengar          SFX di atas VO/BGM di pita 300-2500 Hz di puncaknya (selisih >= -15 dB vs VO, >= -6 dB vs BGM)
  G4 menonjol           kekuatan onset non-vokal di cut keras vs titik acak (p70)
  G5 yatim/spam         bunyi SFX tanpa event; lapis berlebih; kepadatan per segmen (informasi, bukan batas)
  G6 ducking            fraksi duck vs fraksi kata aktif; musik pulih di jeda >= 300 ms
  G7 sub & badan        20-60 / 60-150 Hz relatif total, di jeda vs saat kata, terhadap angka referensi
  G8 lebar stereo       side-mid mix dan non-vokal
  G9 imbang bed:VO      non-vokal - VO saat bicara vs referensi
  G10 busur BGM         bentuk kontur energi BGM vs referensi (korelasi kontur dilengkungkan ke engsel, porsi gerak makro,
                        rentang makro, build ke engsel); ambang = nilai terendah ref utama + ref segenre (paket I8)
Angka target dan sumbernya: spec/sfx-kelas.json blok "ukur" (E-sound-transisi §6.3/§6.4); G10: blok "bgm_busur" di --ref-angka.

Pemakaian:
  python g01_g10_audio.py semua --video final.mp4 --events events.json --stems-dir audio/mix --ref-angka ref.json
  python g01_g10_audio.py g3 --video final.mp4 --events events.json --stem-vo vo.wav --stem-musik m.wav --stem-sfx s.wav
  --stems-dir: berisi stem_vo.wav, stem_music.wav, stem_sfx.wav (stem mixer) ATAU vocals/drums/bass/other.wav (demucs).
  --ref-angka: JSON {"sub_db", "badan_db", "nonvokal_vokal_db", "bgm_busur"} atau ref-spec yang memuat blok "audio" dengan kunci sama.
  Blok bgm_busur dibuat sekali per referensi:
    python g01_g10_audio.py g10-ref --ref-bgm REF_UTAMA --ref-engsel 17.6 --ref-segenre REF2 REF3 --ref-angka ref.json --keluar ref.json
    REF = folder demucs (drums/bass/other.wav), folder stem mixer (stem_music.wav), WAV BGM, atau MP4 (dipisah dengan demucs;
    demucs tidak ada/gagal = PASANG DULU, exit 2; REPET-SIM presisi rendah hanya dengan --izinkan-repet, angkanya ditandai).
  Parameter G10 (bar, makro, novelty) dibaca dari spec/sfx-kelas.json ukur.g10_busur (satu sumber); blok bgm_busur menyimpan
  parameter saat dibuat, dan meteran menolak (exit 2) blok yang parameternya beda dari spec.
  Stem parsial (mis. --stem-vo saja untuk G7): korelasi stem<->MP4 hanya dicetak (tidak bisa diverifikasi tanpa stem lengkap);
  meteran yang butuh stem lain meminta stem itu.
  --json <path>: tulis semua angka + render_md5 (md5 MP4 yang diukur; serah_gate mengikat laporan ke render lewat kunci ini).
"""
import argparse, hashlib, json, math, os, shutil, subprocess, sys
from collections import Counter

AKAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(AKAR, "scripts", "audio"))
KELAS_JSON = os.path.join(AKAR, "spec", "sfx-kelas.json")


class Butuh(Exception):
    """alat atau masukan belum ada -> keluar 2."""


def impor():
    try:
        import numpy, scipy.signal, soundfile  # noqa: F401
    except ImportError as ex:
        raise Butuh(f"PASANG DULU: pip install numpy scipy soundfile ({ex})")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise Butuh("PASANG DULU: ffmpeg + ffprobe (apt install ffmpeg / brew install ffmpeg)")


def md5_berkas(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def mmss(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


# ---------------------------------------------------------------- media
def probe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,avg_frame_rate,sample_rate,channels",
                        "-show_entries", "format=duration", "-of", "json", video], capture_output=True, text=True)
    if r.returncode:
        raise Butuh(f"ffprobe gagal membaca {video}: {r.stderr[-200:]}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if not v or not a:
        raise Butuh(f"{video}: butuh stream video dan audio")
    n, dn = (v.get("avg_frame_rate") or v["r_frame_rate"]).split("/")
    fps = float(n) / float(dn) if float(dn) else float(v["r_frame_rate"].split("/")[0])
    return {"fps": fps, "sr": int(a["sample_rate"]), "kanal": int(a.get("channels", 2)), "durasi": float(d["format"]["duration"])}


def baca_audio_video(video, sr):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    if r.returncode:
        raise Butuh(f"ffmpeg gagal: {r.stderr.decode(errors='replace')[-200:]}")
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)


def baca_wav(path, sr):
    import numpy as np, soundfile as sf, scipy.signal as ss
    x, s = sf.read(path, always_2d=True, dtype="float64")
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    x = x[:, :2]
    if s != sr:
        g = math.gcd(int(s), int(sr))
        x = ss.resample_poly(x, sr // g, s // g, axis=0)
    return x


def frame_beda(video, lebar=64, tinggi=36, grid=4):
    """max beda-rata sel (grid x grid) antar frame berurutan, skala abu 0-255; indeks f = beda(f, f-1)."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf", f"scale={lebar}:{tinggi},format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    if r.returncode:
        raise Butuh(f"ffmpeg video gagal: {r.stderr.decode(errors='replace')[-200:]}")
    fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, tinggi, lebar).astype(np.float32)
    d = np.abs(np.diff(fr, axis=0))
    ch, cw = tinggi // grid, lebar // grid
    sel = d[:, :ch * grid, :cw * grid].reshape(len(d), grid, ch, grid, cw).mean(axis=(2, 4)).reshape(len(d), -1)
    return np.concatenate([[0.0], sel.max(1)])


# ---------------------------------------------------------------- sinyal
def db(x):
    import numpy as np
    return float(10 * np.log10(np.mean(np.square(x)) + 1e-14)) if len(x) else -140.0


def env_db(x, sr, hop=0.005, win=0.010):
    import numpy as np
    h, w = max(1, int(hop * sr)), max(1, int(win * sr))
    return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(w) / w, "same")[::h] + 1e-14))


def level_pita_stft(x2, sr, lo, hi, hop, win):
    """level (dB) di pita [lo, hi] Hz per hop dtk, dirata-rata win dtk: daya bin STFT dalam pita, rata-rata kanal L/R.
    Pita = bin STFT dengan parameter yang sama dengan duck mixer (mix_cues.stft_param), jadi pita ukur = pita duck."""
    import numpy as np, scipy.signal as ss
    from mix_cues import stft_param
    n_fft, h = stft_param(sr); n = len(x2); p = None
    for c in range(x2.shape[1]):
        f, t, X = ss.stft(x2[:, c].astype(np.float32), fs=sr, window="hann", nperseg=n_fft, noverlap=n_fft - h)
        q = (np.abs(X[(f >= lo) & (f <= hi)]) ** 2).sum(0)
        p = q if p is None else p + q
    w_ = ss.get_window("hann", n_fft)
    p = p / x2.shape[1] * 2 * w_.sum() ** 2 / (n_fft * (w_ ** 2).sum())  # Parseval: daya bin satu sisi -> rata-rata kuadrat (dBFS)
    tg = np.arange(0, n / sr, hop)
    pg = np.interp(tg, t, p)
    w = max(1, int(round(win / hop)))
    return 10 * np.log10(np.convolve(pg, np.ones(w) / w, "same") + 1e-14)


def bandpass(x, lo, hi, sr, orde=4):
    import scipy.signal as ss
    return ss.sosfilt(ss.butter(orde, [lo, hi], "band", fs=sr, output="sos"), x, axis=0)


def side_mid(x):
    m, s = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2
    return db(s) - db(m)


# ---------------------------------------------------------------- konteks
class Konteks:
    def __init__(self, a):
        impor()
        import numpy as np
        from turunkan_cue import muat_kelas
        self.a = a
        self.spec = muat_kelas(a.kelas)
        self.u = self.spec["ukur"]
        pakai_param_g10(a.kelas)
        if not a.video or not os.path.exists(a.video):
            raise Butuh(f"BERI --video <final.mp4> (tidak ada: {a.video})")
        self.p = probe(a.video)
        self.fps, self.sr = self.p["fps"], self.p["sr"]
        self.mix2 = baca_audio_video(a.video, self.sr)
        self.mix = self.mix2.mean(1)
        self.ev = json.load(open(a.events)) if a.events else None
        if self.ev and abs(self.ev.get("fps", self.fps) - self.fps) > 0.01:
            raise Butuh(f"fps events.json {self.ev['fps']} != fps render {self.fps:.3f} (ffprobe). Ekspor ulang events.")
        self.stem = {}; self.mode_stem = None
        self._muat_stem()
        self._frame = None
        self.peringatan = []

    def _muat_stem(self):
        import numpy as np
        a = self.a; p = {}
        if a.stems_dir:
            d = a.stems_dir
            if all(os.path.exists(os.path.join(d, f"stem_{k}.wav")) for k in ("vo", "music", "sfx")):
                p = {"vo": f"{d}/stem_vo.wav", "musik": f"{d}/stem_music.wav", "sfx": f"{d}/stem_sfx.wav"}
                self.mode_stem = "mixer"
            elif all(os.path.exists(os.path.join(d, f"{k}.wav")) for k in ("vocals", "drums", "bass", "other")):
                p = {"vo": f"{d}/vocals.wav", "_nv": [f"{d}/{k}.wav" for k in ("drums", "bass", "other")]}
                self.mode_stem = "demucs"
            else:
                raise Butuh(f"BERI stem: {d} tidak berisi stem_{{vo,music,sfx}}.wav atau demucs {{vocals,drums,bass,other}}.wav")
        for k, v in (("vo", a.stem_vo), ("musik", a.stem_musik), ("sfx", a.stem_sfx)):
            if v:
                p[k] = v; self.mode_stem = self.mode_stem or "mixer"
        n = len(self.mix)
        for k, v in p.items():
            if k == "_nv":
                x = sum(baca_wav(f, self.sr) for f in v)
            else:
                x = baca_wav(v, self.sr)
            x = x[:n]
            if len(x) < n:
                x = np.vstack([x, np.zeros((n - len(x), 2))])
            self.stem[k] = x
        if "_nv" in self.stem:
            self.stem["nonvokal"] = self.stem.pop("_nv")
        elif "musik" in self.stem and "sfx" in self.stem:
            self.stem["nonvokal"] = self.stem["musik"] + self.stem["sfx"]
        # stem lengkap = jumlahnya harus sama dengan audio MP4 (korelasi diverifikasi). Stem parsial (mis. --stem-vo saja untuk G7)
        # tidak bisa diverifikasi dengan korelasi ke mix penuh; korelasinya hanya dicetak, skala stem dibiarkan (meteran yang
        # menerima stem parsial hanya memakai angka relatif di dalam stem: selubung kata VO, pemulihan musik).
        self.stem_lengkap = self.mode_stem == "demucs" or {"vo", "musik", "sfx"} <= set(self.stem)
        if self.stem:
            jumlah = sum(v for k, v in self.stem.items() if k in ("vo", "musik", "sfx", "nonvokal") and not
                         (k == "nonvokal" and self.mode_stem == "mixer"))
            sm = jumlah.mean(1)
            g = math.sqrt(np.mean(self.mix ** 2) / (np.mean(sm ** 2) + 1e-14)) if self.stem_lengkap else 1.0
            for k in self.stem:
                self.stem[k] = self.stem[k] * g
            k = len(self.mix)
            self.korelasi = float(np.corrcoef(sm[:k] * g, self.mix[:k])[0, 1])
            self.gain_stem_db = 20 * math.log10(g + 1e-14)

    def wajib(self, e):
        """event wajib berbunyi: flag events.json ATAU aturan spec (kelas x segmen). Meteran tidak mempercayai
        wajib_bunyi=false untuk kelas yang wajib menurut spec (KEPUTUSAN #1b): event itu tetap dihitung."""
        from turunkan_cue import wajib_menurut_spec
        _, pf = self.prof(e)
        return bool(e.get("wajib_bunyi")) or wajib_menurut_spec(pf, self.segmen(e["t"]), e)

    def wajib_palsu(self):
        """event yang wajib menurut spec tetapi ditandai wajib_bunyi=false di events.json."""
        from turunkan_cue import wajib_menurut_spec
        return [e for e in self.ev["events"]
                if not e.get("wajib_bunyi") and wajib_menurut_spec(self.prof(e)[1], self.segmen(e["t"]), e)]

    def perlu(self, *k):
        for x in k:
            if x == "events" and not self.ev:
                raise Butuh("BERI --events <events.json> (ekspor resmi: adaptor/<engine>/events_export.*)")
            if x in ("vo", "musik", "sfx", "nonvokal") and x not in self.stem:
                if x == "sfx" and "nonvokal" in self.stem:
                    continue
                raise Butuh(f"BERI stem '{x}' (--stems-dir atau --stem-{x}); mode stem sekarang: {self.mode_stem}")

    def sfx(self):
        if "sfx" in self.stem:
            return self.stem["sfx"].mean(1)
        self.peringatan.append("SFX diukur dari demucs no_vocals (musik ikut terhitung; presisi rendah, E §6.4 G1)")
        return self.stem["nonvokal"].mean(1)

    def frames(self):
        if self._frame is None:
            self._frame = frame_beda(self.a.video)
        return self._frame

    # --- bunyi SFX: puncak berprominensi >= 6 dB, onset = puncak - 12 dB
    def bunyi(self):
        if hasattr(self, "_bunyi"):
            return self._bunyi
        import numpy as np, scipy.signal as ss
        dt = self.u["deteksi"]; hop = dt["selubung_hop_dtk"]
        e = env_db(self.sfx(), self.sr, hop, dt["selubung_win_dtk"])
        pk, pr = ss.find_peaks(e, prominence=dt["prominensi_db"], height=dt["lantai_dbfs"],
                               distance=max(1, int(dt["jarak_min_dtk"] / hop)))
        out = []
        for i, lb in zip(pk, pr["left_bases"]):
            seg = e[lb:i + 1]
            on = lb + int(np.argmax(seg >= e[i] - dt["onset_turun_db"]))
            out.append({"puncak": i * hop, "onset": on * hop, "db": float(e[i])})
        self._bunyi = out; self._env_sfx = e
        return out

    def segmen(self, t):
        from turunkan_cue import segmen_di
        return segmen_di(t, sorted(self.ev["segmen"], key=lambda s: s["t0"]))

    def prof(self, e):
        from turunkan_cue import kanonik
        kk = kanonik(self.spec, e["kelas"])
        if not kk:
            raise Butuh(f"event {e['id']}: kelas {e['kelas']} tidak ada di sfx-kelas.json")
        return kk, self.spec["kelas_event"][kk]

    def basis(self, e, prof):
        f = e.get("v_max_frame", e["frame"]) if prof.get("titik") == "v_max" else e["frame"]
        return f / self.fps

    def jendela_offset(self, prof):
        if "offset_f" in prof:
            return prof["offset_f"][0] / self.fps, prof["offset_f"][1] / self.fps
        if "offset_ms" in prof:
            return prof["offset_ms"][0] / 1000, prof["offset_ms"][1] / 1000
        return 0.0, 0.0

    # --- pencocokan satu-satu event <-> bunyi
    def cocok(self):
        if hasattr(self, "_cocok"):
            return self._cocok
        b = self.bunyi(); lo_w, hi_w = self.u["deteksi"]["jendela_puncak_dtk"]
        pasang = []
        evs = [e for e in self.ev["events"] if self.wajib(e) or e.get("bunyi")]
        for ei, e in enumerate(evs):
            kk, pf = self.prof(e)
            bs = self.basis(e, pf); lo, hi = self.jendela_offset(pf); ideal = bs + (lo + hi) / 2
            for bi, s in enumerate(b):
                if bs + lo_w <= s["puncak"] <= bs + hi_w:
                    ukur = s["puncak"] if pf.get("acuan") == "puncak" else s["onset"]
                    pasang.append((abs(ukur - ideal), ei, bi))
        pasang.sort()
        ev_b, b_ev = {}, {}
        for _, ei, bi in pasang:
            if ei in ev_b or bi in b_ev:
                continue
            ev_b[ei] = bi; b_ev[bi] = ei
        # bagian izin (riser zoom-through): satu bunyi tambahan sebelum potong
        tambahan = {}
        for ei, e in enumerate(evs):
            kk, pf = self.prof(e)
            if pf.get("bagian_izin") and ei in ev_b:
                bs = self.basis(e, pf)
                for bi, s in enumerate(b):
                    if bi not in b_ev and bs - 2.0 <= s["puncak"] <= bs + 0.05:
                        b_ev[bi] = ei; tambahan[ei] = bi; break
        self._cocok = (evs, ev_b, b_ev)
        return self._cocok


# ---------------------------------------------------------------- hasil
class Hasil:
    def __init__(self, kode, nama):
        self.kode, self.nama = kode, nama
        self.ok = True; self.berlaku = True; self.angka = []; self.saran = []; self.data = {}

    def baris(self, teks, dalam=None):
        tanda = "" if dalam is None else ("  [dalam target]" if dalam else "  [DI LUAR TARGET]")
        self.angka.append(teks + tanda)
        if dalam is False:
            self.ok = False

    def cetak(self):
        st = "dalam target" if self.ok else "di luar target"
        if not self.berlaku:
            st = "tidak berlaku (lihat angka)"
        print(f"\n== {self.kode} {self.nama} ==  UKUR: {st}")
        for x in self.angka:
            print("  " + x)
        for s in self.saran:
            print("  saran: " + s)


def kelompok_waktu(items, jarak=3.0):
    """items: list (t, label) -> list (t0, t1, Counter label)."""
    out = []
    for t, lab in sorted(items):
        if out and t - out[-1][1] <= jarak:
            out[-1][1] = t; out[-1][2][lab] += 1
        else:
            out.append([t, t, Counter({lab: 1})])
    return out


def pct(a, b):
    return 100.0 * a / b if b else float("nan")


# ---------------------------------------------------------------- G1
def g1(k):
    k.perlu("events", "sfx")
    import numpy as np
    h = Hasil("G1", "cakupan event (event wajib -> bunyi SFX; event terlihat di render)")
    u = k.u["g1_cakupan"]
    evs, ev_b, _ = k.cocok()
    per = {}
    hilang = []
    for ei, e in enumerate(evs):
        if not k.wajib(e):
            continue
        kk, pf = k.prof(e)
        n, kena = per.get(pf["lapis"], (0, 0))
        per[pf["lapis"]] = (n + 1, kena + (ei in ev_b))
        if ei not in ev_b:
            hilang.append((e["t"], kk))
    if not per:
        raise Butuh("G1: events.json tanpa event wajib berbunyi (kelas x segmen menurut spec/sfx-kelas.json): cakupan tidak "
                    "terukur. Ekspor events dari timeline (adaptor/<engine>/events_export.*), jangan kosongkan")
    palsu = k.wajib_palsu()
    if palsu:
        h.baris(f"event wajib menurut spec yang ditandai wajib_bunyi=false di events.json: {len(palsu)} "
                f"(dihitung sebagai wajib; target 0, KEPUTUSAN #1b)", False)
        h.saran.append("wajib_bunyi=false pada " + ", ".join(f"{e['id']} {mmss(e['t'])} {e['kelas']}" for e in palsu[:6])
                       + " -> kelas ini wajib berbunyi di segmennya; perbaiki ekspor events, turunkan ulang cues")
    for lap in ("transisi", "kamera", "teks", "objek"):
        if lap in per:
            n, kena = per[lap]; tg = u["target"][lap]
            h.baris(f"{lap:9s}: {kena}/{n} event berbunyi ({pct(kena, n):.0f} %, target >= {tg * 100:.0f} %)", kena / n >= tg - 1e-9)
    # verifikasi visual: event harus terlihat di render
    vt = u["visual_terlihat"]
    try:
        m = k.frames()
    except Butuh as ex:
        raise
    tak = []
    for e in k.ev["events"]:
        f = e["frame"]; j = vt["jendela_f"]
        if f >= len(m):
            tak.append((e["t"], e["kelas"], 0.0)); continue
        puncak = float(m[max(0, f - j):f + j + 1].max())
        w = int(round(k.fps))
        lokal = float(np.median(m[max(1, f - w):f + w + 1]))
        if not (puncak >= vt["rasio_min"] * lokal and puncak >= vt["beda_min_abu"]):
            tak.append((e["t"], e["kelas"], round(puncak / (lokal + 1e-9), 2)))
    n_ev = len(k.ev["events"])
    h.baris(f"event terlihat di render (selisih frame ±{vt['jendela_f']} f >= {vt['rasio_min']}x median lokal): "
            f"{n_ev - len(tak)}/{n_ev} (target {vt['target'] * 100:.0f} %; ambang kalibrasi implementer)", len(tak) == 0)
    for t, kl, r in tak[:10]:
        h.angka.append(f"    tak terlihat: {mmss(t)} {kl} rasio {r}")
    h.data = {"per_lapis": {k_: {"n": v[0], "berbunyi": v[1]} for k_, v in per.items()},
              "tanpa_sfx": [{"t": t, "kelas": c} for t, c in hilang], "tak_terlihat": [{"t": t, "kelas": c, "rasio": r} for t, c, r in tak]}
    for t0, t1, c in kelompok_waktu(hilang):
        isi = ", ".join(f"{n} {kl.split('.')[-1]}" for kl, n in c.items())
        kl0 = c.most_common(1)[0][0]
        h.saran.append(f"{mmss(t0)}-{mmss(t1)}: {sum(c.values())} event tanpa SFX ({isi}) -> "
                       f"{k.spec['kelas_event'][kl0]['saran']}; turunkan lewat turunkan_cue.py, jangan tulis tangan")
    if tak:
        h.saran.append(f"{len(tak)} event di events.json tidak tampak berubah di render: cek ekspor events (waktu/frame) atau gerakannya terlalu kecil")
    return h


# ---------------------------------------------------------------- G2
def g2(k):
    k.perlu("events", "sfx")
    import numpy as np
    h = Hasil("G2", "offset puncak SFX terhadap frame/v_max event")
    u = k.u["g2_offset"]; res = u["resolusi_ms"] / 1000
    evs, ev_b, _ = k.cocok(); b = k.bunyi()
    offs, luar = [], []
    per_kel = {}
    for ei, bi in ev_b.items():
        e = evs[ei]; kk, pf = k.prof(e)
        bs = k.basis(e, pf); lo, hi = k.jendela_offset(pf)
        ukur = b[bi]["puncak"] if pf.get("acuan") == "puncak" else b[bi]["onset"]
        off = ukur - bs; offs.append(off)
        ok = lo - res <= off <= hi + res
        per_kel.setdefault(kk, []).append(off)
        if not ok:
            luar.append((e["t"], kk, off, lo, hi, pf.get("acuan")))
    n = len(offs)
    if not n:
        h.baris("tidak ada event yang punya bunyi SFX untuk diukur", False)
        return h
    h.baris(f"median offset (ukur - acuan) {np.median(offs) * 1000:+.0f} ms; p90 {np.percentile(offs, 90) * 1000:+.0f} ms; n={n}")
    for kk, v in sorted(per_kel.items()):
        lo, hi = k.jendela_offset(k.spec["kelas_event"][kk])
        h.angka.append(f"  {kk:22s} n={len(v):3d} median {np.median(v) * 1000:+5.0f} ms (jendela {lo * 1000:+.0f}..{hi * 1000:+.0f} ms)")
    h.baris(f"dalam jendela kelas: {n - len(luar)}/{n} ({pct(n - len(luar), n):.0f} %, target {u['target_lolos'] * 100:.0f} %; "
            f"terlambat > 150 ms: {sum(1 for x in luar if x[2] > 0.15)})", (n - len(luar)) / n >= u["target_lolos"])
    h.data = {"median_ms": float(np.median(offs) * 1000), "n": n, "luar": [{"t": t, "kelas": kk, "off_ms": o * 1000} for t, kk, o, *_ in luar]}
    for t, kk, o, lo, hi, ac in sorted(luar, key=lambda x: -abs(x[2]))[:8]:
        arah = "terlambat" if o > hi else "terlalu awal"
        h.saran.append(f"{mmss(t)} {kk}: {ac} SFX {arah} {o * 1000:+.0f} ms -> t_mulai = t_puncak - puncak_ms (turunkan_cue.py); "
                       "jangan tambah fade-in di mixer")
    return h


# ---------------------------------------------------------------- G3
def g3(k):
    k.perlu("events", "sfx", "vo", "musik")
    if "sfx" not in k.stem:
        # perlu("sfx") menerima nonvokal demucs sebagai pengganti (G1/G2/G5); G3 membandingkan SFX terhadap BGM, jadi
        # nonvokal gabungan (musik + SFX) tidak bermakna di sini (temuan A2 F003 putaran 2: dulu KeyError 'sfx').
        raise Butuh(f"G3 butuh stem SFX terpisah (--stem-sfx atau stem_sfx.wav di --stems-dir); mode stem sekarang: "
                    f"{k.mode_stem}, stem ada: {', '.join(sorted(k.stem))}")
    h = Hasil("G3", "SFX terdengar di atas VO/BGM (pita 300-2500 Hz, di puncak SFX)")
    u = k.u["g3_terdengar"]; lo, hi = u["pita_hz"]; w = u["jendela_dtk"]
    pf_ = bandpass(k.stem["sfx"].mean(1), lo, hi, k.sr)
    pv = bandpass(k.stem["vo"].mean(1), lo, hi, k.sr)
    pm = bandpass(k.stem["musik"].mean(1), lo, hi, k.sr)
    evs, ev_b, _ = k.cocok(); b = k.bunyi()
    per = {}; buruk = []; rows = []
    for ei, e in enumerate(evs):
        if not k.wajib(e):
            continue
        kk, prof = k.prof(e); lap = prof["lapis"]
        n, ok_n = per.get(lap, (0, 0))
        if ei not in ev_b:
            per[lap] = (n + 1, ok_n); buruk.append((e["t"], kk, None, None, prof)); continue
        tp = b[ev_b[ei]]["puncak"]; i, j = int(max(0, tp - w) * k.sr), int((tp + w) * k.sr)
        dv, dm = db(pf_[i:j]) - db(pv[i:j]), db(pf_[i:j]) - db(pm[i:j])
        ok = dv >= u["sfx_minus_vo_min_db"] and dm >= u["sfx_minus_bgm_min_db"]
        per[lap] = (n + 1, ok_n + ok); rows.append({"t": e["t"], "kelas": kk, "sfx_vo": round(dv, 1), "sfx_bgm": round(dm, 1), "terdengar": ok})
        if not ok:
            buruk.append((e["t"], kk, dv, dm, prof))
    if not per:
        raise Butuh("G3: events.json tanpa event wajib berbunyi: keterdengaran tidak terukur (ekspor events dari timeline)")
    for lap in ("transisi", "kamera", "teks", "objek"):
        if lap in per:
            n, ok_n = per[lap]; tg = u["target"][lap]
            h.baris(f"{lap:9s}: {ok_n}/{n} terdengar ({pct(ok_n, n):.0f} %, target >= {tg * 100:.0f} %)", ok_n / n >= tg - 1e-9)
    import numpy as np
    if rows:
        h.baris(f"median SFX-VO {np.median([r['sfx_vo'] for r in rows]):+.1f} dB, SFX-BGM {np.median([r['sfx_bgm'] for r in rows]):+.1f} dB "
                f"(syarat >= {u['sfx_minus_vo_min_db']:+.0f} / >= {u['sfx_minus_bgm_min_db']:+.0f} dB)")
    h.data = {"per_lapis": {a: {"n": v[0], "terdengar": v[1]} for a, v in per.items()}, "event": rows}
    for t0, t1, c in kelompok_waktu([(t, kk) for t, kk, *_ in buruk]):
        contoh = [x for x in buruk if t0 <= x[0] <= t1]
        dvs = [x[2] for x in contoh if x[2] is not None]
        lv = contoh[0][4].get("level_db_vs_vo", [None, None])
        h.saran.append(f"{mmss(t0)}-{mmss(t1)}: {len(contoh)} SFX tidak terdengar"
                       + (f" (SFX-VO median {np.median(dvs):+.1f} dB)" if dvs else " (tanpa SFX)")
                       + f" -> naikkan ke {lv[0]}..{lv[1]} dB vs VO di pita 300-2500 Hz; jangan carve 300-2500 Hz di SFX")
    return h


# ---------------------------------------------------------------- G4
def g4(k):
    k.perlu("events", "nonvokal")
    try:
        import librosa
    except ImportError:
        raise Butuh("PASANG DULU: pip install librosa (G4 memakai librosa.onset.onset_strength, metode E §2.1)")
    import numpy as np
    h = Hasil("G4", "cut keras menonjol di atas titik acak (non-vokal)")
    u = k.u["g4_menonjol"]
    sr2 = 22050; x = librosa.resample(k.stem["nonvokal"].mean(1), orig_sr=k.sr, target_sr=sr2)
    hop = 512; oe = librosa.onset.onset_strength(y=x, sr=sr2, hop_length=hop); to = np.arange(len(oe)) * hop / sr2
    def prom(t):
        a = oe[(to >= t - u["jendela_dtk"]) & (to <= t + u["jendela_dtk"])]
        m = oe[(to >= t - u["median_dtk"]) & (to <= t + u["median_dtk"])]
        return float(a.max() / (np.median(m) + 1e-9)) if len(a) else 0.0
    dur = len(x) / sr2
    rng = np.random.default_rng(u["seed"])
    p = float(np.percentile([prom(t) for t in rng.uniform(1, max(1.5, dur - 1), u["n_acak"])], u["persentil_acak"]))
    cut = [e for e in k.ev["events"] if (k.prof(e)[0] in u["kelas"])]
    if not cut:
        h.berlaku = False; h.baris("tidak ada event cut keras: tidak berlaku"); return h
    # Menonjol = prominensi >= p70 titik acak DAN ada bunyi non-vokal di cut (puncak jendela >= lantai deteksi). Tanpa syarat
    # kedua, non-vokal sunyi membuat p70 = 0 dan setiap cut sunyi "menonjol" 0 >= 0 (temuan A2 F002 putaran 2: 100 % lolos).
    lantai = k.u["deteksi"]["lantai_dbfs"]; nv = k.stem["nonvokal"].mean(1); w = u["jendela_dtk"]
    def puncak_db(t):
        a = nv[int(max(0.0, t - w) * k.sr):int((t + w) * k.sr) + 1]
        return 20 * math.log10(float(np.max(np.abs(a))) + 1e-12) if len(a) else -240.0
    kena = [e for e in cut if prom(max(0.06, e["t"])) >= p and prom(max(0.06, e["t"])) > 0 and puncak_db(e["t"]) >= lantai]
    sunyi = [e for e in cut if puncak_db(e["t"]) < lantai]
    acak = 100 - u["persentil_acak"]; tg = acak + u["selisih_min_poin"]
    h.baris(f"cut keras menonjol: {len(kena)}/{len(cut)} ({pct(len(kena), len(cut)):.0f} %, peluang acak {acak} %, target >= {tg} %)",
            pct(len(kena), len(cut)) >= tg)
    if sunyi or p <= 0:
        h.baris(f"cut tanpa bunyi non-vokal (puncak < {lantai:.0f} dBFS): {len(sunyi)}/{len(cut)}; p{u['persentil_acak']} titik acak "
                f"{p:.3g}" + (" (non-vokal sunyi di sebagian besar durasi: pembanding acak tidak bermakna)" if p <= 0 else ""))
    h.data = {"p70": p, "n": len(cut), "menonjol": len(kena), "cut_sunyi": len(sunyi)}
    if not h.ok:
        h.saran.append("cut keras perlu 1 hit (body+transien satu file) di frame potong, setara atau di atas bed; "
                       "kurangi bunyi lain di 2 dtk sekitarnya agar cut menonjol")
    return h


# ---------------------------------------------------------------- G5
def g5(k):
    k.perlu("events", "sfx")
    h = Hasil("G5", "bunyi yatim, lapis berlebih, kepadatan")
    u = k.u["g5_yatim"]; kp = k.spec["kepadatan"]
    tol = max(u["toleransi_ms"] / 1000, u["toleransi_f"] / k.fps)
    b = k.bunyi(); evs, ev_b, b_ev = k.cocok()
    ts_ev = [e["t"] for e in k.ev["events"]]
    yatim, lebih = [], []
    for bi, s in enumerate(b):
        if bi in b_ev:
            continue
        dekat = any(s["onset"] - tol <= t <= s["puncak"] + tol for t in ts_ev)
        (lebih if dekat else yatim).append(s)
    n = len(b)
    h.baris(f"bunyi SFX terdeteksi: {n}; yatim (tanpa event ±{tol * 1000:.0f} ms): {len(yatim)} "
            f"({pct(len(yatim), n):.1f} %, target <= {u['yatim_maks'] * 100:.0f} %)", (len(yatim) / n if n else 0) <= u["yatim_maks"])
    h.baris(f"lapis berlebih (bunyi kedua untuk event yang sudah berbunyi): {len(lebih)} (target 0, E §6.2 satu event satu bunyi)", len(lebih) == 0)
    pk = sorted(s["puncak"] for s in b)
    # <= 2 bunyi / 100 ms
    j = 0; maks100 = 0; t100 = None
    for i in range(len(pk)):
        while pk[i] - pk[j] >= 0.1:
            j += 1
        if i - j + 1 > maks100:
            maks100, t100 = i - j + 1, pk[j]
    h.angka.append(f"maks bunyi dalam 100 ms: {maks100}" + (f" di {mmss(t100)}" if t100 is not None else "")
                   + f" (batas {kp['maks_bunyi_per_100ms']} tidak terukur dari stem: jarak deteksi puncak 60 ms; ditegakkan turunkan_cue.py)")
    padat = []
    for sg in sorted(k.ev["segmen"], key=lambda s: s["t0"]):
        mx = kp["maks_cue_per_2dtk"][sg["jenis"]]
        di = [t for t in pk if sg["t0"] <= t < sg["t1"]]; j = 0; best = (0, None)
        for i in range(len(di)):
            while di[i] - di[j] >= 2.0:
                j += 1
            if i - j + 1 > best[0]:
                best = (i - j + 1, di[j])
        if best[0] > mx:
            padat.append((sg, best))
    # kepadatan = INFORMASI (KEPUTUSAN #23 usulan): jumlah bunyi tidak menentukan spam; posisi/level sama dan tanpa
    # masuk/keluar yang menentukan (references/audio-editor.md "Memahami bunyi"). Tidak memengaruhi putusan G5.
    h.baris(f"info kepadatan (bukan batas; TH/footage {kp['maks_cue_per_2dtk']['talking_head']}, MG "
            f"{kp['maks_cue_per_2dtk']['motion_graphic']} per 2 dtk): {len(padat)} segmen di atas angka itu")
    for sg, (c, t) in padat[:6]:
        h.angka.append(f"    {sg['jenis']} {mmss(sg['t0'])}-{mmss(sg['t1'])}: {c} bunyi/2 dtk mulai {mmss(t)}")
    h.data = {"n_bunyi": n, "yatim": [s["puncak"] for s in yatim], "lebih": [s["puncak"] for s in lebih], "maks_100ms": maks100}
    for t0, t1, c in kelompok_waktu([(s["puncak"], "yatim") for s in yatim]):
        h.saran.append(f"{mmss(t0)}-{mmss(t1)}: {sum(c.values())} bunyi tanpa event visual -> hapus, atau tambahkan event-nya di timeline lalu ekspor ulang")
    if lebih:
        h.saran.append(f"{len(lebih)} bunyi menumpuk di event yang sudah berbunyi -> satu event satu file (hit+ekor dalam satu file)")
    return h


# ---------------------------------------------------------------- mask kata
def mask_kata(k):
    import numpy as np
    u = k.u["g6_ducking"]; vo = k.stem["vo"].mean(1)
    hop = 0.005; e = env_db(vo, k.sr, hop, u["selubung_kata_dtk"])
    mentah = e > db(vo) - u["kata_aktif_db_di_bawah_rms_vo"]
    rel = int(u["release_dtk"] / hop); aktif = mentah.copy(); sisa = 0
    for i in range(len(mentah)):
        if mentah[i]:
            sisa = rel
        elif sisa > 0:
            aktif[i] = True; sisa -= 1
    return mentah, aktif, hop


def ke_sampel(mask, hop, sr, n):
    import numpy as np
    idx = np.minimum((np.arange(n) / sr / hop).astype(int), len(mask) - 1)
    return mask[idx]


# ---------------------------------------------------------------- G6
def g6(k):
    k.perlu("vo", "musik")
    import numpy as np
    h = Hasil("G6", "ducking mengikuti kata, musik pulih di jeda (pita VO)")
    u = k.u["g6_ducking"]
    mentah, aktif, hop = mask_kata(k)
    # diukur di pita tempat ducking diatur (spec mix.duck_musik: hanya di pita VO), supaya aturan mix dan meteran satu sumber
    lo, hi = u["pita_hz"]
    L = level_pita_stft(k.stem["musik"], k.sr, lo, hi, hop, u["level_musik_win_dtk"])
    n = min(len(L), len(aktif)); L, mentah, aktif = L[:n], mentah[:n], aktif[:n]
    ada_musik = L > -60
    frac_kata = float(aktif.mean())
    # jeda mentah >= jeda_min
    jeda = []; i = 0
    while i < n:
        if not mentah[i]:
            j = i
            while j < n and not mentah[j]:
                j += 1
            if (j - i) * hop >= u["jeda_min_dtk"] and i > 0:
                jeda.append((i, j))
            i = j
        else:
            i += 1
    # pulih = median level musik di [jeda+200 ms, jeda+400 ms] - median level 300 ms sebelum jeda (median: kebal ketukan)
    pulih = []
    for a, b_ in jeda:
        pre = L[max(0, a - int(0.3 / hop)):a]
        post = L[a + int(0.2 / hop):min(n, b_, a + int(u["pulih_dalam_dtk"] / hop))]
        if len(pre) and len(post) and ada_musik[max(0, a - 1)]:
            pulih.append((a * hop, float(np.median(post) - np.median(pre))))
    # level acuan tanpa duck = level musik di bagian akhir tiap jeda, diinterpolasi
    if jeda:
        cx = np.array([(a + b_) / 2 for a, b_ in jeda]); cy = np.array([float(np.median(L[(a + b_) // 2:b_])) for a, b_ in jeda])
        ref = np.interp(np.arange(n), cx, cy)
    else:
        ref = np.full(n, np.percentile(L[ada_musik], 95) if ada_musik.any() else -140)
    duck = (ref - L > u["duck_db"]) & ada_musik
    frac_duck = float(duck.mean())
    h.angka.append(f"level musik diukur di pita {lo:.0f}-{hi:.0f} Hz (bin STFT yang sama dengan duck mix_cues.py; daya rata-rata kanal L/R)")
    h.baris(f"kata aktif {frac_kata * 100:.0f} % waktu; musik ter-duck > {u['duck_db']:.0f} dB {frac_duck * 100:.0f} % waktu "
            f"(target <= kata aktif + {u['duck_lebih_poin_maks']:.0f} poin)", frac_duck * 100 <= frac_kata * 100 + u["duck_lebih_poin_maks"])
    gagal = [(t, p) for t, p in pulih if p < u["pulih_db_min"]]
    if pulih:
        h.baris(f"jeda >= {u['jeda_min_dtk'] * 1000:.0f} ms: {len(pulih)}; musik pulih >= {u['pulih_db_min']:.0f} dB dalam "
                f"{u['pulih_dalam_dtk'] * 1000:.0f} ms di {len(pulih) - len(gagal)}/{len(pulih)} jeda (target: setiap jeda); "
                f"median {np.median([p for _, p in pulih]):+.1f} dB", not gagal)
        for t, p in gagal[:10]:
            h.angka.append(f"    tidak pulih: jeda {mmss(t)} {p:+.1f} dB")
    else:
        h.baris(f"jeda >= {u['jeda_min_dtk'] * 1000:.0f} ms dengan musik: 0 (pemulihan tidak dapat diukur)")
    h.data = {"frac_kata": frac_kata, "frac_duck": frac_duck, "n_jeda": len(pulih), "pulih": pulih, "tidak_pulih": gagal}
    if not h.ok:
        h.saran.append("musik tidak naik di jeda " + ", ".join(mmss(t) for t, _ in gagal[:6])
                       + " -> duck per kata dengan release <= 250 ms hanya di pita VO (release panjang menutup jeda pendek); "
                       "bila turunnya disengaja (stop-down), catat sebagai keputusan editor")
    return h


# ---------------------------------------------------------------- ref
def ref_angka(k, kunci):
    if not k.a.ref_angka:
        raise Butuh(f"BERI --ref-angka <json> berisi '{kunci}' (angka referensi segenre, mis. dari ref-spec proyek)")
    d = json.load(open(k.a.ref_angka)); d = d.get("audio", d)
    if kunci not in d:
        raise Butuh(f"--ref-angka {k.a.ref_angka} tanpa kunci '{kunci}'")
    return float(d[kunci])


# ---------------------------------------------------------------- G7
def g7(k):
    k.perlu("vo")
    import numpy as np
    h = Hasil("G7", "sub & badan (relatif total) di jeda dan saat kata")
    u = k.u["g7_bass"]
    _, aktif, hop = mask_kata(k)
    m = ke_sampel(aktif, hop, k.sr, len(k.mix))
    for nama, pita, kunci in (("sub", u["pita_sub_hz"], "sub_db"), ("badan", u["pita_badan_hz"], "badan_db")):
        r = ref_angka(k, kunci)
        bx = bandpass(k.mix, pita[0], pita[1], k.sr)
        tot = db(bx) - db(k.mix)
        h.baris(f"{nama} {pita[0]}-{pita[1]} Hz seluruh video: {tot:+.1f} dB (ref {r:+.1f}; target >= ref {u['total_min_vs_ref_db']:+.0f} = "
                f"{r + u['total_min_vs_ref_db']:+.1f})", tot >= r + u["total_min_vs_ref_db"])
        if (~m).sum() > k.sr * 0.5:
            j = db(bx[~m]) - db(k.mix[~m])
            h.baris(f"{nama} di jeda/montase: {j:+.1f} dB (target >= ref {u['jeda_min_vs_ref_db']:+.0f} = {r + u['jeda_min_vs_ref_db']:+.1f})",
                    j >= r + u["jeda_min_vs_ref_db"])
            h.data[f"{nama}_jeda"] = j
        else:
            h.angka.append(f"{nama} di jeda: jeda < 0,5 dtk total, tidak diukur")
        if m.sum() > k.sr * 0.5:
            s = db(bx[m]) - db(k.mix[m])
            h.baris(f"{nama} saat kata: {s:+.1f} dB (target <= ref +{u['kata_maks_vs_ref_db']:.0f} = {r + u['kata_maks_vs_ref_db']:+.1f})",
                    s <= r + u["kata_maks_vs_ref_db"])
            h.data[f"{nama}_kata"] = s
        h.data[f"{nama}_total"] = tot
    if not h.ok:
        h.saran.append("bass hilang: cabut low-shelf/HPF global di musik dan SFX; potong 80-200 Hz hanya saat kata aktif, pulihkan di jeda/transisi/montase")
    return h


# ---------------------------------------------------------------- G8
def g8(k):
    k.perlu("nonvokal")
    h = Hasil("G8", "lebar stereo (side - mid)")
    u = k.u["g8_stereo"]
    a = side_mid(k.mix2); b = side_mid(k.stem["nonvokal"])
    h.baris(f"mix: {a:+.1f} dB (target >= {u['mix_min_db']:+.0f})", a >= u["mix_min_db"])
    h.baris(f"non-vokal (musik+SFX): {b:+.1f} dB (target >= {u['nonvokal_min_db']:+.0f})", b >= u["nonvokal_min_db"])
    h.data = {"mix": a, "nonvokal": b}
    if not h.ok:
        h.saran.append("mix nyaris mono: pan SFX kiri/kanan bergantian, lebarkan stem musik (side >= -14 dB); VO tetap di tengah")
    return h


# ---------------------------------------------------------------- G9
def g9(k):
    k.perlu("vo", "nonvokal")
    h = Hasil("G9", "imbang bed:VO saat bicara")
    u = k.u["g9_imbang"]; r = ref_angka(k, "nonvokal_vokal_db")
    _, aktif, hop = mask_kata(k)
    m = ke_sampel(aktif, hop, k.sr, len(k.mix))
    x = db(k.stem["nonvokal"].mean(1)[m]) - db(k.stem["vo"].mean(1)[m])
    h.baris(f"non-vokal - VO saat bicara: {x:+.1f} dB (ref {r:+.1f}, target {r - u['toleransi_db']:+.1f}..{r + u['toleransi_db']:+.1f})",
            abs(x - r) <= u["toleransi_db"])
    h.data = {"nonvokal_vo": x, "ref": r}
    if not h.ok:
        h.saran.append(f"{'naikkan' if x < r else 'turunkan'} bed (musik+SFX) sekitar {abs(x - r):.0f} dB saat bicara; "
                       "ruang VO dibuat dengan level/durasi, bukan carve pita")
    return h


# ---------------------------------------------------------------- G10 (paket I8: busur BGM relatif referensi)
# Kenapa diganti: versi I1 (build >= 6 dB antar-bar + novelty kroma > p80 di batas babak) menyatakan R13 "dalam target",
# padahal Irfan ("satu musik statis" 5 Des, "gak ada naik turunnya" 9 Des) dan audit E §4 menilai BGM R13 datar.
# Build-nya terbaca dari stop-down lalu masuk lagi, dan persentil novelty dihitung terhadap lagu itu sendiri sehingga
# selalu ada titik "di atas p80". Versi ini membandingkan BENTUK kontur energi BGM dengan referensi (KEPUTUSAN #11:
# angka relatif ref, editor memutuskan). Asal tiap ambang ditulis ke blok "bgm_busur" (perintah g10-ref).
# Parameter G10 satu sumber: spec/sfx-kelas.json ukur.g10_busur (asal tiap angka tertulis di sana). --kelas menimpa.
G10_KUNCI = ("sr", "frame_dtk", "bar_dtk", "hop_dtk", "makro_dtk", "nov_sisi_dtk", "nov_mel", "lantai_db_di_bawah_maks")
G10_P = {}


def pakai_param_g10(kelas_path=KELAS_JSON):
    """isi G10_P dari spec (dict yang sama dipakai semua fungsi G10)."""
    b = json.load(open(kelas_path, encoding="utf-8"))["ukur"]["g10_busur"]
    kurang = [x for x in G10_KUNCI if x not in b]
    if kurang:
        raise Butuh(f"G10: {kelas_path} ukur.g10_busur tanpa {', '.join(kurang)}")
    G10_P.clear(); G10_P.update({x: b[x] for x in G10_KUNCI}); G10_P["sumber"] = b.get("sumber", "")
    return G10_P


pakai_param_g10()
NONVOKAL_DEMUCS = ("drums", "bass", "other")
EKST_BGM = (".wav", ".flac", ".aif", ".aiff")


def _g10_mono(x, sr):
    import numpy as np, librosa
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 2:
        x = x.mean(1)
    return librosa.resample(x, orig_sr=sr, target_sr=G10_P["sr"]) if sr != G10_P["sr"] else x


def _g10_baca(path):
    """berkas audio/video apa pun -> mono G10_P['sr'] lewat ffmpeg."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(G10_P["sr"]), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode or not r.stdout:
        raise Butuh(f"G10: ffmpeg gagal membaca {path}: {r.stderr.decode(errors='replace')[-200:]}")
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


PASANG_DEMUCS = ("PASANG DULU: pip install demucs (G10 memisahkan BGM dari MP4 campuran dengan htdemucs). Atau beri stem musik "
                 "(--stems-dir / --stem-musik). REPET-SIM berpresisi rendah hanya dengan --izinkan-repet (angka ditandai kurang andal)")


def _g10_pisah(path, cache, izinkan_repet=False):
    """BGM dari media campuran: demucs htdemucs (no_vocals). Alat hilang/gagal = Butuh (PASANG DULU), bukan alasan lewat
    (KEPUTUSAN #6). REPET-SIM sederhana hanya bila editor menyatakan --izinkan-repet; caranya ditandai 'kurang andal'."""
    import hashlib, importlib.util
    st = os.stat(path)
    kunci = hashlib.md5(f"{os.path.abspath(path)}|{st.st_size}|{int(st.st_mtime)}".encode()).hexdigest()[:12]
    d = os.path.join(cache, kunci); nama = os.path.splitext(os.path.basename(path))[0]
    nv = os.path.join(d, "htdemucs", nama, "no_vocals.wav")
    if os.path.exists(nv):
        return _g10_baca(nv), f"demucs htdemucs no_vocals (cache {nv})"
    if importlib.util.find_spec("demucs"):
        os.makedirs(d, exist_ok=True)
        r = subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs", "-d", "cpu", "--two-stems", "vocals", "-o", d, path],
                           capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(nv):
            return _g10_baca(nv), f"demucs htdemucs no_vocals dijalankan (cache {nv})"
        sebab = f"demucs gagal memisahkan {path} (exit {r.returncode}: {(r.stderr or r.stdout).strip()[-200:]})"
        if not izinkan_repet:
            raise Butuh(f"G10: {sebab}. Perbaiki demucs atau beri stem musik; REPET-SIM hanya dengan --izinkan-repet")
    else:
        sebab = "demucs tidak terpasang"
        if not izinkan_repet:
            raise Butuh(f"G10: {PASANG_DEMUCS}")
    import numpy as np, librosa
    y = _g10_baca(path)
    S, ph = librosa.magphase(librosa.stft(y, n_fft=2048, hop_length=512))
    filt = np.minimum(S, librosa.decompose.nn_filter(S, aggregate=np.median, metric="cosine",
                                                     width=int(librosa.time_to_frames(2, sr=G10_P["sr"], hop_length=512))))
    m = librosa.util.softmask(filt, 2 * (S - filt), power=2)
    return (librosa.istft(m * S * ph, hop_length=512, length=len(y)),
            f"pemisahan sederhana REPET-SIM ({sebab}; --izinkan-repet): angka G10 kurang andal, presisi rendah")


def g10_muat_bgm(path, cache, izinkan_repet=False):
    """-> (mono 22050, cara). Folder demucs (drums/bass/other) atau folder stem mixer (stem_music), berkas WAV = BGM
    apa adanya, berkas lain (MP4/MP3) = campuran yang dipisah dulu."""
    if os.path.isdir(path):
        if all(os.path.exists(os.path.join(path, f"{k}.wav")) for k in NONVOKAL_DEMUCS):
            x = None
            for k in NONVOKAL_DEMUCS:
                y = _g10_baca(os.path.join(path, f"{k}.wav"))
                x = y if x is None else x[:len(y)] + y[:len(x)]
            return x, "demucs drums+bass+other (stem sudah ada)"
        if os.path.exists(os.path.join(path, "stem_music.wav")):
            return _g10_baca(os.path.join(path, "stem_music.wav")), "stem mixer stem_music.wav"
        raise Butuh(f"G10: folder {path} tanpa demucs {{drums,bass,other}}.wav atau stem_music.wav")
    if not os.path.exists(path):
        raise Butuh(f"G10: tidak ada {path}")
    if path.lower().endswith(EKST_BGM):
        return _g10_baca(path), "berkas BGM apa adanya"
    return _g10_pisah(path, cache, izinkan_repet)


def g10_kontur(x):
    """mono 22050 -> (c, B, M): pusat bar (dtk), level per bar (dB), kontur makro (rata-rata bergerak B)."""
    import numpy as np
    p = G10_P; h = int(p["frame_dtk"] * p["sr"]); n = len(x) // h
    if n < 2:
        raise Butuh("G10: BGM terlalu pendek")
    e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-12)
    e = np.maximum(e, e.max() - p["lantai_db_di_bawah_maks"])
    dur = n * p["frame_dtk"]; half = p["bar_dtk"] / 2
    if dur <= p["bar_dtk"]:
        c = np.array([dur / 2]); B = np.array([float(np.median(e))])
    else:
        c = np.arange(half, dur - half + 1e-9, p["hop_dtk"])
        B = np.array([float(np.median(e[int(round((t - half) / p["frame_dtk"])):int(round((t + half) / p["frame_dtk"]))])) for t in c])
    k = int(p["makro_dtk"] / p["hop_dtk"]) | 1
    k = max(1, min(k, len(B) if len(B) % 2 else len(B) - 1))
    M = np.convolve(np.pad(B, k // 2, mode="edge"), np.ones(k) / k, "valid")
    return c, B, M


def g10_novelty(x):
    """novelty spektral kebal level (log-mel dinormalkan per frame, jarak kosinus +-nov_sisi) per hop_dtk."""
    import numpy as np, librosa
    p = G10_P; sub = int(round(p["hop_dtk"] / 0.05))
    mel = librosa.feature.melspectrogram(y=x, sr=p["sr"], hop_length=int(0.05 * p["sr"]), n_mels=p["nov_mel"])
    L = np.log(mel + 1e-10); L = L - L.mean(0, keepdims=True)
    m = L.shape[1] // sub
    F = L[:, :m * sub].reshape(p["nov_mel"], m, sub).mean(2).T
    w = int(p["nov_sisi_dtk"] / p["hop_dtk"]); v = np.full(m, np.nan)
    for i in range(w, m - w):
        a, b = F[i - w:i].mean(0), F[i:i + w].mean(0)
        v[i] = 1 - float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
    return np.arange(m) * p["hop_dtk"], v


def g10_template(ref, c, engsel, T):
    """kontur makro ref dilengkungkan ke engsel video uji: tiap [engsel sebelumnya, engsel] <- ref [0, engsel_ref]
    (build), [engsel terakhir, akhir] <- ref [engsel_ref, akhir ref] (resolusi + ekor)."""
    import numpy as np
    rc, rM, re, Tr = np.array(ref["c"]), np.array(ref["M"]), ref["engsel"], ref["durasi"]
    eng = sorted(e for e in engsel if 0 < e < T); tt = np.empty(len(c))
    for i, t in enumerate(c):
        k = int(np.searchsorted(eng, t))
        if k < len(eng):
            a0 = eng[k - 1] if k else 0.0
            tt[i] = (t - a0) / max(eng[k] - a0, 1e-9) * re
        else:
            a0 = eng[-1] if eng else 0.0
            tt[i] = re + (t - a0) / max(T - a0, 1e-9) * (Tr - re) if eng else t / T * Tr
    return np.interp(tt, rc, rM)


def _korelasi(a, b):
    import numpy as np
    a, b = np.asarray(a), np.asarray(b)
    if len(a) < 3 or a.std() < 1e-6 or b.std() < 1e-6:
        return 0.0  # kontur rata: tidak ada busur
    return float(np.corrcoef(a, b)[0, 1])


def g10_ukur(x, engsel, ref=None):
    """angka busur satu BGM. ref: blok 'utama' (c, M, engsel, durasi) untuk korelasi dan panjang build."""
    import numpy as np, scipy.signal as ss
    c, B, M = g10_kontur(x); T = len(x) / G10_P["sr"]
    rentang = float(np.percentile(M, 90) - np.percentile(M, 10))
    porsi = float(np.var(M) / (np.var(B) + 1e-12))
    L = ref["engsel"] if ref else max(engsel)
    build = []
    for e in engsel:
        i = int(np.argmin(np.abs(c - e))); j = int(np.argmin(np.abs(c - (e - L))))
        build.append((float(e), float(M[i] - M[j:i + 1].min())))
    tn, v = g10_novelty(x)
    out = {"durasi": T, "rentang_makro_db": rentang, "porsi_lambat": porsi, "build": build,
           "c": [round(float(t), 3) for t in c], "M": [round(float(m), 2) for m in M]}
    if ref:
        out["busur_r"] = _korelasi(M, g10_template(ref, c, engsel, T))
        amb = ref["nov_ambang"]
        pk, _ = ss.find_peaks(np.nan_to_num(v, nan=0.0), height=amb, distance=max(1, int(G10_P["nov_sisi_dtk"] / G10_P["hop_dtk"])))
        out["perubahan_aransemen"] = [round(float(tn[i]), 2) for i in pk]
        out["perubahan_per_menit"] = len(pk) / (T / 60)
    out["_nov"] = (tn, v)
    return out


def g10_ref(utama, engsel_utama, segenre, cache, izinkan_repet=False):
    """blok 'bgm_busur' untuk --ref-angka. Target = nilai terendah di antara ref utama dan ref segenre."""
    import numpy as np
    xu, cara = g10_muat_bgm(utama, cache, izinkan_repet)
    c, B, M = g10_kontur(xu)
    tn, v = g10_novelty(xu)
    amb = float(np.nanpercentile(v, 90))
    u = {"nama": os.path.basename(os.path.normpath(utama)), "sumber": os.path.abspath(utama), "cara": cara,
         "durasi": len(xu) / G10_P["sr"], "engsel": float(engsel_utama), "nov_ambang": amb,
         "c": [round(float(t), 3) for t in c], "M": [round(float(m), 2) for m in M]}
    mu = g10_ukur(xu, [engsel_utama], u); mu.pop("_nov")
    u["metrik"] = {k: mu[k] for k in ("rentang_makro_db", "porsi_lambat", "build", "busur_r", "perubahan_per_menit")}
    seg = []
    for p in segenre:
        x, cr = g10_muat_bgm(p, cache, izinkan_repet)
        c2, _, M2 = g10_kontur(x)
        e2 = float(c2[int(np.argmax(M2))])
        m = g10_ukur(x, [e2], u); m.pop("_nov")
        seg.append({"nama": os.path.basename(os.path.normpath(p)), "sumber": os.path.abspath(p), "cara": cr, "engsel": e2,
                    "engsel_cara": "puncak kontur makro (ref segenre tanpa anotasi cerita)",
                    "metrik": {k: m[k] for k in ("rentang_makro_db", "porsi_lambat", "build", "busur_r", "perubahan_per_menit")}})
    if not seg:
        raise Butuh("G10 g10-ref: beri minimal satu --ref-segenre (toleransi diturunkan dari sebaran ref, bukan dikarang)")
    semua = [(u["nama"], u["metrik"])] + [(s["nama"], s["metrik"]) for s in seg]

    def terendah(f, daftar=semua):
        n, val = min(((n, f(m)) for n, m in daftar), key=lambda z: z[1])
        return {"nilai": round(float(val), 3), "asal": f"terendah di antara ref ({n})"}
    tg = {"busur_r_min": terendah(lambda m: m["busur_r"], [(s["nama"], s["metrik"]) for s in seg]),
          "porsi_lambat_min": terendah(lambda m: m["porsi_lambat"]),
          "rentang_makro_min_db": terendah(lambda m: m["rentang_makro_db"]),
          "build_min_db": terendah(lambda m: max(b for _, b in m["build"]))}
    ppm = [m["perubahan_per_menit"] for _, m in semua]
    return {"versi": 1, "param": dict(G10_P), "utama": u, "segenre": seg, "target": tg,
            "perubahan_per_menit_sebaran": [round(min(ppm), 2), round(max(ppm), 2)],
            "sumber": f"g01_g10_audio.py g10-ref; engsel ref utama {engsel_utama} dtk; ambang novelty = p90 novelty ref utama; "
                      "busur_r ref utama = 1 menurut definisi, sehingga busur_r_min diambil dari ref segenre"}


def g10_blok_ref(k):
    a = k.a
    if getattr(a, "ref_bgm", None):
        if a.ref_engsel is None:
            raise Butuh("G10: --ref-bgm butuh --ref-engsel <dtk> (engsel cerita ref utama)")
        return g10_ref(a.ref_bgm, a.ref_engsel, a.ref_segenre or [], a.cache_dir, a.izinkan_repet)
    if a.ref_angka:
        d = json.load(open(a.ref_angka)); d = d.get("audio", d)
        if "bgm_busur" in d:
            return d["bgm_busur"]
    raise Butuh("G10: BERI --ref-angka yang memuat blok 'bgm_busur' (buat: g01_g10_audio.py g10-ref --ref-bgm REF --ref-engsel T "
                "--ref-segenre REF2 ... --keluar ref.json) atau --ref-bgm/--ref-engsel/--ref-segenre langsung")


def g10(k):
    k.perlu("events")
    try:
        import librosa  # noqa: F401
    except ImportError:
        raise Butuh("PASANG DULU: pip install librosa (G10: resample, mel)")
    import numpy as np
    h = Hasil("G10", "busur BGM relatif referensi: bentuk kontur, gerak makro, rentang, build ke engsel")
    st = k.ev.get("struktur") or {}
    if not st.get("engsel"):
        raise Butuh("BERI struktur.engsel di events.json (G10)")
    rb = g10_blok_ref(k); ref = rb["utama"]; tg = rb["target"]
    beda = [f"{x}: blok {rb.get('param', {}).get(x)} vs spec {G10_P[x]}" for x in G10_KUNCI if rb.get("param", {}).get(x) != G10_P[x]]
    if beda:
        raise Butuh("G10: blok bgm_busur dibuat dengan parameter lain dari spec/sfx-kelas.json ukur.g10_busur ("
                    + "; ".join(beda) + "); target ref tidak sebanding. Jalankan g10-ref ulang")
    if "musik" in k.stem:
        x, cara = _g10_mono(k.stem["musik"], k.sr), "stem musik (mixer)"
    elif "nonvokal" in k.stem:
        x, cara = _g10_mono(k.stem["nonvokal"], k.sr), "demucs non-vokal (SFX ikut terhitung)"
    else:
        x, cara = g10_muat_bgm(k.a.video, k.a.cache_dir, k.a.izinkan_repet)
    if "REPET-SIM" in cara:
        k.peringatan.append(f"G10: BGM dipisah dengan {cara}")
    engsel = sorted(float(e) for e in st["engsel"])
    m = g10_ukur(x, engsel, ref)
    h.angka.append(f"BGM diukur dari: {cara}; ref utama {ref['nama']} ({ref['cara']}), engsel ref {ref['engsel']:.2f} dtk; "
                   f"ref segenre: {', '.join(s['nama'] for s in rb['segenre'])}")
    t = tg["busur_r_min"]
    # korelasi kebal skala: pada kontur rata, riak 0,2 dB pun bisa berkorelasi tinggi. Di bawah rentang ref terendah,
    # bentuk dianggap tidak ada (BGM statis sintetis: korelasi +0,71 dengan rentang 0,2 dB).
    rata = m["rentang_makro_db"] < tg["rentang_makro_min_db"]["nilai"]
    h.baris(f"bentuk busur (korelasi kontur makro vs ref dilengkungkan ke engsel): {m['busur_r']:+.2f}"
            + (" -> tidak bermakna, kontur rata (rentang di bawah target)" if rata else "")
            + f" (ref utama +1,00; target >= {t['nilai']:+.2f}, {t['asal']})", m["busur_r"] >= t["nilai"] and not rata)
    t = tg["porsi_lambat_min"]
    h.baris(f"porsi gerak makro (var kontur 8 dtk / var level per bar): {m['porsi_lambat']:.2f} "
            f"(ref utama {ref['metrik']['porsi_lambat']:.2f}; target >= {t['nilai']:.2f}, {t['asal']})", m["porsi_lambat"] >= t["nilai"])
    t = tg["rentang_makro_min_db"]
    h.baris(f"rentang dinamika makro p90-p10: {m['rentang_makro_db']:.1f} dB (ref utama {ref['metrik']['rentang_makro_db']:.1f}; "
            f"target >= {t['nilai']:.1f}, {t['asal']})", m["rentang_makro_db"] >= t["nilai"])
    t = tg["build_min_db"]; nb = sum(1 for _, b in m["build"] if b >= t["nilai"])
    h.baris(f"build makro ke engsel (naik dari titik terendah {ref['engsel']:.1f} dtk sebelumnya): "
            + ", ".join(f"{mmss(e)} {b:+.1f} dB" for e, b in m["build"])
            + f" (ref utama {max(b for _, b in ref['metrik']['build']):+.1f}; target >= {t['nilai']:.1f} di >= 1 engsel, {t['asal']})", nb >= 1)
    sb = rb.get("perubahan_per_menit_sebaran", [None, None])
    h.angka.append(f"perubahan aransemen (novelty spektral > p90 ref = {ref['nov_ambang']:.3f}): {len(m['perubahan_aransemen'])} "
                   f"({m['perubahan_per_menit']:.1f}/menit; ref {sb[0]}-{sb[1]}/menit; angka saja, sebaran ref tidak memberi batas bawah)"
                   + (": " + ", ".join(mmss(t_) for t_ in m["perubahan_aransemen"][:12]) if m["perubahan_aransemen"] else ""))
    tn, v = m.pop("_nov")
    titik = [(float(b), "babak") for b in st.get("babak_batas", [])] + [(e, "engsel") for e in engsel]
    if titik:
        isi = []
        for tt_, jenis in sorted(titik):
            w = (tn >= tt_ - G10_P["bar_dtk"]) & (tn <= tt_ + G10_P["bar_dtk"])
            nv = float(np.nanmax(v[w])) if w.any() and np.isfinite(v[w]).any() else float("nan")
            isi.append(f"{jenis} {mmss(tt_)} {nv:.3f}{' (berubah)' if nv > ref['nov_ambang'] else ''}")
        h.angka.append("novelty di batas babak/engsel +-1 bar (angka saja): " + "; ".join(isi))
    idx = np.linspace(0, len(m["M"]) - 1, min(11, len(m["M"]))).astype(int)
    tpl = g10_template(ref, np.array(m["c"]), engsel, m["durasi"])
    mu_, mx_ = np.array(m["M"]), max(m["M"])
    h.angka.append("kontur makro tiap ~10 % (dB di bawah puncak masing-masing): uji " + " ".join(f"{mu_[i] - mx_:.0f}" for i in idx)
                   + " | ref dilengkungkan " + " ".join(f"{tpl[i] - tpl.max():.0f}" for i in idx))
    h.data = {k_: v_ for k_, v_ in m.items() if k_ not in ("c", "M")}
    h.data.update({"cara": cara, "target": tg, "engsel": engsel, "kontur_uji": m["M"], "kontur_ref_lengkung": [round(float(z), 2) for z in tpl]})
    if not h.ok:
        e0 = mmss(engsel[0])
        if m["busur_r"] < tg["busur_r_min"]["nilai"] or rata:
            h.saran.append(f"energi BGM tidak membentuk busur ref (intro tipis -> build -> puncak di engsel -> resolusi -> ekor): "
                           f"susun bagian lagu/lapisan yang memuncak di {e0}; otomasi level per blok bukan pengganti aransemen")
        if m["porsi_lambat"] < tg["porsi_lambat_min"]["nilai"]:
            h.saran.append("naik-turun BGM didominasi lompatan per bar (otomasi blok, duck panjang, stop-down), bukan gerak makro: "
                           "kurangi lompatan blok, biarkan lagu/lapisan yang membangun dan mereda")
        if m["rentang_makro_db"] < tg["rentang_makro_min_db"]["nilai"]:
            h.saran.append("BGM rata sepanjang video: beri bagian tenang dan bagian penuh (ganti bagian lagu, tambah/kurangi lapisan)")
        if nb == 0:
            h.saran.append(f"tidak ada build ke engsel: naikkan energi bertahap ~{ref['engsel']:.0f} dtk menuju {e0}")
        h.saran.append("bila datarnya disengaja, tulis alasannya sebagai keputusan editor (KEPUTUSAN #11)")
    return h


def g10_ref_cli(a):
    if not a.ref_bgm or a.ref_engsel is None or not a.keluar:
        print("g10-ref butuh --ref-bgm, --ref-engsel, --ref-segenre ..., --keluar"); return 2
    try:
        impor()
        pakai_param_g10(a.kelas)
        blok = g10_ref(a.ref_bgm, a.ref_engsel, a.ref_segenre or [], a.cache_dir, a.izinkan_repet)
    except Butuh as ex:
        print(str(ex)); return 2
    d = {}
    if a.ref_angka and os.path.exists(a.ref_angka):
        d = json.load(open(a.ref_angka))
    d["bgm_busur"] = blok
    json.dump(d, open(a.keluar, "w"), indent=1, ensure_ascii=False)
    u = blok["utama"]
    print(f"ref utama {u['nama']} ({u['cara']}): " + ", ".join(f"{k_} {v_}" for k_, v_ in u["metrik"].items()))
    for s in blok["segenre"]:
        print(f"ref segenre {s['nama']} ({s['cara']}, engsel {s['engsel']:.1f}): " + ", ".join(f"{k_} {v_}" for k_, v_ in s["metrik"].items()))
    for k_, v_ in blok["target"].items():
        print(f"target {k_}: {v_['nilai']} ({v_['asal']})")
    print(f"-> {a.keluar}")
    return 0


GERBANG = {"g1": g1, "g2": g2, "g3": g3, "g4": g4, "g5": g5, "g6": g6, "g7": g7, "g8": g8, "g9": g9, "g10": g10}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("perintah", choices=list(GERBANG) + ["semua", "g10-ref"])
    ap.add_argument("--video")
    ap.add_argument("--events")
    ap.add_argument("--stems-dir"); ap.add_argument("--stem-vo"); ap.add_argument("--stem-musik"); ap.add_argument("--stem-sfx")
    ap.add_argument("--ref-angka"); ap.add_argument("--kelas", default=KELAS_JSON)
    ap.add_argument("--korelasi-min", type=float, default=0.98,
                    help="stem harus berkorelasi dengan audio MP4 (E: stem asli R13 0,998-0,9997)")
    ap.add_argument("--json")
    ap.add_argument("--ref-bgm", help="G10: ref utama (folder demucs/stem, WAV BGM, atau MP4)")
    ap.add_argument("--ref-engsel", type=float, help="G10: engsel cerita ref utama (dtk)")
    ap.add_argument("--ref-segenre", nargs="*", help="G10: ref segenre untuk sebaran/toleransi")
    ap.add_argument("--keluar", help="g10-ref: tulis --ref-angka + blok bgm_busur ke sini")
    ap.add_argument("--cache-dir", default=os.path.expanduser("~/.cache/mg-g10"), help="G10: cache pemisahan demucs")
    ap.add_argument("--izinkan-repet", action="store_true",
                    help="G10: bila demucs tidak ada/gagal, pakai REPET-SIM (presisi rendah, angka ditandai kurang andal)")
    a = ap.parse_args(argv)
    if a.perintah == "g10-ref":
        return g10_ref_cli(a)
    if not a.video:
        ap.error("--video wajib")
    try:
        k = Konteks(a)
    except Butuh as ex:
        print(str(ex)); return 2
    h_render = md5_berkas(a.video)
    print(f"video {a.video}: render_md5 {h_render}; fps {k.fps:.3f} (ffprobe), sr {k.sr}, durasi {k.p['durasi']:.2f} dtk; "
          f"stem {k.mode_stem or 'tidak ada'}")
    if k.stem and k.stem_lengkap:
        print(f"stem vs audio MP4: korelasi {k.korelasi:.4f} (min {a.korelasi_min}), gain stem->mix {k.gain_stem_db:+.1f} dB")
        if not math.isfinite(k.korelasi):
            # NaN = stem atau audio MP4 sunyi/konstan: perbandingan IEEE NaN < min bernilai False, dulu lolos diam-diam
            # (temuan A2 F002 putaran 2). Ikatan tidak bisa diverifikasi -> tidak terukur, bukan dalam target.
            print("UKUR AUDIO: ikatan stem<->MP4 tidak terukur (korelasi NaN: stem atau audio MP4 sunyi/konstan). "
                  "Ekspor stem dari mix yang sama dengan MP4 dan periksa audio render.")
            return 2
        if k.korelasi < a.korelasi_min:
            print("UKUR AUDIO: stem bukan audio render ini (korelasi rendah). Ekspor stem dari mix yang sama dengan MP4.")
            return 2
    elif k.stem:
        ada = sorted(x for x in k.stem if x != "nonvokal")
        print(f"stem parsial ({', '.join(ada)}): korelasi ke audio MP4 {k.korelasi:.4f} hanya angka (bagian mix, bukan seluruhnya); "
              "ikatan stem<->MP4 TIDAK diverifikasi. Beri stem lengkap (vo+musik+sfx) untuk verifikasi; meteran yang butuh "
              "stem lain akan memintanya")
    daftar = list(GERBANG) if a.perintah == "semua" else [a.perintah]
    hasil, kurang = [], []
    for g in daftar:
        try:
            h = GERBANG[g](k)
        except Butuh as ex:
            print(f"\n== {g.upper()} ==  {ex}"); kurang.append(g.upper()); continue
        h.cetak(); hasil.append(h)
    for p in sorted(set(k.peringatan)):
        print("catatan: " + p)
    luar = [h.kode for h in hasil if not h.ok]
    if a.json:
        kor = getattr(k, "korelasi", None)
        json.dump({"video": a.video, "render_md5": h_render, "fps": k.fps,
                   "dalam_target": bool(hasil) and not luar and not kurang,
                   "korelasi_stem": kor if kor is None or math.isfinite(kor) else None,
                   "stem_lengkap": bool(k.stem) and k.stem_lengkap,
                   "hasil": {h.kode: {"dalam_target": h.ok, "berlaku": h.berlaku, "angka": h.angka, "saran": h.saran, "data": h.data}
                             for h in hasil}, "tidak_terukur": kurang},
                  open(a.json, "w"), indent=1, ensure_ascii=False, default=float)
    print()
    if luar:
        print(f"UKUR AUDIO: di luar target di {', '.join(luar)}" + (f"; tidak terukur: {', '.join(kurang)}" if kurang else ""))
        return 1
    if kurang:
        print(f"UKUR AUDIO: tidak terukur: {', '.join(kurang)} (pasang alat/beri masukan di atas)")
        return 2
    print(f"UKUR AUDIO: dalam target ({', '.join(h.kode for h in hasil)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
