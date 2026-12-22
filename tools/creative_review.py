#!/usr/bin/env python3
"""Optional, local, read-only draft comparisons. Project cases require explicit curation."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata

BASE = Path(__file__).resolve().parents[1] / "steward/creative/cases.json"
FIELDS = ("id", "symptom", "evidence", "impact", "try", "keep", "tags", "cues")
OPTIONAL = ("context", "goal", "rationale", "tradeoff", "counterexample", "origin")
LIMIT = 2_000_000


def words(text):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold()))


def validate(card):
    if (not isinstance(card, dict) or not set(FIELDS).issubset(card)
            or set(card).difference(FIELDS + OPTIONAL)):
        raise ValueError("Expected case fields: " + ", ".join(FIELDS))
    if "origin" in card and card["origin"] not in ("owner", "qc"):
        raise ValueError("Expected origin owner or qc")
    for key in card:
        value = card[key]
        multi = key in ("tags", "cues")
        entries = value if multi else [value]
        if not isinstance(entries, list) or len(entries) > 24 or (not entries and key != "cues"):
            raise ValueError("Invalid list: " + key)
        for entry in entries:
            if (not isinstance(entry, str) or not words(entry) or not entry.isprintable()
                    or len(entry) > (64 if multi else 240)):
                raise ValueError("Invalid case field: " + key)
    if not re.fullmatch(r"[A-Za-z][\w-]{1,31}", card["id"]):
        raise ValueError("Invalid case id")
    return card


def read(path):
    if not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError("Expected regular file up to 2 MB")
    return path.read_text(encoding="utf-8")


def digest(card):
    return hashlib.sha256(json.dumps(card, sort_keys=True).encode()).hexdigest()


def project_folder(project):
    if not project.is_dir():
        raise ValueError("Use an existing project directory")
    folder = project.resolve() / ".creative-cases"
    if folder.is_symlink():
        raise ValueError("Project case folder cannot be a symlink")
    return folder


def record(project, path, approve, retire=False):
    card = validate(json.loads(read(path)))
    folder = project_folder(project)
    folder.mkdir(mode=0o700, exist_ok=True)
    fingerprint = digest(card)
    dest = folder / (fingerprint + ".json")
    if approve:
        if not re.fullmatch("[0-9a-f]{64}", approve) or approve != fingerprint:
            raise ValueError("Review the exact case and confirm its fingerprint")
        if dest.is_symlink() or digest(validate(json.loads(read(dest)))) != fingerprint:
            raise ValueError("Case has changed")
        dest = folder / (fingerprint + (".retired" if retire else ".reviewed"))
    with dest.open("x", encoding="utf-8") as out:
        out.write(fingerprint if approve else json.dumps(card, ensure_ascii=False, indent=2))
    print(fingerprint)


def cases(project):
    cards = [validate(c) for c in json.loads(read(BASE))]
    if len({c["id"].casefold() for c in cards}) != len(cards):
        raise ValueError("Duplicate case id")
    if project:
        folder = project_folder(project)
        for marker in sorted(folder.glob("*.reviewed")):
            path = marker.with_suffix(".json")
            if marker.with_suffix(".retired").exists():
                continue
            if marker.is_symlink() or path.is_symlink() or not re.fullmatch("[0-9a-f]{64}", marker.stem):
                continue
            card = validate(json.loads(read(path)))
            if marker.stem != digest(card) or read(marker) != marker.stem:
                raise ValueError("Changed project case " + marker.stem)
            yield "project", card
    for card in cards:
        yield "library", card


class Copy(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script", "head", "template"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("style", "script", "head", "template"):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def find(query, path, project, limit, brief=False):
    draft = ""
    if path:
        raw = read(path)
        if path.suffix.lower() in (".html", ".htm"):
            parser = Copy()
            parser.feed(raw)
            raw = " ".join(parser.parts)
        draft = " " + words(raw) + " "
    terms = set(words(query).split())
    hits = []
    for source, card in cases(project):
        labels = [card["id"], *card["tags"]]
        common = terms.intersection(words(" ".join(labels)).split())
        cues = [cue for cue in card["cues"] if " " + words(cue) + " " in draft]
        if not (common if terms else cues):
            continue
        exact = bool(terms) and any(words(query) == words(label) for label in labels)
        rank = (exact, len(common), bool(cues), source == "project")
        result = {k: card[k] for k in FIELDS[:-2] + OPTIONAL if k in card}
        if brief and card.get("rationale"):
            # Keep the dilemma and the exception together even in a short reading.
            result.pop("evidence")
            result.pop("impact")
            if card.get("counterexample"):
                result.pop("keep")
            if card.get("tradeoff"):
                result.pop("try")
        result.update(source=source, matched=sorted(common) if terms else cues[:1])
        hits.append((rank, result))
    # A generic tag such as "visual" should not crowd a more precise request.
    if terms and hits:
        best = max(rank[:2] for rank, _ in hits)
        hits = [(rank, card) for rank, card in hits if rank[:2] == best]
    hits.sort(key=lambda pair: pair[0], reverse=True)
    return [card for _, card in hits[:limit]]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(required=True, dest="action")
    search = sub.add_parser("find")
    search.add_argument("query", nargs="?", default="")
    search.add_argument("--draft", type=Path)
    search.add_argument("--project", type=Path)
    search.add_argument("--limit", type=int, choices=(1, 2, 3), default=2)
    search.add_argument("--json", action="store_true")
    search.add_argument("--brief", action="store_true", help="Ringkas alasan dan kondisi pengecualian")
    for action in ("propose", "approve", "retire"):
        c = sub.add_parser(action)
        c.add_argument("--project", type=Path, required=True)
        c.add_argument("case", type=Path)
        if action != "propose":
            c.add_argument("--fingerprint", required=True)
    args = cli.parse_args()
    if args.action != "find":
        return record(args.project, args.case, getattr(args, "fingerprint", None), args.action == "retire")
    results = find(args.query, args.draft, args.project, args.limit, args.brief)
    if args.json:
        print(json.dumps(results, ensure_ascii=False))
    elif not results:
        print("Tidak ada contoh terkait. Mutu draf belum dinilai.")
    else:
        print("Bahan perbandingan. Abaikan jika tidak membantu pembaca.")
        for c in results:
            print(f"[{c['source']}/{c['id']}] {c['symptom']} ({', '.join(c['matched'])})")
            if c.get("origin"):
                print("Dasar pertimbangan dari " + {"owner": "masukan pemilik", "qc": "hipotesis QC"}[c["origin"]])
            for key, label in (("context", "Situasi"), ("goal", "Tujuan"), ("evidence", "Contoh"),
                               ("impact", "Dampak"), ("rationale", "Alasan"), ("tradeoff", "Risiko revisi"),
                               ("try", "Coba"), ("keep", "Pertahankan bila"), ("counterexample", "Contoh tandingan")):
                if key in c:
                    print(f"{label} · {c[key]}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RecursionError) as error:
        sys.exit("creative_review: " + str(error))
