"""A preference is evidence about a context, not an automatic verdict."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
PATTERNS = {
    "W23": ("kesimpulan prematur", "owner"),
    "W24": ("pengulangan fungsi", "qc"),
    "W25": ("bridge berlebihan", "qc"),
    "V19": ("keseimbangan baris", "owner"),
    "V20": ("pemenggalan frasa", "qc"),
    "V21": ("beban visual", "owner"),
    "V22": ("red zone", "qc"),
    "R05": ("preferensi per slide", "qc"),
}


class Patterns(unittest.TestCase):
    def find(self, query):
        return json.loads(subprocess.check_output(
            [sys.executable, str(ROOT / "tools/creative_review.py"), "find",
             query, "--brief", "--json"], encoding="utf-8"))

    def test_brief_retains_exceptions_and_provenance(self):
        for key, (query, origin) in PATTERNS.items():
            with self.subTest(query=query):
                hits = self.find(query)
                self.assertEqual([key], [item["id"] for item in hits])
                result = hits[0]
                self.assertEqual(origin, result["origin"])
                for field in ("context", "rationale", "tradeoff", "counterexample"):
                    self.assertTrue(result[field].strip())
                self.assertNotIn("score", result)

    def test_multiple_signals_do_not_define_a_winner(self):
        cards = json.loads((ROOT / "steward/creative/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cards), len({c["id"] for c in cards}))
        for card in cards:
            if card["id"] in PATTERNS:
                self.assertEqual([], card["cues"])
                self.assertTrue(card["keep"])
        self.assertEqual([], self.find("Seri 12"))
