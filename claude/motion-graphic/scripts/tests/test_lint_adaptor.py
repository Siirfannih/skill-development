#!/usr/bin/env python3
"""Lint adaptor HyperFrames/HTML (paket I2; temuan F001/F002/F007 audit gemini v3): adaptor/hyperframes/lint/.
Lint membaca SUMBER, bukan MP4: hasil render tetap diukur alat QC pasca-render. Kasus negatif diambil dari failure_path
F001 (tween multi-baris, variabel DOM, posisi relatif) dan F002 (radial multi-baris, circle tanpa posisi, grid alfa 0,65).
Mode --runtime (Chrome) diuji bila MG_UJI_PUPPETEER=<node_modules/puppeteer-core> diset.
Jalankan: python3 scripts/tests/test_lint_adaptor.py
"""
import glob, json, os, shutil, subprocess, sys, tempfile, unittest

AKAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINT = os.path.join(AKAR, "adaptor", "hyperframes", "lint")
TEMPLAT = sorted(glob.glob(os.path.join(AKAR, "pabrik", "hyperframes", "*", "index.html")))


def html(js, css=""):
    return f"""<html><head><style>{css}</style></head><body><div id="root"></div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js" integrity="sha384-XmJ9SoHtVOHoQUcKvFAzVXwdkKo1Ie3bhmSoIAkcdsHGaIrVJIkmozyq0FJeb/Ly" crossorigin="anonymous"></script>
<script>
{js}
</script></body></html>"""


class Dasar(unittest.TestCase):
    def jalan(self, alat, isi, *arg, akhiran=".html"):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "index" + akhiran); open(p, "w").write(isi)
            return subprocess.run([sys.executable, os.path.join(LINT, alat), p, *arg], capture_output=True, text=True)


class TweenTabrakan(Dasar):
    def t(self, js, *arg):
        return self.jalan("tween_tabrakan.py", html(js), *arg)

    def test_multi_baris_beririsan(self):
        r = self.t('const tl = gsap.timeline({ paused: true });\ntl.to("#box", {\n  x: 100,\n  duration: 1.0\n}, 0.0);\ntl.to("#box", { x: 300, duration: 1 }, 0.5);')
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("TABRAKAN #box [x] 0.000-1.000", r.stdout)

    def test_variabel_dom_dan_ekspresi_fps(self):
        r = self.t('const FPS = 30;\nconst card = document.getElementById("card");\nconst master = gsap.timeline({ paused: true });\n'
                   'master.fromTo(card, { opacity: 0 }, { opacity: 1, duration: 12 / FPS }, 0.1);\nmaster.to(card, { autoAlpha: 0, duration: 6 / FPS }, 0.3);')
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("var:card [opacity]", r.stdout)

    def test_posisi_relatif_dan_rantai(self):
        r = self.t('const tl = gsap.timeline();\ntl.to("#a", { y: 10, duration: 1 }).to("#a", { y: 0, duration: 0.5 }, "<0.2");')
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("0.200-0.700", r.stdout)

    def test_berurutan_bersih(self):
        r = self.t('const tl = gsap.timeline();\ntl.to("#a", { y: 10, duration: 1 }).to("#a", { y: 0, duration: 0.5 }).to("#a", { x: 5 }, "<");')
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("tween terpecahkan: 3", r.stdout); self.assertIn("BERSIH", r.stdout)

    def test_properti_beda_bersih_dan_set_di_dalam_tween_tabrakan(self):
        self.assertEqual(self.t('const tl = gsap.timeline();\ntl.to("#a", { x: 10, duration: 1 }, 0);\ntl.to("#a", { opacity: 0, duration: 1 }, 0.5);').returncode, 0)
        r = self.t('const tl = gsap.timeline();\ntl.to("#a", { x: 10, duration: 1 }, 0);\ntl.set("#a", { x: 0 }, 0.5);')
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_overwrite_dicatat_bukan_tabrakan(self):
        r = self.t('const tl = gsap.timeline();\ntl.to("#a", { x: 10, duration: 1 }, 0);\ntl.to("#a", { x: 0, duration: 1, overwrite: "auto" }, 0.5);')
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("ditangani overwrite", r.stdout)

    def test_perulangan_per_iterasi(self):
        bersih = self.t('const tl = gsap.timeline();\nels.forEach((el) => { tl.to(el, { y: 0, duration: 0.4 }, 0.2); });')
        self.assertEqual(bersih.returncode, 0, bersih.stdout)  # elemen beda tiap iterasi, waktu sama = bukan tabrakan
        r = self.t('const tl = gsap.timeline();\nels.forEach((el) => { tl.to(el, { y: 0, duration: 0.4 }, 0.2); tl.to(el, { y: 20, duration: 0.4 }, 0.4); });')
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("per iterasi fungsi", r.stdout)

    def test_gsap_ada_tetapi_tak_terpecahkan_bukan_bersih(self):
        r = self.t('const tl = gsap.timeline();\nwords.forEach((w, i) => tl.to(w, { y: 0, duration: 0.3 }, start + i * 0.1));')
        self.assertEqual(r.returncode, 2, r.stdout); self.assertIn("TIDAK TERBACA", r.stdout); self.assertIn("tak terpecahkan baris", r.stdout)

    def test_sebagian_tak_terpecahkan_bukan_bersih(self):
        r = self.t('const tl = gsap.timeline();\ntl.to("#a", { x: 1, duration: 1 }, 0);\nitems.forEach((el, i) => tl.to(el, { y: 0 }, i * 0.2));')
        self.assertEqual(r.returncode, 2, r.stdout); self.assertIn("TIDAK LENGKAP", r.stdout); self.assertIn("tween terpecahkan: 1", r.stdout)

    def test_bantuan_dan_berkas_hilang(self):
        h = subprocess.run([sys.executable, os.path.join(LINT, "tween_tabrakan.py"), "--help"], capture_output=True, text=True)
        self.assertEqual(h.returncode, 0); self.assertIn("LINT ADAPTOR", h.stdout)
        r = subprocess.run([sys.executable, os.path.join(LINT, "tween_tabrakan.py"), "/tidak/ada.html"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_templat_tidak_lulus_palsu(self):
        """F001: dulu 8 dari 12 templat terbaca 0 tween lalu LULUS. Sekarang: tween terbaca > 0, atau TIDAK TERBACA (exit 2)."""
        self.assertEqual(len(TEMPLAT), 12)
        for p in TEMPLAT:
            r = subprocess.run([sys.executable, os.path.join(LINT, "tween_tabrakan.py"), p, "--json"], capture_output=True, text=True)
            d = json.loads(r.stdout)
            if r.returncode == 0:  # BERSIH hanya bila semua panggilan terbaca
                self.assertGreater(len(d["tween"]), 0, p); self.assertEqual(d["tak_terpecahkan"], [], p)
            else:
                self.assertIn(r.returncode, (1, 2), p)

    @unittest.skipUnless(os.environ.get("MG_UJI_PUPPETEER") and shutil.which("node"), "MG_UJI_PUPPETEER tidak diset (mode --runtime butuh Chrome)")
    def test_runtime_templat_semua_terbaca(self):
        env = dict(os.environ, PUPPETEER_MODULE=os.environ["MG_UJI_PUPPETEER"])
        for p in TEMPLAT:
            r = subprocess.run([sys.executable, os.path.join(LINT, "tween_tabrakan.py"), p, "--runtime", "--json"], capture_output=True, text=True, env=env, timeout=240)
            self.assertIn(r.returncode, (0, 1), p + r.stdout[-400:])  # runtime: tidak ada yang tak terpecahkan
            self.assertGreater(len(json.loads(r.stdout)["tween"]), 0, p)

    @unittest.skipUnless(os.environ.get("MG_UJI_PUPPETEER") and shutil.which("node"), "MG_UJI_PUPPETEER tidak diset")
    def test_runtime_menangkap_tabrakan_berbasis_data(self):
        js = ('window.__timelines = {}; const tl = gsap.timeline({ paused: true }); const w = [0.2, 0.5];\n'
              'w.forEach((s) => tl.to("#root", { x: s * 100, duration: 0.6 }, s)); window.__timelines["main"] = tl;')
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "index.html"); open(p, "w").write(html(js))
            env = dict(os.environ, PUPPETEER_MODULE=os.environ["MG_UJI_PUPPETEER"])
            st = subprocess.run([sys.executable, os.path.join(LINT, "tween_tabrakan.py"), p], capture_output=True, text=True)
            rt = subprocess.run([sys.executable, os.path.join(LINT, "tween_tabrakan.py"), p, "--runtime"], capture_output=True, text=True, env=env, timeout=240)
        self.assertEqual(st.returncode, 2, st.stdout)   # sumber: posisi dari data = tidak bisa dinyatakan bersih
        self.assertEqual(rt.returncode, 1, rt.stdout)   # runtime: 0.2-0.8 x 0.5-1.1 pada #root.x
        self.assertIn("TABRAKAN #root [x]", rt.stdout)


class LatarLint(Dasar):
    def l(self, css, *arg, akhiran=".html"):
        return self.jalan("latar_lint.py", f"<style>{css}</style>" if akhiran == ".html" else css, *arg, akhiran=akhiran)

    def test_radial_multi_baris_di_tengah(self):
        r = self.l(".bg { background: radial-gradient(\n  ellipse at 50% 40%,\n  #1B262C 0%, #0E1418 70%\n); }")
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("CENTERED_RADIAL_SPOT", r.stdout); self.assertIn(":1 ", r.stdout)

    def test_circle_tanpa_posisi_dan_oklch(self):
        self.assertEqual(self.l(".a{background:radial-gradient(circle, #374151, #111827)}").returncode, 1)
        r = self.l(".a{background:radial-gradient(35% 60% at 4% 30%, oklch(0.6 0.1 60 / .8), transparent 75%)}")
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("COARSE_RADIAL_STOPS", r.stdout)

    def test_vignette_tengah(self):
        r = self.l(".v{background:radial-gradient(circle at 50% 50%, rgba(0,0,0,0) 40%, rgba(0,0,0,.8) 100%)}")
        self.assertIn("DARK_VIGNETTE_RADIAL", r.stdout); self.assertEqual(r.returncode, 1)

    def test_grid_dan_grain_terlalu_tebal(self):
        r = self.l(".grid{background:repeating-linear-gradient(0deg, rgba(255,255,255,0.65) 0 1px, transparent 1px 40px)}")
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("GRID_OPACITY", r.stdout)
        r = self.l(".grain{position:absolute;inset:0;opacity:.35;background:url(n.svg)}")
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("GRAIN_OPACITY", r.stdout)

    def test_pola_titik_cakram_keras_dan_cahaya_tepi_bersih(self):
        stop = ", ".join(f"rgba(255,200,150,{0.5 * (1 - i / 10):.3f}) {i * 10}%" for i in range(11))
        css = (".d{background:radial-gradient(rgba(255,255,255,0.16) 2px, transparent 3px) 0 0 / 80px 80px}"
               ".s{background:radial-gradient(circle at 70% 30%, #ffc478 0 140px, transparent 141px)}"
               f".g{{background:radial-gradient(60% 45% at 95% 5%, {stop})}}"
               ".grid{background:repeating-linear-gradient(90deg, rgba(255,255,255,0.08) 0 1px, transparent 1px 48px)}"
               ".grain{opacity:0.02}"
               ".ring{-webkit-mask:radial-gradient(closest-side, transparent 70%, #000 74%, #000 90%, transparent 97%)}"
               ".sun{width:220px;height:220px;border-radius:50%;background:radial-gradient(circle,#ffe7b0 0%,#ffb36b 45%,transparent 72%)}")
        r = self.l(css)
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("BERSIH", r.stdout)

    def test_izin_tertulis(self):
        r = self.l("/* latar-lint: izinkan lampu panggung disengaja, ditonton di strip 0:12 */\n.a{background:radial-gradient(circle, #fff, #000)}")
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("DIIZINKAN (lampu panggung disengaja", r.stdout)

    def test_tsx_remotion_juga_dibaca(self):
        r = self.l('export const B = () => <div style={{ background: "radial-gradient(circle, #222, #000)" }} />;', akhiran=".tsx")
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_templat_dan_contoh_kamera_bersih(self):
        r = subprocess.run([sys.executable, os.path.join(LINT, "latar_lint.py"), os.path.join(AKAR, "pabrik", "hyperframes"),
                            os.path.join(AKAR, "adaptor", "hyperframes", "contoh-kamera.html")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)



class FilterFootage(Dasar):
    """Laporan filter CSS pada <video>/pembungkus langsung di g11_lapisan_duplikat.py: dicetak, tidak pernah keluar 1."""
    def g(self, body, css=""):
        return self.jalan("g11_lapisan_duplikat.py", f"<html><head><style>{css}</style></head><body>{body}</body></html>")

    def test_filter_inline_dan_css_dilaporkan_tanpa_exit_1(self):
        r = self.g('<div id="w" style="filter: blur(6px)"><video id="a" src="a.mp4"></video></div>'
                   '<video id="b" class="grade" src="b.mp4"></video>', css=".grade { filter: saturate(1.4) contrast(1.1); }")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("FILTER-FOOTAGE a", r.stdout); self.assertIn("pembungkus <div> #w", r.stdout)
        self.assertIn("FILTER-FOOTAGE b", r.stdout); self.assertIn("saturate(1.4)", r.stdout)
        self.assertIn("laporan filter CSS pada footage (tidak memengaruhi putusan): 2", r.stdout)

    def test_backdrop_filter_pembungkus_dari_aturan_css(self):
        r = self.g('<section class="kaca"><video src="a.mp4"></video></section>', css="section.kaca { backdrop-filter: blur(20px) }")
        self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("backdrop-filter: blur(20px)", r.stdout)

    def test_none_dan_tanpa_filter_bersih(self):
        r = self.g('<div style="filter: none"><video src="a.mp4" style="opacity:.9"></video></div>')
        self.assertEqual(r.returncode, 0, r.stdout); self.assertNotIn("FILTER-FOOTAGE", r.stdout)
        self.assertIn("tidak memengaruhi putusan): 0", r.stdout)

    def test_rig_kamera_dof_paksa_dikecualikan(self):
        r = self.g('<div class="mg-lapis" data-z="0" data-dof="paksa" style="filter: blur(3px)"><video src="a.mp4"></video></div>')
        self.assertEqual(r.returncode, 0, r.stdout); self.assertNotIn("FILTER-FOOTAGE", r.stdout)
        self.assertIn('rig kamera data-dof="paksa"', r.stdout)

    def test_kakek_tidak_dihitung(self):
        r = self.g('<div style="filter: url(#lensa)"><div><video src="a.mp4"></video></div></div>')
        self.assertNotIn("FILTER-FOOTAGE", r.stdout)

    def test_putusan_g11_tetap_dari_duplikat(self):
        r = self.g('<div><video id="a" src="x.mp4" style="inset:0;filter:blur(8px)"></video>'
                   '<video id="b" src="x_fish.mp4" style="inset:0;filter:blur(8px)"></video></div>')
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("DUPLIKAT", r.stdout); self.assertIn("FILTER-FOOTAGE", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
