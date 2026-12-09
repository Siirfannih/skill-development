"""Teks aturan tidak boleh lagi mewajibkan bed ambien atau '5 Pilar' (bed opsional atas permintaan pemilik)."""
import os, re, unittest

MG = os.path.join(os.path.dirname(__file__), "..", "..")
BERKAS = ["cookbook/00-core-invariants.md", "cookbook/05-audio-sfx-pacing/A01-five-pillars-and-natural-level.md",
          "cookbook/INDEX.md", "guide/referensi/jefferson-fisher.md", "references/audio-editor.md", "references/audio-workflow.md", "references/buku-editor.md",
          "guide/sfx/FAMILI.md"]
import glob
BERKAS += sorted(os.path.relpath(f, MG) for f in glob.glob(os.path.join(MG, "references/tema/*.md")))
BERKAS += ["cookbook/CATALOG.md", "cookbook/POLA.md", "guide/sfx/GUIDE.md", "guide/audio/GUIDE.md"]
# references/audio.md, dunia-visual.md, alur-teknis.md dihapus oleh rewrite v2 (858bf6bf); berkas yang tidak ada lagi dilewati.
BERKAS = [b for b in BERKAS if os.path.exists(os.path.join(MG, b))]
DILARANG = [r"5 Pilar", r"lima pilar", r"Five Pillars", r"bed ambien tetap", r"bed \+ room tone", r"bed musik ±20", r"(?<!tanpa )bed ruang", r"Bed ambien tetap ada", r"bed ambient sangat tipis", r"drone/room tone"]


class BedOpsional(unittest.TestCase):
    def test_tidak_ada_teks_wajib_bed(self):
        for b in BERKAS:
            s = open(os.path.join(MG, b), encoding="utf-8").read()
            for pola in DILARANG:
                for m in re.finditer(pola, s, re.I):
                    ctx = s[max(0, m.start() - 80):m.end() + 80]
                    # penyebutan yang menolak (mis. "bukan lima pilar") boleh
                    if re.search(r"tidak|bukan|dulu|lama|tanpa", ctx, re.I):
                        continue
                    self.fail(f"{b}: '{m.group(0)}' ...{ctx}...")

    def test_musik_satu_angka_dan_earshot_wajib(self):
        """Musik 8–10 dB di bawah VO (mix_check −12…−6), bukan −16…−22; music_fit.py wajib earshot (keluar kode 2)."""
        for b in ("guide/sfx/GUIDE.md", "guide/audio/GUIDE.md", "references/audio-editor.md", "references/audio-workflow.md"):
            s = open(os.path.join(MG, b), encoding="utf-8").read()
            self.assertNotRegex(s, r"−16…−22 dB di bawah bicara", b)
            self.assertNotRegex(s, r"tanpa itu: `music_fit\.py`", b)
        s = open(os.path.join(MG, "references/audio-editor.md"), encoding="utf-8").read()
        self.assertNotRegex(s, r"whoosh/swoosh ≤", "audio-editor.md: angka puncak SFX harus whoosh/swoosh/whip")


if __name__ == "__main__":
    unittest.main()
