#!/usr/bin/env python3
"""Asset-First Contract (Protokol 1): resolusi ID aset terhadap asset-manifest.json + vault assets/verified/.

Kode proyek hanya boleh merujuk aset eksternal lewat ID buram (`<BrandAsset id="brand/claude-official" />`,
`<MediaSlot id="capture/premiere-fx-panel" />`, atau string 'brand/...' / 'capture/...'). Bila ID dirujuk tetapi
  - tidak ada di manifes, atau
  - verified:false, atau
  - berkas di `path` tidak ada,
keluarannya JSON `MISSING_ASSET_REQUEST` (blocking:true) dan proses keluar kode 3. Dilarang membuat fallback SVG/CSS.

  python3 asset_manifest.py <proyek>            # periksa; cetak JSON MISSING_ASSET_REQUEST bila ada yang kurang
  python3 asset_manifest.py <proyek> --validasi  # hanya validasi manifes terhadap skema
Modul ini juga dipakai dosa.py (`import asset_manifest`).
"""
import argparse, json, math, os, re, sys

KATEGORI_DEFAULT = ["brand", "capture", "photo", "media"]
VAULT = "assets/verified"
FOLDER = {"brand": "brands", "capture": "captures", "photo": "photos", "media": "media"}
EKSTENSI = {"brand": "svg", "capture": "mp4", "photo": "jpg", "media": "mp4"}
TIPE_PERMINTAAN = {"brand": "svg", "capture": "video_or_png", "photo": "image", "media": "video"}
INSTRUKSI = {
    "brand": "Unduh logo/ikon resmi {nama} dari press kit / brand guidelines pemilik merek atau Simple Icons, simpan ke {path}, lalu daftarkan di asset-manifest.json (verified:true, source.origin diisi).",
    "capture": "Rekam layar asli ({nama}) dengan software aslinya, simpan ke {path}, lalu daftarkan di asset-manifest.json (verified:true). Jangan digambar ulang dengan SVG/CSS.",
    "photo": "Sediakan foto berlisensi ({nama}) di {path}; catat asal dan lisensi/atribusi di source, lalu daftarkan di asset-manifest.json (verified:true).",
    "media": "Sediakan berkas media ({nama}) di {path} dan daftarkan di asset-manifest.json (verified:true, source.origin diisi).",
}
SKEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "asset-manifest.schema.json")
ID_RE = r"[a-z][a-z0-9-]*/[a-z0-9][a-z0-9._-]*(?:/[a-z0-9][a-z0-9._-]*)*"
EKS_BERKAS = re.compile(r"\.(svg|png|jpe?g|webp|gif|mp4|mov|webm|wav|mp3|json|tsx?|jsx?)$", re.I)
TAG_RE = re.compile(r"<(?:BrandAsset|MediaSlot)\b(?P<attr>[^>]*)", re.S)
ATTR_ID = re.compile(r"""\b(?:id|assetId)\s*=\s*(?:"([^"]+)"|'([^']+)'|\{\s*["'`]([^"'`]+)["'`]\s*\})""")
ATTR_RASIO = re.compile(r"""\b(?:aspect(?:Ratio)?|ratio)\s*=\s*(?:"([^"]+)"|'([^']+)'|\{\s*["'`]([^"'`]+)["'`]\s*\})""")


class ManifestError(Exception):
    pass


def _rasio(w, h):
    g = math.gcd(int(w), int(h)) or 1
    return f"{int(w) // g}:{int(h) // g}"


def validasi_skema(data):
    """Validasi tanpa dependensi jsonschema (cermin asset-manifest.schema.json). Mengembalikan daftar pesan galat."""
    err = []
    if not isinstance(data, dict):
        return ["manifes bukan objek JSON"]
    for k in data:
        if k not in ("$schema", "version", "assets"):
            err.append(f"kunci tak dikenal di akar: {k}")
    if data.get("version") != 1:
        err.append("version harus 1")
    aset = data.get("assets")
    if not isinstance(aset, list):
        return err + ["assets harus array"]
    lihat = set()
    ok_kunci = {"id", "category", "type", "path", "width", "height", "focalPoint", "verified", "source"}
    for i, a in enumerate(aset):
        p = f"assets[{i}]"
        if not isinstance(a, dict):
            err.append(f"{p}: bukan objek"); continue
        for k in ("id", "category", "type", "path", "verified", "source"):
            if k not in a:
                err.append(f"{p}: kunci wajib '{k}' tidak ada")
        for k in a:
            if k not in ok_kunci:
                err.append(f"{p}: kunci tak dikenal '{k}'")
        i_d = a.get("id")
        if isinstance(i_d, str):
            p = f"assets[{i}] ({i_d})"
            if not re.fullmatch(ID_RE, i_d):
                err.append(f"{p}: id tidak sesuai pola '<kategori>/<nama>' huruf kecil")
            if i_d in lihat:
                err.append(f"{p}: id ganda")
            lihat.add(i_d)
            if a.get("category") and not i_d.startswith(str(a["category"]) + "/"):
                err.append(f"{p}: id harus diawali '{a['category']}/'")
        if a.get("category") not in ("brand", "capture", "photo", "media"):
            err.append(f"{p}: category tidak valid")
        tipe = a.get("type")
        if tipe not in ("svg", "png", "jpg", "webp", "video", "audio", "lottie"):
            err.append(f"{p}: type tidak valid")
        jalur = a.get("path")
        if not isinstance(jalur, str) or not jalur.startswith(VAULT + "/"):
            err.append(f"{p}: path harus di dalam {VAULT}/ (vault)")
        elif ".." in jalur.split("/"):
            err.append(f"{p}: path tidak boleh memakai '..'")
        if not isinstance(a.get("verified"), bool):
            err.append(f"{p}: verified harus boolean")
        for k in ("width", "height"):
            if k in a and not (isinstance(a[k], int) and not isinstance(a[k], bool) and a[k] >= 1):
                err.append(f"{p}: {k} harus bilangan bulat >= 1")
        if tipe not in (None, "audio") and tipe in ("svg", "png", "jpg", "webp", "video", "lottie") and not (a.get("width") and a.get("height")):
            err.append(f"{p}: width dan height wajib untuk type {tipe}")
        fp = a.get("focalPoint")
        if fp is not None:
            if not (isinstance(fp, dict) and set(fp) == {"x", "y"} and all(isinstance(fp[k], (int, float)) and 0 <= fp[k] <= 1 for k in fp)):
                err.append(f"{p}: focalPoint harus {{x,y}} dalam 0..1")
        src = a.get("source")
        if not isinstance(src, dict) or not isinstance(src.get("origin"), str) or len(src.get("origin", "")) < 3:
            err.append(f"{p}: source.origin wajib (asal/atribusi aset)")
        elif any(k not in ("origin", "attribution", "license", "url") for k in src):
            err.append(f"{p}: source memuat kunci tak dikenal")
    return err


def muat_manifest(proyek, rel="asset-manifest.json"):
    """-> (assets_by_id, galat). Berkas tidak ada = ({}, [])  (ID apa pun yang dirujuk lalu dianggap hilang)."""
    p = os.path.join(proyek, rel)
    if not os.path.exists(p):
        return {}, []
    try:
        data = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError) as e:
        return {}, [f"{rel}: tidak bisa dibaca sebagai JSON ({e})"]
    galat = [f"{rel}: {m}" for m in validasi_skema(data)]
    oleh = {}
    for a in data.get("assets", []) if isinstance(data, dict) and isinstance(data.get("assets"), list) else []:
        if isinstance(a, dict) and isinstance(a.get("id"), str):
            oleh.setdefault(a["id"], a)
    return oleh, galat


def acuan_dari_teks(teks, kategori=None):
    """Temukan rujukan ID aset di teks sumber. -> list[(id, line, rasio|None)].
    Sumber rujukan: <BrandAsset/MediaSlot id=...>, assetId=..., dan literal string utuh 'brand/…' (tanpa ekstensi berkas)."""
    kategori = kategori or KATEGORI_DEFAULT
    hasil = []
    for m in TAG_RE.finditer(teks):
        mid = ATTR_ID.search(m.group("attr"))
        if mid:
            i_d = next(g for g in mid.groups() if g)
            r = ATTR_RASIO.search(m.group("attr"))
            hasil.append((i_d, teks.count("\n", 0, m.start()) + 1, next((g for g in r.groups() if g), None) if r else None))
    awalan = "(?:" + "|".join(re.escape(k) for k in kategori) + ")/"
    pola = re.compile(r"""(?<![\w./-])(["'`])(""" + awalan + r"""[A-Za-z0-9][A-Za-z0-9._/-]*)\1""")
    for m in pola.finditer(teks):
        i_d = m.group(2)
        if EKS_BERKAS.search(i_d):
            continue
        hasil.append((i_d, teks.count("\n", 0, m.start()) + 1, None))
    # unik per (id, baris)
    lihat, out = set(), []
    for i_d, ln, r in hasil:
        if (i_d, ln) not in lihat:
            lihat.add((i_d, ln)); out.append((i_d, ln, r))
    return out


def jalur_harapan(i_d, entri=None):
    if entri and isinstance(entri.get("path"), str):
        return entri["path"]
    kat, _, nama = i_d.partition("/")
    return f"{VAULT}/{FOLDER.get(kat, kat)}/{nama.replace('/', '-')}.{EKSTENSI.get(kat, 'bin')}"


def periksa(proyek, acuan, manifest_rel="asset-manifest.json"):
    """acuan: list[(id, file, line, rasio)]. -> (masalah, galat_manifes).
    masalah: list[dict(id, alasan, file, line, expected_path, type, aspect_ratio, source_instruction)] unik per id."""
    oleh, galat = muat_manifest(proyek, manifest_rel)
    masalah, lihat = [], set()
    for i_d, f, ln, rasio in acuan:
        if i_d in lihat:
            continue
        e = oleh.get(i_d)
        alasan = None
        if e is None:
            alasan = "not_in_manifest"
        elif e.get("verified") is not True:
            alasan = "verified_false"
        else:
            jalur = e.get("path") if isinstance(e.get("path"), str) else ""
            if not jalur or not os.path.isfile(os.path.join(proyek, jalur)):
                alasan = "file_missing"
        if not alasan:
            continue
        lihat.add(i_d)
        kat = i_d.partition("/")[0]
        jalur = jalur_harapan(i_d, e)
        tipe = TIPE_PERMINTAAN.get(kat, "file") if e is None else {"png": "png", "jpg": "jpg", "svg": "svg", "video": "video"}.get(e.get("type"), e.get("type", "file"))
        rs = rasio or (_rasio(e["width"], e["height"]) if e and isinstance(e.get("width"), int) and isinstance(e.get("height"), int) else None)
        m = {"id": i_d, "type": tipe, "expected_path": jalur}
        if rs:
            m["aspect_ratio"] = rs
        nama = i_d.partition("/")[2]
        m["source_instruction"] = INSTRUKSI.get(kat, INSTRUKSI["media"]).format(nama=nama, path=jalur)
        m["reason"] = alasan
        m["referenced_at"] = f"{f}:{ln}"
        masalah.append(m)
    return masalah, galat


def permintaan(masalah):
    """Format mandat: status, blocking, required_assets[] (id, type, expected_path, aspect_ratio?, source_instruction).
    `reason` dan `referenced_at` adalah tambahan aditif (tidak mengubah kontrak)."""
    return {"status": "MISSING_ASSET_REQUEST", "blocking": True, "required_assets": masalah}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proyek")
    ap.add_argument("--validasi", action="store_true", help="hanya validasi manifes terhadap skema")
    ap.add_argument("--src", action="append", help="folder sumber relatif proyek (default remotion/src atau src)")
    a = ap.parse_args(argv)
    P = os.path.abspath(a.proyek)
    oleh, galat = muat_manifest(P)
    if galat:
        print("MANIFES TIDAK VALID:\n  " + "\n  ".join(galat), file=sys.stderr)
        return 1
    if a.validasi:
        print(f"manifes ok ({len(oleh)} aset)", file=sys.stderr); return 0
    srcs = a.src or [d for d in ("remotion/src", "src") if os.path.isdir(os.path.join(P, d))]
    acuan = []
    for s in srcs:
        for dp, dn, fn in os.walk(os.path.join(P, s)):
            dn[:] = [d for d in dn if d not in ("node_modules", ".bundle", "toolkit")]
            for f in fn:
                if f.endswith((".tsx", ".ts", ".jsx", ".js")):
                    fp = os.path.join(dp, f)
                    for i_d, ln, rs in acuan_dari_teks(open(fp, encoding="utf-8", errors="replace").read()):
                        acuan.append((i_d, os.path.relpath(fp, P), ln, rs))
    m, _ = periksa(P, acuan)
    if m:
        print(json.dumps(permintaan(m), indent=2, ensure_ascii=False)); return 3
    print(f"aset ok ({len({a[0] for a in acuan})} ID dirujuk, semua terverifikasi)", file=sys.stderr); return 0


if __name__ == "__main__":
    sys.exit(main())
