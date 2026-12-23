#!/usr/bin/env python3
"""Read a scoped creative decision from a local file or an Eff216 intake packet."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

NAME = "DECISIONS.md"
LABEL = {"approved": "Pilihan pemilik", "preserve": "Yang masih berfungsi",
         "revise": "Masalah revisi", "reason": "Pertimbangan"}
FENCE = re.compile(r"^`{3}revision-memory[ \t]*\n(.*?)^`{3}[ \t]*$", re.M | re.S)
SENSITIVE = re.compile(r"(?i)password|secret|api[_ -]?key|bearer |credential|-----BEGIN|data:")


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def read(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 512000,
            "Sumber keputusan tidak tersedia atau terlalu besar")
    return path.read_bytes().decode("utf-8")


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, "Kunci berulang dalam JSON")
        result[k] = v
    return result


def decode(text):
    data = json.loads(text, object_pairs_hook=unique)
    require(isinstance(data, dict), "Objek JSON diperlukan")
    return data


def pin(packet, record):
    refs = packet.get("raw_refs")
    require(isinstance(refs, dict) and NAME in refs, "Rujukan Eff216 tidak tersedia")
    pinned = packet.get("pinned", {})
    require(isinstance(pinned, dict), "Paket pin tidak valid")
    body = pinned.get(NAME)
    if body is None:
        require(record is not None, "Buka DECISIONS.md pada tugas yang sama dan cocokkan raw_refs")
        body = record
    else:
        require(isinstance(body, str) and len(body.encode()) <= 4800, "Pin tidak valid")
        require(record is None or record == body, "Isi lokal berbeda dari pin")
    require(hashlib.sha256(body.encode()).hexdigest()[:12] == refs[NAME], "Hash pin berbeda")
    return body


def source_digest(path):
    require(path.is_file() and not path.is_symlink(), "Acuan tidak tersedia")
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def project(body, scope, sha):
    blocks = FENCE.findall(body.replace("\r\n", "\n"))
    candidates = [decode(raw) for raw in blocks] if blocks else [decode(body)]
    matches = [v for v in candidates if v.get("scope") == scope and v.get("sha256") == sha]
    require(len(matches) == 1, "Periksa lingkup, revisi acuan, dan kemungkinan konflik")
    row = matches[0]
    require(set(row) == {"scope", "sha256", *LABEL}, "Kolom keputusan tidak lengkap atau asing")
    require(0 < len(scope) <= 96 and scope.strip() == scope and scope.isprintable(),
            "Lingkup tidak valid")
    for k in LABEL:
        items = [row[k]] if k == "reason" else row[k]
        require(isinstance(items, list) and len(items) <= 12, "Daftar keputusan tidak valid")
        for item in items:
            require(isinstance(item, str) and item.strip() and item.isprintable()
                    and len(item) <= 400, "Teks keputusan tidak valid")
    compact = json.dumps(row, ensure_ascii=False)
    require(len(compact.encode()) <= 4800 and not SENSITIVE.search(compact),
            "Periksa ukuran dan sensitivitas keputusan")
    return row


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--scope", required=True)
    cli.add_argument("--source", type=Path, required=True)
    cli.add_argument("--record", type=Path)
    cli.add_argument("--packet", type=Path)
    cli.add_argument("--json", action="store_true")
    args = cli.parse_args()
    require(args.record or args.packet, "Sebutkan --record atau --packet")
    raw = read(args.record) if args.record else None
    if args.packet:
        raw = pin(decode(read(args.packet)), raw)
    row = project(raw, args.scope, source_digest(args.source))
    if args.json:
        print(json.dumps(row, ensure_ascii=False))
    else:
        print("Konteks revisi · " + args.scope + " · " + row["sha256"][:12])
        print("Utamakan permintaan terkini. Gunakan catatan ini hanya bila relevan.")
        for k, label in LABEL.items():
            if row[k]:
                print(label + " · " + (row[k] if k == "reason" else " / ".join(row[k])))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RecursionError):
        print("Konteks tidak dipakai. Periksa berkas, cakupan, hash dan pin tugas asli.", file=sys.stderr)
        sys.exit(2)
