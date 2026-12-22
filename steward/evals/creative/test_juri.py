import base64
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
JUDGE = ROOT / 'claude/vibedesign/juri/aset_cek.js'
CLI = ROOT / 'tools/asset_resolver.py'


class Juri(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='project # ')
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.slide = self.root / 'slides/slide-01.html'
        self.slide.parent.mkdir()
        self.addCleanup((Path('/tmp') / f'vd-juri-{self.root.name}.html').unlink, missing_ok=True)
        self.src = self.root / 'photo.png'
        self.other = self.root / 'other.png'
        for f, color in [(self.src, 'red'), (self.other, 'blue')]:
            Image.new('RGB', (15, 20), color).save(f)
        self.photo = self.run_cli('add','a',self.src,'--source','user','--rights','release','--proof','test only')
        self.run_cli('slot','hero','--intent','test','--asset','a')
        self.fonts = [dict(keluarga='Plus Jakarta Sans', sumber='studio', izin='test only')]
        (self.root/'assets/manifest.json').write_text(json.dumps(dict(font=self.fonts)))
        self.run_cli('juri','a')
        (self.root/'base.html').write_text('<section class="slide" id="slide-1"><img data-asset-slot="hero"></section>')

    def run_cli(self, *args):
        return json.loads(subprocess.check_output([sys.executable, '-B', CLI, '--root', self.root, *args]))

    def check(self, ok):
        r = subprocess.run(['node', JUDGE, '--proyek', self.root], cwd=ROOT, text=True,
                           capture_output=True, timeout=35)
        report = self.root / 'qc/aset_cek.json'
        self.assertTrue(report.exists(), r.stderr)
        data = json.loads(report.read_text())
        self.assertNotIn('base64,', report.read_text() + r.stdout + r.stderr)
        self.assertEqual(r.returncode == 0, ok, (data, r.stderr))
        self.assertEqual(data['lulus'] is True, ok, data)
        self.assertTrue(data['ditemukan']['gambar'])
        return data

    def test_linked_and_tamper(self):
        self.run_cli('render','base.html','index.html','--linked','--release')
        self.slide.write_text((self.root/'index.html').read_text())
        self.check(True)
        (self.root/self.photo['path']).write_bytes(self.other.read_bytes())
        self.check(False)

    def test_portable_and_tamper(self):
        self.run_cli('render','base.html','slides/slide-01.html','--release')
        self.check(True)
        raw = self.slide.read_text()
        encode = lambda f: base64.b64encode(f.read_bytes()).decode()
        self.slide.write_text(raw.replace(encode(self.src), encode(self.other)))
        self.check(False)
        self.slide.write_text(raw.replace(encode(self.src), 'YWJj'))
        self.check(False)

    def test_legacy(self):
        (self.root/'assets/manifest.json').write_text(json.dumps(dict(
            font=self.fonts, gambar=[dict(path='photo.png', sumber='user', izin='test only')])))
        tag = '<section class="slide" id="slide-1"><img src="{}"></section>'
        self.slide.write_text(tag.format('photo.png'))
        self.check(True)
        (self.root/'other-photo.png').write_bytes(self.src.read_bytes())
        self.slide.write_text(tag.format('other-photo.png'))
        self.check(False)
        self.slide.write_text(tag.format('photo.png'))
        self.src.write_bytes(b'broken')
        self.check(False)
