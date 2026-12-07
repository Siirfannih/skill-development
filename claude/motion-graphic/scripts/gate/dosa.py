#!/usr/bin/env python3
"""Gerbang dosa: kegagalan TERBUKTI di video kita (Kasus A tuntunly_canvas_v8, Kasus B siirfan_edit_ulang) menjadi hard error.

Kebijakan: gerbang di sini MEMBLOKIR (keluar non-nol), mengesampingkan kebijakan "gerbang informasi" lama, khusus untuk
gerbang-gerbang di bawah. Setiap gerbang berasal dari satu bug yang terlihat di video (lihat README.md). Tidak ada nilai
dari video referensi yang dijadikan gerbang (AMANDEMEN 8 Des). Ambang diatur per proyek lewat <proyek>/gerbang-dosa.json.

Subperintah (semua mencetak JSON status ke stdout, laporan manusia ke stderr):
  aset    <proyek>               ID aset dirujuk tapi tidak ada/verified:false/berkas hilang -> MISSING_ASSET_REQUEST (exit 3)
  svg     <proyek>               (a) SVG merek buatan tangan & rekonstruksi UI software tanpa aset vault
  warna   <proyek>               (b) hex/rgb di luar file token; biru generik pesan khusus
  bocor   <proyek>               (c) identitas internal di teks layar (JSX, props string, JSON storyboard/lapisan)
  transisi <proyek>              (f) wipe melewati batas klip dasar; dua blok keluar-masuk di area sama (dari lego.json)
  statis  <proyek>               semua gerbang sumber di atas (aset+svg+warna+bocor+transisi): dipanggil lapisan.py sebelum render
  video-statis <video> [--proyek P]   (d) static hold di VIDEO AKHIR (seluruh video)
  video-ocr    <video> [--proyek P]   (c) OCR video akhir terhadap pola kebocoran
  video   <proyek> --video V     video-statis + video-ocr
  semua   <proyek> [--video V]   statis, plus video bila --video

Kode keluar: 0 lulus · 1 ada dosa · 2 alat cek gagal/dependensi hilang (BUKAN lewat) · 3 MISSING_ASSET_REQUEST.
Izin sengaja: komentar `// dosa-ok: <svg|warna|bocor> <alasan>` (baris itu atau baris di atasnya) atau daftar izin eksplisit
di gerbang-dosa.json (wajib `alasan`). Setiap izin yang dipakai dicetak.
"""
import argparse, bisect, colorsys, concurrent.futures as cf, fnmatch, json, os, re, shutil, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import asset_manifest as AM  # noqa: E402

EKS_KODE = (".tsx", ".ts", ".jsx", ".js", ".mjs")
EKS_TEKS = EKS_KODE + (".html", ".htm", ".css")
DEFAULT_CFG = {
    "versi": 1,
    "src": None,
    "abaikan": ["toolkit/", "node_modules/", ".bundle/", "dist/", "build/", "out/", ".git/"],
    "manifest": "asset-manifest.json",
    "kategori_id": list(AM.KATEGORI_DEFAULT),
    "merek": {"tambah": [], "hapus": []},
    "svg": {"izin": []},
    "warna": {"file_token": ["tema.ts", "tokens.ts", "token.ts", "warna.ts", "theme.ts", "colors.ts", "palette.ts"],
              "izin": [], "izinkan_netral": True, "file_izin": [], "tanpa_brand_ok": False},
    "bocor": {"izin": [], "file_izin": [], "kata_internal": [], "kode_shot": r"\b[A-Z]\d{2}\b",
              "json": ["lego/lapisan.json", "storyboard/**/*.json"]},
    "statis": {"maks_dtk": 3.0, "ambang_gerak": 0.1, "fps": 8, "jendela_dtk": 0.5, "izin": []},
    "transisi": {"toleransi_frame": 1, "jendela_ganti_dtk": 0.8, "wipe_keluar_frame": None},
}


class AlatGagal(Exception):
    """Alat cek tidak bisa berjalan (dependensi hilang, crash). Selalu menjadi ERROR, tidak pernah lewat diam-diam."""


# ----------------------------------------------------------------------------------------------- konfigurasi
def _gabung(dasar, atas, jalur=""):
    out = dict(dasar)
    for k, v in atas.items():
        if k not in dasar:
            raise ValueError(f"gerbang-dosa.json: kunci tak dikenal '{jalur}{k}'")
        if isinstance(dasar[k], dict) and isinstance(v, dict) and dasar[k]:
            out[k] = _gabung(dasar[k], v, jalur + k + ".")
        else:
            out[k] = v
    return out


def _cek_izin(cfg):
    for bagian, kunci, wajib in (("svg", "izin", "file"), ("warna", "file_izin", "file"), ("bocor", "izin", "pola"),
                                  ("bocor", "file_izin", "file"), ("statis", "izin", "mulai")):
        for e in cfg[bagian][kunci]:
            if not isinstance(e, dict) or wajib not in e or not str(e.get("alasan", "")).strip():
                raise ValueError(f"gerbang-dosa.json: {bagian}.{kunci} harus objek dengan '{wajib}' dan 'alasan' tidak kosong: {e!r}")
    if cfg["statis"]["maks_dtk"] <= 0 or cfg["statis"]["fps"] < 1:
        raise ValueError("gerbang-dosa.json: statis.maks_dtk > 0 dan statis.fps >= 1")
    try:
        re.compile(cfg["bocor"]["kode_shot"])
        for e in cfg["bocor"]["izin"]:
            re.compile(e["pola"])
    except re.error as e:
        raise ValueError(f"gerbang-dosa.json: regex tidak valid: {e}")


def muat_config(proyek, path=None):
    p = path or os.path.join(proyek, "gerbang-dosa.json") if proyek else path
    cfg = json.loads(json.dumps(DEFAULT_CFG))
    if p and os.path.exists(p):
        try:
            cfg = _gabung(cfg, json.load(open(p, encoding="utf-8")))
        except ValueError as e:
            raise ValueError(str(e))
    _cek_izin(cfg)
    if proyek and not cfg["src"]:
        cfg["src"] = [d for d in ("remotion/src", "src") if os.path.isdir(os.path.join(proyek, d))]
    return cfg


# ----------------------------------------------------------------------------------------------- temuan
class Laporan:
    def __init__(self):
        self.temuan, self.izin_dipakai, self.alat_gagal, self.info = [], [], [], []

    def tambah(self, gerbang, kode, pesan, file=None, line=None, cuplikan=None, **ekstra):
        t = {"gerbang": gerbang, "kode": kode, "pesan": pesan}
        if file is not None: t["file"] = file
        if line is not None: t["line"] = line
        if cuplikan: t["cuplikan"] = cuplikan[:160]
        t.update(ekstra)
        self.temuan.append(t)

    def izin(self, gerbang, file, line, alasan, apa=""):
        self.izin_dipakai.append({"gerbang": gerbang, "file": file, "line": line, "alasan": alasan, "apa": apa[:80]})

    def gagal(self, gerbang, pesan):
        self.alat_gagal.append({"gerbang": gerbang, "kode": "ALAT_GAGAL", "pesan": pesan})


# ----------------------------------------------------------------------------------------------- berkas & leksikal
def cocok_glob(rel, pola):
    rel = rel.replace(os.sep, "/")
    if pola.endswith("/"):
        return rel.startswith(pola) or ("/" + pola) in ("/" + rel)
    return fnmatch.fnmatch(rel, pola) or fnmatch.fnmatch(os.path.basename(rel), pola) or rel.endswith("/" + pola)


def daftar_berkas(proyek, cfg, eks=EKS_TEKS):
    out = []
    for s in cfg["src"] or []:
        akar = os.path.join(proyek, s)
        for dp, dn, fn in os.walk(akar):
            dn[:] = sorted(d for d in dn if not any(cocok_glob(os.path.relpath(os.path.join(dp, d), proyek) + "/", a) for a in cfg["abaikan"]))
            for f in sorted(fn):
                fp = os.path.join(dp, f)
                rel = os.path.relpath(fp, proyek)
                if f.endswith(eks) and not f.endswith(".d.ts") and os.path.getsize(fp) < 1_500_000 \
                        and not any(cocok_glob(rel, a) for a in cfg["abaikan"]):
                    out.append(fp)
    return out


class Lex:
    __slots__ = ("src", "nc", "ns", "lits", "komentar", "_nl")


def lex(src):
    """Pemindai leksikal TS/TSX ringan. nc = kode tanpa komentar; ns = tanpa komentar dan tanpa isi string;
    lits = [(pos, end, nilai)] literal string/template; komentar = [(line, teks)]."""
    n = len(src)
    nc, ns = list(src), list(src)
    lits, kom = [], []
    nl = [i for i, c in enumerate(src) if c == "\n"]

    def baris(p):
        return bisect.bisect_left(nl, p) + 1

    def kosong(arr, a, b):
        for k in range(a, b):
            if arr[k] != "\n":
                arr[k] = " "

    i = 0
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            j = n if j < 0 else j
            kom.append((baris(i), src[i + 2:j])); kosong(nc, i, j); kosong(ns, i, j); i = j
        elif c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            j = n if j < 0 else j + 2
            kom.append((baris(i), src[i + 2:j - 2])); kosong(nc, i, j); kosong(ns, i, j); i = j
        elif c in "\"'":
            k = i + 1
            while k < n and src[k] != c and src[k] != "\n":
                k += 2 if src[k] == "\\" else 1
            if k < n and src[k] == c:
                lits.append((i, k + 1, src[i + 1:k])); kosong(ns, i + 1, k); i = k + 1
            else:
                i += 1  # kutip nyasar (apostrof di teks JSX)
        elif c == "`":
            k, buf = i + 1, []
            while k < n and src[k] != "`":
                if src[k] == "\\":
                    buf.append(src[k:k + 2]); k += 2
                elif src[k] == "$" and k + 1 < n and src[k + 1] == "{":
                    d, k = 1, k + 2
                    while k < n and d:
                        d += (src[k] == "{") - (src[k] == "}"); k += 1
                    buf.append("{}")
                else:
                    buf.append(src[k]); k += 1
            lits.append((i, min(k + 1, n), "".join(buf))); kosong(ns, i + 1, min(k, n)); i = k + 1
        else:
            i += 1
    L = Lex()
    L.src, L.nc, L.ns, L.lits, L.komentar, L._nl = src, "".join(nc), "".join(ns), lits, kom, nl
    return L


def _baris(L, pos):
    return bisect.bisect_left(L._nl, pos) + 1


def waiver_map(L, gerbang_ok):
    """{line: alasan} untuk komentar `dosa-ok: <gerbang> <alasan>`; berlaku di baris komentar dan baris sesudahnya.
    Tanpa alasan -> (None) dilaporkan sebagai IZIN_TANPA_ALASAN."""
    m, tanpa = {}, []
    for ln, teks in L.komentar:
        mm = re.search(r"dosa-ok:\s*(\w+)\s*(.*)", teks)
        if mm and mm.group(1) == gerbang_ok:
            alasan = mm.group(2).strip().rstrip("*/ ").strip()
            if len(alasan) < 4:
                tanpa.append(ln)
            else:
                span = teks.count("\n")
                for k in range(ln, ln + span + 2):
                    m[k] = alasan
    return m, tanpa


def _file_diizinkan(rel, daftar):
    for e in daftar:
        if cocok_glob(rel, e["file"]):
            return e["alasan"]
    return None


# ----------------------------------------------------------------------------------------------- (a) SVG merek
MEREK_DEFAULT = [
    "claude", "anthropic", "chatgpt", "openai", "gpt", "gemini", "copilot", "premiere", "after effects", "aftereffects", "adobe", "photoshop",
    "illustrator", "lightroom", "figma", "dock", "macos", "finder", "capcut", "davinci", "final cut", "canva", "notion", "slack", "github",
    "vscode", "youtube", "instagram", "tiktok", "whatsapp", "apple", "google", "microsoft", "spotify", "netflix", "linkedin", "twitter",
]
# Subset yang berarti "software berantarmuka rumit": komponen bernama begini harus memakai rekaman layar asli (MediaSlot), bukan CSS.
SOFTWARE_UI = ["claude", "chatgpt", "premiere", "after effects", "aftereffects", "photoshop", "illustrator", "figma", "dock", "finder",
               "capcut", "davinci", "final cut", "canva", "notion", "slack", "vscode", "macos"]
RE_KATA = re.compile(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+")


def punya_merek(teks, daftar):
    """Cocok kata/frasa merek pada token camelCase/snake: 'ClaudePromptPanel' -> claude; 'claudeOrange' -> claude."""
    token = " ".join(w.lower() for w in RE_KATA.findall(teks))
    return sorted({m for m in daftar if re.search(r"(?<![a-z])" + re.escape(m) + r"(?![a-z])", token)})


def _daftar_merek(cfg, dasar):
    hapus = {x.lower() for x in cfg["merek"]["hapus"]}
    return [m for m in dasar if m not in hapus] + [x.lower() for x in cfg["merek"]["tambah"]]


RE_SVG = re.compile(r"<svg\b.*?</svg>", re.S)
RE_GAMBAR = re.compile(r"<(path|polygon|polyline)\b[^>]*\b(d|points)\s*=", re.S)
RE_VAULT = re.compile(r"MediaSlot|BrandAsset|assets/verified|\"capture/|'capture/|\"brand/|'brand/")


def gerbang_svg(proyek, cfg, lap):
    merek, sw = _daftar_merek(cfg, MEREK_DEFAULT), _daftar_merek(cfg, SOFTWARE_UI)
    for fp in daftar_berkas(proyek, cfg):
        rel = os.path.relpath(fp, proyek)
        try:
            src = open(fp, encoding="utf-8", errors="replace").read()
        except OSError as e:
            lap.gagal("svg", f"tidak bisa membaca {rel}: {e}"); continue
        L = lex(src) if fp.endswith(EKS_KODE) else None
        nc = L.nc if L else src
        wm, tanpa = waiver_map(L, "svg") if L else ({}, [])
        for ln in tanpa:
            lap.tambah("svg", "IZIN_TANPA_ALASAN", "komentar dosa-ok: svg wajib menyebut alasan (>= 4 huruf)", rel, ln)
        izin_cfg = _file_diizinkan(rel, cfg["svg"]["izin"])
        baris_src = src.split("\n")
        for m in RE_SVG.finditer(nc):
            blok = m.group(0)
            if not RE_GAMBAR.search(blok):
                continue
            l0 = nc.count("\n", 0, m.start()) + 1
            l1 = l0 + blok.count("\n")
            konteks = " ".join([os.path.splitext(os.path.basename(rel))[0], blok,
                                "\n".join(baris_src[max(0, l0 - 5):l0 - 1]),
                                " ".join(t for ln, t in (L.komentar if L else []) if l0 - 8 <= ln <= l1)])
            hit = punya_merek(konteks, merek)
            if not hit:
                continue
            alasan = izin_cfg or next((wm[k] for k in range(l0 - 1, l1 + 1) if k in wm), None)
            if alasan:
                lap.izin("svg", rel, l0, alasan, "SVG merek " + "/".join(hit)); continue
            lap.tambah("svg", "SVG_MEREK_TIRUAN",
                       f"inline <svg><path> buatan tangan untuk merek pihak ketiga ({', '.join(hit)}). Dilarang: pakai <BrandAsset id=\"brand/...\"> dari asset-manifest.json "
                       "(vault assets/verified/); bila aset belum ada, berhenti dan keluarkan MISSING_ASSET_REQUEST.",
                       rel, l0, baris_src[l0 - 1].strip())
        # rekonstruksi UI software: komponen bernama merek/software, besar, tanpa MediaSlot/BrandAsset/vault
        stem = os.path.splitext(os.path.basename(rel))[0]
        kepala = " ".join(t for ln, t in (L.komentar if L else []) if ln <= 40)
        hit = punya_merek(stem, sw)
        if not hit and re.search(r"bukan tangkapan layar|tiruan|replika|recreat", kepala, re.I):
            hit = punya_merek(kepala, sw)
        if hit and len(baris_src) >= 25 and not RE_VAULT.search(src) and fp.endswith(EKS_KODE):
            alasan = izin_cfg or wm.get(1) or next(iter(wm.values()), None)
            if alasan:
                lap.izin("svg", rel, 1, alasan, "rekonstruksi UI " + "/".join(hit)); continue
            lap.tambah("svg", "REKONSTRUKSI_UI_MEREK",
                       f"komponen UI software/merek ({', '.join(hit)}) digambar ulang dengan CSS/SVG tanpa MediaSlot/BrandAsset. "
                       "Software rumit wajib rekaman layar asli: <MediaSlot id=\"capture/...\"> dari vault, atau MISSING_ASSET_REQUEST.",
                       rel, 1, baris_src[0].strip())


# ----------------------------------------------------------------------------------------------- (b) warna
HEX = re.compile(r"(?<![\w&#])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])")
FUNGSI_WARNA = re.compile(r"\b(rgba?|hsla?|hwb|oklch|oklab)\(\s*([^)]*)\)", re.I)
TW_BIRU = re.compile(r"\b(?:bg|text|border|ring|from|to|via|fill|stroke|outline|decoration|accent|shadow|divide|caret)-blue-\d{2,3}\b")
NAMA_BIRU = {"blue", "dodgerblue", "royalblue", "cornflowerblue", "steelblue", "deepskyblue", "mediumblue", "skyblue"}
BIRU_GENERIK = {"#007AFF", "#2563EB", "#3B82F6", "#0A66D8", "#2E5BFF",
                # keluarga Tailwind blue 50..950
                "#EFF6FF", "#DBEAFE", "#BFDBFE", "#93C5FD", "#60A5FA", "#1D4ED8", "#1E40AF", "#1E3A8A", "#172554"}


def hex_norm(h):
    h = h.upper().lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    return "#" + h[:6]


def hue_biru(h):
    r, g, b = (int(h[1:3], 16) / 255, int(h[3:5], 16) / 255, int(h[5:7], 16) / 255)
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    return 195 <= hh * 360 <= 248 and s >= 0.35 and v >= 0.30


def _netral_fungsi(isi):
    n = [x.strip() for x in re.split(r"[,\s/]+", isi) if x.strip()]
    try:
        v = [float(x.rstrip("%")) for x in n[:3]]
    except ValueError:
        return False
    return v == [0, 0, 0] or v == [255, 255, 255]


def gerbang_warna(proyek, cfg, lap):
    w = cfg["warna"]
    izin = {hex_norm(x) for x in w["izin"] if re.fullmatch(r"#[0-9a-fA-F]{3,8}", x)}
    if w["izinkan_netral"]:
        izin |= {"#FFFFFF", "#000000"}
    for fp in daftar_berkas(proyek, cfg):
        if fp.endswith(".html") or fp.endswith(".htm"):
            continue
        rel = os.path.relpath(fp, proyek)
        try:
            src = open(fp, encoding="utf-8", errors="replace").read()
        except OSError as e:
            lap.gagal("warna", f"tidak bisa membaca {rel}: {e}"); continue
        L = lex(src) if fp.endswith(EKS_KODE) else None
        nc = L.nc if L else re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), src, flags=re.S)
        wm, tanpa = waiver_map(L, "warna") if L else ({}, [])
        for ln in tanpa:
            lap.tambah("warna", "IZIN_TANPA_ALASAN", "komentar dosa-ok: warna wajib menyebut alasan", rel, ln)
        izin_file = _file_diizinkan(rel, w["file_izin"])
        token = any(cocok_glob(rel, t) for t in w["file_token"])
        baris_src = src.split("\n")

        def laporkan(kode, pesan, pos, cup):
            ln = nc.count("\n", 0, pos) + 1
            alasan = izin_file or wm.get(ln)
            if alasan:
                lap.izin("warna", rel, ln, alasan, cup); return
            lap.tambah("warna", kode, pesan, rel, ln, baris_src[ln - 1].strip())

        for m in HEX.finditer(nc):
            h = "#" + m.group(1)
            if nc[max(0, m.start() - 4):m.start()].endswith("url("):
                continue
            pre = nc[max(0, m.start() - 1):m.start()]
            if m.group(1).isdigit() and len(m.group(1)) <= 4 and pre not in "\"'`":
                continue  # '#123' di teks, bukan warna
            n = hex_norm(h)
            if n in BIRU_GENERIK:
                if token or n in izin:
                    if token:
                        laporkan("BIRU_GENERIK_TOKEN", f"{h} adalah biru generik (daftar dosa Kasus B/A) dan tidak boleh jadi nilai token. Ambil warna dari brand proyek (BRAND.md) atau minta ke user; jangan biru default.", m.start(), h)
                else:
                    laporkan("BIRU_GENERIK", f"{h} = biru generik hardcoded di komponen. Pakai token merek proyek (tema.ts), bukan literal.", m.start(), h)
                continue
            if token or n in izin:
                continue
            ket = " (keluarga biru; biru harus datang dari token merek)" if hue_biru(n) else ""
            laporkan("WARNA_HARDCODED", f"{h} hardcoded di luar file token{ket}. Pindahkan ke tema.ts/token lalu rujuk lewat nama.", m.start(), h)
        for m in FUNGSI_WARNA.finditer(nc):
            if (w["izinkan_netral"] and _netral_fungsi(m.group(2))) or token:
                continue
            laporkan("WARNA_HARDCODED", f"{m.group(0)} hardcoded di luar file token.", m.start(), m.group(0))
        if token and not os.path.exists(os.path.join(proyek, "BRAND.md")) and not w.get("tanpa_brand_ok"):
            for m in re.finditer(r"(?:merek|primer|primary|aksen|accent|brand)\w*\s*[:=]\s*[\"']?(#[0-9a-fA-F]{6})\b", nc, re.I):
                if hue_biru(hex_norm(m.group(1))) and hex_norm(m.group(1)) not in BIRU_GENERIK:
                    laporkan("BIRU_TOKEN_TANPA_BRAND", f"warna merek {m.group(1)} berhue biru, tetapi proyek tidak punya BRAND.md sebagai sumbernya (Bug 4: biru default bocor jadi identitas). "
                             "Isi BRAND.md dari brand yang diberikan user, atau minta warna merek ke user; jangan pilih biru sendiri.", m.start(), m.group(0))
        if not token:
            for m in TW_BIRU.finditer(nc):
                laporkan("BIRU_GENERIK", f"kelas Tailwind '{m.group(0)}' = biru generik. Pakai token merek proyek.", m.start(), m.group(0))
            if L:
                for pos, end, nilai in L.lits:
                    if nilai.strip().lower() in NAMA_BIRU:
                        laporkan("BIRU_GENERIK", f"nama warna CSS '{nilai}' = biru generik hardcoded.", pos, nilai)


# ----------------------------------------------------------------------------------------------- (c) kebocoran identitas
EKS_RE = r"(?:mp4|mov|mkv|webm|avi|wav|mp3|m4a|aac|flac|ogg|ttf|otf|woff2?|md|json|tsx?|jsx|py|sh|ya?ml|toml|csv|srt|vtt|psd|aep|prproj|drp|txt|pdf|docx?|xlsx?|pptx?|png|jpe?g|gif|webp|svg|zip)"
POLA = [
    ("BOCOR_NAMA_BERKAS", re.compile(rf"(?<![\w@-])\w[\w-]*(?:\.[\w-]+)*\.{EKS_RE}\b(?![\w-])", re.I), "nama berkas kerja"),
    ("BOCOR_HASH", re.compile(r"(?<![\w])(?:[\w-]*[-_])?(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b"), "hash berkas"),
    ("BOCOR_PATH", re.compile(r"(?<![\w:/])(?:\./|\.\./|~/|/home/|/mnt/|/Users/|/tmp/|/var/|/etc/|/usr/|[A-Z]:\\)[\w./\\-]+"), "path"),
    ("BOCOR_PATH", re.compile(r"(?<![\w/.-])(?:footage|references?|remotion|node_modules|qc|lego|storyboard|exports|projects)/(?=[\w.]|\s|$)"), "path folder kerja"),
    ("BOCOR_PATH", re.compile(r"(?<![\w/.-])(?:audio|src|out|data|fonts|public|dist)/(?:[\w.-]+\.\w{2,5}\b|(?=\s|$))"), "path folder kerja"),
    ("BOCOR_KODE_SHOT", re.compile(r"\b[A-D]\d-[a-z][a-z0-9-]+\b"), "id lapisan/komposisi"),
    ("BOCOR_PERINTAH", re.compile(r"(?:(?<![\w])\./[\w.-]+\s|\bnpx\s+\w|\bnpm\s+(?:run|i|install|ci|exec)\b|\bpython3?\s+[\w./-]|\bpip3?\s+install\b|"
                                  r"\bnode\s+[\w./-]+\.m?[jt]s\b|\bsudo\s|\bffmpeg\s+-|\bgit\s+(?:commit|push|pull|clone|checkout|add|status)\b|"
                                  r"\bremotion\s+(?:render|still|studio)\b|\bchmod\s|\bssh\s+\w|\bcurl\s+-|\bbash\s+[\w./-]+)"), "perintah terminal"),
    ("BOCOR_PENANDA", re.compile(r"REF[-_ ]?SPEC|Referensi\s*:|\bKIBLAT\b|\bBRIEF-\w+|\bTODO\b|\bFIXME\b|lorem ipsum|\[object Object\]|\bundefined\b", re.I), "penanda internal/placeholder"),
    ("BOCOR_REFERENSI_WAKTU", re.compile(r"\b[A-Za-z][\w-]*\s+\d{1,2}:\d{2}(?::\d{2})?\s*\([^)]{2,30}\)|\b(?:ref|referensi|kiblat|reference)\s*\d{1,2}:\d{2}", re.I), "rujukan 'nama mm:ss (label)' ke video referensi"),
    ("BOCOR_NAMA_KERJA", re.compile(r"\b(?:raw|IMG|DSC|MVI|VID|GOPR|PXL|clip|take)[_-]\d{3,}\b", re.I), "nama klip mentah"),
    ("BOCOR_UKURAN_SPEK", re.compile(r"\d+(?:\s*[–—]\s*|-|\s-\s)\d+\s*px\b"), "ukuran spek tata letak"),
]
POLA_PX = re.compile(r"\b\d{2,4}\s*px\b")


def _prosa(s):
    return len([w for w in re.findall(r"[A-Za-z]{3,}", s)]) >= 2


def cari_bocor(teks, cfg_bocor, slug=None, ocr=False, prosa_ok=True):
    """-> [(kode, cocok, ket)] dengan span tidak tumpang tindih. Dipakai gerbang sumber dan OCR video."""
    hasil, pakai = [], []
    teks_ = re.sub(r"https?://\S+", " ", teks)
    pola = list(POLA)
    pola.append(("BOCOR_KODE_SHOT", re.compile(r"\b[A-Z][0-9O@][0-9O@]\b") if ocr else re.compile(cfg_bocor["kode_shot"]), "kode shot"))
    kata = [k for k in cfg_bocor["kata_internal"] if k]
    if slug:
        kata.append(slug)
    if kata:
        pola.append(("BOCOR_KATA_INTERNAL", re.compile("|".join(re.escape(k) for k in kata), re.I), "kata internal proyek"))
    if prosa_ok and _prosa(teks_):
        pola.append(("BOCOR_UKURAN_SPEK", POLA_PX, "ukuran spek tata letak"))
    for kode, rx, ket in pola:
        for m in rx.finditer(teks_):
            s = m.group(0).strip()
            if not s:
                continue
            if kode == "BOCOR_PERINTAH":
                s = teks_[m.start():m.start() + 60].split("\n")[0].strip()
            if kode == "BOCOR_KODE_SHOT" and ocr and not re.search(r"\d", s):
                continue
            if kode == "BOCOR_HASH":
                inti = re.search(r"[0-9a-f]{7,40}$", s)
                if not inti or not (re.search(r"\d", inti.group(0)) and re.search(r"[a-f]", inti.group(0))):
                    continue
            if any(a < m.end() and m.start() < b for a, b in pakai):
                continue
            if any(re.search(e["pola"], s) for e in cfg_bocor["izin"]):
                continue
            pakai.append((m.start(), m.end())); hasil.append((kode, s, ket))
    return hasil


NON_TAMPIL = {"src", "srcset", "href", "url", "path", "source", "poster", "from", "id", "key", "classname", "class", "type", "kind", "comp",
              "komponen", "fontfamily", "font", "import", "module", "d", "viewbox", "points", "transform", "fill", "stroke", "asset", "aset",
              "xmlns", "rel", "target", "role", "name", "ref", "as", "mode", "easing", "kurva", "variant", "layout", "position", "display",
              "background", "backgroundimage", "transition", "animation", "filter", "mixblendmode", "boxshadow", "border"}
RE_FUNGSI_NON = re.compile(r"(?:staticFile|require|import|new Error|Error|console\.\w+|delayRender|continueRender|querySelector(?:All)?|"
                           r"getElementById|fetch|spawn|exec\w*|resolve|join|readFile\w*|readdir\w*|existsSync|loadFont|Symbol|"
                           r"useVideoConfig|interpolate\w*|spring)\s*\(\s*$")


def konteks_literal(L, pos):
    pre = L.nc[max(0, pos - 80):pos].rstrip()
    if re.search(r"(===?|!==?|\bcase)$", pre):
        return False
    if RE_FUNGSI_NON.search(pre):
        return False
    awal = L.src[L.src.rfind("\n", 0, pos) + 1:pos]
    if re.match(r"\s*(import\s|export\s.*\sfrom\s)", awal):
        return False
    m = re.search(r"""(?:["']([\w$-]+)["']|([\w$]+))\s*[:=]\s*(?:\{\s*)?$""", pre)
    if m and (m.group(1) or m.group(2)).lower() in NON_TAMPIL:
        return False
    return True


RE_JSX = re.compile(r"(?<=[\w\"'`}])>([^<>{}]*[A-Za-z][^<>{}]*)(?=[<{])")


def teks_layar_kode(L):
    """-> [(line, teks, jenis)] : teks JSX dan literal string yang kemungkinan tampil."""
    out = []
    for m in RE_JSX.finditer(L.ns):
        t = L.src[m.start(1):m.end(1)]
        if re.search(r"=>|&&|\|\||;|=", t) or not re.match(r"\s*[A-Za-z0-9\"“‘'¿¡$€@#%(\-]", t):
            continue
        lead = len(t) - len(t.lstrip())
        out.append((_baris(L, m.start(1) + lead), " ".join(t.split()), "jsx"))
    for pos, end, nilai in L.lits:
        if nilai.strip() and konteks_literal(L, pos):
            out.append((_baris(L, pos), nilai, "literal"))
    return out


def _json_teks(node, jalur=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() in NON_TAMPIL:
                continue
            yield from _json_teks(v, f"{jalur}.{k}" if jalur else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _json_teks(v, f"{jalur}[{i}]")
    elif isinstance(node, str) and node.strip():
        yield jalur, node


def gerbang_bocor(proyek, cfg, lap):
    slug = os.path.basename(os.path.abspath(proyek))
    slug = slug if len(slug) >= 8 and "-" in slug else None
    B = cfg["bocor"]
    for fp in daftar_berkas(proyek, cfg, EKS_KODE):
        rel = os.path.relpath(fp, proyek)
        if _file_diizinkan(rel, B["file_izin"]):
            lap.izin("bocor", rel, 0, _file_diizinkan(rel, B["file_izin"]), "seluruh berkas")
            continue
        try:
            src = open(fp, encoding="utf-8", errors="replace").read()
        except OSError as e:
            lap.gagal("bocor", f"tidak bisa membaca {rel}: {e}"); continue
        L = lex(src)
        wm, tanpa = waiver_map(L, "bocor")
        for ln in tanpa:
            lap.tambah("bocor", "IZIN_TANPA_ALASAN", "komentar dosa-ok: bocor wajib menyebut alasan", rel, ln)
        baris_src = src.split("\n")
        lihat = set()
        for ln, teks, jenis in teks_layar_kode(L):
            for kode, s, ket in cari_bocor(teks, B, slug, prosa_ok=(jenis == "jsx" or " " in teks.strip())):
                if (ln, s) in lihat:
                    continue
                lihat.add((ln, s))
                alasan = wm.get(ln)
                if alasan:
                    lap.izin("bocor", rel, ln, alasan, s); continue
                lap.tambah("bocor", kode, f"{ket} akan tampil di layar: '{s}'. Tulis ulang jadi label untuk penonton, atau izinkan eksplisit (dosa-ok / bocor.izin dengan alasan).",
                           rel, ln, baris_src[ln - 1].strip())
    # JSON storyboard/lapisan
    for pola_json in B["json"]:
        for fp in sorted(set(__import__("glob").glob(os.path.join(proyek, pola_json), recursive=True))):
            rel = os.path.relpath(fp, proyek)
            if _file_diizinkan(rel, B["file_izin"]):
                continue
            try:
                data = json.load(open(fp, encoding="utf-8"))
            except (OSError, ValueError) as e:
                lap.gagal("bocor", f"{rel} tidak bisa dibaca sebagai JSON: {e}"); continue
            for jalur, teks in _json_teks(data):
                for kode, s, ket in cari_bocor(teks, B, slug, prosa_ok=" " in teks.strip()):
                    lap.tambah("bocor", kode, f"{ket} di data layar ({jalur}): '{s}'.", rel, None, teks, jalur_json=jalur)


# ----------------------------------------------------------------------------------------------- (a') aset
def gerbang_aset(proyek, cfg, lap):
    acuan = []
    for fp in daftar_berkas(proyek, cfg, EKS_KODE):
        rel = os.path.relpath(fp, proyek)
        L = lex(open(fp, encoding="utf-8", errors="replace").read())
        for i_d, ln, rs in AM.acuan_dari_teks(L.nc, cfg["kategori_id"]):
            acuan.append((i_d, rel, ln, rs))
    for pola_json in cfg["bocor"]["json"]:
        for fp in sorted(set(__import__("glob").glob(os.path.join(proyek, pola_json), recursive=True))):
            try:
                data = json.load(open(fp, encoding="utf-8"))
            except (OSError, ValueError):
                continue
            for jalur, teks in _json_teks(data):
                if re.fullmatch(r"(?:%s)/[A-Za-z0-9][A-Za-z0-9._/-]*" % "|".join(cfg["kategori_id"]), teks) and not AM.EKS_BERKAS.search(teks):
                    acuan.append((teks, os.path.relpath(fp, proyek), 0, None))
    masalah, galat = AM.periksa(proyek, acuan, cfg["manifest"])
    for g in galat:
        lap.tambah("aset", "MANIFES_TIDAK_VALID", g)
    return masalah


# ----------------------------------------------------------------------------------------------- (f) transisi dari data rencana
def _probe_wh(path):
    if not shutil.which("ffprobe") or not os.path.isfile(path):
        return None
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        w, h = r.stdout.strip().split(",")[:2]
        return int(w), int(h)
    except ValueError:
        return None


def gerbang_transisi(proyek, cfg, lap):
    lego_p = os.path.join(proyek, "lego", "lego.json")
    lap_p = os.path.join(proyek, "lego", "lapisan.json")
    if not (os.path.exists(lego_p) and os.path.exists(lap_p)):
        lap.info.append("transisi: lego/lego.json atau lego/lapisan.json tidak ada; dilewati (tidak ada data rencana)")
        return
    try:
        lego = json.load(open(lego_p, encoding="utf-8"))
        rencana = json.load(open(lap_p, encoding="utf-8"))
    except (OSError, ValueError) as e:
        lap.gagal("transisi", f"data rencana tidak terbaca: {e}"); return
    rencana = rencana if isinstance(rencana, list) else rencana.get("lapisan", rencana.get("layers", []))
    dur = {x["id"]: float(x.get("durasi") or 0) for x in rencana if isinstance(x, dict) and "id" in x}
    fps, W, H = float(lego.get("fps", 30)), int(lego.get("w", 1920)), int(lego.get("h", 1080))
    tol = cfg["transisi"]["toleransi_frame"] / fps
    wf = cfg["transisi"]["wipe_keluar_frame"]
    if wf is None:  # ambil dari tema proyek sendiri bila ada (GERAK.ganti.frame), bukan dari referensi
        wf = 0
        for tp in (os.path.join(proyek, "remotion", "src", "tema.ts"), os.path.join(proyek, "src", "tema.ts")):
            if os.path.exists(tp):
                mm = re.search(r"ganti\s*:\s*\{[^}]*frame\s*:\s*(\d+)", open(tp, encoding="utf-8", errors="replace").read())
                wf = int(mm.group(1)) if mm else 0
                break
    klip, t = [], 0.0
    for c in lego.get("dasar", []):
        kam = c.get("kamera") or {}
        klip.append({"a": t, "b": t + float(c["dur"]), "zoom": kam.get("zoom") or [1, 1], "pusat": kam.get("pusat") or [0.5, 0.5]})
        t += float(c["dur"])
    ukuran = {}
    lyr = []
    for L in lego.get("lapisan", []):
        i_d = L.get("id")
        if i_d not in dur:
            continue
        wh = None
        if L.get("src"):
            wh = _probe_wh(os.path.normpath(os.path.join(os.path.dirname(lego_p), L["src"])))
        x, y = float(L.get("x", 0)), float(L.get("y", 0))
        w, h = wh if wh else (None, None)
        penuh = (w is not None and w >= 0.95 * W and h >= 0.95 * H) or (w is None and x == 0 and y == 0)
        panel = (w is not None and w < 0.95 * W and h > 0.5 * H) or (w is None and (x > 0) and y == 0)
        kel = next((x.get("props", {}).get("keluar") for x in rencana if isinstance(x, dict) and x.get("id") == i_d), None)
        akhir = max(dur[i_d], (float(kel) + wf / fps) if isinstance(kel, (int, float)) else 0)
        lyr.append({"id": i_d, "a": float(L["t"]), "b": float(L["t"]) + akhir, "x": x, "y": y, "w": w, "h": h, "penuh": penuh, "panel": panel})

    def bingkai_beda(c1, c2):
        return abs(c1["zoom"][-1] - c2["zoom"][0]) > 0.05 or abs(c1["pusat"][0] - c2["pusat"][0]) > 0.05 or abs(c1["pusat"][1] - c2["pusat"][1]) > 0.05

    for l in lyr:  # (1) panel melewati batas klip dasar yang kerangka kameranya berbeda
        if not l["panel"]:
            continue
        ci = next((i for i, c in enumerate(klip) if c["a"] - 0.02 <= l["a"] + 0.03 < c["b"]), None)
        if ci is None or ci + 1 >= len(klip):
            continue
        lewat = l["b"] - klip[ci]["b"]
        if lewat > tol and bingkai_beda(klip[ci], klip[ci + 1]):
            lap.tambah("transisi", "WIPE_LEWAT_BATAS_KLIP",
                       f"lapisan panel {l['id']} berakhir {lewat:.2f} dtk setelah klip dasar ({klip[ci]['b']:.2f} -> {l['b']:.2f} dtk) padahal kerangka kamera klip berikutnya berbeda "
                       f"(zoom {klip[ci]['zoom'][-1]} -> {klip[ci+1]['zoom'][0]}): wipe keluar berjalan di atas wajah. Selesaikan keluar lapisan <= batas klip atau samakan kerangka.",
                       "lego/lego.json", None, l["id"], lapisan=l["id"], lewat_dtk=round(lewat, 3))

    def iou_kecil(p, q):
        if p["w"] is None or q["w"] is None:
            return 1.0 if (p["x"], p["y"]) == (q["x"], q["y"]) else 0.0
        ix = max(0, min(p["x"] + p["w"], q["x"] + q["w"]) - max(p["x"], q["x"]))
        iy = max(0, min(p["y"] + p["h"], q["y"] + q["h"]) - max(p["y"], q["y"]))
        return (ix * iy) / max(1, min(p["w"] * p["h"], q["w"] * q["h"]))

    for i, p in enumerate(lyr):  # (2) blok lama masih keluar saat blok baru masuk di area yang sama
        for q in lyr:
            if p is q or p["penuh"] or q["penuh"] or p["id"] == q["id"]:
                continue
            if (p["x"], p["y"]) == (q["x"], q["y"]) and p["a"] + 0.25 < q["a"] and q["a"] < p["b"] - tol and (p["b"] - q["a"]) <= cfg["transisi"]["jendela_ganti_dtk"] and iou_kecil(p, q) >= 0.8:
                lap.tambah("transisi", "TUMPANG_STATE_LAPISAN",
                           f"{q['id']} masuk pada {q['a']:.2f} dtk padahal {p['id']} baru selesai keluar pada {p['b']:.2f} dtk di area yang sama ({p['b']-q['a']:.2f} dtk tumpang tindih). Urutkan: keluar A selesai, lalu B masuk.",
                           "lego/lego.json", None, f"{p['id']} / {q['id']}", lapisan=[p["id"], q["id"]])
    lap.info.append("transisi: yang terdeteksi dari data rencana = batas klip dasar dan lapisan terpisah yang bertumpuk. Dua state di dalam SATU komponen (kasus badge 'Benar', SplitPrompt.tsx) tidak terlihat dari lego.json.")


# ----------------------------------------------------------------------------------------------- (d) static hold video akhir
def _butuh(*alat):
    hilang = [a for a in alat if not shutil.which(a)]
    if hilang:
        raise AlatGagal("alat tidak terpasang: " + ", ".join(hilang))


def ukur_diam(video, s):
    """Beda antarframe seluruh video (abu 192x108). Mengembalikan (durasi_dtk, [(mulai, selesai)]) rentang diam > ambang_gerak."""
    _butuh("ffmpeg")
    try:
        import numpy as np
    except ImportError as e:
        raise AlatGagal(f"numpy tidak terpasang ({e}); pasang numpy, gerbang static hold tidak boleh dilewati")
    W, H, F = 192, 108, int(s["fps"])
    cmd = ["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={F},scale={W}:{H},format=gray", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    ukuran, prev, d = W * H, None, []
    while True:
        buf = p.stdout.read(ukuran)
        if len(buf) < ukuran:
            break
        cur = np.frombuffer(buf, np.uint8).astype(np.int16)
        if prev is not None:
            d.append(float(np.abs(cur - prev).mean()))
        prev = cur
    err = p.stderr.read().decode(errors="replace")
    if p.wait() != 0 or prev is None:
        raise AlatGagal(f"ffmpeg gagal membaca {video} (rc={p.returncode}): {err[-300:] or 'tidak ada frame'}")
    jw = max(1, round(s["jendela_dtk"] * F))
    rentang, mulai = [], None
    n = len(d) // jw
    for i in range(n + 1):
        diam = i < n and (sum(d[i * jw:(i + 1) * jw]) / jw) < s["ambang_gerak"]
        if diam and mulai is None:
            mulai = i
        if not diam and mulai is not None:
            rentang.append((mulai * jw / F, i * jw / F)); mulai = None
    return (len(d) + 1) / F, rentang


def gerbang_video_statis(video, cfg, lap):
    s = cfg["statis"]
    try:
        dur, rentang = ukur_diam(video, s)
    except AlatGagal as e:
        lap.gagal("video-statis", str(e)); return
    for a, b in rentang:
        if (b - a) <= s["maks_dtk"] + 1e-9:
            continue
        ok = next((e for e in s["izin"] if e["mulai"] <= a + 0.5 and b - 0.5 <= e.get("selesai", e["mulai"])), None)
        if ok:
            lap.izin("video-statis", os.path.basename(video), 0, ok["alasan"], f"{a:.1f}-{b:.1f}"); continue
        lap.tambah("video-statis", "STATIC_HOLD",
                   f"diam {b-a:.1f} dtk ({fmt(a)}-{fmt(b)}) > batas proyek {s['maks_dtk']:g} dtk: tidak ada gerak antarframe. Tambahkan gerak nyata (drift, isi bekerja) atau potong; "
                   "ambang proyek diatur di gerbang-dosa.json (statis.maks_dtk) atau izin berentang dengan alasan.",
                   os.path.basename(video), None, f"{a:.1f}-{b:.1f}", mulai_dtk=round(a, 2), selesai_dtk=round(b, 2), lama_dtk=round(b - a, 2))
    lap.info.append(f"video-statis: {os.path.basename(video)} {dur:.1f} dtk, {len(rentang)} rentang diam (>= {s['jendela_dtk']} dtk), maks izin {s['maks_dtk']:g} dtk")


def fmt(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


# ----------------------------------------------------------------------------------------------- (c) OCR video akhir
def _ocr_satu(path):
    # OMP_THREAD_LIMIT=1: tanpa ini tiap tesseract memakai beberapa thread dan paralel antar-frame justru lambat (diukur 20-36 dtk/frame)
    r = subprocess.run(["tesseract", path, "stdout", "--psm", "11", "-l", "eng"], capture_output=True, text=True, timeout=120,
                       env={**os.environ, "OMP_THREAD_LIMIT": "1"})
    if r.returncode != 0:
        raise AlatGagal(f"tesseract gagal pada {os.path.basename(path)} (rc={r.returncode}): {r.stderr[-200:]}")
    return r.stdout


def gerbang_video_ocr(video, cfg, lap, proyek=None, tmp_induk=None, fps=1, simpan=None):
    try:
        _butuh("ffmpeg", "tesseract")
        slug = os.path.basename(os.path.abspath(proyek)) if proyek else None
        slug = slug if slug and len(slug) >= 8 and "-" in slug else None
        d = tempfile.mkdtemp(prefix="dosa-ocr-", dir=tmp_induk)
        try:
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={fps}", "-q:v", "3", os.path.join(d, "%05d.jpg")], capture_output=True, text=True)
            fr = sorted(f for f in os.listdir(d) if f.endswith(".jpg"))
            if r.returncode != 0 or not fr:
                raise AlatGagal(f"ffmpeg tidak menghasilkan frame dari {video}: {r.stderr[-300:]}")
            with cf.ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 2)) as ex:
                teks = list(ex.map(lambda f: _ocr_satu(os.path.join(d, f)), fr))
        finally:
            if simpan:
                shutil.copytree(d, simpan, dirs_exist_ok=True)
            shutil.rmtree(d, ignore_errors=True)
    except AlatGagal as e:
        lap.gagal("video-ocr", str(e)); return
    except (subprocess.TimeoutExpired, OSError) as e:
        lap.gagal("video-ocr", f"OCR crash: {e}"); return
    kejadian = {}
    for i, t in enumerate(teks):
        for kode, s, ket in cari_bocor(t, cfg["bocor"], slug, ocr=True):
            kejadian.setdefault((kode, re.sub(r"\s+", " ", s).lower()), []).append((i / fps, ket, s))
    for (kode, _), lst in sorted(kejadian.items(), key=lambda kv: kv[1][0][0]):
        # gabungkan frame berurutan
        grup, awal, prev = [], lst[0][0], lst[0][0]
        for t, _, _ in lst[1:]:
            if t - prev > 2.0 / fps + 1e-9:
                grup.append((awal, prev)); awal = t
            prev = t
        grup.append((awal, prev))
        for a, b in grup:
            lap.tambah("video-ocr", kode, f"{lst[0][1]} terbaca di layar video pada {fmt(a)}-{fmt(b + 1 / fps)}: '{lst[0][2]}'. Nama berkas/path/hash/kode shot/perintah tidak boleh tampil.",
                       os.path.basename(video), None, lst[0][2], mulai_dtk=round(a, 1), selesai_dtk=round(b + 1 / fps, 1))
    lap.info.append(f"video-ocr: {len(teks)} frame @ {fps} fps dibaca tesseract")


# ----------------------------------------------------------------------------------------------- orkestrasi & CLI
def jalankan(gerbang, proyek, video, cfg, lap, a):
    """-> list masalah aset (MISSING_ASSET_REQUEST) bila ada."""
    masalah = []
    tabel = {"svg": gerbang_svg, "warna": gerbang_warna, "bocor": gerbang_bocor, "transisi": gerbang_transisi}
    for g in gerbang:
        try:
            if g == "aset":
                masalah = gerbang_aset(proyek, cfg, lap)
            elif g in tabel:
                tabel[g](proyek, cfg, lap)
            elif g == "video-statis":
                gerbang_video_statis(video, cfg, lap)
            elif g == "video-ocr":
                gerbang_video_ocr(video, cfg, lap, proyek, a.tmp, simpan=a.simpan_ocr)
        except AlatGagal as e:
            lap.gagal(g, str(e))
        except Exception as e:  # crash = ERROR, bukan lewat
            lap.gagal(g, f"gerbang crash: {type(e).__name__}: {e}")
    return masalah


def cetak_manusia(lap, masalah, gerbang):
    o = sys.stderr
    per_kode, ringkas = {}, 25
    for t in lap.temuan:
        per_kode.setdefault(t["kode"], []).append(t)
    for kode, lst in per_kode.items():
        for t in lst[:ringkas]:
            lok = f"{t.get('file', '')}:{t['line']}" if t.get("line") else t.get("file", "")
            print(f"ERROR [{kode}] {lok} {t['pesan']}" + (f"  | {t['cuplikan']}" if t.get("cuplikan") else ""), file=o)
        if len(lst) > ringkas:
            print(f"  ... +{len(lst) - ringkas} temuan {kode} lagi (lihat --keluar JSON)", file=o)
    for t in lap.alat_gagal:
        print(f"ALAT_GAGAL [{t['gerbang']}] {t['pesan']}  (ERROR: gerbang ini TIDAK lulus; perbaiki alat/dependensi, jangan dilewati)", file=o)
    for m in masalah:
        print(f"MISSING_ASSET [{m['reason']}] {m['id']} dirujuk di {m['referenced_at']} -> sediakan {m['expected_path']}", file=o)
    for i in lap.izin_dipakai:
        print(f"IZIN [{i['gerbang']}] {i['file']}:{i['line']} alasan: {i['alasan']} ({i['apa']})", file=o)
    for i in lap.info:
        print(f"info: {i}", file=o)
    n = len(lap.temuan)
    print(f"gerbang dosa [{', '.join(gerbang)}]: {n} temuan, {len(lap.alat_gagal)} alat gagal, {len(masalah)} aset diminta, {len(lap.izin_dipakai)} izin dipakai", file=o)


def hasil(lap, masalah, gerbang, penuh):
    ringkasan = {}
    for t in lap.temuan:
        ringkasan[t["kode"]] = ringkasan.get(t["kode"], 0) + 1
    if masalah:
        status, kode_keluar = "MISSING_ASSET_REQUEST", 3
    elif lap.alat_gagal:
        status, kode_keluar = "TOOL_ERROR", 2
    elif lap.temuan:
        status, kode_keluar = "GATE_FAILED", 1
    else:
        status, kode_keluar = "OK", 0
    if status == "MISSING_ASSET_REQUEST":
        out = AM.permintaan(masalah)
        out["lainnya"] = {"temuan": ringkasan, "alat_gagal": len(lap.alat_gagal)}
        return out, kode_keluar
    out = {"status": status, "blocking": kode_keluar != 0, "gerbang": gerbang, "ringkasan": ringkasan, "alat_gagal": lap.alat_gagal,
           "izin_dipakai": lap.izin_dipakai, "info": lap.info}
    out["temuan"] = lap.temuan if penuh else lap.temuan[:100]
    if not penuh and len(lap.temuan) > 100:
        out["terpotong"] = len(lap.temuan) - 100
    return out, kode_keluar


STATIS = ["aset", "svg", "warna", "bocor", "transisi"]
VIDEO = ["video-statis", "video-ocr"]
PERINTAH = {"aset": ["aset"], "svg": ["svg"], "warna": ["warna"], "bocor": ["bocor"], "transisi": ["transisi"], "statis": STATIS,
            "video-statis": ["video-statis"], "video-ocr": ["video-ocr"], "video": VIDEO, "semua": STATIS}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("perintah", choices=sorted(PERINTAH))
    ap.add_argument("target", help="folder proyek (atau berkas video untuk video-statis/video-ocr)")
    ap.add_argument("--proyek", help="folder proyek untuk video-statis/video-ocr (membaca gerbang-dosa.json)")
    ap.add_argument("--video", help="video akhir (untuk video dan semua)")
    ap.add_argument("--config", help="path gerbang-dosa.json (default <proyek>/gerbang-dosa.json)")
    ap.add_argument("--keluar", help="tulis JSON penuh ke berkas ini")
    ap.add_argument("--tmp", help="folder sementara frame OCR (default sistem; taruh di /mnt/storage/scratch-* bila disk sempit)")
    ap.add_argument("--simpan-ocr", dest="simpan_ocr", help="salin frame OCR ke folder ini")
    a = ap.parse_args(argv)
    gerbang = list(PERINTAH[a.perintah])
    if a.perintah in ("video-statis", "video-ocr"):
        video, proyek = os.path.abspath(a.target), os.path.abspath(a.proyek) if a.proyek else None
    else:
        proyek = os.path.abspath(a.target)
        video = os.path.abspath(a.video) if a.video else None
        if a.perintah == "semua" and video:
            gerbang += VIDEO
        if a.perintah == "video":
            if not video:
                print("perintah video butuh --video", file=sys.stderr); return 2
    if proyek and not os.path.isdir(proyek):
        print(f"folder proyek tidak ada: {proyek}", file=sys.stderr); return 2
    if video and not os.path.isfile(video):
        print(f"ERROR: video tidak ada: {video}", file=sys.stderr); return 2
    try:
        cfg = muat_config(proyek, a.config) if proyek or a.config else muat_config(None)
    except (ValueError, OSError) as e:
        print(f"ERROR konfigurasi: {e}", file=sys.stderr); return 2
    if a.perintah in STATIS + ["statis", "semua"] and not cfg["src"]:
        print(f"info: tidak ada folder sumber (remotion/src atau src) di {proyek}; hanya data JSON dan lego yang diperiksa", file=sys.stderr)
    lap = Laporan()
    masalah = jalankan(gerbang, proyek, video, cfg, lap, a)
    cetak_manusia(lap, masalah, gerbang)
    out, rc = hasil(lap, masalah, gerbang, penuh=bool(a.keluar))
    if a.keluar:
        full, _ = hasil(lap, masalah, gerbang, penuh=True)
        full["temuan"] = lap.temuan
        full["aset_diminta"] = masalah
        json.dump(full, open(a.keluar, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return rc


if __name__ == "__main__":
    sys.exit(main())
