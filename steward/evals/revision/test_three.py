import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[3] / "tools" / "revision.py"


class ThreeWay(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.source, self.draft, self.final = [Path(d.name) / (x + ".html") for x in "abc"]
        self.source.write_text('<section id="s1">Judul</section><section id="s2">Isi</section>')
        self.draft.write_text(self.source.read_text().replace("Judul", "Judul kerja"))
        self.final.write_text(self.draft.read_text().replace("Isi", "<b>Isi</b>"))

    def review(self, *flags):
        return json.loads(subprocess.check_output([
            sys.executable, "-B", CLI, "review", self.source, self.final,
            "--request", "Perjelas konteks", *flags]))

    def test_optional_examples(self):
        self.assertNotIn("analogies", self.review())
        self.assertEqual(self.review("--focus", "xyzabcdef")["analogies"], [])
        r = self.review("--focus", "V19", "--focus", "keseimbangan baris", "--focus", "W23")
        self.assertEqual([a["id"] for a in r["analogies"]], ["V19", "W23"])
        self.assertTrue(all(a["counterexample"] for a in r["analogies"]))
        self.assertNotIn("verdict", r)

    def test_linked_findings(self):
        r = self.review("--draft", self.draft, "--renders", self.source, self.final)
        for section, a, b in [(r, self.source, self.final),
                              (r["source_to_draft"], self.source, self.draft),
                              (r["draft_to_candidate"], self.draft, self.final)]:
            self.assertEqual(section["before"], hashlib.sha256(a.read_bytes()).hexdigest())
            self.assertEqual(section["after"], hashlib.sha256(b.read_bytes()).hexdigest())
            self.assertNotIn("verdict", section)
        self.assertIn("Teks · s1", r["source_to_draft"]["findings"])
        self.assertIn("Struktur/atribut · s2", r["draft_to_candidate"]["findings"])
        self.assertNotIn("s1", r["draft_to_candidate"]["findings"])
        self.assertEqual(r["after"], r["exports"]["after_sha256"])

    def test_reverted_changes_visible(self):
        self.final.write_bytes(self.source.read_bytes())
        r = self.review("--draft", self.draft)
        self.assertEqual(r["before"], r["after"])
        for pair in ("source_to_draft", "draft_to_candidate"):
            self.assertIn("s1", r[pair]["findings"])

    def test_kept_draft(self):
        self.final.write_bytes(self.draft.read_bytes())
        r = self.review("--draft", self.draft)
        self.assertEqual(r["draft_to_candidate"]["findings"], "Isi identik.")
        self.assertNotIn("source_to_draft", self.review())
