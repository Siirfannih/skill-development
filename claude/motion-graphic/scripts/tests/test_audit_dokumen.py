#!/usr/bin/env python3
"""Regresi struktur dokumen v2: rujukan menunjuk file yang ada, PETA.md memuat rute 6 langkah editor + taste, kontrak wajib dan
cookbook/README.md valid, lima invarian ada di byte 0 AGENTS.md, LANTAI.md dan MOTION-CORE.md sudah di archive/riwayat/,
arsip v1 ada di archive/v1-legacy/, dan tidak ada template gaya tetap (formats/).
Bunyi kalimat aturan tidak dikunci di sini."""
import importlib.util, os, re, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]; MG = ROOT / "claude/motion-graphic"
RUJUK = re.compile(r"`([\w./<>-]+\.md)`\s*§\s?(\d+(?:\.\d+)*[A-Za-z]?)")
PINTU = [ROOT / "AGENTS.md", MG / "SKILL.md"]
ARSIP = ROOT / "archive/riwayat"


def baca(p): return Path(p).read_text(encoding="utf-8")


def cari(asal, rel):
    for dasar in (asal.parent, MG, MG / "references", ROOT / "claude", ROOT):
        p = (dasar / rel)
        if p.is_file():
            return p
    return None


def ada_bagian(teks, nomor):
    n = re.escape(nomor)
    return bool(re.search(rf"^#{{1,6}}\s+(?:§\s?)?{n}(?:[.\s:)]|$)", teks, flags=re.M | re.I))


class RujukanBagian(unittest.TestCase):
    def test_rujukan_bernomor_menunjuk_heading_yang_ada(self):
        rusak = []
        for f in PINTU:
            for rel, nomor in RUJUK.findall(baca(f)):
                if "<" in rel:
                    continue
                t = cari(f, rel)
                if t is None:
                    rusak.append(f"{f.relative_to(ROOT)}: file {rel} tidak ada")
                elif not ada_bagian(baca(t), nomor):
                    rusak.append(f"{f.relative_to(ROOT)}: {rel} §{nomor} tidak punya heading")
        self.assertEqual(rusak, [])

    def test_tidak_ada_rujukan_ke_refs_arsip_di_pintu(self):
        for f in PINTU:
            teks = baca(f)
            for lama in ("director-pass", "irfan-creative-workflow", "references/build.md", "references/dunia-visual.md", "references/revisi.md", "references/storyboard.md"):
                self.assertNotIn(lama, teks, f"{f.name}: {lama}")

    def test_path_di_pintu_produksi_ada(self):
        hilang = []
        for f in (MG / "references/kontrak-wajib.md", MG / "references/build-engines.md"):
            teks = baca(f)
            for rel in re.findall(r"`((?:scripts|cookbook|references|guide|templates)/[\w./-]+\.(?:py|sh|md|ts))`", teks):
                if not any((d / rel).exists() for d in (f.parent, MG)):
                    hilang.append(f"{f.name}: {rel}")
        self.assertEqual(hilang, [])


class Peta(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("peta", ROOT / "tools/peta.py"); self.peta = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.peta)

    def test_rute_memuat_taste_dan_lima_fase(self):
        for teks in (baca(ROOT / "PETA.md"), self.peta.build()):
            for k in ("Fase 1 · Rough cut", "Fase 2 · Fast edit", "Fase 3 · Full edit", "Fase 4 · Evaluasi", "Fase 5 · Review pemilik", "taste-workflow.md", "roughcut.md", "pustaka/INDEX.json", "alat/ekspor/README.md"):
                self.assertIn(k, teks)

    def test_regenerasi_menolak_rute_tanpa_guard(self):
        self.assertEqual(self.peta.jaga_rute(), [])
        rusak = self.peta.RUTE.replace("visual-motion.md", "HILANG.md")
        self.assertTrue(self.peta.jaga_rute(rusak))
        self.peta.RUTE = rusak
        with self.assertRaises(SystemExit):
            self.peta.build()

    def test_peta_memuat_rute_produksi(self):
        t = baca(ROOT / "PETA.md")
        b = next(x for x in t.splitlines() if x.startswith("| Sesi produksi video"))
        self.assertIn("motion-graphic/SKILL.md", b); self.assertIn("kontrak-wajib.md", b)
        self.assertNotIn("formats/", t); self.assertNotIn("Format Bible", t)


INVARIAN = ("Gaya = data, bukan aturan", "Referensi dan arahan user = masukan nomor satu", "Storyboard disetujui pemilik sebelum build atau render",
            "Perbaikan per adegan", "Model = co-editor, pemilik = sutradara, skrip = mata")


def blok_invarian(teks):
    """Baris blockquote berurutan di awal file."""
    baris = []
    for b in teks.splitlines():
        if not b.startswith(">"):
            break
        baris.append(b)
    return "\n".join(baris)


class Invarian(unittest.TestCase):
    def test_lima_invarian_di_byte_0(self):
        for f in (ROOT / "AGENTS.md",):
            t = baca(f); self.assertTrue(t.startswith("> **Invarian kerja**"), f.name)
            blok = blok_invarian(t)
            self.assertEqual(re.findall(r"^> (\d)\. \*\*", blok, flags=re.M), list("12345"), f.name)
            for i, x in enumerate(INVARIAN, 1):
                self.assertIn(f"> {i}. **{x}", blok, f.name)

    def test_blok_sama_dan_ringkas(self):
        a = blok_invarian(baca(ROOT / "AGENTS.md"))
        self.assertLess(len(a.encode("utf-8")), 1050)  # < 350 token: ±3 byte per token untuk teks Indonesia ber-markdown

    def test_tidak_ada_template_gaya_tetap(self):
        self.assertFalse((MG / "formats").exists())
        for f in (ROOT / "AGENTS.md", ROOT / "PETA.md", MG / "SKILL.md", MG / "references/build-engines.md", ROOT / "tools/peta.py"):
            t = baca(f)
            for x in ("formats/", "Format Bible", "story-doc-16x9", "journey-talkinghead", "/FORMAT`", "format terkunci", "Format Terkunci"):
                self.assertNotIn(x, t, f"{f.name}: {x}")


class PintuProduksi(unittest.TestCase):
    def test_lantai_dan_motion_core_sudah_diarsipkan(self):
        for n in ("LANTAI.md", "MOTION-CORE.md"):
            self.assertFalse((MG / n).exists(), n)
            self.assertTrue((ARSIP / n).is_file(), n)

    def test_kontrak_wajib_memuat_gerbang_dan_larangan(self):
        t = baca(MG / "references/kontrak-wajib.md")
        for x in ("scripts/gerbang/g01_g10_audio.py", "baseline_lock.py", "Audit Kode Pra-Render", "serah_gate.py"):
            self.assertIn(x, t)
        self.assertNotIn("mix_check.py", t)  # deprecated (audio-editor.md §5); temuan B2 F002 putaran 2

    def test_cookbook_readme_memuat_alur_dua_langkah(self):
        t = baca(MG / "cookbook/README.md")
        alur = t[t.index("## 2."):t.index("## 3.")]
        urut = ["Tanya sebelum meracik", "Langkah 1", "pilih_kartu.py --cari", "2–4 kartu",
                "| Beat | Fungsi cerita | Pola (ID.Tn) |", "Langkah 2"]
        pos = [alur.find(x) for x in urut]
        self.assertNotIn(-1, pos, [x for x, p in zip(urut, pos) if p < 0]); self.assertEqual(pos, sorted(pos))
        for x in ("--pack 01..06", "--bergerak"):
            self.assertIn(x, alur)

    def test_skill_md_adalah_pintu_v2_dan_merutekan_alur(self):
        skill = baca(MG / "SKILL.md")
        for x in ("taste-workflow.md", "audio-workflow.md", "visual-motion.md", "build-engines.md", "revisi-orkestrasi.md",
                  "kontrak-wajib.md", "bedah-referensi.md", "teks.md", "peta-beat.md", "delivery-gate.md", "buku-editor.md",
                  "taste/<slug>/index.html", "serah_gate.py", "spec/ref-spec"):
            self.assertIn(x, skill)

    def test_arsip_lantai_dan_motion_core_ditandai(self):
        self.assertIn("pintu aktif: SKILL.md", baca(ARSIP / "MOTION-CORE.md")[:1500])

    def test_pintu_atas_menunjuk_skill_md_dan_taste(self):
        a = baca(ROOT / "AGENTS.md")[:3000]
        self.assertIn("claude/motion-graphic/SKILL.md", a); self.assertIn("taste/<proyek>/index.html", a)

    def test_taste_dan_flashgrid_ada(self):
        self.assertTrue((ROOT / "tools/taste/measure.mjs").is_file())
        self.assertTrue((ROOT / "taste/siirfannih-editorial/index.html").is_file())
        self.assertTrue((MG / "scripts/remotion/FlashGrid.tsx").is_file())


class CookbookDomainPacks(unittest.TestCase):
    def test_batas_token_router_dan_invarian(self):
        idx = baca(MG / "cookbook/INDEX.md")
        core = baca(MG / "cookbook/00-core-invariants.md")
        self.assertLess(len(idx) // 4, 600)
        self.assertLess(len(core) // 4, 1000)

    def test_cookbook_cek_ketat_lulus(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/cookbook.py"), "cek", "--ketat"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("0 GAGAL", r.stdout)

    def test_vault_utuh_dan_semua_id_lama_terpetakan(self):
        vault = sorted((MG / "cookbook/_vault").glob("*/*.md"))
        self.assertEqual(len(vault), 97)
        spec = importlib.util.spec_from_file_location("cookbook", ROOT / "tools/cookbook.py")
        cb = importlib.util.module_from_spec(spec); spec.loader.exec_module(cb)
        missing = [p.name for p in vault if cb.resolve(p.stem.split("-")[0]) is None]
        self.assertEqual(missing, [])

    def test_tidak_ada_path_cookbook_lama_di_file_aktif(self):
        lama = ("01-camera-and-transitions/", "02-typography-and-captions/", "03-visual-formats/",
                "04-pacing-and-structure/", "05-audio-and-sfx/", "06-script-and-story/", "cookbook/teknik/")
        aktif = [ROOT / "AGENTS.md", ROOT / "PETA.md", ROOT / "tools/peta.py",
                 MG / "SKILL.md", MG / "references/build-engines.md", MG / "references/kontrak-wajib.md",
                 MG / "cookbook/README.md", MG / "scripts/remotion/Kursor.tsx", MG / "scripts/remotion/Penghitung.tsx"]
        temuan = [(f.relative_to(ROOT), p) for f in aktif for p in lama if p in baca(f)]
        self.assertEqual(temuan, [])


class KonsistensiAuditB(unittest.TestCase):
    """Audit B 10 Des (F008, F009): angka kepadatan SFX satu sumber (spec/sfx-kelas.json), doctor.sh memeriksa alat v3
    yang aktif (bukan yang sudah diganti) dan tidak memuat rujukan mati / path sementara."""

    def test_f008_kepadatan_buku_editor_ikut_sfx_kelas(self):
        import json
        k = json.loads(baca(MG / "spec/sfx-kelas.json"))["kepadatan"]
        buku = baca(MG / "references/buku-editor.md")
        self.assertIn(f"maks {k['maks_bunyi_per_100ms']} bunyi per 100 ms", buku)
        self.assertNotIn("jarak antarbunyi ≥ 100 ms", buku)

    def test_f009_doctor_pc_memeriksa_alat_v3_aktif(self):
        d = baca(ROOT / "tools/doctor.sh")
        m = re.search(r"for pair in ([^;]+); do", d)
        self.assertIn("jsonschema:jsonschema", m.group(1).split())
        for pair in ("cv2:opencv-python-headless", "pyloudnorm:pyloudnorm"):  # temuan B2 F005 putaran 2
            self.assertIn(pair, m.group(1).split())
        blok = re.search(r"# Skrip aktif v3.*?for f in (.*?); do", d, flags=re.S)
        self.assertIsNotNone(blok, "daftar skrip --pc tidak ditemukan")
        skrip = re.findall(r"[\w/]+\.py", blok.group(1))
        for f in skrip:
            self.assertTrue((MG / f).is_file(), f"doctor.sh --pc memeriksa skrip yang tidak ada: {f}")
        for wajib in ("scripts/gerbang/g01_g10_audio.py", "scripts/audio/mix_cues.py", "scripts/roughcut/roughcut.py",
                      "pustaka/indeks.py", "alat/ekspor/ke_otio.py"):
            self.assertIn(wajib, skrip)
        for lama in ("mix_check.py", "sfx_density.py"):
            self.assertFalse(any(f.endswith(lama) for f in skrip), f"skrip yang sudah diganti masih diperiksa: {lama}")
        self.assertIn("p.chromium.launch()", d)                       # probe Chromium dipertahankan

    def test_f009_tanpa_rujukan_mati_dan_path_sementara(self):
        self.assertNotIn("orkestrasi.md)", baca(ROOT / "tools/doctor.sh"))
        berkas = [ROOT / "tools/doctor.sh", MG / "alat/ekspor/README.md", MG / "references/roughcut.md"] + \
            sorted((MG / "alat/ekspor").glob("*.py"))
        for f in berkas:
            t = baca(f)
            for pola in ("/tmp/capcut-ref", "final-v3-pc", ".venv-i7"):
                self.assertNotIn(pola, t, f"{f.relative_to(ROOT)} memuat path sementara {pola}")
        rc = baca(MG / "references/roughcut.md")
        for rel in re.findall(r"`((?:[\w-]+/)+[\w-]+\.py)", rc):
            self.assertTrue((MG / rel).is_file() or (MG / "scripts/roughcut" / rel).is_file(),
                            f"references/roughcut.md merujuk path yang tidak ada: {rel}")


if __name__ == "__main__":
    unittest.main()
