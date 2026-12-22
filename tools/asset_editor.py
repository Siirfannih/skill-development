#!/usr/bin/env python3
"""Turn a static, self-contained carousel into a local photo-slot editor."""
import argparse
import base64
from html.parser import HTMLParser
from pathlib import Path
import re


class StaticSource(HTMLParser):
    def __init__(self):
        super().__init__()
        self.slots = set()

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "iframe", "base", "frame", "object", "embed", "link",
                   "form", "template", "foreignobject", "noscript", "frameset",
                   "animate", "animatetransform", "animatemotion", "set", "source"}:
            raise ValueError("Ekspor HTML statis tanpa " + tag)
        for name, value in attrs:
            if name.startswith("on") or name in {"srcdoc", "srcset", "http-equiv", "ping"}:
                raise ValueError("Atribut aktif tidak didukung: " + name)
            if name in {"href", "xlink:href", "src", "poster"} and value:
                if not (value.startswith("#") or re.match("data:image/(png|jpeg|webp);base64,", value, re.I)):
                    raise ValueError("Sematkan foto secara lokal melalui asset_resolver.py")
        slot = dict(attrs).get("data-asset-slot")
        if tag == "img" and slot:
            self.slots.add(slot)


def build(source, output):
    doc = Path(source).read_text(encoding="utf-8")
    check = StaticSource()
    check.feed(doc)
    check.close()
    if not check.slots:
        raise ValueError("Tidak ada img dengan data-asset-slot")
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    encoded = base64.b64encode(doc.encode()).decode("ascii")
    with Path(output).open("x", encoding="utf-8") as f:
        f.write(template.replace("__CAROUSEL__", encoded))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    try:
        build(args.source, args.output)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
