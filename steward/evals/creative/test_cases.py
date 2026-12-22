"""Behavioral checks for optional case retrieval, not aesthetic acceptance."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
CLI = ROOT / "tools/creative_review.py"
DB = ROOT / "steward/creative/cases.json"


class CreativeCases(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.cards = json.loads(DB.read_text(encoding="utf-8"))

    def cli(self, *args, ok=True):
        run = subprocess.run([sys.executable, str(CLI), *args], cwd=self.work,
                             capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode == 0, ok, run.stderr)
        return run.stdout.strip()

    def find(self, *args):
        return json.loads(self.cli("find", *args, "--json"))

    def test_concrete_and_debatable(self):
        cards = self.find("metafora klise")
        self.assertEqual(["W03"], [c["id"] for c in cards])
        self.assertIn("GJ", cards[0]["evidence"])
        self.assertTrue(cards[0]["keep"])
        self.assertTrue(cards[0]["try"])
        self.assertNotIn("score", cards[0])
        self.assertEqual("V01", self.find("visual penuh")[0]["id"])
        self.assertEqual("W06", self.find("narasi putus")[0]["id"])

    def test_bounded(self):
        self.assertEqual(len(self.find("visual")), 2)
        self.assertEqual(len(self.find("visual", "--limit", "1")), 1)
        self.assertLessEqual(len(self.find("visual", "--limit", "3")), 3)
        self.assertEqual(self.find("resep kari"), [])
        self.assertIn("belum dinilai", self.cli("find"))

    def test_html_no_markup_or_script_cues(self):
        draft = self.work / "index.html"
        draft.write_text('<head><title>Kompas kehidupan</title></head><style>pintu dua arah</style>'
                         '<script>mulai di sini</script><b title="tawaran magang">Resep</b>')
        self.assertEqual([], self.find("--draft", draft))
        draft.write_text("Privat. Pintu <b>DUA</b> arah cocok di pintu tiket.")
        raw = draft.read_bytes()
        result = self.find("--draft", draft)
        self.assertEqual(result[0]["id"], "W03")
        self.assertNotIn("Privat", str(result))
        self.assertEqual(draft.read_bytes(), raw)

    def test_project_review_and_retirement(self):
        card = dict(self.cards[0], id="TEST", tags=["lokal"], cues=["perahu kayu"])
        src = self.work / "case.json"
        src.write_text(json.dumps(card))
        original = src.read_bytes()
        glob = hashlib.sha256(DB.read_bytes()).hexdigest()
        def record(action, *args, ok=True):
            return self.cli(action, "--project", self.work, src, *args, ok=ok)
        sha = record("propose")
        path = self.work / ".creative-cases" / (sha + ".json")
        self.assertEqual(json.loads(path.read_text()), card)
        self.assertEqual([], self.find("lokal", "--project", self.work))
        record("propose", ok=False)
        record("approve", "--fingerprint", "0"*64, ok=False)
        record("approve", "--fingerprint", sha)
        self.assertEqual("project", self.find("lokal", "--project", self.work)[0]["source"])
        self.assertEqual([], self.find("lokal"))
        path.write_text(json.dumps(dict(card, id="EDIT")))
        self.cli("find", "lokal", "--project", self.work, ok=False)
        path.write_text(json.dumps(card))
        record("retire", "--fingerprint", sha)
        self.assertEqual([], self.find("lokal", "--project", self.work))
        self.assertTrue(path.exists())
        self.assertEqual(glob, hashlib.sha256(DB.read_bytes()).hexdigest())
        self.assertEqual(original, src.read_bytes())

    def test_invalid_proposal_rejected_without_changes(self):
        src = self.work / "broken.json"
        for item in (dict(self.cards[0], keep=""), {"id": "../../claim"}, dict(self.cards[0], cues=[""])):
            src.write_text(json.dumps(item))
            self.cli("propose", "--project", self.work, src, ok=False)
        self.assertFalse((self.work / ".creative-cases").exists())

    def test_no_project_directory_redirection(self):
        (self.work / ".creative-cases").symlink_to(self.work, target_is_directory=True)
        self.cli("find", "--project", self.work, ok=False)


if __name__ == "__main__":
    unittest.main()
