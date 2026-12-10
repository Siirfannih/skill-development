#!/usr/bin/env python3
"""turunkan_cue.py: events.json + sfx_katalog.json + spec/sfx-kelas.json -> cues.json. cues.json DILARANG ditulis tangan.

Aturan yang dipaksakan (E §6.2/§6.3, KEPUTUSAN-IRFAN #1/#1b):
  - waktu SFX hanya dari event; t_mulai = t_puncak - puncak_ms/pitch (acuan puncak) atau t_onset - onset_ms/pitch (acuan onset),
    pitch diputar sebagai varispeed (resample), maka offset di dalam berkas dibagi pitch;
    riser rata-akhir: t_mulai = t_potong - durasi berkas;
  - satu event = satu bunyi 'utama' (zoom-through boleh + riser, dinyatakan di kelas);
  - event kelas wajib (transisi, kamera, teks; objek di MG) tidak boleh tanpa SFX; kelas tak berbunyi (drift) tidak boleh diberi SFX;
  - kepadatan BUKAN batas (KEPUTUSAN #23, "one frame, one shot"): angka spec `kepadatan` dicetak sebagai PERINGATAN
    dan tidak pernah menolak cue. Satu-satunya batas fisik: berkas yang sama dua kali pada frame yang sama. Pemilih tetap
    mendahulukan varian yang belum dipakai >= berkas_sama_jeda_min_dtk (variasi), lalu jatuh ke batas fisik;
  - varian bergilir (tidak sama berturut-turut); pitch 1,0 (suara asli, KEPUTUSAN #26); rentang `pitch_variasi`
    kelas hanya dipakai bila editor memilih --variasi-pitch;
  - level = peran kelas di spec `hierarki` (aksen -3..0 dB, pengiring -8..-3 dB vs VO; kata kunci = aksen); mix_cues.py
    menjaga batas atas <= VO;
  - bunyi mengikuti jenis gerak (KEPUTUSAN #24): berkas goresan (kelas `gores`, atau `tick` bernama pensil/pena/tangan/
    gores/tulis/scribble/pencil/write/scratch) untuk event selain teks.tulis dan teks.tulis yang tween-nya memakai scale
    dicetak sebagai PERINGATAN (indera, bukan penolak); pemilih tidak memilih goresan untuk event selain teks.tulis
    selama ada berkas lain di kelas yang sama;
  - bahan katalog = bunyi sumber (KEPUTUSAN #28: batas integritas, bukan selera): potongan olahan per-cue (kolom katalog
    `olahan`, atau berkas bernama id cue seperti c-pb-ev-010.wav di katalog lama) dan berkas larangan pemilik (`dilarang`,
    guide/sfx/FAMILI.json) tidak pernah dipilih; --periksa menolak potongan olahan yang dipakai cue selain pemiliknya
    (R15: 27 potongan pembuka menutup 84 dari 163 cue) dan memberi PERINGATAN untuk berkas larangan;
  - gaya (opsional --gaya editorial_halus[,sinematik]): kandidat dengan `gaya` katalog itu didahulukan; tanpa yang cocok,
    kelas memakai semua kandidat dan --periksa mencetak PERINGATAN untuk cue bergaya lain (indera, bukan penolak);
  - `durasi` cue (panjang potongan yang diputar mixer) tidak pernah berakhir sebelum puncak berkas + ekor ukur
    (ukur.g3_terdengar.jendela_dtk, jendela yang dipakai mixer dan G3 untuk mengukur level di puncak), walau aturan
    kelas (mis. "durasi_gerak+0.1") lebih pendek. Tanpa ini mixer memotong whoosh sebelum puncaknya lalu menyetel level
    dari sisa yang hampir sunyi (R14: gain +112 dB). --periksa menolak cue yang melanggar.

Pemakaian:
  python turunkan_cue.py --events events.json --katalog sfx_katalog.json --keluar cues.json [--kelas spec/sfx-kelas.json]
  python turunkan_cue.py --periksa cues.json --events events.json --katalog sfx_katalog.json   (cek cues.json yang sudah ada)
Keluar 0 bila tidak ada pelanggaran; 1 bila ada (semua pelanggaran dicetak, cues.json TIDAK ditulis).
"""
import argparse, hashlib, json, math, os, re, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import katalog_sfx as ps  # noqa: E402  (pustaka kurasi: olahan, cue_olahan)

AKAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
KELAS_JSON = os.path.join(AKAR, "spec", "sfx-kelas.json")
EPS = 1e-6
RE_GORES = re.compile(r"pensil|pencil|tangan|(^|[^a-z])pen([^a-z]|$)|gores|tulis|scribbl|write|writing|scratch|spidol|marker|kapur|chalk", re.I)


def berkas_gores(nama, m):
    """berkas berbunyi goresan: kelas gores, atau tick yang namanya/path-nya menyebut alat tulis (katalog lama)."""
    if m.get("kelas") == "gores":
        return True
    return m.get("kelas") == "tick" and bool(RE_GORES.search(nama) or RE_GORES.search(os.path.basename(os.path.dirname(m.get("path", "")))))


def info_olahan(nama, m):
    """-> (alasan, id cue pemilik) bila berkas katalog = potongan olahan per-cue; (None, None) bila bukan.
    Kolom katalog `olahan` (katalog_sfx.py), atau nama berkas = id cue untuk katalog lama tanpa kolom itu."""
    o = m.get("olahan")
    if o:
        return o.get("alasan") or "olahan per-cue", o.get("cue")
    al = ps.olahan(nama)
    return (al, ps.cue_olahan(nama)) if al else (None, None)


def cek_olahan(cues, kat):
    """batas integritas: potongan olahan hanya untuk cue pemiliknya (tanpa pemilik: paling banyak satu cue)."""
    err, pakai = [], defaultdict(list)
    for c in cues:
        m = kat["berkas"].get(c.get("berkas"))
        if m and info_olahan(c["berkas"], m)[0]:
            pakai[c["berkas"]].append(c.get("id", "?"))
    for b in sorted(pakai):
        al, pemilik = info_olahan(b, kat["berkas"][b])
        ids = pakai[b]
        salah = [i for i in ids if i != pemilik] if pemilik else ids[1:]
        if salah:
            err.append(f"potongan olahan {b} ({al}) dipakai {len(salah)} cue selain " + (f"pemiliknya {pemilik}" if pemilik else "cue pertama")
                       + f": {', '.join(salah[:6])}{' ...' if len(salah) > 6 else ''}. Fade dan panjangnya dibuat untuk satu gerak; "
                       "pakai berkas sumbernya (kolom asal katalog) lewat katalog lalu turunkan ulang")
    return err


# ---------- spesifikasi kelas ----------
def muat_kelas(path=KELAS_JSON):
    spec = json.load(open(path))
    alias = {}
    for k, v in spec["kelas_event"].items():
        alias[k] = k
        for a in v.get("alias", []):
            alias[a] = k
    spec["_alias"] = alias
    return spec


def kanonik(spec, kelas):
    return spec["_alias"].get(kelas)


def segmen_di(t, segmen):
    for s in segmen:
        if s["t0"] - EPS <= t < s["t1"] - EPS:
            return s["jenis"]
    return segmen[-1]["jenis"] if segmen and t >= segmen[-1]["t1"] - EPS else None


def wajib_menurut_spec(prof, seg, ev):
    if not prof.get("berbunyi"):
        return False
    if seg in prof.get("segmen_wajib", []):
        return True
    if prof.get("wajib_bila") == "kt_tick == 'per-word'" and ev.get("kt_tick") == "per-word":
        return True
    return False


def fps_dari(prof, fps):
    """jendela offset kelas dalam detik."""
    if "offset_f" in prof:
        a, b = prof["offset_f"]; return a / fps, b / fps
    if "offset_ms" in prof:
        a, b = prof["offset_ms"]; return a / 1000.0, b / 1000.0
    return 0.0, 0.0


# ---------- validasi events ----------
def validasi_events(ev, spec):
    err = []
    for k in ("fps", "durasi", "segmen", "events"):
        if k not in ev:
            err.append(f"events.json tanpa '{k}'")
    if err:
        return err
    fps = ev["fps"]
    seg = sorted(ev["segmen"], key=lambda s: s["t0"])
    for s in seg:
        if s.get("jenis") not in spec["segmen_jenis"]:
            err.append(f"segmen {s} jenis tidak dikenal")
    ids = set()
    for e in ev["events"]:
        for k in ("id", "frame", "t", "kelas", "lapis", "wajib_bunyi", "sumber"):
            if k not in e:
                err.append(f"event {e.get('id', '?')}: tanpa '{k}'")
        if any(k not in e for k in ("id", "frame", "t", "kelas", "lapis", "wajib_bunyi")):
            continue
        if e["id"] in ids:
            err.append(f"event {e['id']}: id ganda")
        ids.add(e["id"])
        if abs(e["t"] - e["frame"] / fps) > 0.5 / fps + EPS:
            err.append(f"event {e['id']}: t={e['t']} tidak sama dengan frame/fps={e['frame'] / fps:.4f}")
        kk = kanonik(spec, e["kelas"])
        if not kk:
            err.append(f"event {e['id']}: kelas '{e['kelas']}' tidak ada di sfx-kelas.json"); continue
        prof = spec["kelas_event"][kk]
        if prof["lapis"] != e["lapis"]:
            err.append(f"event {e['id']}: lapis '{e['lapis']}' bukan lapis kelas {kk} ('{prof['lapis']}')")
        sj = segmen_di(e["t"], seg)
        if sj is None:
            err.append(f"event {e['id']}: t={e['t']} di luar semua segmen"); continue
        if wajib_menurut_spec(prof, sj, e) and not e["wajib_bunyi"]:
            err.append(f"event {e['id']} ({kk}, {sj}) t={e['t']:.3f}: wajib_bunyi=false padahal kelas ini WAJIB berbunyi "
                       f"di segmen {sj} (KEPUTUSAN #1b / E §6.3)")
        if not prof.get("berbunyi") and (e["wajib_bunyi"] or e.get("bunyi")):
            err.append(f"event {e['id']} ({kk}): kelas tak berbunyi diberi wajib_bunyi/bunyi")
    return err


# ---------- pemilihan berkas ----------
class Pemilih:
    def __init__(self, kat, spec, fps=24.0, gaya=None):
        self.kat = kat["berkas"]; self.spec = spec; self.fps = fps; self.gaya = list(gaya or [])
        self.idx = defaultdict(int); self.akhir = {}; self.pakai = defaultdict(list)
        self.grup_gerak = None; self.err = []; self.catatan = []

    def tersisih(self, nama, m):
        """bukan bahan pilihan: potongan olahan per-cue atau larangan pemilik."""
        return bool(info_olahan(nama, m)[0] or m.get("dilarang"))

    def kandidat(self, kelas_sfx):
        c = sorted(n for n, m in self.kat.items() if m["kelas"] in kelas_sfx and not self.tersisih(n, m))
        if self.gaya and c:
            g = [n for n in c if self.kat[n].get("gaya") in self.gaya]
            if g:
                return g
            cat = f"gaya: kelas {sorted(kelas_sfx)} tanpa berkas bergaya {self.gaya} di katalog; dipakai yang ada " \
                  f"({sorted({self.kat[n].get('gaya', '?') for n in c})}). Dengarkan, atau cari berkas yang sifatnya cocok"
            if cat not in self.catatan:
                self.catatan.append(cat)
        return c

    def tersisih_kelas(self, kelas_sfx):
        return sorted(n for n, m in self.kat.items() if m["kelas"] in kelas_sfx and self.tersisih(n, m))

    def bebas(self, nama, t, jeda=None):
        """jeda None = batas fisik (berkas sama tidak dua kali dalam satu frame); angka = preferensi variasi."""
        if jeda is None:
            return all(abs(t - u) >= 1.0 / self.fps - 1e-6 for u in self.pakai[nama])
        # margin 0,5 ms: cues ditulis dibulatkan 4 desimal; cek_kepadatan menghitung ulang t_bunyi dari angka bulat itu
        return all(abs(t - u) >= jeda + 5e-4 for u in self.pakai[nama])

    def pilih(self, kunci, cands, t, urut_durasi=None, ke_bunyi=None):
        """t = titik acuan event; ke_bunyi(nama) = geser dari t ke puncak bunyi berkas itu di timeline (t_bunyi).
        Jeda berkas sama diukur pada t_bunyi, acuan yang sama dengan cek_kepadatan (jepit t_mulai ke 0 tidak menggeser t_bunyi)."""
        ke_bunyi = ke_bunyi or (lambda n: 0.0)
        if not cands:
            return None
        if urut_durasi is not None:  # whoosh: panjang terdekat dulu
            cands = sorted(cands, key=lambda n: (abs(self.kat[n]["durasi"] - urut_durasi), n))
            urutan = cands
        else:
            i = self.idx[kunci] % len(cands)
            urutan = cands[i:] + cands[:i]
        jeda = self.spec["kepadatan"]["berkas_sama_jeda_min_dtk"]
        for j in (jeda, None):  # dulu: varian yang belum dipakai >= jeda (variasi); lalu batas fisik saja
            for n in urutan:
                if n == self.akhir.get(kunci) and len(cands) > 1:
                    continue
                if self.bebas(n, t + ke_bunyi(n), j):
                    self.idx[kunci] += 1; self.akhir[kunci] = n; self.pakai[n].append(t + ke_bunyi(n))
                    return n
            if len(cands) == 1 and self.bebas(cands[0], t + ke_bunyi(cands[0]), j):
                n = cands[0]; self.idx[kunci] += 1; self.akhir[kunci] = n; self.pakai[n].append(t + ke_bunyi(n))
                return n
        return None


def pitch_untuk(prof, kk, ev, nomor, variasi=False):
    lo, hi = prof.get("pitch_variasi", prof.get("pitch", [1.0, 1.0])) if variasi else prof.get("pitch", [1.0, 1.0])
    if lo == hi:
        return lo
    if prof.get("pitch_menurut") == "skala" and ev.get("skala"):
        s0, s1 = ev["skala"]
        r = min(1.0, abs(math.log(max(s1, 1e-3) / max(s0, 1e-3))) / math.log(1.30))
        return round(hi - (hi - lo) * r, 3)
    if prof.get("pitch_menurut") == "urutan_grid" and "urutan_grid" in ev:
        return round(min(hi, lo + 0.017 * ev["urutan_grid"]), 3)
    pola = [0.0, 0.5, -0.5, 1.0, -1.0]
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    return round(mid + half * pola[nomor % len(pola)], 3)


def ekor_puncak(spec):
    """detik sesudah puncak yang wajib ikut diputar: jendela ukur level di puncak (G3; mixer memakai jendela yang sama)."""
    return float(spec.get("ukur", {}).get("g3_terdengar", {}).get("jendela_dtk", 0.08))


def durasi_min_puncak(puncak_ms, pitch, dalam, dur_berkas, ekor):
    """durasi potongan (detik timeline) minimal supaya puncak + ekor ikut diputar; dibatasi sisa berkas."""
    pit = pitch or 1.0
    return max(0.0, min(dur_berkas / pit - dalam, puncak_ms / 1000.0 / pit - dalam + ekor))


def durasi_untuk(prof, ev, dur_berkas, d_min=0.0):
    d = prof.get("durasi")
    if d == "durasi_gerak+0.1":
        x = min(dur_berkas, ev.get("durasi_gerak", 0.25) + 0.1)
    elif d == "durasi_gerak":
        x = min(dur_berkas, max(ev.get("durasi_gerak", 0.4), 0.05))
    else:
        x = min(dur_berkas, prof.get("ekor_maks_dtk", prof.get("durasi_dtk", [0, dur_berkas])[1]))
    # dibulatkan KE ATAS ke ms supaya pembulatan tidak memotong ekor yang baru dijamin
    return math.ceil(max(x, d_min) * 1000 - 1e-6) / 1000.0


# ---------- penurunan ----------
def level_untuk(spec, prof, ev=None):
    """(peran, rentang dB vs VO): peran kelas dari spec hierarki; kata kunci = aksen."""
    h = spec.get("hierarki", {})
    peran = "aksen" if (ev or {}).get("kata_kunci") else prof.get("peran")
    if peran in ("aksen", "pengiring") and peran in h:
        return peran, list(h[peran])
    return prof.get("peran", "-"), list(prof["level_db_vs_vo"])


def turunkan(ev, kat, spec, variasi_pitch=False, peringatan=None, gaya=None):
    err = validasi_events(ev, spec)
    if err:
        return [], err
    fps = ev["fps"]; seg = sorted(ev["segmen"], key=lambda s: s["t0"])
    pm = Pemilih(kat, spec, fps, gaya)
    cues = []; nomor = defaultdict(int)
    pakai_kelas = defaultdict(set)
    whoosh = [n for n, m in kat["berkas"].items() if m["kelas"] == "whoosh"]
    if whoosh:
        g = defaultdict(list)
        for n in whoosh:
            g[kat["berkas"][n]["varian_grup"]].append(n)
        pm.grup_gerak = sorted(g, key=lambda k: (-len(g[k]), k))[0]
    for e in sorted(ev["events"], key=lambda x: (x["t"], x["id"])):
        kk = kanonik(spec, e["kelas"]); prof = spec["kelas_event"][kk]
        if not (e["wajib_bunyi"] or e.get("bunyi")):
            continue
        sj = segmen_di(e["t"], seg)
        sfx = list(prof["sfx"])
        if e.get("kata_kunci") and prof.get("sfx_kata_kunci"):
            kk_c = pm.kandidat(prof["sfx_kata_kunci"])
            sfx = prof["sfx_kata_kunci"] if kk_c else sfx
        cands = pm.kandidat(sfx)
        if kk != "teks.tulis":  # bunyi mengikuti jenis gerak: goresan hanya untuk animasi menulis, selama ada pilihan lain
            cands = [n for n in cands if not berkas_gores(n, kat["berkas"][n])] or cands
        if kk == "transisi.gerak" and pm.grup_gerak:
            cands = [n for n in cands if kat["berkas"][n]["varian_grup"] == pm.grup_gerak] or cands
        basis = (e.get("v_max_frame", e["frame"]) if prof.get("titik") == "v_max" else e["frame"]) / fps
        lo, hi = fps_dari(prof, fps)
        target = basis + (lo + hi) / 2
        urut = (e.get("durasi_gerak", 0.25) + 0.1) if kk == "transisi.gerak" else None
        pit = pitch_untuk(prof, kk, e, nomor[kk], variasi_pitch)  # tidak bergantung berkas: dihitung dulu supaya t_bunyi tiap kandidat diketahui
        ke_bunyi = (lambda n: 0.0) if prof["acuan"] == "puncak" else \
            (lambda n: (kat["berkas"][n]["puncak_ms"] - kat["berkas"][n]["onset_ms"]) / 1000.0 / pit)
        nama = pm.pilih(kk + ("+kk" if e.get("kata_kunci") else ""), cands, target, urut, ke_bunyi)
        if not nama:
            sis = pm.tersisih_kelas(sfx)
            err.append(f"event {e['id']} ({kk}) t={e['t']:.3f}: tidak ada berkas katalog kelas {sfx} yang bisa dipakai "
                       f"(katalog kosong, atau semua varian sudah dipakai pada frame yang sama: batas fisik)"
                       + (f"; {len(sis)} berkas kelas ini disisihkan sebagai potongan olahan per-cue/larangan "
                          f"({', '.join(sis[:4])}): masukkan berkas sumbernya ke katalog" if sis else ""))
            continue
        m = kat["berkas"][nama]; pakai_kelas[kk].add(nama)
        # pitch = varispeed (resample): titik di dalam berkas bergeser menjadi ms / pitch
        geser = (m["puncak_ms"] if prof["acuan"] == "puncak" else m["onset_ms"]) / 1000.0 / pit
        t_mulai = target - geser; dalam = 0.0
        if t_mulai < 0:
            dalam, t_mulai = -t_mulai, 0.0
        peran, lv = level_untuk(spec, prof, e)
        cues.append({"id": f"c-{e['id']}", "event": e["id"], "bagian": "utama", "kelas_event": kk, "segmen": sj,
                     "kelas_sfx": m["kelas"], "berkas": nama, "varian_grup": m["varian_grup"],
                     "t_puncak": round(target, 4), "t_mulai": round(t_mulai, 4), "mulai_dalam_berkas": round(dalam, 4),
                     "puncak_ms": m["puncak_ms"], "onset_ms": m["onset_ms"], "acuan": prof["acuan"],
                     "level_target_db_vs_vo": round((lv[0] + lv[1]) / 2, 1), "level_rentang_db": lv, "peran": peran,
                     "durasi": durasi_untuk(prof, e, m["durasi"], durasi_min_puncak(m["puncak_ms"], pit, dalam, m["durasi"],
                                                                                    ekor_puncak(spec))), "pitch": pit,
                     "alasan": f"{kk} {e.get('sumber', '')} {e.get('teks', '')}".strip()})
        nomor[kk] += 1
        for bag, bp in prof.get("bagian_izin", {}).items():
            rc = pm.kandidat(bp["sfx"])
            if not rc:
                err.append(f"event {e['id']} ({kk}): katalog tanpa berkas kelas {bp['sfx']} untuk bagian '{bag}'"); continue
            dur_z = e.get("durasi_gerak", 0.5)
            rn = pm.pilih(kk + ":" + bag, rc, basis, dur_z,
                          lambda n: kat["berkas"][n]["puncak_ms"] / 1000.0 - kat["berkas"][n]["durasi"])
            if not rn:
                err.append(f"event {e['id']} ({kk}): semua berkas {bag} sudah dipakai pada frame yang sama (batas fisik)"); continue
            rm = kat["berkas"][rn]; t0 = basis - rm["durasi"]; d0 = 0.0
            if t0 < 0:
                d0, t0 = -t0, 0.0
            cues.append({"id": f"c-{e['id']}-{bag}", "event": e["id"], "bagian": bag, "kelas_event": kk, "segmen": sj,
                         "kelas_sfx": rm["kelas"], "berkas": rn, "varian_grup": rm["varian_grup"],
                         "t_puncak": round(basis, 4), "t_mulai": round(t0, 4), "mulai_dalam_berkas": round(d0, 4),
                         "puncak_ms": rm["puncak_ms"], "onset_ms": rm["onset_ms"], "acuan": "akhir",
                         "level_target_db_vs_vo": round(sum(bp["level_db_vs_vo"]) / 2, 1), "level_rentang_db": bp["level_db_vs_vo"],
                         "peran": bp.get("peran", "pengiring"),
                         "durasi": rm["durasi"], "pitch": 1.0, "alasan": f"{kk} {bag} berakhir di frame potong"})
    # varian minimum per kelas yang dipakai lebih sering dari jumlah variannya
    for kk, n_pakai in nomor.items():
        prof = spec["kelas_event"][kk]; tersedia = len(pm.kandidat(prof["sfx"]))
        if n_pakai >= prof.get("varian_min", 1) and tersedia < prof.get("varian_min", 1):
            if peringatan is not None:  # indera, bukan penolak: monoton = bunyi sama di posisi/level sama (references/audio-editor.md)
                peringatan.append(f"varian: kelas {kk} dipakai {n_pakai}x tetapi katalog hanya punya {tersedia} varian "
                                  f"(saran {prof['varian_min']}, E §6.3 anti-monoton); dengarkan apakah terasa berulang, "
                                  "tambah varian atau bedakan level/pan")
    err += pm.err
    if peringatan is not None:
        peringatan.extend(pm.catatan)
    cues.sort(key=lambda c: (c["t_mulai"], c["id"]))
    if not err:
        err += periksa({"cues": cues}, ev, kat, spec, sudah_valid=True, peringatan=peringatan, gaya=gaya)
    return cues, err


def t_bunyi(c):
    """waktu puncak bunyi di timeline (pitch = varispeed)."""
    return c["t_mulai"] - c.get("mulai_dalam_berkas", 0.0) + c["puncak_ms"] / 1000.0 / c.get("pitch", 1.0)


def cek_kepadatan(cues, spec, ev):
    """-> (err, peringatan). err hanya batas fisik: berkas sama dua kali dalam satu frame. Angka spec `kepadatan` lainnya
    = informasi untuk editor (KEPUTUSAN #23): dicetak sebagai PERINGATAN, tidak menolak."""
    err = []; kp = spec["kepadatan"]; seg = sorted(ev["segmen"], key=lambda s: s["t0"])
    info = []
    tb = sorted(((t_bunyi(c), c) for c in cues), key=lambda x: x[0])
    ts = [x[0] for x in tb]
    j = 0
    for i in range(len(ts)):
        while ts[i] - ts[j] >= 0.1 - EPS:
            j += 1
        if i - j + 1 > kp["maks_bunyi_per_100ms"]:
            info.append(f"kepadatan: {i - j + 1} bunyi dalam 100 ms di {ts[j]:.3f}-{ts[i]:.3f} dtk "
                       f"(maks {kp['maks_bunyi_per_100ms']}; event {', '.join(c['event'] for _, c in tb[j:i + 1])})")
    for s in seg:
        maks = kp["maks_cue_per_2dtk"][s["jenis"]]
        di = [t for t in ts if s["t0"] - EPS <= t < s["t1"]]
        j = 0
        for i in range(len(di)):
            while di[i] - di[j] >= 2.0 - EPS:
                j += 1
            if i - j + 1 > maks:
                info.append(f"kepadatan: {i - j + 1} cue dalam 2 dtk di {di[j]:.2f}-{di[i]:.2f} dtk segmen {s['jenis']} (maks {maks})")
                break
    wh = sorted(t_bunyi(c) for c in cues if c["kelas_sfx"] in kp["kelas_whoosh"])
    for a, b in zip(wh, wh[1:]):
        if b - a < 1.0 / kp["whoosh_maks_per_dtk"] - EPS:
            info.append(f"kepadatan: whoosh {a:.2f} dan {b:.2f} dtk berjarak < 1 dtk (maks {kp['whoosh_maks_per_dtk']}/dtk)")
    per = defaultdict(list)
    for c in cues:  # jeda berkas sama diukur pada puncak bunyi di timeline (t_bunyi), sama dengan Pemilih di turunkan()
        per[c["berkas"]].append(t_bunyi(c))
    fps = ev["fps"]
    for n, tt in per.items():
        tt.sort()
        for a, b in zip(tt, tt[1:]):
            if b - a < 1.0 / fps - EPS:
                err.append(f"fisik: berkas {n} dua kali dalam satu frame ({a:.3f} dan {b:.3f} dtk): dua salinan identik terdengar "
                           "sebagai satu bunyi lebih keras, bukan dua gerak; pilih varian lain")
            elif b - a < kp["berkas_sama_jeda_min_dtk"] - EPS:
                info.append(f"varian: berkas {n} diulang di {a:.2f} dan {b:.2f} dtk (jeda < {kp['berkas_sama_jeda_min_dtk']} dtk); "
                            "dengar apakah terasa berulang (posisi/level sama); variasi pan/level/varian membantu")
    kt = sorted(t_bunyi(c) for c in cues if c["kelas_event"] == "teks.kata_kinetik")
    jm = spec["kelas_event"]["teks.kata_kinetik"].get("jeda_min_dtk", 0)
    for a, b in zip(kt, kt[1:]):
        if b - a < jm - EPS:
            info.append(f"kepadatan: tick kata kinetik {a:.2f}/{b:.2f} dtk berjarak < {jm} dtk")
    return err, info


def periksa(doc, ev, kat, spec, sudah_valid=False, peringatan=None, gaya=None):
    """-> daftar pelanggaran (TOLAK). Temuan yang bersifat indera (kepadatan, bunyi vs jenis gerak) masuk `peringatan`
    (list) bila diberikan; tidak pernah menjadi pelanggaran."""
    info = []
    err = [] if sudah_valid else validasi_events(ev, spec)
    cues = doc.get("cues") if isinstance(doc, dict) else doc
    if not isinstance(cues, list):
        return err + ["cues.json tanpa daftar 'cues'"]
    evs = {e["id"]: e for e in ev["events"]}
    per_event = defaultdict(list)
    for c in cues:
        eid = c.get("event")
        if not eid or eid not in evs:
            err.append(f"cue {c.get('id', '?')} t={c.get('t_mulai', c.get('t', '?'))}: cue YATIM (tanpa event pemicu di events.json)")
            continue
        per_event[eid].append(c)
        kk = kanonik(spec, evs[eid]["kelas"]); prof = spec["kelas_event"][kk]
        if not prof.get("berbunyi"):
            err.append(f"cue {c.get('id')}: event {eid} kelas {kk} tidak berbunyi"); continue
        b = c.get("bagian", "utama")
        izin = prof.get("bagian_izin", {})
        if b != "utama" and b not in izin:
            err.append(f"cue {c.get('id')}: bagian '{b}' tidak diizinkan untuk {kk}")
        m = kat["berkas"].get(c.get("berkas"))
        if not m:
            err.append(f"cue {c.get('id')}: berkas '{c.get('berkas')}' tidak ada di katalog"); continue
        sah = izin[b]["sfx"] if b in izin else prof["sfx"] + prof.get("sfx_kata_kunci", [])
        if m["kelas"] not in sah:
            err.append(f"cue {c.get('id')}: berkas kelas '{m['kelas']}' bukan kelas SFX {kk} ({sah})")
        if m.get("dilarang"):
            info.append(f"larangan: cue {c.get('id')} memakai {c.get('berkas')} yang ada di daftar larangan pemilik ({m['dilarang']})")
        if gaya and m.get("gaya") and m["gaya"] not in gaya:
            info.append(f"gaya: cue {c.get('id')} ({c.get('berkas')}) bergaya {m['gaya']} (pusat {m.get('sifat', {}).get('pusat_hz', '?')} Hz, "
                        f">6 kHz {m.get('sifat', {}).get('tinggi_6k', '?')}), bukan {gaya}. Dengarkan di speaker HP: "
                        "bunyi dipilih dari sifatnya, bukan dari kata di nama berkas")
        if kk != "teks.tulis" and berkas_gores(c.get("berkas", ""), m):
            info.append(f"bunyi-gerak: cue {c.get('id')} ({c.get('berkas')}) = bunyi goresan pada event {eid} ({kk}) yang "
                        "tidak menulis. Goresan terdengar jujur hanya bila yang terlihat memang ditulis (write-on kiri ke kanan); "
                        "teks yang di-pop/geser lebih cocok tick/klik/pluck. Bila animasinya memang menulis, beri kelas teks.tulis")
        props = evs[eid].get("props") or []
        if kk == "teks.tulis" and any(p in props for p in ("scale", "scaleX", "scaleY")):
            info.append(f"bunyi-gerak: event {eid} berkelas teks.tulis tetapi tween-nya memakai {[p for p in props if 'scale' in p]} "
                        "(pop). Lihat lagi: apakah teks ini benar ditulis? Bila di-pop, kelasnya teks.blok_muncul dan bunyinya bukan goresan")
        for k in ("t_mulai", "t_puncak", "puncak_ms"):
            if not isinstance(c.get(k), (int, float)):
                err.append(f"cue {c.get('id')}: tanpa '{k}' angka"); break
        else:
            if c["puncak_ms"] != m["puncak_ms"]:
                err.append(f"cue {c['id']}: puncak_ms {c['puncak_ms']} beda dengan katalog {m['puncak_ms']}")
            dalam = c.get("mulai_dalam_berkas", 0.0)
            if b == "utama":
                geser = (m["puncak_ms"] if prof["acuan"] == "puncak" else m["onset_ms"]) / 1000.0 / c.get("pitch", 1.0)
                harus = c["t_puncak"] - geser
            else:
                harus = c["t_puncak"] - m["durasi"]
            if b == "utama" and isinstance(c.get("durasi"), (int, float)):
                dmin = durasi_min_puncak(m["puncak_ms"], c.get("pitch", 1.0), dalam, m["durasi"], ekor_puncak(spec))
                if c["durasi"] < dmin - 0.001:
                    err.append(f"cue {c['id']}: durasi {c['durasi']:.3f} dtk berakhir sebelum puncak berkas + ekor ukur "
                               f"({dmin:.3f} dtk; puncak_ms {m['puncak_ms']}): mixer akan memotong sebelum puncak dan level "
                               f"dihitung dari sisa yang hampir sunyi. Turunkan ulang cue")
            if abs((c["t_mulai"] - dalam) - harus) > 0.001:
                err.append(f"cue {c['id']}: t_mulai {c['t_mulai']:.4f} != t_puncak - offset berkas = {harus:.4f} "
                           f"(waktu bukan diturunkan dari puncak katalog)")
            fps = ev["fps"]
            basis = (evs[eid].get("v_max_frame", evs[eid]["frame"]) if prof.get("titik") == "v_max" else evs[eid]["frame"]) / fps
            lo, hi = fps_dari(prof, fps) if b == "utama" else (0.0, 0.0)
            if not (basis + lo - 0.001 <= c["t_puncak"] <= basis + hi + 0.001):
                err.append(f"cue {c['id']}: t_puncak {c['t_puncak']:.3f} di luar jendela kelas {kk} "
                           f"[{basis + lo:.3f}, {basis + hi:.3f}]")
    for eid, cs in per_event.items():
        utama = [c for c in cs if c.get("bagian", "utama") == "utama"]
        if len(utama) > 1:
            err.append(f"event {eid}: {len(utama)} cue untuk satu event ({', '.join(c.get('id', '?') for c in utama)}); "
                       "satu event = satu bunyi (E §6.2)")
    for e in ev["events"]:
        if e.get("wajib_bunyi") and e["id"] not in per_event:
            err.append(f"event {e['id']} ({e['kelas']}) t={e['t']:.3f}: wajib berbunyi tetapi tanpa cue (KEPUTUSAN #1b)")
    err += cek_olahan([c for c in cues if c.get("event") in evs], kat)
    e2, i2 = cek_kepadatan([c for c in cues if c.get("event") in evs and c.get("berkas") in kat["berkas"]
                            and isinstance(c.get("t_mulai"), (int, float))], spec, ev)
    err += e2; info += i2
    if peringatan is not None:
        peringatan.extend(info)
    return err


def md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--events", required=True)
    ap.add_argument("--katalog", required=True)
    ap.add_argument("--kelas", default=KELAS_JSON)
    ap.add_argument("--keluar")
    ap.add_argument("--periksa", metavar="CUES_JSON")
    ap.add_argument("--gaya", default="", help="gaya katalog yang didahulukan, koma (mis. editorial_halus,sinematik); kosong = semua")
    ap.add_argument("--variasi-pitch", action="store_true",
                    help="pakai rentang pitch_variasi kelas (bawaan: pitch 1,0 = suara asli, KEPUTUSAN #26)")
    a = ap.parse_args(argv)
    spec = muat_kelas(a.kelas); ev = json.load(open(a.events)); kat = json.load(open(a.katalog))
    gaya = [g.strip() for g in a.gaya.split(",") if g.strip()]
    if a.periksa:
        info = []
        err = periksa(json.load(open(a.periksa)), ev, kat, spec, peringatan=info, gaya=gaya)
        for x in info:
            print("PERINGATAN:", x)
        for x in err:
            print("TOLAK:", x)
        print(f"periksa {a.periksa}: {len(err)} pelanggaran")
        return 1 if err else 0
    if not a.keluar:
        ap.error("beri --keluar atau --periksa")
    info = []
    cues, err = turunkan(ev, kat, spec, a.variasi_pitch, info, gaya)
    for x in info:
        print("PERINGATAN:", x)
    for x in err:
        print("TOLAK:", x)
    if err:
        print(f"{len(err)} pelanggaran; {a.keluar} TIDAK ditulis")
        return 1
    doc = {"versi": 1, "sumber": {"events": os.path.abspath(a.events), "events_md5": md5(a.events),
                                  "katalog": os.path.abspath(a.katalog), "katalog_md5": md5(a.katalog),
                                  "kelas": os.path.abspath(a.kelas), "kelas_md5": md5(a.kelas),
                                  "alat": "scripts/audio/turunkan_cue.py"}, "cues": cues}
    json.dump(doc, open(a.keluar, "w"), indent=1, ensure_ascii=False)
    n = defaultdict(int)
    for c in cues:
        n[c["kelas_event"]] += 1
    print(f"{len(cues)} cue dari {sum(1 for e in ev['events'] if e['wajib_bunyi'] or e.get('bunyi'))} event -> {a.keluar}")
    for k in sorted(n):
        print(f"  {k:24s} {n[k]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
