import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[3] / "tools" / "revision_diff.py"
COVER = '<section id="first"><h1>Ambil?</h1><img data-asset-slot="rain" src="cover.jpg"></section>'
NEXT = '<section id="next">Apa yang diketahui?</section>'
CSS = '<style>/* hi */body{font-family:"General Sans"}:root {--accent:#333} #first h1 {color:red} #first img, #next img {opacity:.6}</style>'


class TestDiff(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)

    def compare(self, a, b, suffix=".html"):
        x = self.dir / ("x" + suffix)
        y = self.dir / ("y" + suffix)
        x.write_bytes(a.encode() if isinstance(a, str) else a)
        y.write_bytes(b.encode() if isinstance(b, str) else b)
        result = subprocess.check_output([sys.executable, SCRIPT, x, y, "--json"])
        self.assertEqual(x.read_bytes(), a.encode() if isinstance(a, str) else a)
        self.assertEqual(y.read_bytes(), b.encode() if isinstance(b, str) else b)
        return json.loads(result)

    def test_local_text(self):
        original = CSS + COVER + NEXT
        r = self.compare(original, original.replace("Ambil?", "Ambil kerja?"))
        self.assertEqual(r["html"]["text_changed"], ["first"])
        self.assertEqual(r["html"]["markup_changed"], [])
        self.assertEqual(r["html"]["asset_changed"], [])
        self.assertFalse(r["css"]["style_source_changed"])
        self.assertNotIn("verdict", r)

    def test_assets_and_markup(self):
        r = self.compare(COVER, COVER.replace("rain", "sun").replace("cover.jpg", "data:image/png;base64,secret").replace("h1", "h2"))
        self.assertEqual(r["html"]["asset_changed"], ["first"])
        self.assertEqual(r["html"]["markup_changed"], ["first"])
        self.assertEqual(r["html"]["text_changed"], [])
        self.assertNotIn("secret", json.dumps(r))

    def test_shared_local(self):
        a = CSS + COVER + NEXT
        b = a.replace("#333", "green").replace("red", "blue").replace(".6", ".2")
        r = self.compare(a,b)
        self.assertEqual(r["css"]["shared_changed"], [":root"])
        self.assertEqual(set(r["css"]["local_changed"]), {"first","next"})
        self.assertFalse(r["css"]["order_changed"])

    def test_reorder_and_replace(self):
        r = self.compare(COVER+NEXT+'<section id="n"></section>', NEXT+COVER+'<section id="m"></section>')
        self.assertTrue(r["html"]["reordered"])
        self.assertEqual(r["html"]["removed"], ["n"])
        self.assertEqual(r["html"]["added"], ["m"])
        self.assertEqual(r["html"]["text_changed"], [])

    def test_rules_order_and_complex_css(self):
        a = '<style>h1{color:red}.title{color:blue}</style>'+COVER
        self.assertTrue(self.compare(a, '<style>.title{color:blue}h1{color:red}</style>'+COVER)["css"]["order_changed"])
        self.assertTrue(self.compare(a, '<style>@media print {h1{color:red}}</style>'+COVER)["css"]["shared_changed"])

    def test_notes_and_whole_page(self):
        self.assertTrue(self.compare(COVER+COVER, COVER)["html"]["notes"])
        self.assertEqual(self.compare("<h1>Title</h1>", "<h1>Another</h1>")["html"]["text_changed"], ["[page]"])
        self.assertFalse(self.compare(COVER, COVER)["changed"])

    def test_plain_and_binary(self):
        self.assertEqual(self.compare("a\nb\n", "a\nc\n", ".txt")["lines"], [{"action":"replace","before":[1,2],"after":[1,2]}])
        self.assertEqual(self.compare(b"\0\0", b"\0\1", ".bin")["kind"], "binary")

    def test_folder_and_symlink(self):
        x,y=self.dir / "left",self.dir / "right"
        x.mkdir()
        y.mkdir()
        (x/"k").write_text("x")
        (y/"k").write_text("y")
        (y/"more").write_bytes(b"\0")
        cmd = [sys.executable, SCRIPT, "--json",x,y]
        r=json.loads(subprocess.check_output(cmd))
        self.assertEqual(r["files"]["modified"], ["k"])
        self.assertEqual(r["files"]["added"], ["more"])
        (y/"link").symlink_to(x)
        self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
