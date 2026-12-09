#!/usr/bin/env python3
"""Fase 1 dari lima fase editing: rough cut oleh skrip, model hanya membaca kasus meragukan.

  python3 roughcut.py mentah.mp4 --out DIR [--naskah naskah.txt] [--model medium] [--transkrip transkrip.json]
  python3 roughcut.py mentah.mp4 --out DIR --dari-edl DIR/edl.json      (render ulang setelah edl.json dikoreksi)

Keluar di DIR:
  transkrip.json     kata + waktu sumber (faster-whisper lokal, `transkrip.py`)
  kandidat.json      setiap rentang buang + jenis (filler/jeda/take_ganda/salah_mulai) + alasan + confidence,
                     dan kandidat ragu yang TIDAK dipotong
  edl.json           EDL netral (`spec/schema/edl.schema.json`): klip sumber in/out dalam DETIK; fps sumber = keterangan
  vo.wav, roughcut.mp4   audio crossfade equal-power + video potong per frame sumber (`sambung.py`)
  peta_waktu.json    lama -> baru, format `scripts/audio/recut.py` map.json (`removed`, `fps`, `dur_old`, `dur_new`)
                     + `segmen`; transkrip_hasil.json dibuat dengan `recut.py remap` memakai peta ini
  cek_model.json + cek_model/   HANYA ini yang dibaca model: kasus meragukan, klip +-1,5 dtk + gambar sebelum|sesudah
  sambungan.jpg      contact sheet frame sebelum/sesudah setiap sambungan (untuk dilihat, bukan dinilai skrip)
  ringkas.json       angka: durasi, jumlah potongan per jenis, jumlah kasus cek, waktu proses, validasi
Exit 0 = berkas lengkap dan video/audio sinkron (selisih <= 1 frame). Exit 1 = drift/berkas gagal. Ini produsen,
bukan gerbang: kualitas sambungan diputuskan editor (model) dari cek_model, lalu Irfan di fase 5.
"""
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deteksi as D  # noqa: E402
import sambung as S  # noqa: E402
import transkrip as T  # noqa: E402

recut = D._muat("recut", "audio/recut.py")
cut_check = D._muat("cut_check", "gate/cut_check.py")
rakitan_cek = D._muat("rakitan_cek", "selects/rakitan_cek.py")
SKEMA = HERE.parents[1] / "spec/schema/edl.schema.json"
BATAS_P = 0.4      # probabilitas kata Whisper di bawah ini = kemungkinan salah ucap/salah dengar -> cek model
SEKITAR = 1.5      # klip cek +-1,5 dtk (brief I6)


def baca_naskah(p):
    return [t for t in (D.norm_tok(w) for w in re.split(r"\s+", open(p, encoding="utf-8").read())) if t]


def teks_rentang(kata, a, b):
    return " ".join(k["w"] for k in kata if a <= (k["s"] + k["e"]) / 2 < b)


def butuh_jsonschema():
    """jsonschema wajib (validasi edl.json). Tidak ada = PASANG DULU, exit 2; tidak pernah dilewati diam-diam."""
    try:
        import jsonschema
    except ImportError:
        print("PASANG DULU: pip install jsonschema (dibutuhkan untuk validasi edl.json; venv PC: ~/work/mg-venv)",
              file=sys.stderr)
        sys.exit(2)
    return jsonschema


def validasi_edl(edl):
    butuh_jsonschema().validate(edl, json.load(open(SKEMA)))
    prev = -1.0
    for k in edl["klip"]:
        if k["out"] <= k["in"]:
            raise ValueError(f"klip {k['id']}: out <= in")
        if k["in"] < prev - 1e-6:
            raise ValueError(f"klip {k['id']}: tumpang tindih/urutan mundur (in {k['in']} < out sebelumnya {prev})")
        prev = k["out"]


def klip_dari_edl(edl, num, den):
    """Snap in/out klip edl.json ke grid frame sumber. Klip yang < 1 frame setelah snap dibuang dari edl["klip"] JUGA
    (bukan hanya dari daftar render), supaya urutan id klip tetap sejajar dengan segmen di timeline.json dan
    cek_model.json. Kembalikan (klip [(in, out)], id yang dibuang)."""
    snap = D.grid(num, den)
    frame = den / num
    simpan, klip, dibuang = [], [], []
    for k in edl["klip"]:
        i, o = snap(k["in"]), snap(k["out"])
        if o - i >= frame - 1e-9:
            simpan.append(k); klip.append((i, o))
        else:
            dibuang.append(k["id"])
    if not klip:
        raise ValueError("semua klip edl.json < 1 frame setelah dibulatkan ke frame sumber")
    edl["klip"] = simpan
    return klip, dibuang


def kasus_naskah(naskah, hasil_kata):
    """Bandingkan token naskah vs token hasil: frasa naskah hilang (>=2 kata), ucapan di luar naskah (>=3), beda (>=2)."""
    tok = [D.norm_tok(k["w"]) for k in hasil_kata]
    sm = __import__("difflib").SequenceMatcher(None, naskah, tok, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        t = hasil_kata[min(j1, len(hasil_kata) - 1)]["s"] if hasil_kata else 0.0
        if op == "delete" and i2 - i1 >= 2:
            out.append(("naskah_hilang", t, f"naskah '{' '.join(naskah[i1:i2])}' tidak terdengar di hasil"))
        elif op == "insert" and j2 - j1 >= 3:
            out.append(("di_luar_naskah", t, f"hasil memuat '{' '.join(tok[j1:j2])}' yang tidak ada di naskah"))
        elif op == "replace" and max(i2 - i1, j2 - j1) >= 2:
            out.append(("beda_naskah", t, f"naskah '{' '.join(naskah[i1:i2])}' vs terdengar '{' '.join(tok[j1:j2])}'"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mentah"); ap.add_argument("--out", required=True)
    ap.add_argument("--naskah"); ap.add_argument("--model", default="medium"); ap.add_argument("--bahasa", default="id")
    ap.add_argument("--transkrip", help="pakai transkrip.json yang sudah ada (lewati Whisper)")
    ap.add_argument("--dari-edl", help="render ulang dari edl.json yang sudah dikoreksi (lewati deteksi)")
    ap.add_argument("--xfade-ms", type=float, default=30.0)
    ap.add_argument("--batas-p", type=float, default=BATAS_P)
    ap.add_argument("--tanpa-klip-cek", action="store_true", help="jangan tulis klip mp4 cek_model (tes cepat)")
    a = ap.parse_args()
    butuh_jsonschema()   # gagal cepat (exit 2) sebelum Whisper/render, bukan traceback di tengah jalan
    log = lambda *z: print("[roughcut]", *z, flush=True)
    t_mulai = time.time(); waktu = {}
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    info = T.probe(a.mentah)
    if "fps_num" not in info:
        sys.exit("FAIL: sumber tidak punya stream video")
    num, den = info["fps_num"], info["fps_den"]
    frame = den / num

    t0 = time.time()
    wav = out / "sumber.wav"
    T.ambil_suara(a.mentah, wav)
    x, sr = sf.read(wav, dtype="float32"); x = x.mean(1) if x.ndim > 1 else x
    waktu["ambil_suara"] = round(time.time() - t0, 1)

    t0 = time.time()
    tr_path = out / "transkrip.json"
    if a.transkrip:
        tr = json.load(open(a.transkrip))
        if Path(a.transkrip).resolve() != tr_path.resolve():
            json.dump(tr, open(tr_path, "w"), ensure_ascii=False, indent=1)
    elif a.dari_edl and tr_path.exists():
        tr = json.load(open(tr_path))
    else:
        tr = T.transkrip(wav, a.model, a.bahasa)
        tr.update(sumber=str(Path(a.mentah).resolve()), durasi=info["durasi"], sr=sr)
        json.dump(tr, open(tr_path, "w"), ensure_ascii=False, indent=1)
    waktu["transkrip"] = round(time.time() - t0, 1)
    kata = sorted(tr["kata"], key=lambda k: k["s"])

    t0 = time.time()
    an = None
    if a.dari_edl:
        edl = json.load(open(a.dari_edl))
        validasi_edl(edl)
        klip, kurang_frame = klip_dari_edl(edl, num, den)
        if kurang_frame:
            log(f"klip < 1 frame dibuang dari edl.json: {', '.join(kurang_frame)}")
            edl["klip_dibuang_kurang_1_frame"] = kurang_frame
        xfade = float(edl.get("crossfade_ms", a.xfade_ms))
        edl["dibuat_oleh"] = edl.get("dibuat_oleh", "") + " | render ulang --dari-edl"
    else:
        an = D.analisa(x, sr, kata, num, den)
        klip, xfade = an["klip"], a.xfade_ms
        sambung_masuk = {round(c["akhir"], 4): c for c in an["potong"]}
        edl = {"versi": 1, "satuan": "detik", "dibuat_oleh": "scripts/roughcut/roughcut.py (deteksi skrip)",
               "sumber": {"path": str(Path(a.mentah).resolve()), "fps": f"{num}/{den}", "sr": sr,
                          "durasi": round(info["durasi"], 4), "lebar": info["w"], "tinggi": info["h"]},
               "crossfade_ms": xfade, "klip": []}
        for n, (i, o) in enumerate(klip):
            k = {"id": f"K{n + 1:02d}", "in": round(i, 6), "out": round(o, 6), "teks": teks_rentang(kata, i, o)}
            c = sambung_masuk.get(round(i, 4))
            if c:
                k["sambung_masuk"] = {"jenis": c["jenis"], "alasan": c["alasan"], "confidence": c["confidence"]}
            edl["klip"].append(k)
    edl["sumber"]["fps"] = f"{num}/{den}"
    json.dump(edl, open(out / "edl.json", "w"), ensure_ascii=False, indent=1)
    validasi_edl(edl)
    waktu["deteksi"] = round(time.time() - t0, 1)

    # rentang buang (termasuk kepala/ekor) untuk peta waktu
    removed, cur = [], 0.0
    for i, o in klip:
        if i > cur + 1e-9: removed.append([round(cur, 6), round(i, 6)])
        cur = o
    if info["durasi"] > cur + 1e-9: removed.append([round(cur, 6), round(info["durasi"], 6)])

    # kandidat.json
    if an is not None:
        kand = []
        for n, c in enumerate(an["potong"]):
            kand.append({"id": f"P{n + 1:02d}", "mulai": c["mulai"], "akhir": c["akhir"], "dur": round(c["akhir"] - c["mulai"], 3),
                         "jenis": c["jenis"], "confidence": c["confidence"], "alasan": c["alasan"], "catatan": c["catatan"],
                         "dipotong": True, "teks_dibuang": " ".join(an["kata"][i]["w"] for i in c["kata_dibuang"]),
                         "jeda_sumber": c["jeda_sumber"], "jeda_hasil": c["jeda_hasil"]})
        for t in an.get("tepi", []):
            if t["akhir"] - t["mulai"] > 0:
                kand.append({"id": t["bagian"], "mulai": round(t["mulai"], 4), "akhir": round(t["akhir"], 4),
                             "dur": round(t["akhir"] - t["mulai"], 3), "jenis": t["jenis"], "confidence": t["confidence"],
                             "alasan": t["alasan"], "dipotong": True,
                             "teks_dibuang": " ".join(an["kata"][i]["w"] for i in t["kata_dibuang"])})
        for r in an["ragu"]:
            kand.append({"id": None, "mulai": round(r["t"], 3), "akhir": None, "jenis": [r["jenis"]], "confidence": r["confidence"],
                         "alasan": r["alasan"], "dipotong": False})
        ring = {}
        for c in an["potong"]:
            for j in c["jenis"]:
                ring[j] = ring.get(j, 0) + 1
        json.dump({"sumber": edl["sumber"], "ambang": {"lantai_db": round(an["energi"].lantai, 1), "ambang_diam_db": round(an["energi"].ambang, 1),
                                                       "ucapan_median_db": round(an["energi"].ucapan, 1), "sunyi_titik_db": round(an["energi"].sunyi_lim, 1)},
                   "kepala": [0.0, an["kepala"]], "ekor": [an["ekor"], info["durasi"]],
                   "ringkas_jenis": ring, "kandidat": kand, "takes": an["takes"]},
                  open(out / "kandidat.json", "w"), ensure_ascii=False, indent=1)

    # render
    log(f"deteksi selesai: {len(klip)} klip; render audio+video")
    t0 = time.time()
    y, juncs = S.render_audio(x, sr, klip, xfade)
    sf.write(out / "vo.wav", y, sr, subtype="FLOAT")
    frame_klip = [(int(round(i * num / den)), int(round(o * num / den))) for i, o in klip]
    n_frame = S.render_video(a.mentah, frame_klip, num, den, out / "vo.wav", out / "roughcut.mp4")
    waktu["render"] = round(time.time() - t0, 1)
    harap = sum(b - c for c, b in frame_klip)
    dur_new = len(y) / sr
    drift_frame = abs(dur_new * num / den - n_frame)

    # peta waktu (format recut.py map.json) + remap transkrip lewat recut.py
    segmen, pos = [], 0.0
    for (i, o), (f0, f1) in zip(klip, frame_klip):
        segmen.append({"src_in": round(i, 6), "src_out": round(o, 6), "out_in": round(pos, 6),
                       "out_out": round(pos + (f1 - f0) * den / num, 6), "f_in": f0, "f_out": f1})
        pos += (f1 - f0) * den / num
    peta = {"removed": removed, "fps": num / den, "fps_pecahan": f"{num}/{den}", "dur_old": round(info["durasi"], 4),
            "dur_new": round(dur_new, 4), "segmen": segmen}
    json.dump(peta, open(out / "peta_waktu.json", "w"), indent=1)
    # timeline.json format scripts/selects/timeline.py: dipakai rakitan_cek.py rakitan dan cue_sumber.py
    mmss = lambda t: f"{int(t // 60):02d}:{t % 60:05.2f}"
    assert len(edl["klip"]) == len(segmen), "edl.json klip tidak sejajar dengan segmen render"
    rows = [{"no": k["id"], "beat": "", "tl_in": mmss(sg["out_in"]), "tl_out": mmss(sg["out_out"]), "tl_in_s": sg["out_in"],
             "durasi": round(sg["out_out"] - sg["out_in"], 4), "src_in": mmss(sg["src_in"]), "src_out": mmss(sg["src_out"]),
             "src_in_s": sg["src_in"], "src_out_s": sg["src_out"], "ucapan": teks_rentang(kata, sg["src_in"], sg["src_out"]) or "—"}
            for k, sg in zip(edl["klip"], segmen)]
    json.dump({"rows": rows, "total": mmss(dur_new)}, open(out / "timeline.json", "w"), ensure_ascii=False, indent=1)
    subprocess.run([sys.executable, str(HERE.parent / "audio/recut.py"), "remap", "--map", str(out / "peta_waktu.json"),
                    str(tr_path), str(out / "transkrip_hasil.json"), "--keys", "s,e"], check=True, capture_output=True)
    m = recut.mapper(removed)
    # kata yang benar-benar terdengar di hasil = kata sumber yang titik tengahnya di dalam klip
    hasil_kata = []
    for k in kata:
        mid = (k["s"] + k["e"]) / 2
        for sg in segmen:
            if sg["src_in"] <= mid < sg["src_out"]:
                hasil_kata.append(dict(k, s=m(k["s"]), e=m(k["e"]), src=k["s"])); break

    # ukur sambungan
    log(f"render {waktu['render']} dtk; ukur sambungan")
    t0 = time.time()
    samb, dasar = S.ukur_sambungan(a.mentah, x, sr, klip, frame_klip, recut.endpoint_quiet)
    waktu["ukur"] = round(time.time() - t0, 1)
    for s_, sg in zip(samb, segmen[1:]):
        s_["t_hasil"] = sg["out_in"]
    # validasi kata sumber (cut_check.validate_cuts): rentang yang membuang kata dilabeli editorial
    cuts = [{"label": "editorial", "source_start": r0, "source_end": r1} for r0, r1 in removed
            if any(r0 <= k["s"] and k["e"] <= r1 for k in kata)]
    val = cut_check.validate_cuts([dict(w=k["w"], s=k["s"], e=k["e"]) for k in kata], removed, cuts=cuts)

    # kasus cek model
    kasus = []

    def tambah(jenis, t_hasil, t_sumber, conf, alasan, sambungan=None):
        kasus.append({"jenis": [jenis], "t_hasil": round(t_hasil, 3), "t_sumber": None if t_sumber is None else round(t_sumber, 3),
                      "confidence": conf, "alasan": [alasan], "sambungan": sambungan})
    if an is not None:
        by_masuk = {round(sg["src_in"], 4): n for n, sg in enumerate(segmen)}
        for c in an["potong"]:
            n = by_masuk.get(round(c["akhir"], 4))
            if n is None:
                continue
            if c["confidence"] < D.CONF_YAKIN:
                tambah("potong_ragu:" + "+".join(c["jenis"]), segmen[n]["out_in"], c["akhir"], c["confidence"],
                       f"{c['alasan']} | dibuang: '{' '.join(an['kata'][i]['w'] for i in c['kata_dibuang'])}'", n)
            for cat in c["catatan"]:
                tambah("sambungan_sempit", segmen[n]["out_in"], c["akhir"], c["confidence"], cat, n)
        for r in an["ragu"]:
            if r.get("cek", True):
                tambah(r["jenis"], m(r["t"]), r["t"], r["confidence"], r["alasan"])
    for s_ in samb:
        if s_["loncat_visual"]:
            tambah("loncat_visual", s_["t_hasil"], s_["src_masuk"], None,
                   f"beda visual {s_['beda_visual']} > batas pencilan {dasar['batas_pencilan_visual']} (alami {dasar['beda_visual_alami_median']})", s_["sambungan"])
        if s_["loncat_energi"]:
            tambah("loncat_energi", s_["t_hasil"], s_["src_masuk"], None,
                   f"level {s_['level_keluar_db']} -> {s_['level_masuk_db']} dB (selisih {s_['loncat_level_db']} > {dasar['batas_pencilan_level_db']})", s_["sambungan"])
        if not (s_["sunyi_keluar"] and s_["sunyi_masuk"]):
            tambah("titik_tidak_sunyi", s_["t_hasil"], s_["src_masuk"], None, s_["info_sunyi"], s_["sambungan"])
    # kata ber-probabilitas rendah: hanya yang dekat sambungan (<= 1 dtk) relevan untuk rough cut; sisanya dicatat
    # untuk fase 2 (subtitle/teks), tidak menambah beban cek model sekarang
    fase2 = []
    t_samb = [s_["t_hasil"] for s_ in samb]
    for k in hasil_kata:
        if k.get("p", 1.0) < a.batas_p:
            al = f"'{k['w']}' probabilitas Whisper {k['p']} < {a.batas_p}: salah ucap/salah dengar?"
            if any(abs(k["s"] - t) <= 1.0 for t in t_samb):
                tambah("kata_ragu", k["s"], k["src"], k["p"], al + " (dekat sambungan)")
            else:
                fase2.append({"t_hasil": round(k["s"], 3), "t_sumber": round(k["src"], 3), "alasan": al})
    for g, s1, s2 in rakitan_cek.dobel([(D.norm_tok(k["w"]), k["s"], k["e"]) for k in hasil_kata if D.norm_tok(k["w"])], 3, 8, longgar=True):
        tambah("kata_diulang", s2, None, None, f"frasa '{g}' terdengar di {s1:.2f} dan {s2:.2f} dtk hasil (take ganda lolos?)")
    if a.naskah:
        for jenis, t, al in kasus_naskah(baca_naskah(a.naskah), hasil_kata):
            tambah(jenis, t, None, None, al)
    # cut_check memakai timestamp Whisper (sering berisi sunyi). Kasus cek hanya bila bagian kata yang terbuang
    # memang BERBUNYI (>= 30 ms di atas ambang diam): itu kata terpotong; sisanya padding Whisper (dicatat di ringkas).
    en = an["energi"] if an is not None else D.Energi(x, sr, kata)
    by_kata = {}
    for f in val["failures"]:
        mm = re.search(r" (\S+)@([0-9.]+)", f)
        if mm:
            by_kata.setdefault(float(mm.group(2)), []).append(f)
    padding, sengaja = 0, 0
    dibuang_s = {round(an["kata"][i]["s"], 3) for i in an["buang"]} if an is not None else set()
    for ts, fl in sorted(by_kata.items()):
        k = min(kata, key=lambda q: abs(q["s"] - ts))
        if round(k["s"], 3) in dibuang_s:   # kata yang memang diputuskan dibuang (filler/take lama), bukan terpotong
            sengaja += 1
            continue
        loud = 0.0
        for r0, r1 in removed:
            a0, b0 = max(r0, k["s"]), min(r1, k["e"])
            if b0 > a0:
                loud += float(np.sum(en.db[int(a0 / D.HOP):int(b0 / D.HOP)] >= en.ambang)) * D.HOP
        if loud >= 0.03:
            tambah("kata_terpotong", m(ts), ts, None, f"{loud:.2f} dtk bunyi kata '{k['w']}' ikut terbuang | " + "; ".join(fl))
        else:
            padding += 1
    # jeda yang masih terlalu panjang DI HASIL (diukur dari vo.wav, tidak bergantung timestamp Whisper)
    en_h = D.Energi(y, sr, [])
    en_h.ambang = en.ambang
    batas_jeda = D.JEDA["titik"][1] + 0.1
    diam = en_h.db < en.ambang
    i, nd = 0, len(diam)
    while i < nd:
        if diam[i]:
            j = i
            while j < nd and diam[j]:
                j += 1
            if (j - i) * D.HOP > batas_jeda and i > 0 and j < nd:
                tambah("jeda_tersisa", i * D.HOP, None, None, f"sunyi {(j - i) * D.HOP:.2f} dtk di hasil > {batas_jeda:.2f} (Whisper salah waktu? dengar)")
            i = j
        else:
            i += 1
    # gabung kasus yang berdekatan (< 1 dtk) jadi satu
    kasus.sort(key=lambda c: c["t_hasil"])
    gabung = []
    for c in kasus:
        if gabung and c["t_hasil"] - gabung[-1]["t_hasil"] < 1.0:
            g = gabung[-1]
            g["jenis"] += [j for j in c["jenis"] if j not in g["jenis"]]
            g["alasan"] += c["alasan"]
            if c["confidence"] is not None:
                g["confidence"] = c["confidence"] if g["confidence"] is None else min(g["confidence"], c["confidence"])
            g["sambungan"] = g["sambungan"] or c["sambungan"]
        else:
            gabung.append(c)
    cekdir = out / "cek_model"; cekdir.mkdir(exist_ok=True)
    for f in cekdir.glob("C*.*"):
        f.unlink()
    pas_cek = []
    for n, c in enumerate(gabung):
        c["id"] = f"C{n + 1:02d}"
        c["teks_sebelum"] = " ".join(k["w"] for k in hasil_kata if c["t_hasil"] - 4 <= k["s"] < c["t_hasil"])
        c["teks_sesudah"] = " ".join(k["w"] for k in hasil_kata if c["t_hasil"] <= k["s"] < c["t_hasil"] + 4)
        if c["sambungan"]:
            sg_prev, sg = segmen[c["sambungan"] - 1], segmen[c["sambungan"]]
            c["teks_dibuang"] = teks_rentang(kata, sg_prev["src_out"], sg["src_in"])
            c["edl_klip"] = [edl["klip"][c["sambungan"] - 1]["id"], edl["klip"][c["sambungan"]]["id"]]
        if not a.tanpa_klip_cek:
            S.potong_klip(out / "roughcut.mp4", c["t_hasil"] - SEKITAR, c["t_hasil"] + SEKITAR, cekdir / f"{c['id']}.mp4")
            c["klip"] = f"cek_model/{c['id']}.mp4"
        fh = int(round(c["t_hasil"] * num / den))
        pas_cek.append((max(0, fh - 1), fh))
        c["gambar"] = f"cek_model/{c['id']}.jpg"
    pas = [(max(0, int(round(sg["out_in"] * num / den)) - 1), int(round(sg["out_in"] * num / den))) for sg in segmen[1:]]
    fr = S.frame_jpg(out / "roughcut.mp4", [f for p in pas_cek + pas for f in p], 360)   # satu pass decode hasil
    for c, p in zip(gabung, pas_cek):
        S.contact_sheet(out / "roughcut.mp4", [p], [f"{c['id']} {c['t_hasil']:.2f}s {' '.join(c['jenis'])[:60]}"], cekdir / f"{c['id']}.jpg", fr=fr)
    json.dump({"petunjuk": "Dengar/lihat tiap klip (+-1,5 dtk di sekitar t_hasil). Putuskan: biarkan, kembalikan bagian yang dibuang, "
                            "atau potong lebih. Koreksi = ubah in/out klip di edl.json lalu `roughcut.py MENTAH --out DIR --dari-edl DIR/edl.json`.",
               "jumlah": len(gabung), "kasus": gabung,
               "catatan_fase2": fase2}, open(out / "cek_model.json", "w"), ensure_ascii=False, indent=1)

    # contact sheet semua sambungan
    lab = [f"#{s_['sambungan']} {s_['t_hasil']:.2f}s src {s_['src_keluar']:.2f}>{s_['src_masuk']:.2f} vis {s_['beda_visual']}" for s_ in samb]
    S.contact_sheet(out / "roughcut.mp4", pas, lab, out / "sambungan.jpg", fr=fr)

    ring = {"sumber_dtk": round(info["durasi"], 3), "hasil_dtk": round(dur_new, 3), "frame_video": n_frame, "frame_harap": harap,
            "drift_frame": round(drift_frame, 3), "fps": f"{num}/{den}", "klip": len(klip), "sambungan": len(samb),
            "kasus_cek_model": len(gabung), "dasar_sambungan": dasar, "sambungan_detail": samb,
            "validasi_cut_check": {"lulus": val["pass_"], "gagal": val["failures"],
                                   "catatan": f"{padding} kata gagal hanya karena padding sunyi Whisper (tanpa bunyi terbuang), {sengaja} kata memang dibuang (filler/take lama); keduanya tidak jadi kasus cek"}, "waktu_dtk": dict(waktu, total=round(time.time() - t_mulai, 1))}
    json.dump(ring, open(out / "ringkas.json", "w"), ensure_ascii=False, indent=1)
    print(f"roughcut: {info['durasi']:.2f} -> {dur_new:.2f} dtk, {len(klip)} klip, {len(samb)} sambungan, "
          f"cek_model {len(gabung)} kasus, frame {n_frame}/{harap}, waktu {ring['waktu_dtk']['total']} dtk -> {out}")
    if n_frame != harap or drift_frame > 1.0:
        print(f"FAIL: video {n_frame} frame, harap {harap}; drift audio/video {drift_frame:.2f} frame")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
