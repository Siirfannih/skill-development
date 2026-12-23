"""Offline, optional browser checks for the standalone locator expression."""
import unittest
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

METRICS = (Path(__file__).resolve().parents[3] / 'tools/line_metrics.js').read_text()


@unittest.skipUnless(sync_playwright, 'Playwright unavailable')
class LineMetrics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        if not Path(pw.chromium.executable_path).exists():
            raise unittest.SkipTest('Chromium unavailable')
        browser = pw.chromium.launch(args=['--disable-gpu', '--renderer-process-limit=1'])
        cls.addClassCleanup(browser.close)
        cls.page = browser.new_page(offline=True)

    def measure(self, fragment, width=40):
        self.page.set_content(f'<div style="font:24px/1 monospace;width:{width}ch">{fragment}</div>')
        self.page.evaluate('document.fonts.ready')
        return self.page.locator('div').evaluate(METRICS)

    def test_nested_inline_breaks(self):
        m = self.measure('am<span>bi<span>l</span></span> ini<br>tanggung?<br>lagi.')
        self.assertEqual([r['text'] for r in m['lines']], ['ambil ini', 'tanggung?', 'lagi.'])
        self.assertAlmostEqual(m['firstPair'], 1, places=2)
        self.assertAlmostEqual(m['lastPair'], 5 / 9, places=2)
        self.assertEqual(m['fontSize'], 24)

    def test_automatic_wrap_and_reversed_length(self):
        m = self.measure('ambil saja lagi.', 11)
        self.assertEqual([r['text'] for r in m['lines']], ['ambil saja', 'lagi.'])
        self.assertAlmostEqual(m['lastPair'], .5, places=2)
        self.assertAlmostEqual(self.measure('lagi.<br>ambil saja')['firstPair'], .5, places=2)

    def test_missing_pair(self):
        for fragment in ('<br>', 'Tanya<span hidden>hilang</span>'):
            m = self.measure(fragment)
            self.assertIsNone(m['firstPair'])
            self.assertIsNone(m['lastPair'])
            self.assertEqual(len(m['lines']), int(fragment != '<br>'))
