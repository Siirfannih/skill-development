import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[3]
CLI=ROOT/"tools/revision.py"


class Flow(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.a=self.root/"a.html"
        self.b=self.root/"b.html"
        self.a.write_text('<section id="s1">A</section>')
        self.b.write_text('<section id="s1">B</section>')
    def cli(self,*args,fail=False):
        result=subprocess.run([sys.executable,"-B",CLI,*args],capture_output=True,text=True)
        if fail:
            self.assertNotEqual(result.returncode,0)
            self.assertEqual(result.stdout,"")
            return
        self.assertEqual(result.returncode,0,result.stderr)
        return json.loads(result.stdout)
    def test_minimal(self):
        self.assertEqual(list(self.cli("context")),["intent"])
    def test_scoped(self):
        d=self.root/"dec.json"
        data=dict(scope="p",sha256=hashlib.sha256(self.a.read_bytes()).hexdigest(),approved=["judul"],preserve=[],revise=[],reason="sasaran")
        d.write_text(json.dumps(data))
        packet=self.root/"pin.json"
        packet.write_text(json.dumps(dict(raw_refs={"DECISIONS.md":hashlib.sha256(d.read_bytes()).hexdigest()[:12]},pinned={"DECISIONS.md":d.read_text()})))
        for flag,f in [("--record",d),("--packet",packet)]:
            self.assertEqual(self.cli("context","--scope","p","--source",self.a,flag,f)["decision"],data)
            self.cli("context","--scope","p","--source",self.b,flag,f,fail=True)
    def test_review_is_evidence(self):
        for target in [self.a,self.b]:
            old,target_bytes=self.a.read_bytes(),target.read_bytes()
            result=self.cli("review",self.a,target,"--request","ubah judul","--renders",self.a,target)
            self.assertEqual(result["exports"]["changed"],self.a!=target)
            self.assertNotIn("verdict",result)
            self.assertEqual(old,self.a.read_bytes())
            self.assertEqual(target_bytes,target.read_bytes())
