#!/usr/bin/env python3
"""Local still-image catalogue and replaceable slots for trusted static HTML."""
import argparse
import base64
import fcntl
import hashlib
import io
import json
import os
import re
import stat
import sys
import tempfile
from urllib.parse import quote_plus, quote
from html import escape
from html.parser import HTMLParser
from pathlib import Path

LIMIT = 24 * 1024 * 1024
FORMATS = {"JPEG": "jpeg", "PNG": "png", "WEBP": "webp"}
PINS = re.compile(r'(?i)\b(?:pinterest|pinimg|pin\.it)\b')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identifier(key):
    require(isinstance(key, str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", key),
            "ID tidak valid")
    return key


def label(value):
    require(isinstance(value, str) and value.strip(), "Teks kosong")
    return value.strip()


def local(root, rel):
    p = Path(rel)
    require(not p.is_absolute() and p.parts and ".." not in p.parts, "Path di luar proyek")
    for part in p.parts:
        root = root / part
        require(not root.is_symlink(), "Symlink tidak diterima")
    return root


def read(path, limit=LIMIT):
    require(path.is_file() and not path.is_symlink(), f"Berkas lokal tidak valid: {path.name}")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        require(stat.S_ISREG(os.fstat(f.fileno()).st_mode), "Bukan berkas biasa")
        data = f.read(limit + 1)
    require(len(data) <= limit, "Berkas terlalu besar")
    return data


def write(path, data, replace=False):
    if not isinstance(data, bytes):
        data = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
            if replace:
                os.replace(tmp, path)
            else:
                os.link(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def inspect(data):
    from PIL import Image
    try:
        with Image.open(io.BytesIO(data), formats=list(FORMATS)) as im:
            w, h = im.size
            require(w * h <= 32_000_000 and not getattr(im, "is_animated", False),
                    "Gunakan foto diam maksimal 32 MP")
            ext = FORMATS[im.format]
            im.verify()
        with Image.open(io.BytesIO(data), formats=list(FORMATS)) as im:
            im.load()
    except (Image.DecompressionBombError, SyntaxError, OSError) as exc:
        raise ValueError("Gambar rusak atau tidak didukung") from exc
    sha = hashlib.sha256(data).hexdigest()
    return dict(path=f"assets/{sha}.{ext}", sha256=sha, width=w, height=h)


def permission(entry, release):
    require(entry["kind"] in ("user", "library") and not PINS.search(label(entry["source"])),
            "Hanya referensi. Gunakan sumber asli yang dapat dipakai.")
    require(entry["rights"] in ("test", "release"), "Status izin tidak dikenal")
    if release or entry["rights"] == "release":
        require(entry["rights"] == "release" and label(entry.get("proof", "")),
                "Izin produksi belum tercatat")


def resolve(root, assets, key, release):
    entry = assets[identifier(key)]
    permission(entry, release)
    sha = entry["sha256"]
    require(re.fullmatch(r"[0-9a-f]{64}", sha) and
            entry["path"] in {f"assets/{sha}.{ext}" for ext in FORMATS.values()},
            "Path aset tidak sesuai manifest")
    data = read(local(root, entry["path"]))
    require(all(entry[k] == v for k, v in inspect(data).items()), "Isi aset berubah")
    return entry, data


def search(assets, query, release):
    terms = set(query.casefold().split())
    hits = []
    for key, item in assets.items():
        if release and item["rights"] != "release":
            continue
        haystack = " ".join([key, item["tags"], item["source"]]).casefold()
        score = sum(word in haystack for word in terms)
        if score or not terms:
            hits.append((-score, key))
    return [dict(id=key, **assets[key]) for _, key in sorted(hits)[:12]]


def check_slot(s):
    label(s["intent"])
    require(s["fit"] in ("contain", "cover"), "Fit tidak valid")
    require(len(s["focus"]) == 2 and all(type(x) in (int, float) and 0 <= x <= 1
                                         for x in s["focus"]), "Fokus di luar 0–1")


class Bind(HTMLParser):
    """Patch only literal img start tags. Template is trusted, not sanitized."""
    def __init__(self, root, db, args, text):
        super().__init__(convert_charrefs=False)
        self.root, self.db, self.args = root, db, args
        self.lines = [0] + [m.end() for m in re.finditer("\n", text)]
        self.changes = []
        self.used = {}
        self.total = 0

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if self.args.release and tag in ("img", "source"):
            require(tag == "img" and "data-asset-slot" in attrs,
                    "Gambar tanpa slot. Periksa lewat juri atau tautkan ke slot.")
        if "data-asset-slot" not in attrs:
            return
        require(tag == "img" and len(attrs) == len(pairs) and "srcset" not in attrs,
                "Gunakan img tunggal tanpa atribut ganda atau srcset")
        name = identifier(attrs["data-asset-slot"])
        slot = self.db["slots"][name]
        check_slot(slot)
        key = slot.get("asset")
        require(key, f"Slot {name} kosong. Cari aset, ganti konsep atau hapus elemen.")
        entry, data = resolve(self.root, self.db["assets"], key, self.args.release)
        self.total += len(data)
        require(self.total <= 128 * 1024 * 1024, "Jumlah byte gambar melebihi 128 MiB")
        src = entry["path"]
        if not self.args.linked:
            mime = src.rsplit(".", 1)[1]
            src = "data:image/" + mime + ";base64," + base64.b64encode(data).decode()
        x, y = slot["focus"]
        css = f"object-fit:{slot['fit']};object-position:{100*x:g}% {100*y:g}%"
        existing = (attrs.get("style") or "").rstrip("; ")
        attrs["style"] = existing + ";" + css if existing else css
        attrs.update({"src": src, "data-asset-id": key, "data-asset-sha256": entry["sha256"]})
        mark = "<img" + "".join(" " + k + (f'="{escape(v, quote=True)}"' if v is not None else "")
                                 for k, v in attrs.items()) + ">"
        line, col = self.getpos()
        start = self.lines[line-1] + col
        self.changes.append((start, start+len(self.get_starttag_text()), mark))
        self.used[name] = key


def run(root, args):
    path = local(root, "assets.json")
    db = json.loads(read(path)) if path.exists() else dict(version=1, assets={}, slots={})
    require(db["version"] == 1, "Versi manifest berbeda")
    assets, slots = db["assets"], db["slots"]
    cmd = args.cmd
    if cmd == "search":
        hits = search(assets, args.query, args.release)
        if not args.discover:
            return hits
        require(not args.release and args.query.strip(), "Untuk referensi web, pakai kata kunci tanpa --release")
        return {"local": hits, "reference_links": {
            "Pinterest": "https://www.pinterest.com/search/pins/?q=" + quote_plus(args.query),
            "Unsplash": "https://unsplash.com/s/photos/" + quote(args.query.strip().replace(" ", "-"), safe=""),
            "Pexels": "https://www.pexels.com/search/" + quote(args.query, safe="") + "/",
        }}
    if cmd == "render":
        output = local(root, args.output)
        require(output.suffix.lower() in (".htm", ".html"), "Keluaran harus HTML")
        require(not args.linked or output.parent == root, "Mode linked di root proyek")
        text = read(local(root, args.template)).decode("utf-8")
        bind = Bind(root, db, args, text)
        bind.feed(text)
        bind.close()
        parts, pos = [], 0
        for start, end, tag in bind.changes:
            parts.extend([text[pos:start], tag])
            pos = end
        parts.append(text[pos:])
        write(output, "".join(parts).encode())
        return dict(output=args.output, slots=bind.used, mode="release" if args.release else "test")
    if cmd == "juri":
        target = local(root, "assets/manifest.json")
        manifest = json.loads(read(target)) if target.exists() else {}
        rows = manifest.setdefault("gambar", [])
        for key in args.ids:
            entry, _ = resolve(root, assets, key, True)
            row = dict(path=entry["path"], sumber=entry["source"], izin=entry["proof"])
            for existing in rows:
                if existing["path"] == row["path"]:
                    require(all(existing.get(k) == v for k, v in row.items()),
                            "Catatan izin berbeda, periksa manual")
                    break
            else:
                rows.append(row)
        write(target, manifest, replace=True)
        return dict(registered=args.ids)
    key = identifier(args.id)
    if cmd == "add":
        require(key not in assets, "ID sudah ada, gunakan ID baru")
        item = dict(kind=args.kind, source=label(args.source), tags=args.tags,
                    rights=args.rights, proof=args.proof)
        if args.kind == "reference" or PINS.search(item["source"]):
            require(not args.file and not args.proof and args.rights == "test",
                    "Referensi hanya menerima metadata, tanpa file atau izin")
            item.update(kind="reference", rights="reference")
        else:
            permission(item, False)
            require(args.file, "Pilih berkas lokal atau gunakan --kind reference")
            data = read(Path(args.file))
            item.update(inspect(data))
            folder = local(root, "assets")
            folder.mkdir(mode=0o700, exist_ok=True)
            dest = local(root, item["path"])
            if dest.exists():
                require(read(dest) == data, "Salinan di library berubah")
            else:
                write(dest, data)
        assets[key] = item
    elif cmd == "slot":
        old = slots.get(key, {})
        require(bool(old) == args.replace, "Gunakan --replace hanya pada slot yang sudah ada")
        item = dict(asset=identifier(args.asset) if args.asset else old.get("asset"),
                    intent=args.intent if args.intent is not None else old.get("intent"),
                    focus=args.focus or old.get("focus", [.5, .5]),
                    fit=args.fit or old.get("fit", "cover"))
        check_slot(item)
        if item["asset"]:
            resolve(root, assets, item["asset"], False)
        else:
            print("Slot menunggu aset. Gunakan search atau ubah komposisi.", file=sys.stderr)
        slots[key] = item
    else:
        raise ValueError("Perintah tidak dikenal")
    write(path, db, replace=True)
    return dict(id=key, **item)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", default=".")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("id")
    a.add_argument("file", nargs="?")
    a.add_argument("--kind", choices=("user","library","reference"), default="user")
    a.add_argument("--source", required=True)
    a.add_argument("--proof")
    a.add_argument("--tags", default="")
    a.add_argument("--rights", choices=("test","release"), default="test")
    s = sub.add_parser("search")
    s.add_argument("query", nargs="?", default="")
    s.add_argument("--release", action="store_true")
    s.add_argument("--discover", action="store_true", help="Cetak tautan pencarian referensi tanpa membuka jaringan")
    b = sub.add_parser("slot")
    b.add_argument("id")
    b.add_argument("--asset")
    b.add_argument("--intent")
    b.add_argument("--focus", nargs=2, type=float)
    b.add_argument("--fit", choices=("cover","contain"))
    b.add_argument("--replace", action="store_true")
    c = sub.add_parser("render")
    c.add_argument("template")
    c.add_argument("output")
    c.add_argument("--release", action="store_true")
    c.add_argument("--linked", action="store_true")
    sub.add_parser("juri").add_argument("ids", nargs="+")
    args = p.parse_args()
    try:
        root = Path(args.root).resolve(strict=True)
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            print(json.dumps(run(root, args), ensure_ascii=False))
        finally:
            os.close(fd)
    except (KeyError, OSError, ValueError, TypeError, ImportError, OverflowError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
