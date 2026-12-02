"""rakitan_cek: transkrip pencocokan naskah tidak memakai initial_prompt disfluensi."""
import os, sys, types, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "selects"))
import rakitan_cek  # noqa: E402


class TanpaPromptDisfluensi(unittest.TestCase):
    def test_transcribe_tanpa_initial_prompt(self):
        model = mock.Mock(); model.transcribe.return_value = ([], None)
        fake = types.SimpleNamespace(WhisperModel=mock.Mock(return_value=model))
        with mock.patch.dict(sys.modules, {"faster_whisper": fake}):
            rakitan_cek.transkrip("a.wav", "small")
        kw = model.transcribe.call_args.kwargs
        self.assertNotIn("initial_prompt", kw)
        self.assertEqual(kw["language"], "id")


if __name__ == "__main__":
    unittest.main()
