"""transcribe.py: prompt disfluensi aktif untuk bahasa id, eksplisit maupun terdeteksi."""
import os, sys, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "engines", "talking-head-reels", "scripts"))
import transcribe  # noqa: E402


class PilihPrompt(unittest.TestCase):
    def test_id_eksplisit(self):
        self.assertEqual(transcribe.pilih_prompt(mock.Mock(), None, "id", None), transcribe.PROMPT_ID)

    def test_id_terdeteksi_otomatis(self):
        m = mock.Mock(); m.detect_language.return_value = ("id", 0.97, [])
        self.assertEqual(transcribe.pilih_prompt(m, [0.0], None, None), transcribe.PROMPT_ID)

    def test_bahasa_lain_tanpa_prompt(self):
        m = mock.Mock(); m.detect_language.return_value = ("en", 0.99, [])
        self.assertIsNone(transcribe.pilih_prompt(m, [0.0], None, None))
        self.assertIsNone(transcribe.pilih_prompt(mock.Mock(), None, "en", None))

    def test_prompt_eksplisit_menang(self):
        self.assertEqual(transcribe.pilih_prompt(mock.Mock(), None, "id", "kustom"), "kustom")

    def test_deteksi_gagal_tanpa_prompt_bukan_crash(self):
        m = mock.Mock(); m.detect_language.side_effect = RuntimeError("x")
        self.assertIsNone(transcribe.pilih_prompt(m, [0.0], None, None))


if __name__ == "__main__":
    unittest.main()
