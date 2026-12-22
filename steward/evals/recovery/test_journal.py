import hashlib
import sqlite3
import stat
import sys
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
import qc_journal as j


def _attempt(root):
    try:
        return j.append(root, "same", {"state": "pending"}, expected=0)["id"]
    except ValueError as exc:
        if "conflict" not in str(exc):
            raise
        return 0


class Journal(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / ".qc-recovery"

    def test_snapshot_history_and_permissions(self):
        self.assertEqual(j.history(self.root), [])
        self.assertIsNone(j.latest(self.root, "clip"))
        self.assertIsNone(j.read_snapshot(self.root, 1))
        self.assertFalse(self.root.exists())
        source = self.root.parent / "report"
        data = b"raw\x00\xff\r\n"
        source.write_bytes(data)
        first = j.append(self.root, "clip", {"status": "ditolak"}, expected=0, snapshot=source.read_bytes())
        self.assertEqual(first["snapshot_sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(stat.S_IMODE(self.root.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE((self.root / "journal.sqlite3").stat().st_mode), 0o600)
        self.assertEqual((self.root / ".gitignore").read_text().strip(), "*")
        other = j.append(self.root, "unrelated", {}, expected=0, snapshot=b"")
        second = j.append(self.root, "clip", {"status": "ditinjau"}, expected=first["id"])
        self.assertEqual(j.history(self.root, "clip"), [first, second])
        self.assertEqual(j.history(self.root), [first, other, second])
        self.assertEqual(j.latest(self.root, "clip"), second)
        self.assertEqual(source.read_bytes(), data)
        source.write_bytes(b"updated")
        self.assertEqual(j.read_snapshot(self.root, first["id"]), data)
        self.assertEqual(j.read_snapshot(self.root, other["id"]), b"")
        self.assertIsNone(j.read_snapshot(self.root, second["id"]))
        with self.assertRaisesRegex(ValueError, "conflict"):
            j.append(self.root, "clip", {}, expected=first["id"])
        self.assertEqual(len(j.history(self.root)), 3)

    def test_concurrent_writers(self):
        with ProcessPoolExecutor(max_workers=2) as pool:
            result = list(pool.map(_attempt, [self.root] * 2))
        self.assertEqual(sorted(result), [0, 1])
        self.assertEqual(len(j.history(self.root)), 1)

    def test_invalid_and_corrupted_snapshot(self):
        with self.assertRaises(ValueError):
            j.append(self.root, "clip", {"id": 1})
        event = j.append(self.root, "clip", {}, snapshot=b"original")
        db = sqlite3.connect(self.root / "journal.sqlite3")
        self.addCleanup(db.close)
        with db:
            db.execute("UPDATE events SET snapshot=?", (b"other",))
        with self.assertRaisesRegex(ValueError, "digest"):
            j.read_snapshot(self.root, event["id"])

    def test_refuse_link_or_overwrite(self):
        source = self.root.parent / "report"
        source.write_bytes(b"original")
        self.root.mkdir(mode=0o700)
        (self.root / "journal.sqlite3").symlink_to(source)
        with self.assertRaises(ValueError):
            j.append(self.root, "clip", {})
        self.assertEqual(source.read_bytes(), b"original")


if __name__ == "__main__":
    unittest.main()
