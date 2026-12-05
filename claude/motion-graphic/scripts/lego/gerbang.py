#!/usr/bin/env python3
"""Gerbang final teknis: lima cek yang menolak tanpa sakelar advisory (Irfan 5 Des 2026, audit case01; SUMBER.md).

Dijalankan lewat compose.py:
  python3 compose.py --gerbang lego.json --video final.mp4 --refspec REF-SPEC.md [--json laporan.json] [--kerja DIR]
  python3 compose.py --gerbang --video final.mp4 --refspec REF-SPEC.md     # bukan lego (Remotion langsung)
compose.py lego.json (render penuh) menjalankan gerbang ini sendiri di akhir; PASS hanya bila semua cek lulus.
Keluar 1 bila ada temuan. Tidak ada KETAT, tidak ada lewati: penilaian selera tetap di mata (JURI.md), bukan di sini.

Cek (alat yang sudah ada, dirangkai; parameter dari blok ```gerbang di REF-SPEC.md, lihat references/bedah-referensi.md §9):
  1 seragam  : blackdetect pada video dan pada negate (frame seragam hitam / putih), pic_th 0,998, pix_th 0,10,
               lebih lama dari `seragam_maks_dtk` (bawaan 1,0 dtk). Hanya frame yang benar-benar polos; kanvas putih berisi
               (UI kecil, logo, PiP) TIDAK terbedakan dari kosong dengan ukuran ini (kalibrasi case01 vs kiblat Zeel).
  2 wajah    : `talking_head: ya` -> dasar_kamera.py (lapisan `kartu_wajah` menjauh 40 px dari wajah, diukur dari kotak
               kartu; kamera diam > `kamera_diam_maks`).
               Hanya lego (lapisan terpisah); bukan lego = INFO "tidak berlaku" dengan alasan tercetak (bukan lulus diam-diam).
  3 lapisan  : base_pts.py + cek_master.py; jumlah frame src tiap lapisan = durasi di lapisan.json (rencana render);
               frame yang direncanakan tertutup lapisan harus tertutup di master. Hanya lego.
  4 musik    : `musik: ya` -> tiap trek di `musik_rencana` PAKAI (atau PAKAI + EQ) pada kategori `musik_profil` di
               `musik_profil_berkas` = profil PROYEK yang dikalibrasi dari stem musik kiblat (music_fit.py --calibrate
               --profiles <berkas proyek>; Irfan 6 Des 2026). references/music-profiles.json global tidak dipakai gerbang
               dan tidak ditimpa: profil satu proyek tidak boleh mengubah proyek lain. Berkas tidak ada / tanpa `kalibrasi`
               = temuan berisi perintah kalibrasinya.
  5 sfx      : sfx_density.py pada video komposit, `--max-gap sfx_max_gap` dari kiblat (nilai besar sah untuk video tenang),
               cue `sfx_cue` (`tidak ada` = video tanpa SFX). Celah > max-gap yang berisi gerak = temuan.
Parameter wajib tidak dinyatakan = temuan "nyatakan di REF-SPEC", bukan dilewati.
"""
import json, math, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
PY = sys.executable
SERAGAM_PIC_TH, SERAGAM_PIX_TH, SERAGAM_MAKS = 0.998, 0.10, 1.0
YA, TIDAK = {"ya", "yes", "true", "1"}, {"tidak", "no", "false", "0"}
BLOK = re.compile(r"^```gerbang[ \t]*\n(.*?)^```", re.M | re.S)
WAJIB = ("talking_head", "musik", "sfx_cue", "sfx_max_gap")


def mmss(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def T(cek, pesan, t0=None, t1=None):
    return dict(cek=cek, t0=t0, t1=t1, pesan=pesan)


# ---------- REF-SPEC ----------
def baca_blok(teks):
    """Isi blok ```gerbang -> dict kunci: nilai (string, komentar # dibuang). None bila tidak ada blok."""
    m = BLOK.search(teks)
    if not m:
        return None
    out = {}
    for ln in m.group(1).splitlines():
        ln = ln.split("#", 1)[0].strip()
        if not ln or ":" not in ln:
            continue
        k, v = ln.split(":", 1)
        out[k.strip().lower()] = v.strip().strip('"').strip("'").strip("`")
    return out


def _bool(v):
    v = (v or "").strip().lower()
    return True if v in YA else False if v in TIDAK else None


def _angka(v):
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def parameter(refspec):
    """REF-SPEC.md -> (cfg, temuan). Path relatif ke folder REF-SPEC. Parameter wajib hilang/salah = temuan."""
    if not refspec or not os.path.exists(refspec):
        return None, [T("refspec", f"REF-SPEC tidak ada ({refspec}); nyatakan di REF-SPEC blok ```gerbang (talking_head, musik, sfx_cue, sfx_max_gap)")]
    with open(refspec, encoding="utf-8") as f:
        raw = baca_blok(f.read())
    if raw is None:
        return None, [T("refspec", f"{refspec}: blok ```gerbang tidak ada; nyatakan di REF-SPEC: talking_head, musik, sfx_cue, sfx_max_gap (templat: references/bedah-referensi.md §9)")]
    d = os.path.dirname(os.path.abspath(refspec))
    jalur = lambda v: v if os.path.isabs(v) else os.path.normpath(os.path.join(d, v))
    temuan, cfg = [], {}
    hilang = lambda k, arti: temuan.append(T("refspec", f"nyatakan di REF-SPEC: `{k}` ({arti})"))
    for k in WAJIB:
        if not raw.get(k):
            hilang(k, {"talking_head": "ya | tidak", "musik": "ya | tidak", "sfx_cue": "path cue SFX atau `tidak ada`",
                       "sfx_max_gap": "detik celah tanpa SFX terpanjang di kiblat"}[k])
    for k in ("talking_head", "musik"):
        if raw.get(k):
            b = _bool(raw[k])
            if b is None: temuan.append(T("refspec", f"`{k}: {raw[k]}` bukan ya/tidak"))
            cfg[k] = b
    if raw.get("sfx_max_gap"):
        g = _angka(raw["sfx_max_gap"])
        if g is None or g <= 0: temuan.append(T("refspec", f"`sfx_max_gap: {raw['sfx_max_gap']}` harus angka detik > 0 (0 = tanpa batas tidak sah)"))
        cfg["sfx_max_gap"] = g
    if raw.get("sfx_cue"):
        cfg["sfx_cue"] = None if raw["sfx_cue"].lower() in ("tidak ada", "-", "tidak") else jalur(raw["sfx_cue"])
    if cfg.get("talking_head"):
        g = _angka(raw.get("kamera_diam_maks"))
        if g is None or g <= 0: hilang("kamera_diam_maks", "detik kamera diam terpanjang yang sah, dari kiblat; wajib bila talking_head: ya")
        cfg["kamera_diam_maks"] = g
        k = raw.get("kartu_wajah")
        if not k: hilang("kartu_wajah", "pola id lapisan kartu yang wajib menjauh 40 px dari wajah, mis. `*` atau `b*,kt_*`; `tidak ada` bila kiblat membungkus wajah dengan teks; wajib bila talking_head: ya")
        cfg["kartu_wajah"] = None if (k or "").strip().lower() in ("tidak ada", "-", "tidak") else [p.strip() for p in (k or "").split(",") if p.strip()]
    if cfg.get("musik"):
        for k, arti in (("musik_rencana", "path rencana musik, mis. music_plan.json"),
                        ("musik_profil", "kategori di profil musik proyek, mis. fokus"),
                        ("musik_profil_berkas", "profil musik PROYEK yang dikalibrasi dari stem kiblat, mis. audio/music-profil.json")):
            if not raw.get(k): hilang(k, arti + "; wajib bila musik: ya")
        cfg["musik_rencana"] = jalur(raw["musik_rencana"]) if raw.get("musik_rencana") else None
        cfg["musik_profil"] = raw.get("musik_profil")
        cfg["musik_profil_berkas"] = jalur(raw["musik_profil_berkas"]) if raw.get("musik_profil_berkas") else None
        cfg["musik_vo"] = jalur(raw["musik_vo"]) if raw.get("musik_vo") else None
    s = raw.get("seragam_maks_dtk")
    cfg["seragam_maks_dtk"] = _angka(s) if s else SERAGAM_MAKS
    if cfg["seragam_maks_dtk"] is None: temuan.append(T("refspec", f"`seragam_maks_dtk: {s}` bukan angka"))
    return cfg, temuan


# ---------- cek 1: frame seragam ----------
def cek_seragam(video, maks):
    """Dua blackdetect paralel: video apa adanya (hitam) dan negate (putih). Satu proses ffmpeg tidak bisa membedakan
    log kedua instance, jadi dijalankan terpisah."""
    f = f"blackdetect=d={maks}:pic_th={SERAGAM_PIC_TH}:pix_th={SERAGAM_PIX_TH}"
    jalan = lambda vf: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vf", vf, "-an", "-f", "null", "-"],
                                      capture_output=True, text=True)
    with ThreadPoolExecutor(2) as ex:
        hasil = {"hitam": ex.submit(jalan, f), "putih": ex.submit(jalan, "negate," + f)}
        hasil = {k: v.result() for k, v in hasil.items()}
    temuan = []
    for warna, r in hasil.items():
        if r.returncode:
            return [T("cek1-seragam", f"blackdetect gagal membaca video: {r.stderr[-200:]}")]
        for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+) black_duration:([\d.]+)", r.stderr):
            temuan.append(T("cek1-seragam", f"frame {warna} seragam {float(m.group(3)):.1f} dtk (> {maks:g} dtk)", float(m.group(1)), float(m.group(2))))
    return sorted(temuan, key=lambda t: t["t0"])


# ---------- cek 3: lapisan tampil sesuai rencana ----------
def _jalan(args, **kw):
    return subprocess.run([PY, *args], capture_output=True, text=True, **kw)


def cek_lapisan(lego, L, base, kerja):
    import cek_master
    temuan = []
    fps = L["fps"]
    lp = os.path.join(base, "lapisan.json")
    rencana = {}
    if os.path.exists(lp):
        raw = json.load(open(lp, encoding="utf-8"))
        for e in (raw if isinstance(raw, list) else raw.get("lapisan", [])):
            if isinstance(e, dict) and "id" in e and "durasi" in e: rencana[e["id"]] = float(e["durasi"])
    for l in L.get("lapisan", []):
        if l.get("id") not in rencana: continue
        inf = cek_master.info_src(os.path.join(base, l["src"]))
        if not inf: continue
        n_src = inf["nb"] or round(inf["dur"] * fps)
        n_ren = round(rencana[l["id"]] * fps)
        if abs(n_src - n_ren) >= 1:
            temuan.append(T("cek3-lapisan", f"lapisan {l['id']}: src {n_src} frame, rencana lapisan.json {n_ren} frame ({n_src - n_ren:+d}); "
                                            "render ulang lapisan di timeline baru, jangan potong frame dari dalamnya", float(l["t"]), float(l["t"]) + n_ren / fps))
    jm = os.path.join(kerja, "cek_master.json")
    with ThreadPoolExecutor(2) as ex:
        fb = ex.submit(_jalan, [os.path.join(HERE, "base_pts.py"), lego])
        fm = ex.submit(_jalan, [os.path.join(HERE, "cek_master.py"), lego, "--json", jm])
        rb, rm = fb.result(), fm.result()
    if rb.returncode:
        for ln in (rb.stdout + rb.stderr).splitlines():
            if ln.startswith(("GAGAL", "FAIL")): temuan.append(T("cek3-lapisan", "base_pts: " + ln))
    if rm.returncode:
        for ln in (rm.stdout + rm.stderr).splitlines():
            if ln.startswith(("GAGAL", "FAIL")): temuan.append(T("cek3-lapisan", "cek_master: " + ln))
    if os.path.exists(jm):
        got = json.load(open(jm))
        info, _ = cek_master.rencana(L, base)
        total = round(sum(c["dur"] for c in L["dasar"]) * fps)
        mau, ada = set(), set()
        for i, (inf, mulai, (lo, hi)) in info.items():
            mau |= set(range(max(0, mulai), min(total, mulai + hi)))
            g = got.get(i)
            if g and g[0] is not None: ada |= set(range(g[0], g[1]))
        lubang = sorted(mau - ada)
        for a, b in _rentang_int(lubang):
            temuan.append(T("cek3-lapisan", f"frame {a}{'' if b == a + 1 else f'-{b - 1}'} ({b - a} f) direncanakan tertutup lapisan tetapi terbuka di master", a / fps, b / fps))
    elif not rm.returncode:
        temuan.append(T("cek3-lapisan", "cek_master tidak menulis hasil ukur"))
    return temuan


def _rentang_int(xs):
    out = []
    for x in xs:
        if out and x == out[-1][1]: out[-1][1] = x + 1
        else: out.append([x, x + 1])
    return [tuple(r) for r in out]


# ---------- cek 4: musik ----------
GLOBAL_PROFIL = os.path.normpath(os.path.join(SCRIPTS, "..", "references", "music-profiles.json"))


def perintah_kalibrasi(p, berkas):
    mf = os.path.join(SCRIPTS, "audio", "music_fit.py")
    salin = "" if os.path.exists(berkas) else f"cp {GLOBAL_PROFIL} {berkas} && "
    return (f"{salin}python3 {mf} --calibrate {p} --profiles {berkas} <stem musik kiblat ...> "
            "(stem: demucs -n htdemucs --two-stems=vocals <kiblat> -> no_vocals.wav; satu kiblat: potong 15 dtk, "
            "ffmpeg -f segment -segment_time 15, agar rentang tidak nol)")


def cek_musik(cfg, kerja):
    temuan = []
    p, berkas = cfg["musik_profil"], cfg["musik_profil_berkas"]
    if os.path.realpath(berkas) == os.path.realpath(GLOBAL_PROFIL):
        return [T("cek4-musik", f"musik_profil_berkas menunjuk profil global {GLOBAL_PROFIL}; gerbang hanya memakai profil "
                                f"proyek (profil satu proyek tidak boleh mengubah proyek lain): {perintah_kalibrasi(p, os.path.join('<proyek>', 'audio', 'music-profil.json'))}")]
    if not os.path.exists(berkas):
        return [T("cek4-musik", f"profil musik proyek belum ada ({berkas}): {perintah_kalibrasi(p, berkas)}")]
    profil = json.load(open(berkas, encoding="utf-8"))
    if p not in profil or p.startswith("_"):
        return [T("cek4-musik", f"musik_profil `{p}` tidak ada di {berkas}")]
    if not profil[p].get("kalibrasi"):
        return [T("cek4-musik", f"profil `{p}` di {berkas} belum dikalibrasi dari stem kiblat: {perintah_kalibrasi(p, berkas)}")]
    rp = cfg["musik_rencana"]
    if not os.path.exists(rp):
        return temuan + [T("cek4-musik", f"rencana musik tidak ada: {rp}")]
    d = json.load(open(rp, encoding="utf-8"))
    cues = d if isinstance(d, list) else (d.get("cues") or d.get("tracks") or d.get("trek") or [])
    files, waktu = [], {}
    for c in cues:
        f = c.get("file") or c.get("src") or c.get("path") if isinstance(c, dict) else c
        if not f: continue
        f = f if os.path.isabs(f) else os.path.normpath(os.path.join(os.path.dirname(rp), f))
        if f not in files: files.append(f)
        if isinstance(c, dict) and c.get("t0") is not None: waktu.setdefault(f, (float(c["t0"]), float(c.get("t1", c["t0"]))))
    if not files:
        return temuan + [T("cek4-musik", f"rencana musik {rp} tanpa trek (`cues[].file`); musik: ya butuh trek")]
    hilang = [f for f in files if not os.path.exists(f)]
    for f in hilang: temuan.append(T("cek4-musik", f"trek musik tidak ada di disk: {f}"))
    ada = [f for f in files if f not in hilang]
    if not ada: return temuan
    js = os.path.join(kerja, "music_fit.json")
    args = [os.path.join(SCRIPTS, "audio", "music_fit.py"), "--category", p, "--profiles", berkas, "--min-kandidat", "1", "--json", js, *ada]
    if cfg.get("musik_vo"):
        if os.path.exists(cfg["musik_vo"]): args[1:1] = ["--voice", cfg["musik_vo"]]
        else: temuan.append(T("cek4-musik", f"musik_vo tidak ada: {cfg['musik_vo']}"))
    r = _jalan(args, timeout=3600)
    if r.returncode or not os.path.exists(js):
        return temuan + [T("cek4-musik", f"music_fit gagal (kode {r.returncode}; earshot wajib): {(r.stderr or r.stdout).strip()[-240:]}")]
    for row in json.load(open(js))["ranked"]:
        if row["gugur"]: v = "GUGUR " + "/".join(row["gugur"])
        elif row["score"] >= 70 and row["snr_ok"]: v = "PAKAI"
        else: v = "tolak"
        if v != "PAKAI":
            t = waktu.get(os.path.abspath(row["file"])) or waktu.get(row["file"]) or (None, None)
            temuan.append(T("cek4-musik", f"{os.path.basename(row['file'])} [{v}] skor {row['score']} pada profil {p}" +
                            (f": {'; '.join(row['why'][:2])}" if row.get("why") else ""), *t))
    return temuan


# ---------- cek 5: celah SFX ----------
def cek_sfx(video, cfg, kerja):
    cue = cfg["sfx_cue"]
    if cue is None:
        cue = os.path.join(kerja, "cue_kosong.json"); json.dump([], open(cue, "w"))
    elif not os.path.exists(cue):
        return [T("cek5-sfx", f"sfx_cue tidak ada: {cue}")]
    js = os.path.join(kerja, "sfx_density.json")
    r = _jalan([os.path.join(SCRIPTS, "gate", "sfx_density.py"), video, cue, "--max-gap", str(cfg["sfx_max_gap"]), "--json", js])
    if r.returncode or not os.path.exists(js):
        return [T("cek5-sfx", f"sfx_density gagal membaca masukan: {(r.stderr or r.stdout).strip()[-240:]}")]
    return [T("cek5-sfx", f"celah tanpa SFX {hi - lo:.1f} dtk berisi {n} gerak (> sfx_max_gap {cfg['sfx_max_gap']:g} dtk)", lo, hi)
            for lo, hi, n in json.load(open(js))["gaps"]]


# ---------- rangkai ----------
def jalankan(video, refspec, lego=None, kerja=None, json_out=None):
    """-> (lulus: bool, temuan). Mencetak temuan bernama dengan timestamp."""
    kerja = kerja or tempfile.mkdtemp(prefix="gerbang_")
    os.makedirs(kerja, exist_ok=True)
    temuan, info = [], []
    if not video or not os.path.exists(video):
        temuan.append(T("video", f"video tidak ada: {video}"))
    cfg, t_ref = parameter(refspec)
    temuan += t_ref
    L = base = None
    if lego:
        L = json.load(open(lego, encoding="utf-8")); base = os.path.dirname(os.path.abspath(lego))
    tugas = {}
    with ThreadPoolExecutor(4) as ex:
        if video and os.path.exists(video):
            tugas["1"] = ex.submit(cek_seragam, video, (cfg or {}).get("seragam_maks_dtk") or SERAGAM_MAKS)
        if L is not None:
            tugas["3"] = ex.submit(cek_lapisan, lego, L, base, kerja)
        else:
            info.append("cek3-lapisan tidak berlaku: bukan lego (Remotion langsung)")
        if cfg is not None:
            if cfg.get("talking_head") and cfg.get("kamera_diam_maks") and "kartu_wajah" in cfg:
                if L is not None:
                    import dasar_kamera
                    k2 = os.path.join(kerja, "cek2"); os.makedirs(k2, exist_ok=True)
                    tugas["2"] = ex.submit(_cek_wajah, dasar_kamera, L, base, cfg["kamera_diam_maks"], k2, cfg["kartu_wajah"])
                    if cfg["kartu_wajah"] is None: info.append("cek2-kartu-wajah tidak berlaku: REF-SPEC kartu_wajah: tidak ada (kamera diam tetap dicek)")
                else:
                    info.append("cek2-kartu-wajah tidak berlaku: bukan lego (kartu dan wajah sudah satu gambar Remotion; kotak kartu tidak terukur terpisah)")
            elif cfg.get("talking_head") is False:
                info.append("cek2-kartu-wajah tidak berlaku: REF-SPEC talking_head: tidak")
            if cfg.get("musik") and cfg.get("musik_rencana") and cfg.get("musik_profil") and cfg.get("musik_profil_berkas"):
                tugas["4"] = ex.submit(cek_musik, cfg, kerja)
            elif cfg.get("musik") is False:
                info.append("cek4-musik tidak berlaku: REF-SPEC musik: tidak")
            if cfg.get("sfx_max_gap") and "sfx_cue" in cfg and video and os.path.exists(video):
                tugas["5"] = ex.submit(cek_sfx, video, cfg, kerja)
        for k in sorted(tugas):
            try:
                temuan += tugas[k].result()
            except Exception as e:     # alat rusak = gagal, bukan lewat
                temuan.append(T(f"cek{k}", f"alat gagal: {type(e).__name__}: {str(e)[:240]}"))
    for i in info: print("INFO " + i)
    for t in temuan:
        print("GAGAL " + t["cek"] + " " + (f"{mmss(t['t0'])}–{mmss(t['t1'])} " if t["t0"] is not None else "") + t["pesan"])
    lulus = not temuan
    print(f"GERBANG FINAL: {'LULUS' if lulus else f'GAGAL ({len(temuan)} temuan)'} · {video}")
    if json_out:
        json.dump({"lulus": lulus, "video": video, "refspec": refspec, "lego": lego, "info": info, "temuan": temuan},
                  open(json_out, "w"), indent=1, ensure_ascii=False)
    return lulus, temuan


def _cek_wajah(dasar_kamera, L, base, maks, kerja, pola):
    t, info = dasar_kamera.periksa(L, base, maks, kerja, pola)
    json.dump(info, open(os.path.join(kerja, "info.json"), "w"))
    return t


def cari_refspec(mulai):
    d = os.path.abspath(mulai)
    for _ in range(3):
        p = os.path.join(d, "REF-SPEC.md")
        if os.path.exists(p): return p
        d = os.path.dirname(d)
    return None
