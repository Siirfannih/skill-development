"""Offline integration checks for design jury -> Python recovery transport."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


@unittest.skipUnless(shutil.which('node'), 'Node required')
class DesignTransport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.project = self.base / 'poster ; biru'
        self.qc = self.project / 'qc'
        for rel in ('claude/vibedesign/juri/lib.js', 'claude/vibedesign/juri/hierarki_cek.js',
                    'claude/vibedesign/engine/scripts/lib.js'):
            (self.base/rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO/rel, self.base/rel)
        (self.base/'tools').mkdir()
        (self.base/'tools/qc_recovery.py').write_text("""
import json,sys
from pathlib import Path
flag,root,mode,name,src = sys.argv[1:]
raw = sys.stdin.buffer.read()
assert (flag,mode,src) == ('--root','design','-')
assert json.loads(raw)['juri'] == name
path = Path(root)
path.mkdir(parents=True,exist_ok=True)
if (path/'fail').exists():
    sys.exit(2)
(path/str(len(list(path.iterdir())))).write_bytes(raw)
""")

    def node(self, code, expected):
        p = subprocess.run(['node', '-e', 'const lib=require("./claude/vibedesign/juri/lib");'+code,
                            str(self.project)], cwd=self.base, text=True, capture_output=True)
        self.assertEqual(p.returncode, expected, p.stderr + p.stdout)

    def test_snapshot_and_later_success(self):
        for i, ok in enumerate(('false', 'true')):
            self.node('lib.report(process.argv[1],"teks_cek",{text:"Pita hijau ✓"},'+ok+')', 1-i)
            self.assertEqual((self.qc/'.qc-recovery'/str(i)).read_bytes(),
                             (self.qc/'teks_cek.json').read_bytes())
        self.assertFalse(json.loads((self.qc/'.qc-recovery/0').read_text())['lulus'])
        self.assertTrue(json.loads((self.qc/'teks_cek.json').read_text())['lulus'])

    def test_failed_archive_keeps_previous(self):
        (self.qc/'.qc-recovery').mkdir(parents=True)
        (self.qc/'.qc-recovery/fail').touch()
        (self.qc/'aset_cek.json').write_text('old')
        self.node('lib.report(process.argv[1],"aset_cek",{},true)', 2)
        self.assertEqual((self.qc/'aset_cek.json').read_text(), 'old')
        saved, = self.qc.glob('.aset_cek.*.json')
        self.assertEqual(saved.stat().st_mode & 0o777, 0o600)

    def test_hierarchy_stays_advisory(self):
        for strict in (0,1):
            self.node('process.env.KETAT="'+str(strict)+'";'+"""
lib.E.args=()=>({proyek:process.argv[1]});
lib.openProject=async()=>({b:{close:async()=>{}},page:{evaluate:async()=>"bobot"},nums:[1],errors:[]});
lib.backgrounds=async()=>[{},{}];
lib.contrast=()=>({median:5});
lib.texts=async()=>({items:[{text:'Buku',fontSize:60,baca:1,rects:[{y0:1,y1:61}]},
 {text:'a'.repeat(40),fontSize:26,baca:2,rects:[{y0:70,y1:96}]}]});
require('./claude/vibedesign/juri/hierarki_cek');
""", strict)
            data = json.loads((self.qc/'.qc-recovery'/str(strict)).read_text())
            self.assertEqual(data['temuan'], 1)
            self.assertTrue(data['informasi'])
            self.assertNotIn('lulus', data)
