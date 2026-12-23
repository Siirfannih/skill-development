#!/usr/bin/env python3
"""Compare two trusted local revisions without executing code or judging suitability."""
import argparse
import difflib
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import stat
import sys


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(131072), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect(path):
    mode = path.lstat().st_mode
    if stat.S_ISREG(mode):
        return "file"
    if stat.S_ISDIR(mode):
        return "folder"
    raise ValueError(f"Expected local regular file or directory: {path}")


def manifest(root):
    files = {}

    def fail(exc):
        raise exc

    for base, dirs, names in os.walk(root, onerror=fail):
        for name in dirs + names:
            path = Path(base) / name
            if inspect(path) == "file":
                files[path.relative_to(root).as_posix()] = file_hash(path)
    return files


def difference(a, b):
    return dict(added=sorted(b.keys() - a.keys()), removed=sorted(a.keys() - b.keys()),
                modified=sorted(k for k in a.keys() & b.keys() if a[k] != b[k]))


def line_changes(a, b):
    seq = difflib.SequenceMatcher(None, a.splitlines(), b.splitlines())
    return [{"action": op, "before": [i, j], "after": [k, l]}
            for op, i, j, k, l in seq.get_opcodes() if op != "equal"]


def record():
    return {"text": [], "markup": [], "assets": []}


class Slides(HTMLParser):
    """Inspect outer sections. A document without sections is treated as one page."""
    def __init__(self, source):
        super().__init__()
        self.pages = {}
        self.shell = self.current = record()
        self.depth = 0
        self.notes = []
        self.style = []
        self.raw = None
        self.feed(source)
        self.close()
        if self.depth or self.raw:
            self.notes.append("Unclosed section, style or script")
        if not self.pages:
            self.pages["[page]"] = self.shell
            self.shell = record()

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "section":
            if not self.depth:
                key = data.get("id")
                if not key or key in self.pages:
                    self.notes.append("Missing or duplicate section ID, matched by position")
                    key = f"[{len(self.pages)+1}]"
                    while key in self.pages:
                        key += "*"
                self.current = self.pages[key] = record()
            self.depth += 1
        if tag in ("style", "script"):
            self.raw = tag
            if tag == "style":
                self.style.append("")
        media = {}
        props = []
        for name, val in attrs:
            if name in ("src", "srcset", "poster", "data-asset-slot", "data-asset-id",
                        "data-asset-sha256") or (name in ("href", "xlink:href") and
                                                  tag in ("image", "use", "link")):
                media[name] = val if name == "data-asset-slot" and len(val or "") <= 80 else sha((val or "").encode())
            else:
                props.append((name, val))
        if media:
            self.current["assets"].append([tag, media])
        self.current["markup"].append((tag, sorted(props, key=lambda p: p[0])))

    def handle_data(self, data):
        if self.raw == "style":
            self.style[-1] += data
        elif self.raw == "script":
            self.current["markup"].append(sha(data.encode()))
        elif data.strip():
            self.current["text"].append(" ".join(data.split()))

    def handle_endtag(self, tag):
        self.current["markup"].append("/" + tag)
        if tag == self.raw:
            self.raw = None
        if tag == "section":
            if self.depth:
                self.depth -= 1
            else:
                self.notes.append("Unmatched section end")
            if not self.depth:
                self.current = self.shell


def css_rules(blocks):
    rules = {}
    order = []
    # Conservative fallback for nesting, quoted braces and at-rules.
    flat = re.compile(r"([^{}]+)\{([^{}]*)\}")
    for block in blocks:
        css = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
        literals = re.findall(r'''['"][^'"\n]*['"]''', css)
        parts = []
        cursor = 0
        while cursor < len(css):
            m = flat.match(css, cursor)
            if not m:
                break
            parts.append(m)
            cursor = m.end()
        if ("@" in css or any("{" in v or "}" in v for v in literals)
                or css[cursor:].strip()):
            rules.setdefault("[complex CSS]", []).append(css)
            order.append("[complex CSS]")
            continue
        for m in parts:
            selector = m[1].strip()
            rules.setdefault(selector, []).append(m[2].strip())
            order.append(selector)
    return rules, order


def css_diff(a, b):
    left, x = css_rules(a.style)
    right, y = css_rules(b.style)
    shared, local = [], {}
    ids = a.pages.keys() | b.pages.keys()
    for sel in sorted(left.keys() | right.keys()):
        if left.get(sel) == right.get(sel):
            continue
        matches = [re.match(r"^#([\w-]+)", t.strip()) for t in sel.split(",")]
        label = sel if len(sel) <= 180 else "[long selector " + sha(sel.encode())[:12] + "]"
        if any(not m or m[1] not in ids for m in matches) or re.search(r"[+~]", sel):
            shared.append(label)
        else:
            for key in sorted({m[1] for m in matches}):
                local.setdefault(key, []).append(label)
    return {"shared_changed": shared, "local_changed": local, "style_source_changed": a.style != b.style,
            "order_changed": [s for s in x if s in right] != [s for s in y if s in left]}


def html_diff(before, after):
    a, b = Slides(before), Slides(after)
    old, new = a.pages, b.pages
    common = [k for k in old if k in new]
    info = dict(old_order=list(old), new_order=list(new), notes=a.notes+b.notes,
                added=[k for k in new if k not in old], removed=[k for k in old if k not in new],
                reordered=common != [k for k in new if k in old], shell_changed=a.shell != b.shell)
    for field in ("text", "markup", "assets"):
        info[("asset" if field == "assets" else field) + "_changed"] = [k for k in common if old[k][field] != new[k][field]]
    info["asset_details"] = {k: {"before": old[k]["assets"], "after": new[k]["assets"]}
                             for k in info["asset_changed"]}
    return info, css_diff(a, b)


def compare(a, b):
    kind = inspect(a)
    if kind != inspect(b):
        raise ValueError("Compare two files or two folders")
    if kind == "folder":
        x, y = manifest(a), manifest(b)
        digest = lambda d: sha(json.dumps(d, sort_keys=True).encode())
        delta = difference(x, y)
        delta["hashes"] = {k: [x.get(k), y.get(k)] for keys in delta.values() for k in keys}
        return dict(kind=kind, changed=x != y, before_sha256=digest(x), after_sha256=digest(y), files=delta)
    x, y = file_hash(a), file_hash(b)
    report = dict(kind="binary", changed=x != y, before_sha256=x, after_sha256=y)
    html = a.suffix.lower() in (".htm", ".html") or b.suffix.lower() in (".htm", ".html")
    if max(a.stat().st_size, b.stat().st_size) > 32 * 1024**2:
        report.update(kind="hash-only", note="Over 32 MiB, compare templates separately")
        return report
    try:
        first, second = a.read_bytes().decode("utf-8"), b.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        if html:
            report.update(kind="hash-only", note="Expected UTF-8 HTML")
        return report
    if html:
        report["kind"] = "html"
        report["html"], report["css"] = html_diff(first, second)
    elif "\0" not in first + second:
        report.update(kind="text", lines=line_changes(first, second))
    return report


def summary(r):
    if not r["changed"]:
        return "Isi identik."
    if "html" not in r:
        if "files" in r:
            return "Perubahan berkas · " + ", ".join(f"{k} {len(r['files'][k])}" for k in ("added","removed","modified"))
        return r.get("note", "Isi berubah. Lihat --json untuk rincian.")
    h, c = r["html"], r["css"]
    items = []
    for field, label in (("text_changed", "Teks"), ("markup_changed", "Struktur/atribut"),
                         ("asset_changed", "Aset"), ("added", "Baru"), ("removed", "Hilang")):
        if h[field]:
            items.append(label + " · " + ", ".join(h[field]))
    if h["reordered"]:
        items.append("Urutan berubah")
    if h["shell_changed"]:
        items.append("Bagian luar slide berubah")
    if c["local_changed"]:
        items.append("CSS lokal · " + ", ".join(c["local_changed"]))
    if c["shared_changed"] or c["order_changed"]:
        items.append("Periksa dampak CSS umum atau urutan aturan")
    if not items:
        items.append("Isi berubah di luar perbandingan terstruktur")
    return "\n".join(items + h["notes"] + ["Bandingkan render dan maksud revisi."])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("before", type=Path)
    cli.add_argument("after", type=Path)
    cli.add_argument("--json", action="store_true")
    args = cli.parse_args()
    result = compare(args.before, args.after)
    print(json.dumps(result, ensure_ascii=True) if args.json else summary(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        sys.exit(str(e))
