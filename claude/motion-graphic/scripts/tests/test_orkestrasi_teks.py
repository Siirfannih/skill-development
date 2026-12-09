"""Teks orkestrasi tidak boleh saling bentrok: tanpa polling berkala, penilaian frame ≤ ±20 gambar/ronde, satu batas konteks."""
import os, re, unittest

MG = os.path.join(os.path.dirname(__file__), "..", "..")


def baca(p):
    with open(os.path.join(MG, p), encoding="utf-8") as f:
        return f.read()


class OrkestrasiKonsisten(unittest.TestCase):
    def test_pemeriksa_frame_tidak_membuka_semua_tahan(self):
        self.assertNotRegex(baca("templates/roles/pemeriksa-frame.md"), r"Buka semua `tahan")
        self.assertIn("≤ ±20", baca("templates/roles/pemeriksa-frame.md"))

    def test_pemeriksa_audio_tidak_membuka_semua_lembar(self):
        t = baca("templates/roles/pemeriksa-audio.md")
        self.assertNotRegex(t, r"Buka SEMUA")
        self.assertIn("≤ ±20", t)

    # references/orkestrasi.md dan roles.md dihapus oleh rewrite v2 (858bf6bf); penggantinya revisi-orkestrasi.md.
    def test_tanpa_pemantauan_berkala(self):
        self.assertNotRegex(baca("references/revisi-orkestrasi.md"), r"tiap ±10 menit")

    def test_batas_konteks_tidak_kembali_ke_angka_lama(self):
        for p in ("references/revisi-orkestrasi.md", "references/kontrak-wajib.md", "SKILL.md"):
            self.assertNotIn("200 ribu", baca(p), p)


if __name__ == "__main__":
    unittest.main()
