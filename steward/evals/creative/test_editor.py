"""Offline browser checks. Run in a Python environment with Playwright Chromium and Pillow."""
import base64
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from asset_editor import build

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError:
    sync_playwright = None


class Editor(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.src = self.root / "source.html"
        self.editor = self.root / "editor.html"

    def test_static_only(self):
        for fragment in ['<script>alert(1)</script>', '<iframe>', '<img onerror=alert(1)>',
                         '<img src="https://example.org">', '<meta http-equiv=refresh>']:
            self.src.write_text('<img data-asset-slot="hero">' + fragment)
            with self.assertRaises(ValueError):
                build(self.src, self.editor)
            self.assertFalse(self.editor.exists())

    def test_exclusive(self):
        self.src.write_text('<img data-asset-slot="hero">')
        self.editor.write_text("keep")
        with self.assertRaises(FileExistsError):
            build(self.src, self.editor)
        self.assertEqual(self.editor.read_text(), "keep")

    @unittest.skipUnless(sync_playwright, "requires Pillow + Playwright")
    def test_local_roundtrip(self):
        def sample(color):
            img = Image.new("RGB", (20, 20), color)
            buf = io.BytesIO()
            img.save(buf, "PNG")
            return buf.getvalue()

        url = "data:image/png;base64," + base64.b64encode(sample("red")).decode()
        self.src.write_text('<!doctype html><html><head><meta charset="utf-8"><style>'
                            'img{object-position:20% 65%!important}body{margin:0}section,img{display:block;width:1080px;height:1350px}'
                            'body{background:url("https://example.org/probe")}</style></head><body>'
                            f'<section><img alt="Foto merah" style="object-position:50% 50%" data-asset-id="red" data-asset-slot="hero" src="{url}"></section>'
                            f'<section><img data-asset-slot="end" src="{url}"></section></body></html>')
        build(self.src, self.editor)
        with sync_playwright() as play:
            browser = play.chromium.launch()
            page = browser.new_page(viewport={"width":390, "height":844})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route("**/*", lambda route: (errors.append(route.request.url), route.abort()) if route.request.url.startswith("http") else route.continue_())
            page.set_default_timeout(3000)
            page.goto(self.editor.as_uri())
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth<=innerWidth"))
            self.assertEqual(page.input_value("#x"),"20")
            self.assertEqual(page.input_value("#y"),"65")
            self.assertEqual(page.input_value("#alt"),"Foto merah")
            page.click("#next")
            self.assertEqual(page.input_value("#slots"),"end")
            self.assertEqual(page.evaluate("frame.contentWindow.scrollY"), 1350)
            page.select_option("#slots", "hero")
            page.set_input_files("#pick", {"name":"bad.jpg","mimeType":"image/jpeg","buffer":b"invalid"})
            page.get_by_text("Foto tidak diganti.",exact=False).wait_for()
            page.set_input_files("#pick", {"name":"swap.png","mimeType":"image/png","buffer":sample("blue")})
            page.get_by_text("Draf berubah.",exact=False).wait_for()
            self.assertEqual(page.input_value("#alt"),"")
            self.assertEqual(page.evaluate("doc.querySelector('img').alt"),"")
            page.fill("#alt", "Langit biru")
            page.evaluate("document.querySelector('#z').value=150;change()")
            page.select_option("#fit","contain")
            for button, name in [("#draft","draft.html"),("#save","saved.html")]:
                with page.expect_download() as d:
                    page.click(button)
                d.value.save_as(str(self.root / name))
            page.goto((self.root / "draft.html").as_uri())
            self.assertEqual(page.locator("html").get_attribute("data-asset-review"),"draft")
            self.assertNotEqual(page.locator("img").first.get_attribute("src"),url)
            self.assertEqual(page.locator("img").last.get_attribute("src"),url)
            self.assertEqual(page.locator("img").first.get_attribute("alt"),"Langit biru")
            self.assertIsNone(page.locator("img").first.get_attribute("data-asset-id"))
            page.set_viewport_size({"width":1440,"height":900})
            page.goto((self.root / "saved.html").as_uri())
            self.assertEqual(page.input_value("#fit"),"contain")
            self.assertEqual(page.input_value("#z"),"150")
            if not page.is_disabled("#z"):
                self.assertIn("inset(21.",page.evaluate("doc.querySelector('img').style.objectViewBox"))
            self.assertEqual(page.input_value("#alt"),"Langit biru")
            page.click("#reset")
            self.assertEqual(page.input_value("#alt"),"Foto merah")
            self.assertEqual(page.evaluate("doc.querySelector('img').alt"),"Foto merah")
            self.assertEqual(page.evaluate("doc.querySelector('img').src"),url)
            self.assertFalse(errors)
            browser.close()


if __name__ == "__main__":
    unittest.main()
