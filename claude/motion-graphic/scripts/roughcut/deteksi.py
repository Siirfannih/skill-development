#!/usr/bin/env python3
"""Deteksi rentang buang rough cut dari kata Whisper + energi suara (tanpa model bahasa).

Dipakai oleh `roughcut.py`; bisa diuji tanpa Whisper (`scripts/tests/test_roughcut.py` memberi kata sintetis).

Yang dicari (setiap rentang membawa `jenis`, `alasan`, `confidence` 0..1):
  filler      kata eee/emm/hmm (regex `filler_scan.FILLER`) dan bunyi bersuara tanpa kata di sela kata
              (`filler_scan.scan` -> filler_suara). Bunyi tanpa kata yang spektrumnya berubah-ubah bisa jadi kata yang
              tidak tertangkap Whisper, jadi confidence-nya rendah dan masuk cek model.
  take_ganda  frasa yang diulang dalam JARAK_TAKE dtk: take sebelumnya dibuang, take TERAKHIR dipertahankan.
  salah_mulai kata terpotong yang diulang utuh ("menghabis- menghabiskan") atau kata yang diulang langsung ("aku aku").
  jeda        celah sunyi antar kata yang lebih panjang dari batas atas jeda alami; dipendekkan ke jeda sasaran.
Titik potong dicari di energi, bukan hanya timestamp Whisper: ujung kata = frame keras terakhir (energi >= ambang
diam) + ekor, awal kata = frame keras pertama - napas; lalu digeser ke batas frame video yang sunyi.

Sumber angka (tidak dikarang di sini):
  ambang diam  max(median ucapan - 18 dB, lantai p10 + 8 dB)   = `scripts/gate/cut_check.py`
  sunyi ujung  max(p90 - 32 dB, p10 + 10 dB) pada 20 ms       = `scripts/audio/recut.py` endpoint_quiet
  ekor/napas   TAIL 0,08 / PRE 0,04 dtk                         = `scripts/gate/cut_check.py`
  jeda alami   titik 0,32-0,49 (median 0,43), koma 0,20-0,32, ragu tengah frasa 0,12-0,22 dtk
               = gap_rules `tuntunly-3-bulan-hf/r7/edl_r7.json` (diukur dari ref siirfannih); sasaran = tengah rentang
  take ganda   frasa >= 2 kata dalam 20 dtk, kemiripan ejaan >= 0,75 = `scripts/selects/rakitan_cek.py` (sama, --jarak 20)
  kata panjang > 0,9 dtk = kemungkinan menelan take/jeda             = `rakitan_cek.py sumber --maks-kata`
Bobot confidence take ganda adalah heuristik awal (belum dikalibrasi pada banyak rekaman); lihat references/roughcut.md.
"""
import difflib, importlib.util, re
from pathlib import Path

import numpy as np

SKRIP = Path(__file__).resolve().parents[1]


def _muat(nama, rel):
    spec = importlib.util.spec_from_file_location(nama, SKRIP / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


filler_scan = _muat("filler_scan", "audio/filler_scan.py")

HOP = 0.01
TAIL, PRE = 0.08, 0.04
JEDA = {"titik": (0.32, 0.49, 0.43), "koma": (0.20, 0.32, 0.26), "frasa": (0.12, 0.22, 0.17)}
JARAK_TAKE, MAKS_SPAN_TAKE = 20.0, 20
MAKS_KATA = 0.9
DIAM_DALAM = 15          # frame 10 ms: sunyi >= 0,15 dtk di dalam rentang kata = jeda yang ditelan (cut_check --max-inner)
AWAL_SISA = 0.15          # kepala sebelum kata pertama (= PRE + sedikit napas)
EKOR_SISA = 0.80          # ekor setelah kata terakhir: ekor_akhir_min_s r7
MIN_BUANG = 0.1667        # jeda murni tidak dipotong bila hematnya < ini: potongan terkecil r7 (seams_r7.json); tiap potongan = jump cut
JEDA_MIN = 0.04           # ada "jeda" di antara dua kata bila sunyi >= 2 x 20 ms (jendela endpoint_quiet recut.py di kedua sisi)
MIN_KLIP = 0.87           # klip terpendek di r7 ('Makanya,' 138,42-139,29, edl_r7_resolved.json): jeda murni tidak dipotong bila menyisakan klip lebih pendek
MUNDUR_FRASA = 3          # take ganda: titik potong boleh mundur maks 3 kata ke awal frasa (jeda) terdekat
CONF_POTONG, CONF_YAKIN = 0.5, 0.8   # >= POTONG: dipotong; < YAKIN: masuk cek model
CONF_RAGU_CEK = 0.35      # take ganda ragu (tidak dipotong) masuk cek model hanya bila confidence >= ini


def norm_tok(w):
    w = w.lower().strip()
    w = re.sub(r"[^\w\-]", "", w).strip("-")
    return w


def akhir_kalimat(w):
    w = w.strip()
    if re.search(r"[.?!…]$", w):
        return "titik"
    if re.search(r"[,;:]$", w):
        return "koma"
    return "frasa"


def mirip(a, b):
    """Kemiripan ejaan longgar ala rakitan_cek.sama (>= 0,75) + kata terpotong (a = awalan b, >= 2 huruf)."""
    if not a or not b:
        return False
    if a == b:
        return True
    if len(a) >= 2 and len(a) < len(b) and b.startswith(a):
        return True
    return difflib.SequenceMatcher(None, a, b).ratio() >= 0.75


class Energi:
    """Amplop energi 10 ms + ambang relatif rekaman itu sendiri."""

    def __init__(self, x, sr, kata):
        self.x, self.sr = x, sr
        hop = int(round(HOP * sr))
        n = len(x) // hop
        rms = np.sqrt(np.mean(np.square(x[:n * hop].reshape(n, hop).astype(np.float64)), axis=1))
        self.db = 20 * np.log10(rms + 1e-9)
        isi = [self.db[int(k["s"] / HOP):int(k["e"] / HOP)] for k in kata if k["e"] > k["s"]]
        isi = np.concatenate(isi) if isi else self.db
        self.ucapan = float(np.median(isi)) if len(isi) else -30.0
        self.lantai = float(np.percentile(self.db, 10))
        self.ambang = max(self.ucapan - 18.0, self.lantai + 8.0)
        self.sunyi_lim = max(float(np.percentile(self.db, 90)) - 32.0, self.lantai + 10.0)
        self.dur = len(x) / sr

    def keras(self, t):
        i = int(t / HOP)
        return 0 <= i < len(self.db) and self.db[i] >= self.ambang

    def db_rentang(self, a, b):
        a, b = max(0.0, a), min(self.dur, b)
        seg = self.x[int(round(a * self.sr)):int(round(b * self.sr))]
        return float(20 * np.log10(np.sqrt(np.mean(seg.astype(np.float64) ** 2)) + 1e-9)) if len(seg) else -120.0

    def sunyi_titik(self, t, win=0.02):
        """Syarat recut.endpoint_quiet di KEDUA sisi titik potong (dipakai sebelum dan sesudah crossfade)."""
        return self.db_rentang(t - win, t) <= self.sunyi_lim and self.db_rentang(t, t + win) <= self.sunyi_lim

    def akhir_akustik(self, k, batas):
        """Frame keras terakhir di dalam rentang kata Whisper, lalu diperpanjang selama masih keras (ekor konsonan)
        maks 0,2 dtk dan tidak melewati `batas` (awal bunyi berikutnya)."""
        i0, j_e = int(k["s"] / HOP), min(int(k["e"] / HOP), len(self.db) - 1)
        last = next((i for i in range(j_e, i0 - 1, -1) if self.db[i] >= self.ambang), None)
        if last is None:
            return k["e"]
        lim = min(int(min(k["e"] + 0.20, batas) / HOP), len(self.db))
        while last + 1 < lim and self.db[last + 1] >= self.ambang:
            last += 1
        return (last + 1) * HOP

    def keras_dtk(self, a, b):
        """Detik frame >= ambang diam di [a, b]."""
        if b <= a:
            return 0.0
        return float(np.sum(self.db[int(a / HOP):int(b / HOP)] >= self.ambang)) * HOP

    def awal_akustik(self, k, batas, kepala=False):
        """Frame keras pertama di rentang kata (boleh mundur maks 0,2 dtk sebelum awal Whisper, tidak melewati `batas`).
        kepala=True (kata pertama rekaman): pindai mundur dari ujung kata dan berhenti di sunyi >= 0,15 dtk, karena
        Whisper sering menaruh kata pertama di 0,0 dan derau/napas awal rekaman ikut terhitung keras."""
        i0, i1 = int(max(k["s"] - 0.20, batas) / HOP), min(int(k["e"] / HOP), len(self.db))
        if not kepala:
            j_s = int(k["s"] / HOP)
            first = next((i for i in range(max(i0, j_s), i1) if self.db[i] >= self.ambang), None)
            if first is None:
                return k["s"]
            while first - 1 >= i0 and self.db[first - 1] >= self.ambang:
                first -= 1
            return first * HOP
        first = None
        for i in range(i1 - 1, i0 - 1, -1):
            if self.db[i] >= self.ambang:
                first = i
            elif first is not None and first - i > DIAM_DALAM:
                break
        return first * HOP if first is not None else k["s"]

    def sunyi_dari(self, t, arah, batas):
        """Ujung run sunyi mulai t ke arah +1/-1, dibatasi `batas`."""
        i = int(t / HOP)
        lim = int(batas / HOP)
        while 0 <= i < len(self.db) and (i < lim if arah > 0 else i > lim) and self.db[i] < self.ambang:
            i += arah
        return i * HOP if arah > 0 else (i + 1) * HOP

    def stabil_spektrum(self, a, b):
        """0..1: makin tinggi makin stabil (vokal ditahan seperti 'eee'); kata asli berubah cepat."""
        n = int(0.02 * self.sr)
        seg = self.x[int(a * self.sr):int(b * self.sr)]
        if len(seg) < 4 * n:
            return 0.0
        fr = [np.abs(np.fft.rfft(seg[i:i + n] * np.hanning(n))) for i in range(0, len(seg) - n, n)]
        fr = [f / (np.linalg.norm(f) + 1e-12) for f in fr]
        cos = [float(np.dot(p, q)) for p, q in zip(fr, fr[1:])]
        return float(np.median(cos)) if cos else 0.0


def grid(fps_num, fps_den):
    """Fungsi pembulat ke batas frame video (detik eksak frame k = k*den/num)."""
    def snap(t, mode="dekat"):
        k = t * fps_num / fps_den
        k = int(np.floor(k + 1e-9)) if mode == "bawah" else int(np.ceil(k - 1e-9)) if mode == "atas" else int(round(k))
        return k * fps_den / fps_num
    return snap


def kandidat_frame(snap, lo, hi, frame):
    out, t = [], snap(lo, "atas")
    while t <= hi + 1e-9:
        out.append(t); t += frame
    return out


def pilih_potong(en, snap, frame, L0, R0, f_awal, f_akhir, T):
    """Pilih (keluar, masuk) di batas frame: jeda hasil ~ T, ekor/napas kata terlindungi, titik sesunyi mungkin.

    L0 = akhir bunyi kata kiri, R0 = awal bunyi kata kanan, [f_awal, f_akhir] = bunyi yang harus dibuang (filler,
    kata take lama) atau None. skor = |jeda - T| + 2 x kekurangan ekor/napas + 0,02 x dB di atas batas sunyi
    (1 dB = 20 ms galat jeda; bobot heuristik, lihat references/roughcut.md)."""
    hi_out = (f_awal if f_awal is not None else R0) - 0.02
    lo_in = (f_akhir if f_akhir is not None else L0) + 0.02
    outs = kandidat_frame(snap, L0 + 0.02, hi_out, frame) or kandidat_frame(snap, L0 - 0.04, hi_out + 0.04, frame)
    ins = kandidat_frame(snap, lo_in, R0 - 0.02, frame) or kandidat_frame(snap, lo_in - 0.04, R0 + 0.04, frame)
    if not outs or not ins:
        return None

    def keras(t):
        return max(0.0, max(en.db_rentang(t - 0.02, t), en.db_rentang(t, t + 0.02)) - en.sunyi_lim)
    ko = {t: keras(t) for t in outs}; ki = {t: keras(t) for t in ins}
    best = None
    for o in outs:
        for i in ins:
            if i - o < frame - 1e-9:
                continue
            jeda = (o - L0) + (R0 - i)
            kurang = max(0.0, TAIL - (o - L0)) + max(0.0, PRE - (R0 - i))
            sk = abs(jeda - T) + 2 * kurang + 0.02 * (ko[o] + ki[i])
            if best is None or sk < best[0]:
                best = (sk, o, i, jeda, ko[o] == 0 and ki[i] == 0)
    return None if best is None else best[1:]


def cari_take_ganda(kata, idx, jeda_sebelum):
    """Take lama idx[i'..j'-1] diulang oleh take baru mulai idx[j'] (take terakhir dipertahankan).

    Cocok = frasa >= 2 kata berurutan mirip (ejaan longgar) dalam JARAK_TAKE dtk; 1 kata hanya untuk salah mulai
    langsung ("menghabis menghabiskan", "aku aku"). Titik potong lalu dimundurkan (maks MUNDUR_FRASA kata) ke awal
    frasa terdekat (ada jeda) di kedua take, supaya potongan jatuh di sunyi dan sisa take lama tidak tertinggal.
    jeda_sebelum(k) = detik sunyi sebelum kata kata[k]."""
    tok = [norm_tok(kata[k]["w"]) for k in idx]
    out, N, j = [], len(idx), 1
    while j < N:
        best = None
        for i in range(j - 1, max(-1, j - 1 - MAKS_SPAN_TAKE), -1):
            if kata[idx[j]]["s"] - kata[idx[i]]["s"] > JARAK_TAKE:
                break
            L = 0
            while i + L < j and j + L < N and mirip(tok[i + L], tok[j + L]):
                L += 1
            span = j - i
            if L == 0 or len(tok[i]) < 2 or (L < 2 and span > 1):
                continue
            cov = L / span
            if best is None or (cov, L) > (best[2], best[1]):
                best = (i, L, cov)
        if best is None:
            j += 1
            continue
        i, L, cov = best
        span = j - i
        lama_akhir = kata[idx[j - 1]]
        hes = jeda_sebelum(idx[j]) >= JEDA["frasa"][1] or any(kata[k].get("_filler") for k in range(idx[j - 1] + 1, idx[j]))
        utuh = L == span                                   # seluruh take lama diulang
        ditinggal = akhir_kalimat(lama_akhir["w"]) == "frasa"   # take lama berhenti tanpa tanda baca
        if span == 1:
            terpotong = tok[i] != tok[j] and tok[j].startswith(tok[i])
            conf, jenis = (0.85 if terpotong else (0.7 if hes else 0.55)), "salah_mulai"
            i2, j2 = i, j
        else:
            jenis = "take_ganda"
            conf = 0.4 * cov + 0.25 * hes + 0.15 * (L >= 3) + 0.2 * ditinggal
            if not utuh and not ditinggal:
                conf = min(conf, 0.45)  # "bagaimana X, bagaimana Y": klausa lengkap berpola sejajar, bukan take ulang
            # mundur ke awal frasa
            i2 = i
            for b in range(0, MUNDUR_FRASA + 1):
                if i - b < 0:
                    break
                if i - b == 0 or jeda_sebelum(idx[i - b]) >= JEDA_MIN:
                    i2 = i - b; break
            j2 = j
            for b in range(0, MUNDUR_FRASA + 1):
                if j - b <= max(i2, i + L - 1):
                    break
                if jeda_sebelum(idx[j - b]) >= JEDA_MIN:
                    j2 = j - b; break
        conf = round(min(conf, 0.95), 2)
        out.append({"jenis": jenis, "lama": [idx[k] for k in range(i2, j2)], "baru_mulai": idx[j2], "cocok_kata": L,
                    "cakupan": round(cov, 2), "jeda_sebelum_take_baru": round(jeda_sebelum(idx[j]), 2), "confidence": conf,
                    "teks_lama": " ".join(kata[idx[k]]["w"] for k in range(i2, j2)),
                    "teks_baru": " ".join(kata[idx[k]]["w"] for k in range(j2, min(N, j + L + 1)))})
        j += max(1, L)
    return out


def gabung_reduplikasi(kata):
    """Whisper menulis "konten-konten" sebagai "konten" + "-konten": gabungkan supaya tidak dikira salah mulai."""
    out = []
    for k in sorted(kata, key=lambda q: q["s"]):
        w = str(k["w"]).strip()
        if out and w.startswith("-") and len(w) > 1:
            prev = out[-1]
            prev.update(w=prev["w"] + w, e=max(prev["e"], k["e"]), p=min(prev.get("p", 1.0), k.get("p", 1.0)))
        else:
            out.append(dict(k, w=w))
    return out


def analisa(x, sr, kata, fps_num, fps_den):
    """x mono float, kata [{w,s,e,p}] (detik sumber). Kembalikan dict keputusan rough cut (lihat roughcut.py)."""
    kata = [dict(k, i=n) for n, k in enumerate(gabung_reduplikasi(kata))]
    en = Energi(x, sr, kata)
    snap = grid(fps_num, fps_den)
    frame = fps_den / fps_num
    buang, ragu = {}, []

    def jeda_sebelum(k):
        if k == 0:
            return 1.0
        p, q = kata[k - 1], kata[k]
        return max(0.0, en.awal_akustik(q, p["e"]) - en.akhir_akustik(p, q["s"]))

    # 1. filler kata
    for k in kata:
        if filler_scan.FILLER.match(re.sub(r"[^\w]", "", k["w"])):
            k["_filler"] = True
            buang[k["i"]] = {"jenis": "filler", "confidence": 0.9, "alasan": f"kata filler '{k['w']}'"}
    # 2. take ganda / salah mulai
    idx = [k["i"] for k in kata if not k.get("_filler") and norm_tok(k["w"])]
    takes = cari_take_ganda(kata, idx, jeda_sebelum)
    for g in takes:
        info = {"jenis": g["jenis"], "confidence": g["confidence"],
                "alasan": f"{g['jenis']}: '{g['teks_lama']}' diulang sebagai '{g['teks_baru']}' (take terakhir dipakai; "
                          f"{g['cocok_kata']} kata cocok, cakupan {g['cakupan']}, jeda {g['jeda_sebelum_take_baru']} dtk)"}
        if g["confidence"] >= CONF_POTONG:
            for k in g["lama"]:
                buang.setdefault(k, dict(info))
        else:
            ragu.append({"jenis": "take_ganda_ragu", "t": kata[g["lama"][0]]["s"], "confidence": g["confidence"],
                         "cek": g["confidence"] >= CONF_RAGU_CEK, "lama": g["lama"],
                         "alasan": info["alasan"] + " -> TIDAK dipotong (confidence rendah)"})
    # 3. bunyi bersuara tanpa kata (filler_scan.filler_suara); spektrum stabil = vokal ditahan ("eee")
    fs = filler_scan.scan(x, sr, [{"w": k["w"], "s": k["s"], "e": k["e"]} for k in kata])
    # Bunyi yang sekeras ucapan bertekanan (>= persentil 75 frame bersuara di dalam kata) kemungkinan kata yang
    # waktunya digeser Whisper (DJI 127,5 dtk: "jadi" terbaca filler, ikut terbuang dari hasil): TIDAK dipotong,
    # hanya masuk cek model (ragu). Hanya bunyi di bawah p75 yang boleh dipotong otomatis sebagai filler.
    isi = [en.db[int(k["s"] / HOP):int(k["e"] / HOP)] for k in kata if k["e"] > k["s"]]
    isi = np.concatenate(isi) if isi else en.db
    isi = isi[isi >= en.ambang]
    p75 = float(np.percentile(isi, 75)) if len(isi) else 0.0
    filler_suara = []
    for c in fs["kandidat"]:
        if c["jenis"] != "filler_suara":
            continue
        stab = en.stabil_spektrum(c["mulai"], c["akhir"])
        if c["level_db"] >= p75:
            ragu.append({"jenis": "bunyi_keras_tanpa_kata", "t": c["mulai"], "confidence": 0.3, "cek": True,
                         "alasan": f"bunyi tanpa kata {c['mulai']:.2f}-{c['akhir']:.2f} ({c['level_db']} dB >= p75 ucapan "
                                   f"{p75:.1f} dB, stabil {stab:.2f}): mungkin kata yang digeser Whisper; TIDAK dipotong (dengar)"})
            continue
        yakin = stab >= 0.8 and c["akhir"] - c["mulai"] >= 0.2
        filler_suara.append(dict(c, stabil=round(stab, 2), confidence=0.85 if yakin else 0.55, p75_ucapan=round(p75, 1)))

    kept = [k for k in kata if k["i"] not in buang]
    if not kept:
        return {"kata": kata, "buang": buang, "potong": [], "klip": [], "energi": en, "ragu": ragu, "takes": takes,
                "filler_suara": filler_suara, "kepala": 0.0, "ekor": 0.0}
    potong = []
    # 4. sambungan antar kata yang dipertahankan
    for p, q in zip(kept, kept[1:]):
        dibuang = [kata[n] for n in range(p["i"] + 1, q["i"])]
        L0 = en.akhir_akustik(p, dibuang[0]["s"] if dibuang else q["s"])
        R0 = en.awal_akustik(q, dibuang[-1]["e"] if dibuang else p["e"])
        fsu = [c for c in filler_suara if c["mulai"] >= L0 - 0.02 and c["akhir"] <= R0 + 0.02]
        kelas = akhir_kalimat(p["w"])
        lo_j, hi_j, T = JEDA[kelas]
        celah = R0 - L0
        if not dibuang and not fsu and celah <= hi_j:
            continue
        f_awal = f_akhir = None
        if dibuang:
            f_awal = min(en.awal_akustik(dibuang[0], L0), dibuang[0]["s"])
            f_akhir = max(en.akhir_akustik(dibuang[-1], R0), dibuang[-1]["e"])
        for c in fsu:
            f_awal = c["mulai"] if f_awal is None else min(f_awal, c["mulai"])
            f_akhir = c["akhir"] if f_akhir is None else max(f_akhir, c["akhir"])
        if f_awal is not None:
            f_awal, f_akhir = max(f_awal, L0 + 0.02), min(f_akhir, R0 - 0.02)
        pil = pilih_potong(en, snap, frame, L0, R0, f_awal, f_akhir, T)
        if pil is None:
            if dibuang:
                ragu.append({"jenis": "sambungan_rapat", "t": L0, "confidence": 0.3, "cek": True,
                             "alasan": f"kata dibuang di antara '{p['w']}' dan '{q['w']}' tanpa ruang potong; TIDAK dipotong"})
            continue
        out_t, in_t, jeda_baru, sunyi = pil
        # pengaman: bunyi keras di rentang buang yang tidak dijelaskan kata dibuang/filler = ucapan; jangan dibuang
        terjelaskan = 0.0 if f_awal is None else en.keras_dtk(max(out_t, f_awal - 0.05), min(in_t, f_akhir + 0.05))
        liar = en.keras_dtk(out_t, in_t) - terjelaskan
        if liar > 0.03:
            ragu.append({"jenis": "bunyi_di_jeda", "t": out_t, "confidence": 0.3, "cek": True,
                         "alasan": f"{liar:.2f} dtk bunyi keras di celah '{p['w']}' -> '{q['w']}' tanpa kata Whisper; "
                                   "TIDAK dipotong (kata tertelan? dengar)"})
            continue
        if not dibuang and not fsu and in_t - out_t < MIN_BUANG - 1e-9:
            continue
        jenis, conf, alasan, catatan = [], 1.0, [], []
        for k in dibuang:
            inf = buang.get(k["i"])
            if inf:
                if inf["jenis"] not in jenis: jenis.append(inf["jenis"])
                conf = min(conf, inf["confidence"])
                if inf["alasan"] not in alasan: alasan.append(inf["alasan"])
        for c in fsu:
            if "filler" not in jenis: jenis.append("filler")
            conf = min(conf, c["confidence"])
            alasan.append(f"bunyi tanpa kata {c['mulai']:.2f}-{c['akhir']:.2f} ({c['level_db']} dB, p75 ucapan {c['p75_ucapan']}, stabil {c['stabil']})")
        if celah > hi_j:
            jenis.append("jeda")
            alasan.append(f"jeda {kelas} {celah:.2f} dtk > {hi_j} -> {jeda_baru:.2f}")
            conf = min(conf, 0.95)
        if not sunyi:
            catatan.append("titik potong tidak sepenuhnya sunyi (crossfade menutupi; dengar)")
        if jeda_baru < lo_j - 0.05:
            catatan.append(f"jeda hasil {jeda_baru:.2f} < {lo_j} (ruang sunyi kurang)")
        potong.append({"mulai": round(out_t, 6), "akhir": round(in_t, 6), "jenis": jenis or ["jeda"],
                       "confidence": round(conf, 2), "alasan": "; ".join(alasan), "catatan": catatan,
                       "kiri": p["i"], "kanan": q["i"], "kata_dibuang": [k["i"] for k in dibuang],
                       "jeda_sumber": round(celah, 3), "jeda_hasil": round(jeda_baru, 3)})

    # 4b. jangan menyisakan klip sangat pendek di antara dua potongan (dua jump cut beruntun): batalkan potongan jeda murni
    def murni(c):
        return c["jenis"] == ["jeda"] and not c["kata_dibuang"]
    ubah = True
    while ubah:
        ubah = False
        for a, b in zip(potong, potong[1:]):
            if b["mulai"] - a["akhir"] < MIN_KLIP:
                calon = [c for c in (a, b) if murni(c)]
                if calon:
                    potong.remove(min(calon, key=lambda c: c["akhir"] - c["mulai"]))
                    ubah = True
                    break

    # 5. kepala dan ekor (kata yang dibuang sebelum kata pertama / setelah kata terakhir ikut terbuang)
    first, last = kept[0], kept[-1]
    R0 = en.awal_akustik(first, kata[first["i"] - 1]["e"] if first["i"] > 0 else 0.0, kepala=first["i"] == 0)
    lo_h = kata[first["i"] - 1]["e"] if first["i"] > 0 else 0.0
    c = [t for t in kandidat_frame(snap, max(lo_h, R0 - 0.5), R0 - PRE, frame) if en.sunyi_titik(t)]
    head = min(c, key=lambda t: abs(t - (R0 - AWAL_SISA))) if c else max(0.0, snap(R0 - AWAL_SISA, "bawah"))
    hi_t = kata[last["i"] + 1]["s"] if last["i"] + 1 < len(kata) else en.dur
    L0 = en.akhir_akustik(last, hi_t)
    c = [t for t in kandidat_frame(snap, L0 + TAIL, min(hi_t, L0 + 2 * EKOR_SISA), frame) if en.sunyi_titik(t)]
    tail = min(c, key=lambda t: abs(t - (L0 + EKOR_SISA))) if c else snap(min(hi_t, L0 + EKOR_SISA), "bawah")
    tail = min(tail, snap(en.dur, "bawah"))
    klip, cur = [], head
    for c in potong:
        klip.append((cur, c["mulai"])); cur = c["akhir"]
    klip.append((cur, tail))
    klip = [(round(a, 6), round(b, 6)) for a, b in klip if b - a >= frame - 1e-9]

    # 6. kata yang menelan sunyi di TENGAH-nya (>= 0,15 dtk = cut_check --max-inner): mungkin menelan take/filler
    for k in kept:
        if k["e"] - k["s"] <= MAKS_KATA:
            continue
        a, b = int(en.awal_akustik(k, k["s"] - 0.2) / HOP), int(en.akhir_akustik(k, k["e"] + 0.2) / HOP)
        diam = en.db[a:b] < en.ambang
        run, best = 0, 0
        for v in diam:
            run = run + 1 if v else 0; best = max(best, run)
        if best * HOP >= 0.15:
            ragu.append({"jenis": "kata_panjang", "t": k["s"], "confidence": 0.5, "cek": True,
                         "alasan": f"'{k['w']}' {k['e'] - k['s']:.2f} dtk berisi sunyi {best * HOP:.2f} dtk di tengah: "
                                   "mungkin menelan take/jeda (transkrip ulang jendela ini, rakitan_cek sumber)"})
    # take ragu yang take lamanya sudah terbuang oleh potongan lain tidak perlu dicek lagi
    terbuang = {n for c in potong for n in c["kata_dibuang"]}
    for r in ragu:
        if r.get("lama") and sum(n in terbuang for n in r["lama"]) >= len(r["lama"]) / 2:
            r["cek"] = False
            r["alasan"] += " (take lama sudah terbuang oleh potongan lain)"
    tepi = [{"bagian": "kepala", "mulai": 0.0, "akhir": head, "kata_dibuang": [k["i"] for k in kata[:first["i"]]]},
            {"bagian": "ekor", "mulai": tail, "akhir": en.dur, "kata_dibuang": [k["i"] for k in kata[last["i"] + 1:]]}]
    for t in tepi:
        inf = [buang[i] for i in t["kata_dibuang"] if i in buang]
        t["jenis"] = sorted({b["jenis"] for b in inf}) or ["tepi"]
        t["confidence"] = min([b["confidence"] for b in inf], default=1.0)
        t["alasan"] = "; ".join(dict.fromkeys(b["alasan"] for b in inf)) or f"{t['bagian']} tanpa ucapan"
    return {"kata": kata, "buang": buang, "potong": potong, "klip": klip, "energi": en, "ragu": ragu, "takes": takes,
            "filler_suara": filler_suara, "kepala": head, "ekor": tail, "tepi": tepi}
