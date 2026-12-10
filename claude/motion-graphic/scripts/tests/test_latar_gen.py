"""Unit test untuk latar_gen.py (generator latar editorial; `audit` = pembungkus adaptor/hyperframes/lint/latar_lint.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

LATAR_DIR = Path(__file__).resolve().parents[2] / "toolkit" / "latar"
sys.path.insert(0, str(LATAR_DIR))
import latar_gen as LG  # noqa: E402


class TestLatarGen(unittest.TestCase):
    def test_semua_preset_lolos_validasi_dan_kontras(self):
        cat = LG.load_catalog()
        self.assertEqual(set(cat["archetypes"]), set(LG.ARCHETYPES))
        self.assertGreaterEqual(len(cat["presets"]), 14)
        for name, item in cat["presets"].items():
            built = LG._build_layers(item["archetype"], item["params"])
            self.assertGreaterEqual(built["ink_contrast_vs_base"], 4.5, f"{name} kontras ink < 4.5")
            self.assertLessEqual(built["grain"], LG.GRAIN_MAX, f"{name} grain berlebih")

    def test_tolak_cahaya_di_tengah_frame(self):
        with self.assertRaises(ValueError):
            LG.gaussian_radial_css(0.50, 0.45, 0.9, "#2563EB", 0.8)

    def test_tolak_gradien_ragu_ragu(self):
        with self.assertRaises(ValueError):
            LG.validate_params(
                "smooth-glow",
                {"base": "#121417", "core": "#1B262C", "core_x": 1.05, "core_y": 0.2, "grain": 0.015},
            )

    def test_tolak_grid_terlalu_tebal(self):
        with self.assertRaises(ValueError):
            LG.validate_params("dot-grid", {"base": "#0D0E12", "dot_opacity": 0.35, "grain": 0.01})

    def test_gaussian_punya_11_stop_dan_audit_tangkap_radial_slop(self):
        css = LG.gaussian_radial_css(1.05, 0.10, 1.0, "#2563EB", 0.8)
        self.assertEqual(css.count("rgba("), len(LG.GAUSS_STOPS))
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.html"
            bad.write_text(
                "<style>.feed{background:radial-gradient(ellipse at 50% 40%, #1B262C 0%, #0E1418 70%);}</style>",
                encoding="utf-8",
            )
            rules = {f["rule"] for f in LG.audit_file(bad)}
            self.assertIn("CENTERED_RADIAL_SPOT", rules)

            kasar = Path(td) / "kasar.html"
            kasar.write_text(
                "<style>.feed{background:radial-gradient(ellipse at 95% 5%, #2563EB 0%, #0E1418 70%);}</style>",
                encoding="utf-8",
            )
            self.assertIn("COARSE_RADIAL_STOPS", {f["rule"] for f in LG.audit_file(kasar)})

            good = Path(td) / "good.html"
            ns = type("A", (), {
                "preset": "blue-sweep", "archetype": None, "mode": None, "base": None, "accent": None,
                "accent2": None, "corner": "top-right", "corner_explicit": False, "radius": 1.05,
                "intensity": 0.8, "angle": -24.0, "spacing": 28, "grid_opacity": 0.1, "ruled": False,
                "grain": None,
            })()
            good.write_text(LG.format_html(LG.resolve_spec(ns)), encoding="utf-8")
            self.assertEqual(LG.audit_file(good), [])


    def test_semua_preset_bersih_menurut_latar_lint(self):
        """Keluaran generator tidak boleh ditandai lint latar v3 (satu logika: latar_lint.periksa)."""
        cat = LG.load_catalog()
        with tempfile.TemporaryDirectory() as td:
            for name in cat["presets"]:
                ns = type("A", (), {
                    "preset": name, "archetype": None, "mode": None, "base": None, "accent": None,
                    "accent2": None, "corner": "top-right", "corner_explicit": False, "radius": 1.05,
                    "intensity": 0.8, "angle": -24.0, "spacing": 28, "grid_opacity": 0.1, "ruled": False,
                    "grain": None,
                })()
                f = Path(td) / f"{name}.html"
                f.write_text(LG.format_html(LG.resolve_spec(ns)), encoding="utf-8")
                self.assertEqual(LG.audit_file(f), [], f"{name} ditandai latar_lint")

    def test_izin_sadar_tidak_dihitung(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "izin.html"
            f.write_text(
                "<style>/* latar-lint: izinkan spotlight sengaja di adegan panggung */\n"
                ".feed{background:radial-gradient(ellipse at 50% 40%, #1B262C 0%, #0E1418 70%);}</style>",
                encoding="utf-8",
            )
            self.assertEqual(LG.audit_file(f), [])


if __name__ == "__main__":
    unittest.main()
