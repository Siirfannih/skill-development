"""Automatic recovery must never turn a source conflict into a new sign-off."""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gerbang"))
sys.path.insert(0, str(HERE))
import _pulih
from test_indera_v3 import bukti_sintetis, ada_modul


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg required")
class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / ".qc-recovery"
        self.video, self.manifest = map(Path, bukti_sintetis(tmp.name))
        self.sheet = self.manifest.parent / "lembar_tonton" / "lembar_tonton.json"
        self.reasons = ["tonton.lembar_tonton: lembar lembar_001.jpg tidak ada"]

    def call(self):
        return _pulih.recover(self.video, self.manifest, self.root, self.reasons)

    @unittest.skipUnless(ada_modul("cv2", "numpy"), "OpenCV required")
    def test_missing_sheet_rebuilt_separately(self):
        from serah_gate import cek_lembar_tonton
        from _bukti_media import media
        (self.sheet.parent / "lembar_001.jpg").rename(self.sheet.parent / "old.jpg")
        original = self.manifest.read_bytes()
        result = self.call()
        self.assertIsNotNone(result["manifest"], result)
        candidate = Path(result["manifest"])
        self.assertTrue(candidate.is_relative_to(self.root))
        self.assertEqual(candidate.parent.stat().st_mode & 0o777, 0o700)
        self.assertTrue((self.sheet.parent / "old.jpg").exists())
        self.assertEqual(self.manifest.read_bytes(), original)
        data = json.loads(candidate.read_bytes())
        self.assertEqual(data["penonton"], json.loads(original)["penonton"])
        self.assertEqual(Path(data["keluhan"]["path"]).resolve(), self.root.parent / "keluhan.json")
        errors, _ = cek_lembar_tonton(str(candidate.parent), data["tonton"]["lembar_tonton"],
                                     data["render"]["md5"], str(self.video), media(str(self.video)), 2.)
        self.assertEqual(errors, [])

    @patch.object(_pulih, "_generate")
    def test_invalid_hashes_and_mixed_reasons_require_review(self, generate):
        self.reasons.append("penonton: sesi tidak dapat diverifikasi")
        self.assertIsNone(self.call()["manifest"])
        self.reasons.pop()
        self.sheet.write_text('{"render":{"md5":"other"}}')
        self.assertIsNone(self.call()["manifest"])
        self.video.write_bytes(b"other")
        self.assertIsNone(self.call()["manifest"])
        generate.assert_not_called()

    @patch.object(_pulih, "_capacity", return_value=False)
    @patch.object(_pulih, "_generate")
    def test_capacity_guard(self, generate, capacity):
        self.assertIsNone(self.call()["manifest"])
        capacity.assert_called_once()
        generate.assert_not_called()

    def test_does_not_rewrite_disputed_evidence(self):
        self.reasons = ["tonton.lembar_tonton: lembar a diganti sesudah dibuat (md5 tidak cocok)"]
        self.assertIsNone(self.call()["manifest"])
        self.assertFalse(self.root.exists())

    @unittest.skipUnless(ada_modul("cv2","numpy"), "OpenCV required")
    def test_gate_rechecks_real_candidate_but_needs_review(self):
        import subprocess
        sys.path.insert(0,str(HERE.parents[3]/'tools'))
        import qc_journal as journal
        cli=HERE.parents[3]/'tools/qc_recovery.py'
        out=self.manifest.parent/'report.json'
        gate=HERE.parent/'gerbang/serah_gate.py'
        def run(path,code):
            proc=subprocess.run([sys.executable,str(gate),str(self.video),'--manifest',str(path),
                                 '--json',str(out)],capture_output=True,text=True)
            self.assertEqual(proc.returncode,code,proc.stdout+proc.stderr)
            return json.loads(out.read_text())
        original=self.manifest.read_bytes()
        self.sheet.rename(self.sheet.with_suffix('.bak'))
        first=run(self.manifest,1)['recovery']
        self.assertEqual(first['state'],'independent')
        self.assertTrue(first['recovery']['technical_ok'],first)
        self.assertEqual(journal.read_snapshot(first['root'],first['parent']),original)
        self.assertEqual(original,self.manifest.read_bytes())
        candidate=Path(first['recovery']['manifest'])
        pending=run(candidate,1)['recovery']
        self.assertEqual(len(list(Path(first['root']).glob('sheets-*'))),1)
        subprocess.run([sys.executable,str(cli),'--root',first['root'],'decide',str(pending['id']),
                        '--by','peer','--decision','recheck','--basis','fixture: inspect regenerated sheet',
                        '--evidence',str(candidate)],capture_output=True,check=True)
        final=run(candidate,0)
        self.assertEqual(final['recovery']['state'],'closed')
        self.assertEqual(final['persetujuan_pemilik'],'tidak_diverifikasi')
