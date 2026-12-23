import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[3] / "tools" / "revision_memory.py"


def sha(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def block(data):
    return "```revision-memory\n" + json.dumps(data) + "\n```\n"


class MemoryTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)
        self.source = self.d / "approved"
        self.source.write_text("sample")
        self.row = dict(scope="demo", sha256=sha("sample"), approved=["intro"],
                        preserve=["foto"], revise=["transisi"], reason="Alur cerita")
        self.body = "Catatan lain\n" + block(self.row)
        self.file = self.d / "DECISIONS.md"
        self.file.write_text(self.body)
        self.packet = self.d / "note.json"
        self.raw = dict(pinned={"DECISIONS.md": self.body, "FEEDBACK.md": "personal"},
                        raw_refs={"DECISIONS.md": sha(self.body)[:12]},
                        snippets=["private"], project212={"owner": "private"})
        self.packet.write_text(json.dumps(self.raw))

    def call(self, *args, ok=True):
        before = {p: p.read_bytes() for p in self.d.iterdir()}
        run = subprocess.run([sys.executable, "-B", CLI, "--source", self.source,
                              "--scope", "demo", *args], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0 if ok else 2, run.stderr)
        self.assertEqual(before, {p: p.read_bytes() for p in self.d.iterdir()})
        self.assertNotIn("private", run.stdout + run.stderr)
        self.assertNotIn("personal", run.stdout + run.stderr)
        if not ok:
            self.assertFalse(run.stdout)
        return run.stdout

    def test_portable_and_eff216(self):
        local = self.call("--record", self.file)
        remote = self.call("--packet", self.packet)
        self.assertEqual(remote, local)
        self.assertEqual(local.count("Alur cerita"), 1)
        self.assertNotIn("Catatan lain", local)
        self.file.write_text(json.dumps(self.row))
        self.assertEqual(json.loads(self.call("--record", self.file, "--json")), self.row)

    def test_stale_asset(self):
        self.source.write_text("new version")
        self.call("--packet", self.packet, ok=False)

    def test_scope_and_conflict(self):
        other = block(dict(self.row, scope="other", reason="private"))
        self.file.write_text(other)
        self.call("--record", self.file, ok=False)
        self.file.write_text(other + self.body)
        self.call("--record", self.file)
        self.file.write_text(self.body + block(dict(self.row, reason="unknown")))
        self.call("--record", self.file, ok=False)

    def test_resume_and_digest(self):
        del self.raw["pinned"]
        self.packet.write_text(json.dumps(self.raw))
        self.call("--packet", self.packet, ok=False)
        self.call("--packet", self.packet, "--record", self.file)
        self.file.write_text(self.body + "changed")
        self.call("--packet", self.packet, "--record", self.file, ok=False)
        self.raw.pop("raw_refs")
        self.packet.write_text(json.dumps(self.raw))
        self.call("--packet", self.packet, "--record", self.file, ok=False)

    def test_tampered_or_unrelated_pin(self):
        self.raw["pinned"]["DECISIONS.md"] += " "
        self.packet.write_text(json.dumps(self.raw))
        self.call("--packet", self.packet, ok=False)
        self.packet.write_text(json.dumps({"snippets": [self.body]}))
        self.call("--packet", self.packet, ok=False)

    def test_sensitive_and_malformed(self):
        for reason in ("private api_key", "duplicate\nprivate", ["private"], "a"*401):
            self.file.write_text(json.dumps(dict(self.row, reason=reason)))
            self.call("--record", self.file, ok=False)
        self.file.write_text('{"scope":"private","scope":"demo"}')
        self.call("--record", self.file, ok=False)
        self.file.write_text("historical free text only")
        self.call("--record", self.file, ok=False)


if __name__ == "__main__":
    unittest.main()
