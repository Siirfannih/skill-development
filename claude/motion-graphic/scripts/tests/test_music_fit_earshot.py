"""earshot wajib di music_fit.py: tidak ada atau gagal = keluar kode 2 (bukan peringkat diam-diam tanpa dengar)."""
import os, sys, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "audio"))
with mock.patch.dict(sys.modules, {"librosa": mock.MagicMock(), "pyloudnorm": mock.MagicMock()}):
    import music_fit  # noqa: E402
import earshot_aman  # noqa: E402


class EarshotWajib(unittest.TestCase):
    def test_tanpa_earshot_keluar_kode_2(self):
        with mock.patch.object(earshot_aman, "earshot_ada", return_value=False), self.assertRaises(SystemExit) as c:
            music_fit.earshot_rank("q", ["a.mp3"])
        self.assertEqual(c.exception.code, 2)

    def test_earshot_gagal_keluar_kode_2(self):
        with mock.patch.object(earshot_aman, "earshot_ada", return_value=True), \
             mock.patch.object(music_fit.subprocess, "run", side_effect=OSError("boom")), self.assertRaises(SystemExit) as c:
            music_fit.earshot_rank("q", ["a.mp3"])
        self.assertEqual(c.exception.code, 2)

    def test_earshot_ada_mengembalikan_z(self):
        out = mock.Mock(stdout='{"results": [{"path": "a.mp3", "z": 1.5}]}')
        with mock.patch.object(earshot_aman, "earshot_ada", return_value=True), \
             mock.patch.object(music_fit.subprocess, "run", return_value=out):
            self.assertEqual(music_fit.earshot_rank("q", ["a.mp3"]), {os.path.abspath("a.mp3"): 1.5})

    def test_deteksi_lewat_import_bukan_path(self):
        # CLI tidak di PATH tetapi modul bisa diimpor oleh interpreter venv: harus terdeteksi
        with mock.patch.object(earshot_aman, "real_exe", return_value=None):
            self.assertFalse(earshot_aman.earshot_ada())


class KumpulanKandidat(unittest.TestCase):
    def test_di_bawah_bawaan_hanya_peringatan(self):
        self.assertEqual(music_fit.pool_peringatan(["/a/1.mp3", "/b/2.mp3"], 5), ["kandidat 2 < 5 (bawaan)"])
        self.assertEqual(music_fit.pool_peringatan([f"/{c}/{i}.mp3" for i in range(3) for c in "ab"], 5), [])
        self.assertEqual(music_fit.pool_peringatan(["/a/1.mp3", "/a/2.mp3"], 2), ["kandidat dari < 2 folder sumber"])

    def test_bawaan_20_dari_dua_sumber(self):
        # standar kerja pemilik: >= 20 kandidat dari >= 2 sumber; di bawahnya peringatan, bukan FAIL
        self.assertEqual(music_fit.pool_peringatan([f"/a/{i}.mp3" for i in range(19)] + ["/b/x.mp3"]), [])
        self.assertEqual(music_fit.pool_peringatan([f"/{c}/{i}.mp3" for i in range(5) for c in "ab"]), ["kandidat 10 < 20 (bawaan)"])


if __name__ == "__main__":
    unittest.main()
