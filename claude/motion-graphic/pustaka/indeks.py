#!/usr/bin/env python3
"""indeks.py: satu pintu pustaka preset (pustaka/preset/<id>.json -> pustaka/INDEX.json).

Sumber kebenaran = berkas spec per preset di pustaka/preset/. INDEX.json adalah gabungan yang DIBANGUN, jangan disunting tangan.

  python3 pustaka/indeks.py bangun                 # gabung preset/*.json -> INDEX.json (urut kategori, id)
  python3 pustaka/indeks.py cek                    # skema + cek silang; keluar 1 bila ada pelanggaran, 2 bila alat tidak ada
  python3 pustaka/indeks.py cari <kata ...> [--kategori K] [--kelas KELAS_EVENT] [--status S] [--segmen J] [--semua]
  python3 pustaka/indeks.py tambah <spec.json>      # validasi, salin ke preset/<id>.json, bangun ulang (dipakai panen.py dan pabrik)
  python3 pustaka/indeks.py variabel <index.html>   # cetak blok "parameter" dari data-composition-variables HyperFrames

Cek silang (selain skema pustaka/schema/preset.schema.json):
  - kelas event ada di spec/sfx-kelas.json (nama atau alias; paket I1), kelas SFX bawaan anggota kelas itu;
  - id kamera di keyframe.rujuk_kamera ada di spec/kamera-preset.json (paket I2); parameter bersumber_angka
    "spec/kamera-preset.json#Cxx.<param|durasi>" rentangnya sama dengan spec itu;
  - semua path (adaptor, demo termasuk demo.log, r2h_lint.log, diff.log, sumber berjenis berkas) ada di repo; rujukan ke
    `.bukti/` (folder bukti lokal yang tidak ikut git) DITOLAK di field mana pun (temuan A2 F006 / B2 F003 putaran 2);
  - status siap: adaptor HyperFrames berstatus jalan, demo MP4 + strip + events.json ada, md5 demo cocok, events.json valid
    terhadap spec/schema/events.schema.json, kelas event demo == kelas event yang dideklarasikan;
  - parameter preset == variabel data-composition-variables adaptor HyperFrames (dua arah);
  - INDEX.json sinkron dengan preset/*.json.
"""
import argparse, glob, hashlib, html, json, os, re, shutil, sys

PUSTAKA = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.dirname(PUSTAKA)                      # claude/motion-graphic
SKEMA = os.path.join(PUSTAKA, "schema", "preset.schema.json")
INDEX = os.path.join(PUSTAKA, "INDEX.json")
DIR_PRESET = os.path.join(PUSTAKA, "preset")
SFX_KELAS = os.path.join(AKAR, "spec", "sfx-kelas.json")
KAMERA = os.path.join(AKAR, "spec", "kamera-preset.json")
EVENTS_SKEMA = os.path.join(AKAR, "spec", "schema", "events.schema.json")
URUT_KATEGORI = ["subtitle", "teks", "transisi", "kamera", "ui", "aksen", "latar", "sfx-rangkaian"]
URUT_STATUS = {"siap": 0, "kandidat": 1, "perlu-adaptor": 2}
JENIS_BERKAS = {"kartu", "vault", "pabrik", "toolkit", "ae-primitives", "spec"}
# satu sumber versi CLI HyperFrames untuk semua perintah yang dicetak/ditulis skill (dokumen menulis versi yang sama)
HF_VERSI = open(os.path.join(AKAR, "adaptor", "hyperframes", "VERSI"), encoding="utf-8").read().strip()
HF_NPX = "npx hyperframes@" + HF_VERSI


def muat(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def tulis_json(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def validator():
    try:
        import jsonschema
    except ImportError:
        return None
    return jsonschema


def semua_preset():
    out = []
    for p in sorted(glob.glob(os.path.join(DIR_PRESET, "*.json"))):
        out.append((p, muat(p)))
    return out


def bangun_data():
    ps = [d for _, d in semua_preset()]
    ps.sort(key=lambda d: (URUT_KATEGORI.index(d["kategori"]) if d["kategori"] in URUT_KATEGORI else 99,
                           URUT_STATUS.get(d["status"], 9), d["id"]))
    jumlah = {"total": len(ps)}
    for d in ps:
        jumlah["status:" + d["status"]] = jumlah.get("status:" + d["status"], 0) + 1
        jumlah["kategori:" + d["kategori"]] = jumlah.get("kategori:" + d["kategori"], 0) + 1
    return {"versi": 1,
            "_tentang": "DIBANGUN oleh pustaka/indeks.py dari pustaka/preset/*.json; jangan disunting tangan. Skema: pustaka/schema/preset.schema.json. Panduan: pustaka/README.md.",
            "dibangun_oleh": "pustaka/indeks.py bangun", "jumlah": jumlah, "preset": ps}


def variabel_hf(path_html):
    with open(path_html, encoding="utf-8") as f:
        s = f.read()
    m = re.search(r"data-composition-variables='(.*?)'", s, re.S)
    if not m:
        return None
    return json.loads(html.unescape(m.group(1)))


# ---------------- cek ----------------
class Kelas:
    def __init__(self):
        self.spec = muat(SFX_KELAS)
        self.alias = {}
        for k, v in self.spec["kelas_event"].items():
            self.alias[k] = k
            for a in v.get("alias", []):
                self.alias[a] = k

    def kanonik(self, k):
        return self.alias.get(k)

    def sfx_boleh(self, k):
        v = self.spec["kelas_event"][k]
        b = set(v.get("sfx", [])) | set(v.get("sfx_kata_kunci", []))
        for bag in (v.get("bagian_izin") or {}).values():
            b |= set(bag.get("sfx", []))
        return b


def path_ada(rel):
    return os.path.exists(os.path.join(AKAR, rel))


def cek_preset(d, K, kamera, js=None, ev_validator=None):
    """Kembalikan daftar pelanggaran (string) untuk satu preset."""
    e = []
    pid = d.get("id", "?")
    if js is not None:
        skema = muat(SKEMA)
        sub = {"$ref": "#/$defs/preset", "$defs": skema["$defs"]}
        for err in js.Draft202012Validator(sub).iter_errors(d):
            e.append("%s: skema: %s (di %s)" % (pid, err.message, "/".join(map(str, err.path))))
        if e:
            return e
    # event + SFX (I1)
    for ev in d.get("events", []):
        k = K.kanonik(ev["kelas"])
        if not k:
            e.append("%s: kelas event %s tidak ada di spec/sfx-kelas.json" % (pid, ev["kelas"]))
            continue
        boleh = K.sfx_boleh(k)
        if not K.spec["kelas_event"][k].get("berbunyi", True) and ev.get("sfx"):
            e.append("%s: kelas %s tidak berbunyi, tetapi sfx %s dinyatakan" % (pid, k, ev["sfx"]))
        for s in ev.get("sfx", []):
            if s not in K.spec["sfx_kelas"]:
                e.append("%s: kelas SFX %s tidak ada di sfx_kelas" % (pid, s))
            elif s not in boleh:
                e.append("%s: SFX %s bukan anggota kelas %s (%s)" % (pid, s, k, sorted(boleh)))
    # kamera (I2)
    for kid in (d.get("keyframe") or {}).get("rujuk_kamera", []):
        if kid not in kamera["preset"]:
            e.append("%s: rujuk_kamera %s tidak ada di spec/kamera-preset.json" % (pid, kid))
    for nama, p in d.get("parameter", {}).items():
        sa = p.get("sumber_angka", "")
        m = re.match(r"spec/kamera-preset\.json#([A-Z]\d{2})\.(\w+)", sa)
        if m:
            kp = kamera["preset"].get(m.group(1))
            if not kp:
                e.append("%s: parameter %s merujuk kamera %s yang tidak ada" % (pid, nama, m.group(1)))
                continue
            sumber = kp["durasi_dtk"] if m.group(2) == "durasi" else (kp.get("parameter") or {}).get(m.group(2))
            if not sumber:
                e.append("%s: parameter %s merujuk %s.%s yang tidak ada" % (pid, nama, m.group(1), m.group(2)))
            elif "rentang" in p and [sumber.get("min"), sumber.get("maks")] != p["rentang"]:
                e.append("%s: rentang %s %s != spec kamera %s.%s [%s, %s]" % (pid, nama, p["rentang"], m.group(1), m.group(2), sumber.get("min"), sumber.get("maks")))
        if "rentang" in p and isinstance(p["default"], (int, float)) and not isinstance(p["default"], bool):
            lo, hi = p["rentang"]
            if not (lo - 1e-9 <= p["default"] <= hi + 1e-9):
                e.append("%s: default %s=%s di luar rentang %s" % (pid, nama, p["default"], p["rentang"]))
    # path
    for eng, a in (d.get("adaptor") or {}).items():
        if not path_ada(a["path"]):
            e.append("%s: adaptor %s tidak ada: %s" % (pid, eng, a["path"]))
        if a.get("catatan_terjemah") and not path_ada(a["catatan_terjemah"]):
            e.append("%s: catatan_terjemah tidak ada: %s" % (pid, a["catatan_terjemah"]))
    for s in d.get("sumber", []):
        if s["jenis"] in JENIS_BERKAS:
            rel = re.split(r"[#\s]", s["rujukan"])[0]
            if not path_ada(rel):
                e.append("%s: sumber %s tidak ada: %s" % (pid, s["jenis"], rel))
    for dup in d.get("duplikat", []) + d.get("pakai_bersama", []):
        if not os.path.exists(os.path.join(DIR_PRESET, dup + ".json")):
            e.append("%s: rujukan preset %s tidak ada" % (pid, dup))
    # .bukti/ = bukti lokal sesi kerja, tidak ikut git: rujukan ke sana mati di clone bersih. Bukti ringan disimpan di
    # pustaka/bukti/ (diff/, demo/, r2h-lint/) atau pustaka/hyperframes/<id>/.
    for jalur, nilai in _semua_string(d):
        if ".bukti/" in nilai:
            e.append("%s: %s merujuk .bukti/ (tidak ikut git; pindahkan ke pustaka/bukti/): %s" % (pid, jalur, nilai))
    for nama, blok in (("diff", d.get("diff")), ("r2h_lint", d.get("r2h_lint"))):
        if blok and blok.get("log") and ".bukti/" not in blok["log"] and not path_ada(blok["log"]):
            e.append("%s: %s.log tidak ada: %s" % (pid, nama, blok["log"]))
    demo = d.get("demo")
    if demo:
        for k in ("mp4", "strip", "events", "log"):
            if demo.get(k) and ".bukti/" not in demo[k] and not path_ada(demo[k]):
                e.append("%s: demo.%s tidak ada: %s" % (pid, k, demo[k]))
        if demo.get("md5_mp4") and path_ada(demo["mp4"]) and md5(os.path.join(AKAR, demo["mp4"])) != demo["md5_mp4"]:
            e.append("%s: md5 demo berubah (render ulang -> perbarui spec)" % pid)
    # HF variabel == parameter
    hf = (d.get("adaptor") or {}).get("hyperframes")
    if hf and hf["path"].endswith(".html") and path_ada(hf["path"]):
        var = variabel_hf(os.path.join(AKAR, hf["path"]))
        if var is not None:
            ids = {v["id"] for v in var}
            prm = {p.get("variabel_hf", n) for n, p in d.get("parameter", {}).items()}
            if prm - ids:
                e.append("%s: parameter tanpa variabel HF: %s" % (pid, sorted(prm - ids)))
            if d["status"] == "siap" and ids - prm:
                e.append("%s: variabel HF tidak dideklarasikan di spec: %s" % (pid, sorted(ids - prm)))
    # siap
    if d.get("status") == "siap":
        if not hf or hf.get("status") != "jalan":
            e.append("%s: siap tanpa adaptor HyperFrames berstatus jalan" % pid)
        if not demo or not demo.get("events"):
            e.append("%s: siap tanpa demo.events" % pid)
        elif path_ada(demo["events"]):
            evd = muat(os.path.join(AKAR, demo["events"]))
            if ev_validator is not None:
                for err in ev_validator.iter_errors(evd):
                    e.append("%s: events demo tidak valid: %s" % (pid, err.message))
            dek = {K.kanonik(x["kelas"]) for x in d.get("events", [])}
            ada = {K.kanonik(x["kelas"]) for x in evd.get("events", [])}
            if None in ada:
                e.append("%s: events demo memuat kelas di luar spec/sfx-kelas.json" % pid)
            if dek != ada:
                e.append("%s: kelas event demo %s != dideklarasikan %s" % (pid, sorted(x for x in ada if x), sorted(x for x in dek if x)))
            kosong = [x["id"] for x in evd.get("events", []) if x.get("wajib_bunyi") is None]
            if kosong:
                e.append("%s: events demo tanpa wajib_bunyi: %s" % (pid, kosong))
    return e


def _semua_string(x, jalur=""):
    """(jalur.field, nilai) untuk setiap string di dalam spec preset."""
    if isinstance(x, str):
        yield jalur or "(akar)", x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _semua_string(v, "%s.%s" % (jalur, k) if jalur else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _semua_string(v, "%s[%d]" % (jalur, i))


def cek_semua(cetak=True):
    js = validator()
    if js is None:
        print("PASANG DULU: pip install jsonschema (venv PC: ~/work/mg-venv/bin/python)")
        return 2, []
    K, kamera = Kelas(), muat(KAMERA)
    evv = js.Draft202012Validator(muat(EVENTS_SKEMA))
    salah, ids = [], {}
    for p, d in semua_preset():
        nama = os.path.splitext(os.path.basename(p))[0]
        if d.get("id") != nama:
            salah.append("%s: id %s != nama berkas" % (nama, d.get("id")))
        if d.get("id") in ids:
            salah.append("id ganda: %s" % d.get("id"))
        ids[d.get("id")] = p
        salah += cek_preset(d, K, kamera, js, evv)
    # INDEX
    if not os.path.exists(INDEX):
        salah.append("INDEX.json tidak ada: jalankan indeks.py bangun")
    else:
        idx = muat(INDEX)
        for err in js.Draft202012Validator(muat(SKEMA)).iter_errors(idx):
            salah.append("INDEX.json: skema: %s" % err.message)
        if idx != bangun_data():
            salah.append("INDEX.json tidak sinkron dengan preset/*.json: jalankan indeks.py bangun")
    if cetak:
        idx = bangun_data()
        print("preset:", idx["jumlah"])
        for s in salah:
            print("GAGAL", s)
        print("LULUS: %d preset, 0 pelanggaran" % len(ids) if not salah else "TIDAK LULUS: %d pelanggaran" % len(salah))
    return (1 if salah else 0), salah


# ---------------- cari ----------------
def cari(kata, kategori=None, kelas=None, status=None, segmen=None, semua=False):
    """Kontrak README: bawaan hanya preset siap; --semua melonggarkan filter STATUS (kandidat, perlu-adaptor ikut),
    bukan filter kata kunci. --status S memilih satu status persis. Kata kunci tidak cocok = tidak tampil."""
    K = Kelas()
    if status is None and not semua:
        status = "siap"
    kk = K.kanonik(kelas) if kelas else None
    hasil = []
    for _, d in semua_preset():
        if kategori and d["kategori"] != kategori:
            continue
        if status and d["status"] != status:
            continue
        if segmen and segmen not in d.get("segmen", []):
            continue
        if kk and kk not in {K.kanonik(e["kelas"]) for e in d.get("events", [])}:
            continue
        teks = " ".join([d["id"], d["nama"], d["fungsi"], " ".join(d.get("kapan", [])), d.get("catatan", ""),
                         " ".join(e["kelas"] for e in d.get("events", []))]).lower()
        skor = sum(teks.count(w.lower()) for w in kata) if kata else 1
        if skor:
            hasil.append((URUT_STATUS[d["status"]], -skor, -d["tingkat_jadi"], d))
    hasil.sort(key=lambda x: x[:3])
    for _, sk, _, d in hasil:
        hf = (d.get("adaptor") or {}).get("hyperframes", {}).get("path", "-")
        ev = ",".join(sorted({e["kelas"] for e in d.get("events", [])})) or "-"
        print("%-30s %-13s %-13s %3d%%  ev=%s\n    kapan: %s\n    hf: %s" % (d["id"], d["kategori"], d["status"], d["tingkat_jadi"], ev, d["kapan"][0], hf))
    if not hasil:
        print("tidak ada preset yang cocok; lihat README 'kapan menulis dari nol' dan katalog HyperFrames (%s catalog --query)" % HF_NPX)
    return hasil


def tambah(src):
    js = validator()
    if js is None:
        print("PASANG DULU: pip install jsonschema")
        return 2
    d = muat(src)
    salah = cek_preset(d, Kelas(), muat(KAMERA), js, js.Draft202012Validator(muat(EVENTS_SKEMA)))
    if salah:
        for s in salah:
            print("GAGAL", s)
        return 1
    tujuan = os.path.join(DIR_PRESET, d["id"] + ".json")
    if os.path.abspath(src) != os.path.abspath(tujuan):
        if os.path.exists(tujuan):
            print("GAGAL id %s sudah ada di pustaka (ganti id atau sunting berkasnya)" % d["id"])
            return 1
        shutil.copyfile(src, tujuan)
    tulis_json(INDEX, bangun_data())
    print("ditambahkan:", os.path.relpath(tujuan, AKAR), "; INDEX.json dibangun ulang")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("bangun")
    sub.add_parser("cek")
    c = sub.add_parser("cari")
    c.add_argument("kata", nargs="*")
    c.add_argument("--kategori"); c.add_argument("--kelas"); c.add_argument("--status"); c.add_argument("--segmen")
    c.add_argument("--semua", action="store_true")
    t = sub.add_parser("tambah"); t.add_argument("spec")
    v = sub.add_parser("variabel"); v.add_argument("html")
    a = ap.parse_args()
    if a.cmd == "bangun":
        d = bangun_data()
        tulis_json(INDEX, d)
        print("INDEX.json:", d["jumlah"])
        return 0
    if a.cmd == "cek":
        return cek_semua()[0]
    if a.cmd == "cari":
        cari(a.kata, a.kategori, a.kelas, a.status, a.segmen, a.semua)
        return 0
    if a.cmd == "tambah":
        return tambah(a.spec)
    if a.cmd == "variabel":
        var = variabel_hf(a.html) or []
        out = {}
        for x in var:
            tipe = {"number": "angka", "color": "warna", "boolean": "boolean", "enum": "pilihan"}.get(x.get("type"), "teks")
            p = {"tipe": tipe, "default": x.get("default"), "arti": x.get("label", x["id"])}
            if x.get("type") == "number" and "min" in x and "max" in x:
                p["rentang"] = [x["min"], x["max"]]
            if x.get("type") == "enum":
                p["pilihan"] = [o["value"] if isinstance(o, dict) else o for o in x.get("options", [])]
            out[x["id"]] = p
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0


if __name__ == "__main__":
    sys.exit(main())
