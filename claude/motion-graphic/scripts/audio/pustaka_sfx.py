#!/usr/bin/env python3
"""pustaka_sfx.py: letak pustaka SFX kurasi, asal tiap berkas katalog, dan tanda potongan olahan per-cue.

Pustaka kurasi = bunyi yang sudah didengar dan dinamai pemilik (katalognya: guide/sfx/SFXIRFAN.md, EPIDEMIC.md, FAMILI.md).
Urutan akar (semua yang ada dipakai; berkas yang sama secara realpath dihitung sekali; md5 pertama yang ditemukan menang):
  1. MG_SFX_PUSTAKA  folder tambahan dipisah ':' (os.pathsep), mis. ~/sfx/Kenyset:~/sfx/Epidemic (Kenyset dan Epidemic tidak
                     ada di repo; pasang lewat env bila mesin punya)
  2. <repo>/Asset/musik  pustaka SFXIrfan yang ikut repo (35 berkas, md5 di guide/sfx/pustaka.md5.json), dicari relatif
                     terhadap lokasi skill yang sebenarnya (symlink ~/.claude/skills/motion-graphic diikuti). Nama foldernya
                     "musik" (folder milik pemilik), isinya SFX; ":" di nama asli Drive menjadi "_".
  3. lama            ~/sfx/{SFXIrfan,Kenyset,Epidemic} dan ~/work/sfx/{...}: hanya bila env TIDAK diset; SFXIrfan lama dilewati
                     bila Asset/musik ada (isinya sama).
Folder unduhan massal yang belum dipilih (mis. ~/sfx/myinstants) BUKAN pustaka kurasi. Sumber asli: Google Drive "Claude edit/sfx".

Asal berkas katalog (dipakai katalog_sfx.py; indera, bukan penolak):
  pustaka   md5 sama dengan berkas pustaka, atau path-nya di dalam akar pustaka
  turunan   salinan/potongan dari berkas pustaka: sidecar <berkas>.asal.json {"dari": path pustaka, "md5_sumber"}
            (sfx_potong.py --out menulisnya), atau isinya cocok dengan satu berkas pustaka (sidik selubung 3 pita)
  proyek    tidak terlacak ke pustaka (unduhan proyek, sintesis, hasil olah tanpa sidecar)
Potongan olahan per-cue (`olahan`): berkas yang dibuat untuk SATU cue (fade/ease dipanggang ke berkas karena mixer belum
punya otomasi gain), dikenali dari nama id cue turunkan_cue (c-<id event>[-bagian], mis. c-pb-ev-010.wav) atau sidecar
{"olahan": true, "cue": "<id cue>"}. Potongan seperti itu bukan bahan katalog: dipakai ulang di cue lain, fade dan
panjangnya ikut terbawa ke gerak yang lain (R15: 27 potongan pembuka menutup 84 dari 163 cue).

Pakai:
  python3 pustaka_sfx.py status [--json]      letak + jumlah berkas tiap akar; keluar 1 bila tidak ada akar berisi
  python3 pustaka_sfx.py asal BERKAS...       asal tiap berkas (md5/sidecar/isi)
"""
import argparse, hashlib, json, os, re, subprocess, sys

ENV = "MG_SFX_PUSTAKA"
AKAR_LAMA = tuple(f"{d}/{k}" for d in ("~/sfx", "~/work/sfx") for k in ("SFXIrfan", "Kenyset", "Epidemic"))
REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "..", ".."))
MANIFEST = os.path.join(REPO, "claude", "motion-graphic", "guide", "sfx", "pustaka.md5.json")


def akar_repo():
    """<repo>/Asset/musik dari lokasi berkas ini yang sebenarnya (realpath: symlink skill diikuti)."""
    return os.path.join(REPO, "Asset", "musik")
EKST = (".wav", ".flac", ".mp3", ".ogg", ".m4a", ".aif", ".aiff")
# id cue turunkan_cue = "c-" + id event (ev-001, pb-ev-010, klip-003) [+ "-" + bagian]; berkas bernama id cue = potongan per-cue
RE_OLAHAN = re.compile(r"^c-(?:[a-z0-9]+-)*(?:ev|klip)-\d+(?:-[a-z_]+)?$", re.I)
SIDIK_SR, SIDIK_HOP, SIDIK_N = 16000, 160, 512
PITA_SIDIK = ((20, 150), (150, 400), (400, 1000), (1000, 3000), (3000, 6000), (6000, 8000))
SIDIK_MIN_FRAME, SIDIK_COCOK, SIDIK_MAKS_DTK = 6, 0.95, 30.0
SIDIK_BALANS_DB = 4.0  # beda keseimbangan antar-pita (dB rms) maksimal pada posisi cocok: salinan/potongan/fade ~0-2 dB


def akar(env=None, repo=None):
    """-> (daftar akar yang ada, urut env > repo > lama; keterangan sumber). env None = baca os.environ."""
    val = os.environ.get(ENV, "") if env is None else env
    rp = akar_repo() if repo is None else repo
    ada_repo = os.path.isdir(rp)
    if val.strip():
        cand = [x for x in val.split(os.pathsep) if x.strip()] + [rp]
        sumber = f"{ENV}={val} + repo {rp}"
    else:
        lama = [x for x in AKAR_LAMA if not (ada_repo and os.path.basename(x) == "SFXIrfan")]
        cand = [rp] + lama
        sumber = f"repo {rp}" + (" (tidak ada)" if not ada_repo else "") + f" + lama {os.pathsep.join(lama)} ({ENV} tidak diset)"
    out, real = [], set()
    for c in cand:
        p = os.path.abspath(os.path.expanduser(c.strip()))
        if os.path.isdir(p) and os.path.realpath(p) not in real:  # ~/work/sfx/X sering symlink ke ~/sfx/X: satu akar
            out.append(p); real.add(os.path.realpath(p))
    return out, sumber


def daftar_berkas(roots):
    """berkas audio di semua akar (symlink diikuti); berkas yang sama (realpath) sekali. -> [(path, akar)]."""
    lihat, out = set(), []
    for r in roots:
        for d, _sub, fs in os.walk(r, followlinks=True):
            for f in sorted(fs):
                if not f.lower().endswith(EKST):
                    continue
                p = os.path.join(d, f); rp = os.path.realpath(p)
                if rp in lihat:
                    continue
                lihat.add(rp); out.append((p, r))
    return out


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def status(roots, sumber):
    files = daftar_berkas(roots)
    per = {}
    for p, r in files:
        per[r] = per.get(r, 0) + 1
    nama = {}
    for p, _ in files:
        nama.setdefault(os.path.basename(p).lower(), []).append(p)
    return {"sumber": sumber, "akar": roots, "berkas": len(files), "per_akar": per,
            "nama_ganda": sorted(k for k, v in nama.items() if len(v) > 1)}


def manifest(path=MANIFEST):
    try:
        return json.load(open(path, encoding="utf-8")).get("berkas", {})
    except (OSError, ValueError):
        return {}


def cek_manifest(rp=None, path=MANIFEST):
    """pustaka repo vs manifest md5 -> {berkas, cocok, beda: [...], hilang: [...], lebih: [...]}."""
    rp = akar_repo() if rp is None else rp
    man = manifest(path)
    ada = {f: md5(os.path.join(rp, f)) for f in sorted(os.listdir(rp)) if f.lower().endswith(EKST)} if os.path.isdir(rp) else {}
    return {"berkas": len(ada), "manifest": len(man), "cocok": sum(1 for f, h in ada.items() if man.get(f) == h),
            "beda": sorted(f for f, h in ada.items() if f in man and man[f] != h), "hilang": sorted(f for f in man if f not in ada),
            "lebih": sorted(f for f in ada if f not in man)}


def relatif(path, roots):
    rp = os.path.realpath(path)
    for r in roots:
        rr = os.path.realpath(r)
        if rp == rr or rp.startswith(rr + os.sep):
            label = "Asset/musik" if rr == os.path.realpath(akar_repo()) else os.path.basename(r.rstrip(os.sep))
            return os.path.join(label, os.path.relpath(rp, rr))
    return None


def baca_sidecar(path):
    p = path + ".asal.json"
    if not os.path.isfile(p):
        return None
    try:
        d = json.load(open(p, encoding="utf-8"))
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def olahan(nama, sidecar=None):
    """-> alasan (str) bila berkas adalah potongan olahan per-cue, selain itu None."""
    if sidecar and (sidecar.get("olahan") or sidecar.get("cue")):
        return f"sidecar .asal.json: olahan per-cue{(' ' + str(sidecar['cue'])) if sidecar.get('cue') else ''}"
    stem = os.path.splitext(os.path.basename(nama))[0]
    if RE_OLAHAN.match(stem):
        return f"nama = id cue ({stem}): potongan yang dibuat untuk satu cue"
    return None


def cue_olahan(nama, sidecar=None):
    """id cue pemilik potongan olahan (sidecar 'cue', atau nama berkas tanpa ekstensi)."""
    if sidecar and sidecar.get("cue"):
        return str(sidecar["cue"])
    stem = os.path.splitext(os.path.basename(nama))[0]
    return stem if RE_OLAHAN.match(stem) else None


# ---------- sidik isi: selubung log 3 pita, hop 10 ms ----------
def _baca(path, sr=SIDIK_SR, maks=None):
    import numpy as np
    cmd = ["ffmpeg", "-v", "error"] + (["-t", str(maks)] if maks else []) + ["-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode(errors="replace")[-200:])
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


def sidik(x, sr=SIDIK_SR):
    """-> matriks (n_pita, n_frame) energi dB per pita (lantai -80 dB relatif puncak berkas)."""
    import numpy as np
    if len(x) < SIDIK_N:
        x = np.pad(x, (0, SIDIK_N - len(x)))
    n = 1 + (len(x) - SIDIK_N) // SIDIK_HOP
    idx = np.arange(SIDIK_N)[None, :] + SIDIK_HOP * np.arange(n)[:, None]
    X = np.abs(np.fft.rfft(x[idx] * np.hanning(SIDIK_N), axis=1)) ** 2
    f = np.fft.rfftfreq(SIDIK_N, 1 / sr)
    B = np.stack([X[:, (f >= a) & (f < b)].sum(axis=1) for a, b in PITA_SIDIK])
    db = 10 * np.log10(B + 1e-14)
    return np.maximum(db, db.max() - 80.0)


def bagian_aktif(S, turun=30.0):
    """kolom yang energi totalnya >= puncak - turun dB (bagian yang terdengar; fade di tepi dibuang)."""
    import numpy as np
    tot = 10 * np.log10((10 ** (S / 10)).sum(axis=0))
    i = np.nonzero(tot >= tot.max() - turun)[0]
    return S[:, i[0]:i[-1] + 1] if len(i) else S


def beda_balans(q, seg):
    """rms (dB) beda keseimbangan antar-pita q vs seg setelah selisih level per frame dibuang (gain/fade tidak dihitung)."""
    import numpy as np
    d = q - seg
    d = d - d.mean(axis=0, keepdims=True)
    return float(np.sqrt((d ** 2).mean()))


def skor_cocok(q, ref):
    """NCC geser (rata-rata pita) potongan q di dalam ref -> (skor, geser frame) terbaik yang keseimbangan spektrumnya juga
    sama (beda_balans <= SIDIK_BALANS_DB). Selubung saja tidak cukup: semua bunyi yang meluruh berkorelasi tinggi.
    Tidak ada posisi yang lolos keduanya -> skor dibatasi di bawah SIDIK_COCOK. q lebih pendek dari ref."""
    import numpy as np
    m, n = q.shape[1], ref.shape[1]
    if m < SIDIK_MIN_FRAME or n < m:
        return -1.0, 0
    skor = np.zeros(n - m + 1)
    for b in range(q.shape[0]):
        a = q[b] - q[b].mean(); sa = np.sqrt((a ** 2).sum())
        r = ref[b]
        c = np.correlate(r, a, "valid")
        cs, cs2 = np.cumsum(np.r_[0, r]), np.cumsum(np.r_[0, r ** 2])
        s, s2 = cs[m:] - cs[:-m], cs2[m:] - cs2[:-m]
        sd = np.sqrt(np.maximum(s2 - s * s / m, 1e-12))
        skor += np.where(sa > 1e-6, c / (sd * sa + 1e-12), 0.0)
    skor /= q.shape[0]
    calon = [int(k) for k in np.argsort(-skor)[:8] if skor[k] >= SIDIK_COCOK]
    for k in calon:
        if beda_balans(q, ref[:, k:k + m]) <= SIDIK_BALANS_DB:
            return float(skor[k]), k
    k = int(np.argmax(skor))
    return (min(float(skor[k]), SIDIK_COCOK - 0.001) if calon else float(skor[k])), k


class Indeks:
    """indeks pustaka sekali per jalan: md5 -> path; sidik (lazy) untuk pencocokan isi."""

    def __init__(self, roots):
        self.roots = roots; self.files = daftar_berkas(roots)
        self.md5 = {}
        for p, _ in self.files:
            self.md5.setdefault(md5(p), p)
        self._sidik = None

    def sidik_semua(self):
        if self._sidik is None:
            self._sidik = []
            for p, _ in self.files:
                try:
                    self._sidik.append((p, sidik(_baca(p, maks=SIDIK_MAKS_DTK))))
                except Exception:  # berkas rusak di pustaka: dilewati, status() tetap menghitungnya
                    continue
        return self._sidik

    def cocok_isi(self, path):
        """-> (path pustaka, skor) bila isi berkas = potongan/salinan satu berkas pustaka, selain itu (None, skor terbaik)."""
        q = bagian_aktif(sidik(_baca(path)))
        best = (None, -1.0)
        for p, S in self.sidik_semua():
            s, _ = skor_cocok(q, S)
            if s > best[1]:
                best = (p, s)
        return best if best[1] >= SIDIK_COCOK else (None, best[1])

    def asal(self, path, md5_berkas=None, isi=True):
        """-> dict asal {jenis, pustaka, md5_sumber, dasar, skor?}."""
        h = md5_berkas or md5(path)
        rel = lambda p: relatif(p, self.roots) or p  # noqa: E731
        if h in self.md5:
            return {"jenis": "pustaka", "pustaka": rel(self.md5[h]), "md5_sumber": h, "dasar": "md5"}
        r = relatif(path, self.roots)
        if r:
            return {"jenis": "pustaka", "pustaka": r, "md5_sumber": h, "dasar": "path"}
        sc = baca_sidecar(path)
        if sc and sc.get("dari"):
            src = os.path.expanduser(str(sc["dari"]))
            ms = sc.get("md5_sumber")
            ok = (ms in self.md5) if ms else (os.path.isfile(src) and relatif(src, self.roots) is not None)
            return {"jenis": "turunan" if ok else "proyek", "pustaka": rel(self.md5[ms]) if ms in self.md5 else (relatif(src, self.roots) or src),
                    "md5_sumber": ms, "dasar": "sidecar" + ("" if ok else " (sumber tidak ada di pustaka)")}
        if isi and self.files:
            try:
                p, s = self.cocok_isi(path)
            except Exception:
                p, s = None, -1.0
            if p:
                return {"jenis": "turunan", "pustaka": rel(p), "md5_sumber": None, "dasar": "isi", "skor": round(s, 3)}
        return {"jenis": "proyek", "pustaka": None, "md5_sumber": None, "dasar": "tidak terlacak"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status"); s.add_argument("--json", action="store_true")
    sub.add_parser("manifest", help="tulis ulang guide/sfx/pustaka.md5.json dari <repo>/Asset/musik (setelah pemilik menambah berkas)")
    s2 = sub.add_parser("asal"); s2.add_argument("berkas", nargs="+"); s2.add_argument("--tanpa-isi", action="store_true")
    a = ap.parse_args(argv)
    roots, sumber = akar()
    if a.cmd == "manifest":
        rp = akar_repo()
        ber = {f: md5(os.path.join(rp, f)) for f in sorted(os.listdir(rp)) if f.lower().endswith(EKST)}
        json.dump({"keterangan": "md5 pustaka SFXIrfan di <repo>/Asset/musik; dibangkitkan scripts/audio/pustaka_sfx.py manifest",
                   "berkas": ber}, open(MANIFEST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{len(ber)} berkas -> {MANIFEST}")
        return 0
    if a.cmd == "status":
        st = status(roots, sumber); st["manifest"] = cek_manifest()
        if a.json:
            print(json.dumps(st, ensure_ascii=False, indent=1))
        else:
            print(f"pustaka SFX kurasi: {sumber}")
            if not roots:
                print("  TIDAK ADA: tidak satu pun akar ada di mesin ini. Pustaka SFXIrfan ikut repo di Asset/musik (git pull / checkout "
                      f"lengkap); pustaka tambahan lewat {ENV}. Tanpa itu katalog proyek dibangun dari bunyi yang tidak terkurasi")
            for r in roots:
                n = st["per_akar"].get(r, 0)
                print(f"  {r}: {n} berkas audio" + ("" if n else "  KOSONG"))
            m = st["manifest"]
            print(f"  repo Asset/musik vs guide/sfx/pustaka.md5.json: {m['berkas']} berkas, md5 cocok {m['cocok']}/{m['manifest']}"
                  + (f", beda {len(m['beda'])} ({', '.join(m['beda'][:3])})" if m["beda"] else "")
                  + (f", hilang {len(m['hilang'])} ({', '.join(m['hilang'][:3])})" if m["hilang"] else "")
                  + (f", tak tercatat {len(m['lebih'])}" if m["lebih"] else ""))
            if st["nama_ganda"]:
                print(f"  nama berkas ganda antar-folder: {len(st['nama_ganda'])} (mis. {st['nama_ganda'][0]}); katalog memakai nama berkas sebagai kunci")
        m = st["manifest"]
        return 0 if st["berkas"] and not (m["beda"] or m["hilang"]) else 1
    idx = Indeks(roots)
    for f in a.berkas:
        sc = baca_sidecar(f)
        print(f"{f}: {json.dumps(idx.asal(f, isi=not a.tanpa_isi), ensure_ascii=False)}"
              + (f"  OLAHAN: {olahan(f, sc)}" if olahan(f, sc) else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
