"""Retrieve individual CINEDANCE sections without loading the catalogue into chat."""
import argparse
from pathlib import Path
import re


def sections():
    source = Path(__file__).with_name("LIBRARY.md").read_text(encoding="utf-8")
    blocks = {}
    for part in re.split(r"(?=^#{2,4} )", source, flags=re.M):
        if part.startswith("#### "):
            code = part.split()[1]
            if code in blocks:
                raise ValueError(f"Duplicate code {code}")
            blocks[code] = part.strip()
    return blocks


if __name__ == "__main__":
    blocks = sections()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codes", nargs="*", type=str.upper, metavar="CODE")
    codes = parser.parse_args().codes
    for code in codes:
        if code not in blocks:
            parser.error(f"Unknown block {code}")
    print("\n\n".join(blocks[k] for k in dict.fromkeys(codes)) if codes else " ".join(blocks))
