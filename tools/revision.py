#!/usr/bin/env python3
"""Prepare scoped revision context or evidence for another reviewer; never grade or edit the work."""
import argparse
import json
from pathlib import Path
import revision_diff as diff
import revision_memory as memory

INTENT = Path(__file__).with_name("revision-intent.txt")


def context(args):
    out = {"intent": INTENT.read_text(encoding="utf8").strip()}
    if not (args.record or args.packet):
        return out
    if not args.scope or not args.source:
        raise ValueError("Untuk memakai keputusan, tentukan --scope dan --source")
    body = memory.read(args.record) if args.record else None
    if args.packet:
        body = memory.pin(memory.decode(memory.read(args.packet)), body)
    sha = memory.source_digest(args.source)
    row = memory.project(body, args.scope, sha)
    out["decision"] = row
    return out


def comparison(a, b):
    report = diff.compare(a, b)
    return {"before": report["before_sha256"], "after": report["after_sha256"],
            "findings": diff.summary(report)}


def review(args):
    evidence = {
        "request": args.request,
        **comparison(args.source, args.candidate),
        "review": ("Bandingkan hasil utuh dan bagian yang berubah. Apa yang membaik atau hilang "
                   "bagi pembaca, termasuk di bagian sebelum dan sesudahnya? Preferensi satu "
                   "slide belum tentu berlaku di slide lain. Pertahankan, sesuaikan atau tolak "
                   "koreksi dengan bukti. Bedakan selera, masalah hasil dan klaim keliru."),
    }
    if args.focus:
        import creative_review
        # Offer the nearest analogy with its exception, never a pass/fail result.
        evidence["analogies"] = []
        seen = set()
        for query in args.focus:
            for card in creative_review.find(query, None, None, 1, brief=True):
                if card["id"] not in seen:
                    evidence["analogies"].append(card)
                    seen.add(card["id"])
    if args.draft:
        first = comparison(args.source, args.draft)
        second = comparison(args.draft, args.candidate)
        if (first["before"] != evidence["before"] or first["after"] != second["before"]
                or second["after"] != evidence["after"]):
            raise ValueError("Bahan berubah saat dibandingkan. Gunakan salinan stabil.")
        evidence["source_to_draft"] = first
        evidence["draft_to_candidate"] = second
    if args.renders:
        a, b = args.renders
        images = diff.compare(a, b)
        evidence["exports"] = {k: images[k] for k in ("kind", "changed", "before_sha256", "after_sha256")}
        if "files" in images:
            evidence["exports"]["files"] = {k: images["files"][k] for k in ("added", "removed", "modified")}
    return evidence


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    c = commands.add_parser("context")
    c.add_argument("--source", type=Path)
    c.add_argument("--scope")
    c.add_argument("--record", type=Path)
    c.add_argument("--packet", type=Path)
    r = commands.add_parser("review")
    r.add_argument("source", type=Path)
    r.add_argument("candidate", type=Path)
    r.add_argument("--request", required=True)
    r.add_argument("--focus", action="append", help="Cari contoh pembanding opsional per topik")
    r.add_argument("--draft", type=Path, help="Draf sebelum koreksi QC")
    r.add_argument("--renders", nargs=2, type=Path, metavar=("OLD", "NEW"))
    args = p.parse_args()
    try:
        result = context(args) if args.command == "context" else review(args)
    except (ValueError, OSError, RecursionError) as err:
        p.error(str(err))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
