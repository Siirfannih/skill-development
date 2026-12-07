"""Gerbang dosa (gate/dosa.py + asset_manifest.py): fixture yang HARUS GAGAL dan yang HARUS LULUS.

Jalankan: python3 -m unittest discover -s claude/motion-graphic/scripts/gate/tests -v
Fixture dibuat di folder sementara (proyek mini: remotion/src/..., tema.ts, asset-manifest.json). Video uji dibuat dengan ffmpeg.
"""
import json, os, shutil, subprocess, sys, tempfile, textwrap, unittest
from pathlib import Path

GATE = Path(__file__).resolve().parents[1]
DOSA = GATE / "dosa.py"
LAPISAN = GATE.parent / "lego" / "lapisan.py"
sys.path.insert(0, str(GATE))
import asset_manifest as AM  # noqa: E402


def jalan(*args, env=None):
    r = subprocess.run([sys.executable, str(DOSA), *map(str, args)], capture_output=True, text=True, env=env)
    try:
        out = json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        out = None
    return r.returncode, out, r.stderr


class Proyek(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp(prefix="dosa-uji-"))
        (self.d / "remotion/src/adegan").mkdir(parents=True)
        self.tulis("remotion/src/tema.ts", "export const MEREK = { merek: '#C2410C', primer: '#C2410C' };\nexport const NETRAL = { tinta: '#1D1E20' };\n")
        self.tulis("BRAND.md", "# merek uji\n")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def tulis(self, rel, isi):
        p = self.d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(isi), encoding="utf-8")
        return p

    def adegan(self, isi, nama="A.tsx"):
        return self.tulis(f"remotion/src/adegan/{nama}", isi)

    def kode(self, out):
        return {t["kode"] for t in (out or {}).get("temuan", [])}


class BersihLulus(Proyek):
    def test_proyek_bersih_lulus(self):
        self.adegan("""
            import React from 'react';
            import { MEREK, NETRAL } from '../tema';
            export const A: React.FC = () => (
              <div style={{ color: NETRAL.tinta, background: MEREK.merek, boxShadow: '0 4px 12px rgba(0,0,0,0.3)' }}>
                Satu pesan untuk penonton
                <svg width={24} height={24} viewBox="0 0 24 24"><path d="M4 12h16M14 6l6 6-6 6" stroke="currentColor" /></svg>
              </div>
            );
        """)
        rc, out, err = jalan("statis", self.d)
        self.assertEqual(rc, 0, err)
        self.assertEqual(out["status"], "OK")

    def test_warna_lewat_token_lulus(self):
        self.adegan("export const A = () => <div style={{ color: MEREK.merek }} />;\n")
        rc, out, err = jalan("warna", self.d)
        self.assertEqual(rc, 0, err)

    def test_aset_di_manifest_lulus(self):
        (self.d / "assets/verified/brands").mkdir(parents=True)
        (self.d / "assets/verified/brands/claude-official.svg").write_text("<svg/>")
        self.tulis("asset-manifest.json", json.dumps({"version": 1, "assets": [{
            "id": "brand/claude-official", "category": "brand", "type": "svg", "path": "assets/verified/brands/claude-official.svg",
            "width": 24, "height": 24, "verified": True, "source": {"origin": "Anthropic brand kit (diunduh manusia)"}}]}))
        self.adegan('export const A = () => <BrandAsset id="brand/claude-official" />;\n')
        rc, out, err = jalan("aset", self.d)
        self.assertEqual(rc, 0, err)
        self.assertEqual(out["status"], "OK")

    def test_izin_dengan_alasan_dicatat(self):
        self.adegan("""
            // dosa-ok: bocor demo terminal sengaja untuk tutorial CLI
            export const A = () => <pre>{"npx remotion render"}</pre>;
        """)
        rc, out, err = jalan("bocor", self.d)
        self.assertEqual(rc, 0, err + json.dumps(out)[:500])
        self.assertEqual(len(out["izin_dipakai"]), 1)

    def test_teks_editorial_bersih(self):
        self.adegan("""
            export const A = () => <div>Claude tidak punya pustaka SFX<span>Komen SOUND EFFECTS, filenya gratis</span></div>;
            export const J = { judul: "Alur dari ide ke video", chip: "Roadmap 6 langkah" };
        """)
        rc, out, err = jalan("bocor", self.d)
        self.assertEqual(rc, 0, err + json.dumps(out)[:500])

    def test_aset_di_staticfile_tidak_dianggap_bocor(self):
        self.adegan("""
            import { staticFile, Img } from 'remotion';
            export const A = () => <Img src={staticFile("ui/foto-meja.png")} />;
        """)
        rc, out, err = jalan("bocor", self.d)
        self.assertEqual(rc, 0, err)


class HarusGagal(Proyek):
    def test_biru_hardcoded(self):
        self.adegan("export const A = () => <div style={{ background: '#2563EB' }} />;\n")
        rc, out, _ = jalan("warna", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BIRU_GENERIK", self.kode(out))

    def test_biru_007aff_dan_tailwind(self):
        self.adegan("export const A = () => <div className='bg-blue-500' style={{ color: '#007AFF' }} />;\n")
        rc, out, _ = jalan("warna", self.d)
        self.assertEqual(rc, 1)
        self.assertEqual([t["kode"] for t in out["temuan"]].count("BIRU_GENERIK"), 2)

    def test_hex_non_biru_di_luar_token(self):
        self.adegan("export const A = () => <div style={{ color: '#D97757' }} />;\n")
        rc, out, _ = jalan("warna", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("WARNA_HARDCODED", self.kode(out))

    def test_biru_di_token_generik(self):
        self.tulis("remotion/src/tema.ts", "export const MEREK = { merek: '#2E5BFF' };\n")
        rc, out, _ = jalan("warna", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BIRU_GENERIK_TOKEN", self.kode(out))

    def test_merek_biru_tanpa_brand_md(self):
        (self.d / "BRAND.md").unlink()
        self.tulis("remotion/src/tema.ts", "export const MEREK = { merek: '#0D83F0' };\n")
        rc, out, _ = jalan("warna", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BIRU_TOKEN_TANPA_BRAND", self.kode(out))

    def test_ref_spec_di_teks(self):
        self.adegan("export const A = () => <div>REF-SPEC.md + tema.ts</div>;\n")
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BOCOR_NAMA_BERKAS", self.kode(out))

    def test_hash_wav(self):
        self.adegan('const BERKAS = ["whoosh-mids-16bb9f7c.wav", "riser-566b642a.wav"];\nexport const A = () => <List item={BERKAS} />;\n')
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertEqual(len([t for t in out["temuan"] if t["kode"] == "BOCOR_NAMA_BERKAS"]), 2)

    def test_hash_tanpa_ekstensi(self):
        self.adegan('export const A = () => <div>{"sfx-d8dd8d3d"}</div>;\n')
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BOCOR_HASH", self.kode(out))

    def test_kode_shot(self):
        self.adegan('const BARIS = [["B05", "0:31", "Roadmap 6 langkah"]];\nexport const A = () => <T b={BARIS} />;\n')
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BOCOR_KODE_SHOT", self.kode(out))

    def test_perintah_terminal(self):
        self.adegan('export const J = { perintah: "./render.sh siirfan-claude-edit-ulang lego lego/lego.json" };\n')
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertTrue(self.kode(out) & {"BOCOR_NAMA_BERKAS", "BOCOR_PERINTAH", "BOCOR_PATH"})

    def test_perintah_npx(self):
        self.adegan('export const A = () => <code>npx remotion render</code>;\n')
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BOCOR_PERINTAH", self.kode(out))

    def test_ukuran_spek_dan_referensi(self):
        self.adegan('export const A = () => <div>Split: wajah 0–760 px, kanvas 760–1920</div>;\nexport const R = { label: "Referensi", isi: "Zeel 05:39 (split)" };\n')
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertTrue({"BOCOR_UKURAN_SPEK", "BOCOR_REFERENSI_WAKTU"} <= self.kode(out))

    def test_bocor_di_json_lapisan(self):
        self.tulis("lego/lapisan.json", json.dumps([{"id": "A1", "comp": "A1", "src": "x.mov", "props": {"teks": "lihat footage/raw_0645.mp4"}, "durasi": 1}]))
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("BOCOR_NAMA_BERKAS", self.kode(out))

    def test_waiver_tanpa_alasan_gagal(self):
        self.adegan('// dosa-ok: bocor\nexport const A = () => <div>REF-SPEC.md</div>;\n')
        rc, out, _ = jalan("bocor", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("IZIN_TANPA_ALASAN", self.kode(out))

    def test_svg_bintang_claude_inline(self):
        self.adegan("""
            const SparkSvg = ({ s }) => (
              <svg width={s} height={s} viewBox="0 0 24 24">
                <path d="M12 2L14.2 8.2L20.5 6.5L15.8 11.4L22 14L15.5 15.2L18.2 21.2L12.5 17L9.5 22.5L9.8 15.8L3.2 17.5L8.2 12.6L2 10L8.5 8.8L5.8 2.8L11.5 7L12 2Z" fill={MEREK.merek} />
              </svg>
            );
            export const Chat = () => <SparkSvg s={20} />;
        """, "Chat.tsx")
        # konteks merek datang dari nama berkas
        self.tulis("remotion/src/adegan/ClaudeLogo.tsx", """
            export const L = () => (<svg viewBox="0 0 24 24"><path d="M12 2L14 8L20 6L16 11Z" /></svg>);
        """)
        rc, out, _ = jalan("svg", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("SVG_MEREK_TIRUAN", self.kode(out))
        self.assertEqual(len([t for t in out["temuan"] if t["kode"] == "SVG_MEREK_TIRUAN"]), 1)  # hanya ClaudeLogo (konteks nama berkas)

    def test_svg_merek_dari_token_warna(self):
        self.adegan("""
            const Spark = ({ s }) => (
              <svg width={s} viewBox="0 0 24 24">
                <path d="M12 2L14.2 8.2L20.5 6.5Z" fill={TOKENS.colors.claudeOrange} />
              </svg>
            );
        """, "ChatGelap.tsx")
        rc, out, _ = jalan("svg", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("SVG_MEREK_TIRUAN", self.kode(out))

    def test_rekonstruksi_panel_premiere(self):
        isi = "// Panel Premiere digambar (bukan tangkapan layar)\n" + "\n".join(f"const baris{i} = <div style={{{{ height: {i} }}}} />;" for i in range(40))
        self.adegan(isi + "\nexport const PanelHidup = () => <div>{baris1}</div>;\n", "PanelHidup.tsx")
        rc, out, _ = jalan("svg", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("REKONSTRUKSI_UI_MEREK", self.kode(out))

    def test_rekonstruksi_lulus_bila_pakai_mediaslot(self):
        isi = "\n".join(f"const baris{i} = <div style={{{{ height: {i} }}}} />;" for i in range(40))
        self.adegan(isi + '\nexport const DockMac = () => <MediaSlot id="capture/macos-dock" />;\n', "DockMac.tsx")
        rc, out, err = jalan("svg", self.d)
        self.assertEqual(rc, 0, err)

    # ---- aset
    def test_aset_hilang_missing_asset_request(self):
        self.adegan('export const A = () => <><BrandAsset id="brand/claude-official" /><MediaSlot id="capture/macos-dock-pr-ae" aspectRatio="16:9" /></>;\n')
        rc, out, err = jalan("aset", self.d)
        self.assertEqual(rc, 3, err)
        self.assertEqual(out["status"], "MISSING_ASSET_REQUEST")
        self.assertIs(out["blocking"], True)
        ids = {a["id"]: a for a in out["required_assets"]}
        self.assertEqual(ids["brand/claude-official"]["type"], "svg")
        self.assertEqual(ids["brand/claude-official"]["expected_path"], "assets/verified/brands/claude-official.svg")
        self.assertEqual(ids["capture/macos-dock-pr-ae"]["expected_path"], "assets/verified/captures/macos-dock-pr-ae.mp4")
        self.assertEqual(ids["capture/macos-dock-pr-ae"]["aspect_ratio"], "16:9")
        for a in ids.values():
            self.assertTrue({"id", "type", "expected_path", "source_instruction"} <= set(a))

    def test_aset_string_id(self):
        self.adegan('const LOGO = "brand/chatgpt";\nexport const A = () => <Logo id={LOGO} />;\n')
        rc, out, _ = jalan("aset", self.d)
        self.assertEqual(rc, 3)
        self.assertEqual(out["required_assets"][0]["id"], "brand/chatgpt")

    def test_aset_verified_false(self):
        (self.d / "assets/verified/brands").mkdir(parents=True)
        (self.d / "assets/verified/brands/x.svg").write_text("<svg/>")
        self.tulis("asset-manifest.json", json.dumps({"version": 1, "assets": [{
            "id": "brand/x", "category": "brand", "type": "svg", "path": "assets/verified/brands/x.svg", "width": 1, "height": 1,
            "verified": False, "source": {"origin": "gambar model"}}]}))
        self.adegan('export const A = () => <BrandAsset id="brand/x" />;\n')
        rc, out, _ = jalan("aset", self.d)
        self.assertEqual(rc, 3)
        self.assertEqual(out["required_assets"][0]["reason"], "verified_false")

    def test_aset_berkas_hilang(self):
        self.tulis("asset-manifest.json", json.dumps({"version": 1, "assets": [{
            "id": "capture/layar", "category": "capture", "type": "video", "path": "assets/verified/captures/layar.mp4", "width": 1920, "height": 1080,
            "verified": True, "source": {"origin": "rekaman layar sendiri"}}]}))
        self.adegan('export const A = () => <MediaSlot id="capture/layar" />;\n')
        rc, out, _ = jalan("aset", self.d)
        self.assertEqual(rc, 3)
        self.assertEqual(out["required_assets"][0]["reason"], "file_missing")
        self.assertEqual(out["required_assets"][0]["aspect_ratio"], "16:9")

    def test_semua_mengeluarkan_missing_asset_bila_ada_aset_dan_dosa(self):
        self.adegan('export const A = () => <><BrandAsset id="brand/x" /><div style={{ color: "#2563EB" }} /></>;\n')
        rc, out, err = jalan("semua", self.d)
        self.assertEqual(rc, 3)
        self.assertEqual(out["status"], "MISSING_ASSET_REQUEST")
        self.assertIn("BIRU_GENERIK", err)

    def test_manifes_tidak_valid_gagal(self):
        self.tulis("asset-manifest.json", json.dumps({"version": 1, "assets": [{"id": "brand/x", "category": "brand"}]}))
        rc, out, _ = jalan("aset", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("MANIFES_TIDAK_VALID", self.kode(out))

    def test_config_kunci_salah_error(self):
        self.tulis("gerbang-dosa.json", json.dumps({"warnaa": {}}))
        rc, _, err = jalan("statis", self.d)
        self.assertEqual(rc, 2)
        self.assertIn("kunci tak dikenal", err)

    def test_config_izin_tanpa_alasan_error(self):
        self.tulis("gerbang-dosa.json", json.dumps({"bocor": {"izin": [{"pola": "x"}]}}))
        rc, _, err = jalan("statis", self.d)
        self.assertEqual(rc, 2)

    def test_izin_config_dengan_alasan(self):
        self.adegan('export const A = () => <div>npx remotion render</div>;\n')
        self.tulis("gerbang-dosa.json", json.dumps({"bocor": {"file_izin": [{"file": "adegan/A.tsx", "alasan": "demo terminal tutorial"}]}}))
        rc, out, err = jalan("bocor", self.d)
        self.assertEqual(rc, 0, err)
        self.assertTrue(out["izin_dipakai"])

    # ---- alat crash = error
    def test_video_rusak_alat_gagal(self):
        v = self.d / "rusak.mp4"
        v.write_bytes(b"bukan video")
        rc, out, err = jalan("video-statis", v)
        self.assertEqual(rc, 2, err)
        self.assertEqual(out["status"], "TOOL_ERROR")
        self.assertEqual(out["alat_gagal"][0]["kode"], "ALAT_GAGAL")

    def test_tanpa_ffmpeg_alat_gagal(self):
        v = self.d / "x.mp4"
        v.write_bytes(b"x")
        env = {**os.environ, "PATH": os.path.dirname(sys.executable)}
        rc, out, err = jalan("video-statis", v, env=env)
        self.assertEqual(rc, 2, err)
        self.assertIn("ffmpeg", out["alat_gagal"][0]["pesan"])

    def test_tanpa_tesseract_alat_gagal(self):
        v = self.d / "x.mp4"
        v.write_bytes(b"x")
        env = {**os.environ, "PATH": os.path.dirname(sys.executable) + os.pathsep + os.path.dirname(shutil.which("ffmpeg") or "/usr/bin")}
        # buat PATH tanpa tesseract: hanya folder python dan folder ffmpeg bila bukan folder tesseract
        if shutil.which("tesseract") and os.path.dirname(shutil.which("tesseract")) == os.path.dirname(shutil.which("ffmpeg") or ""):
            self.skipTest("tesseract satu folder dengan ffmpeg")
        rc, out, err = jalan("video-ocr", v, env=env)
        self.assertEqual(rc, 2, err)
        self.assertIn("tesseract", out["alat_gagal"][0]["pesan"])

    def test_lapisan_py_berhenti_sebelum_render(self):
        self.adegan("export const A = () => <div>REF-SPEC.md</div>;\n")
        self.tulis("lapisan.json", "[]")
        r = subprocess.run([sys.executable, str(LAPISAN), str(self.d), str(self.d / "lapisan.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn("BOCOR_NAMA_BERKAS", r.stderr)
        self.assertIn("tidak ada lapisan yang dirender", r.stderr)

    def test_lapisan_py_proyek_bersih_lanjut_ke_bundle(self):
        self.adegan("export const A = () => <div>Pesan bersih</div>;\n")
        self.tulis("lapisan.json", "[]")
        r = subprocess.run([sys.executable, str(LAPISAN), str(self.d), str(self.d / "lapisan.json")], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("bundle belum ada", r.stderr + r.stdout)  # lolos gerbang, berhenti di syarat lama

    def test_lapisan_py_gerbang_saja_dan_lewati_tercatat(self):
        self.adegan("export const A = () => <div>REF-SPEC.md</div>;\n")
        self.tulis("lapisan.json", "[]")
        env = {**os.environ, "GERBANG_DOSA_LEWATI": "uji internal"}
        r = subprocess.run([sys.executable, str(LAPISAN), str(self.d), str(self.d / "lapisan.json"), "--gerbang-saja"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DILEWATI", r.stderr)


@unittest.skipIf(shutil.which("ffmpeg") is None, "ffmpeg tidak ada")
class VideoStatis(Proyek):
    def video(self, nama, filtergraf, dur):
        p = self.d / nama
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", filtergraf, "-t", str(dur), "-pix_fmt", "yuv420p", str(p)], check=True)
        return p

    def gabung(self, nama, *bagian):
        lst = self.d / (nama + ".txt")
        lst.write_text("".join(f"file '{b}'\n" for b in bagian))
        p = self.d / nama
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(p)], check=True)
        return p

    def test_diam_lama_gagal_dan_rentang_benar(self):
        gerak = self.video("gerak.mp4", "testsrc2=size=640x360:rate=30", 4)
        diam = self.video("diam.mp4", "color=c=0x303030:size=640x360:rate=30", 6)
        v = self.gabung("campur.mp4", gerak, diam, gerak)
        rc, out, err = jalan("video-statis", v)
        self.assertEqual(rc, 1, err)
        t = [x for x in out["temuan"] if x["kode"] == "STATIC_HOLD"]
        self.assertEqual(len(t), 1)
        self.assertAlmostEqual(t[0]["mulai_dtk"], 4.0, delta=0.6)
        self.assertAlmostEqual(t[0]["lama_dtk"], 6.0, delta=1.0)

    def test_gerak_terus_lulus(self):
        v = self.video("gerak.mp4", "testsrc2=size=640x360:rate=30", 8)
        rc, out, err = jalan("video-statis", v)
        self.assertEqual(rc, 0, err)

    def test_ambang_proyek_bisa_diatur(self):
        gerak = self.video("gerak.mp4", "testsrc2=size=640x360:rate=30", 3)
        diam = self.video("diam.mp4", "color=c=0x303030:size=640x360:rate=30", 5)
        v = self.gabung("campur.mp4", gerak, diam)
        self.tulis("gerbang-dosa.json", json.dumps({"statis": {"maks_dtk": 8.0}}))
        rc, out, err = jalan("video-statis", v, "--proyek", self.d)
        self.assertEqual(rc, 0, err)
        self.tulis("gerbang-dosa.json", json.dumps({"statis": {"maks_dtk": 2.0}}))
        rc, out, err = jalan("video-statis", v, "--proyek", self.d)
        self.assertEqual(rc, 1, err)

    def test_izin_rentang_dengan_alasan(self):
        gerak = self.video("gerak.mp4", "testsrc2=size=640x360:rate=30", 3)
        diam = self.video("diam.mp4", "color=c=0x303030:size=640x360:rate=30", 6)
        v = self.gabung("campur.mp4", gerak, diam)
        self.tulis("gerbang-dosa.json", json.dumps({"statis": {"izin": [{"mulai": 3, "selesai": 9, "alasan": "kartu penutup sengaja diam"}]}}))
        rc, out, err = jalan("video-statis", v, "--proyek", self.d)
        self.assertEqual(rc, 0, err)
        self.assertTrue(out["izin_dipakai"])


@unittest.skipIf(shutil.which("ffmpeg") is None or shutil.which("tesseract") is None, "ffmpeg/tesseract tidak ada")
class VideoOcr(Proyek):
    def video_teks(self, teks, nama="t.mp4"):
        p = self.d / nama
        font = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.exists(f)), None)
        if not font:
            self.skipTest("font tidak ada")
        vf = f"drawtext=fontfile={font}:text='{teks}':fontcolor=black:fontsize=64:x=40:y=140"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=white:size=1280x400:rate=10", "-vf", vf, "-t", "3", "-pix_fmt", "yuv420p", str(p)], check=True)
        return p

    def test_ocr_menangkap_nama_berkas(self):
        v = self.video_teks("Lihat REF-SPEC.md sekarang")
        rc, out, err = jalan("video-ocr", v, "--tmp", self.d)
        self.assertEqual(rc, 1, err)
        self.assertIn("BOCOR_NAMA_BERKAS", self.kode(out))

    def test_ocr_teks_bersih_lulus(self):
        v = self.video_teks("Satu pesan untuk penonton")
        rc, out, err = jalan("video-ocr", v, "--tmp", self.d)
        self.assertEqual(rc, 0, err + json.dumps(out)[:400])


class Transisi(Proyek):
    def lego(self, lapisan, durasi, kamera_beda=True):
        self.tulis("lego/lego.json", json.dumps({"fps": 30, "w": 1920, "h": 1080, "dasar": [
            {"src": "x.mp4", "in": 0, "dur": 10, "kamera": {"zoom": [1.6, 1.64], "pusat": [1.0, 0.44]}},
            {"src": "x.mp4", "in": 10, "dur": 10, "kamera": {"zoom": [1.08, 1.12] if kamera_beda else [1.62, 1.64], "pusat": [0.5, 0.42] if kamera_beda else [1.0, 0.44]}}],
            "lapisan": lapisan}))
        self.tulis("lego/lapisan.json", json.dumps([{"id": i["id"], "comp": i["id"], "props": {}, "durasi": durasi[i["id"]]} for i in lapisan]))

    def test_panel_lewat_batas_klip_dengan_kamera_beda(self):
        self.lego([{"id": "P1", "src": "p.mov", "t": 0.0, "x": 760, "y": 0}], {"P1": 10.5})
        rc, out, _ = jalan("transisi", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("WIPE_LEWAT_BATAS_KLIP", self.kode(out))

    def test_panel_selesai_sebelum_batas_lulus(self):
        self.lego([{"id": "P1", "src": "p.mov", "t": 0.0, "x": 760, "y": 0}], {"P1": 9.9})
        rc, out, err = jalan("transisi", self.d)
        self.assertEqual(rc, 0, err)

    def test_panel_lewat_tapi_kamera_sama_lulus(self):
        self.lego([{"id": "P1", "src": "p.mov", "t": 0.0, "x": 760, "y": 0}], {"P1": 10.5}, kamera_beda=False)
        rc, out, err = jalan("transisi", self.d)
        self.assertEqual(rc, 0, err)

    def test_dua_blok_keluar_masuk_area_sama(self):
        self.lego([{"id": "LT1", "src": "a.mov", "t": 1.0, "x": 0, "y": 860}, {"id": "LT2", "src": "b.mov", "t": 4.6, "x": 0, "y": 860}], {"LT1": 4.0, "LT2": 3.0})
        rc, out, _ = jalan("transisi", self.d)
        self.assertEqual(rc, 1)
        self.assertIn("TUMPANG_STATE_LAPISAN", self.kode(out))

    def test_blok_berurutan_rapi_lulus(self):
        self.lego([{"id": "LT1", "src": "a.mov", "t": 1.0, "x": 0, "y": 860}, {"id": "LT2", "src": "b.mov", "t": 5.2, "x": 0, "y": 860}], {"LT1": 4.0, "LT2": 3.0})
        rc, out, err = jalan("transisi", self.d)
        self.assertEqual(rc, 0, err)


class Skema(unittest.TestCase):
    CONTOH = {"version": 1, "assets": [{
        "id": "brand/claude-official", "category": "brand", "type": "svg", "path": "assets/verified/brands/claude-official.svg",
        "width": 24, "height": 24, "focalPoint": {"x": 0.5, "y": 0.5}, "verified": True,
        "source": {"origin": "Simple Icons", "license": "CC0", "url": "https://simpleicons.org"}}]}

    def test_contoh_kosong_valid(self):
        data = json.loads((GATE / "asset-manifest.contoh.json").read_text())
        self.assertEqual(AM.validasi_skema(data), [])

    def test_contoh_valid_skema_manual_dan_jsonschema(self):
        self.assertEqual(AM.validasi_skema(self.CONTOH), [])
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema tidak ada")
        sk = json.loads((GATE / "asset-manifest.schema.json").read_text())
        jsonschema.validate(self.CONTOH, sk)
        jelek = json.loads(json.dumps(self.CONTOH)); jelek["assets"][0]["path"] = "public/x.svg"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(jelek, sk)
        self.assertTrue(AM.validasi_skema(jelek))

    def test_path_di_luar_vault_ditolak(self):
        jelek = json.loads(json.dumps(self.CONTOH)); jelek["assets"][0]["path"] = "public/x.svg"
        self.assertTrue(any("vault" in m for m in AM.validasi_skema(jelek)))


if __name__ == "__main__":
    unittest.main()
