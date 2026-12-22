import base64
import concurrent.futures as cf
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

CLI = Path(__file__).resolve().parents[3] / "tools/asset_resolver.py"


class AssetTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "source.png"
        Image.new("RGB", (12, 13), "orange").save(self.src)
        self.tpl = self.root / "raw.html"
        self.tpl.write_text('Naskah &amp; isi\n<img alt="a &amp; b" data-asset-slot="hero" style="width:42px"/>')

    def call(self, *args, fail=False):
        r = subprocess.run([sys.executable, "-B", CLI, "--root", self.root, *args],
                           text=True, capture_output=True)
        if fail:
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("Traceback", r.stderr)
            return
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_discover_offline(self):
        result = self.call("search", "peron & pagi", "--discover")
        self.assertEqual(result["local"], [])
        self.assertTrue(result["reference_links"]["Pinterest"].endswith("peron+%26+pagi"))
        self.call("search", "peron", "--discover", "--release", fail=True)

    def bind(self):
        item = self.call("add", "a", self.src, "--source", "pemilik", "--tags", "meja rumah")
        self.call("slot", "hero", "--asset", "a", "--intent", "bukti", "--focus", ".2", ".4")
        return item

    def test_real_bytes_and_replacement(self):
        self.bind()
        self.assertEqual(self.call("search", "MEJA")[0]["id"], "a")
        self.assertEqual(self.call("search", "meja", "--release"), [])
        self.call("render", "raw.html", "first.html")
        first = (self.root / "first.html").read_text()
        self.assertIn(base64.b64encode(self.src.read_bytes()).decode(), first)
        self.assertIn('alt="a &amp; b"', first)
        self.assertIn("width:42px;object-fit:cover;object-position:20% 40%", first)
        Image.new("RGB", (30, 23), "blue").save(self.src)
        self.call("add", "b", self.src, "--source", "studio", "--kind", "library")
        self.call("slot", "hero", "--asset", "b", fail=True)
        self.call("slot", "hero", "--asset", "b", "--replace")
        self.call("render", "raw.html", "second.html")
        self.assertIn(base64.b64encode(self.src.read_bytes()).decode(),
                      (self.root / "second.html").read_text())
        self.call("render", "raw.html", "first.html", fail=True)
        self.assertEqual((self.root / "first.html").read_text(), first)

    def test_release_and_juri(self):
        self.bind()
        self.call("render", "raw.html", "final.html", "--release", fail=True)
        self.assertFalse((self.root / "final.html").exists())
        self.call("juri", "a", fail=True)
        self.call("add", "b", self.src, "--source", "tim", "--rights", "release", fail=True)
        item = self.call("add", "b", self.src, "--source", "tim", "--rights", "release",
                         "--proof", "arsip-izin")
        self.call("slot", "hero", "--asset", "b", "--replace")
        self.call("render", "raw.html", "final.html", "--release", "--linked")
        self.assertIn(item["path"], (self.root / "final.html").read_text())
        mf = self.root / "assets/manifest.json"
        mf.write_text('{"font":[{"keluarga":"A"}]}')
        for _ in range(2):
            self.call("juri", "b")
        doc = json.loads(mf.read_text())
        self.assertEqual(doc["font"][0]["keluarga"], "A")
        self.assertEqual(len(doc["gambar"]), 1)
        self.assertEqual(doc["gambar"][0]["izin"], "arsip-izin")

    def test_reference_and_missing(self):
        for src in ("https://id.pinterest.com/pin/1", "https://i.pinimg.com/img.jpg", "https://pin.it/abc"):
            self.call("add", "pin", self.src, "--source", src, fail=True)
        self.call("add", "pin", "--source", "https://pinterest.com/pin/1", "--kind", "reference")
        self.call("slot", "hero", "--intent", "inspirasi", "--asset", "pin", fail=True)
        self.call("slot", "hero", "--intent", "inspirasi")
        self.call("render", "raw.html", "preview.html", fail=True)
        self.assertFalse((self.root / "preview.html").exists())
        self.assertEqual(self.call("search", "pin")[0]["rights"], "reference")

    def test_integrity(self):
        item = self.bind()
        (self.root / item["path"]).write_bytes(b"not a photo")
        self.call("render", "raw.html", "preview.html", fail=True)
        Image.new("RGB", (12, 13), "blue").save(self.root / item["path"])
        self.call("render", "raw.html", "preview.html", fail=True)
        self.call("add", "bad", self.tpl, "--source", "team", fail=True)
        self.call("slot", "foo", "--intent", "p", "--focus", "nan", "0", fail=True)

    def test_paths_and_manifest(self):
        item = self.bind()
        self.call("render", "raw.html", "../escape.html", fail=True)
        (self.root / "link").symlink_to(self.src)
        self.call("add", "bad", self.root / "link", "--source", "test", fail=True)
        (self.root / item["path"]).unlink()
        (self.root / item["path"]).symlink_to(self.src)
        self.call("render", "raw.html", "preview.html", fail=True)
        mf = self.root / "assets.json"
        doc = json.loads(mf.read_text())
        doc["assets"]["a"]["path"] = "../secret"
        mf.write_text(json.dumps(doc))
        self.call("render", "raw.html", "preview.html", fail=True)

    def test_concurrent(self):
        with cf.ThreadPoolExecutor(2) as pool:
            list(pool.map(lambda x: self.call("add", x, self.src, "--source", "user"), ("a","b")))
        self.assertEqual(len(self.call("search")), 2)

    def test_text_only(self):
        self.tpl.write_text("Bebas memakai tipografi.")
        self.assertEqual(self.call("render", "raw.html", "preview.html")["slots"], {})
