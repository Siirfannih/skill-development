#!/usr/bin/env python3
"""Tes paket I2 (indera v3): rig kamera 3D, alat ukur (frame_statis, G11, G12, keterbacaan_hp), dan serah_gate.

Tanpa data proyek: tes spec/skema, matematika kamera (node), G11 sintetis, serah_gate sintetis, dan (bila ffmpeg +
numpy + cv2 ada) frame_statis/keterbacaan pada video sintetis.
Data nyata lewat variabel lingkungan (dilewati dengan alasan jelas bila tidak ada):
  MG_UJI_R13        MP4 render R13 (tuntunly_3bulan_r13.mp4)       -> frame_statis, keterbacaan_hp, G12 HARUS di luar target
  MG_UJI_R12_HTML   index.html R12 (berisi #a-fish)                -> G11 HARUS di luar target
  MG_UJI_R13_HTML   index.html R13 (a-fish dihapus)                -> G11 dalam target
  MG_UJI_FA_R13     folder qa/fa_r13/audit (VERDICT frame_audit)   -> angka pendukung G12
  MG_UJI_KAMERA_MP4 MP4 render contoh-kamera.html (HyperFrames)    -> frame tidak statis, lapis bergerak berbeda
Jalankan: python3 scripts/tests/test_indera_v3.py   (unittest; tidak butuh pytest)
"""
import json, os, re, shutil, subprocess, sys, tempfile, time, unittest

AKAR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = os.path.join(AKAR, "scripts", "gerbang")
PY = sys.executable
FIX = os.path.join(AKAR, "scripts", "tests", "fixtures")
# G11 = lint adaptor HyperFrames (membaca sumber HTML, bukan MP4), bukan alat ukur bebas engine (F006 audit agy 10 Des)
G11_LINT = os.path.join(AKAR, "adaptor", "hyperframes", "lint", "g11_lapisan_duplikat.py")


def jalan(*arg, **kw):
    return subprocess.run([PY, *arg], capture_output=True, text=True, **kw)


def ada_modul(*m):
    try:
        for x in m:
            __import__(x)
        return True
    except ImportError:
        return False


ADA_NODE = shutil.which("node") is not None
ADA_MEDIA = shutil.which("ffmpeg") is not None and ada_modul("numpy", "cv2")


def node(js):
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd=AKAR)
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


class SpecKamera(unittest.TestCase):
    def test_skema_preset_dan_bukti(self):
        if not ada_modul("jsonschema"):
            self.skipTest("jsonschema tidak terpasang di " + PY)
        import jsonschema
        s = json.load(open(os.path.join(AKAR, "spec/schema/kamera.schema.json")))
        jsonschema.validate(json.load(open(os.path.join(AKAR, "spec/kamera-preset.json"))), s)
        jsonschema.validate(json.load(open(os.path.join(AKAR, "spec/kurva.json"))), {"$defs": s["$defs"], "$ref": "#/$defs/berkasKurva"})
        b = json.load(open(os.path.join(AKAR, "spec/schema/bukti-indera.schema.json")))
        jsonschema.Draft202012Validator.check_schema(b)
        jsonschema.validate(json.load(open(os.path.join(FIX, "keluhan_r13.json"))), {"$defs": b["$defs"], "$ref": "#/$defs/berkasKeluhan"})

    def test_bundel_spec_sinkron(self):
        r = jalan(os.path.join(AKAR, "adaptor/inti/bundel_spec.py"), "--cek")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


@unittest.skipUnless(ADA_NODE, "node tidak ada")
class MatematikaKamera(unittest.TestCase):
    PRE = ("const I=require('./adaptor/inti/kamera_inti.js'),S=require('./adaptor/inti/spec.gen.js');"
           "const J=(a,o)=>I.buatJalur(S.kameraPreset,S.kurva,a,Object.assign({lebar:1920},o||{}));")

    def test_lensa_cocok_after_effects(self):
        # panel AE: 50 mm, film 36 mm horizontal -> Angle of View 39,60 derajat, Zoom 2666,7 px (komposisi 1920)
        d = node(self.PRE + "console.log(JSON.stringify({a:I.aov(50,36),z:I.zoomPx(50,36,1920),z35:I.zoomPx(35,36,1920),"
                 "p:S.kameraPreset.rig.lensa_preset_mm}))")
        self.assertAlmostEqual(d["a"], 39.60, places=2)
        self.assertAlmostEqual(d["z"], 2666.67, places=1)
        self.assertAlmostEqual(d["z35"], 1866.67, places=1)
        self.assertEqual(d["p"], [15, 20, 24, 35, 50, 80, 135])

    def test_poi_tetap_di_tengah_saat_orbit_dan_matriks_css_sama_dengan_proyeksi(self):
        d = node(self.PRE + """
const j=J({lensa:35,rotY:-12,bukaan:45}); j.preset('L01',0.2,{durasi:5.6,param:{sudut:24}}).preset('C02',0.2,{durasi:2,param:{zoom:1.1}});
const css=(c,X)=>{const M=I.matriksDunia(c),p=[X[0],X[1],-X[2],1],o=[0,1,2,3].map(i=>M[i]*p[0]+M[4+i]*p[1]+M[8+i]*p[2]+M[12+i]*p[3]);return [o[0]*c.Z/(c.Z-o[2]),o[1]*c.Z/(c.Z-o[2])];};
let poi=0,mat=0,xs=[];
for(let t=0;t<=6.0001;t+=1/24){const s=j.keadaan(t),c=I.kamera(s,1920,1080,j),q=I.proyeksi(c,c.POI);poi=Math.max(poi,Math.hypot(q.x,q.y));
 for(const X of [[400,-300,2600],[-800,200,-1150],[0,0,0]]){const a=I.proyeksi(c,X),b=css(c,X);mat=Math.max(mat,Math.hypot(a.x-b[0],a.y-b[1]));}}
const c0=I.kamera(j.keadaan(0),1920,1080,j),c6=I.kamera(j.keadaan(6),1920,1080,j);
const geser=z=>I.proyeksi(c6,[0,0,z]).x-I.proyeksi(c0,[0,0,z]).x;
console.log(JSON.stringify({poi,mat,rot:[j.keadaan(0).rotY,j.keadaan(6).rotY],g:[geser(-1150),geser(0),geser(2600)]}));""")
        self.assertLess(d["poi"], 1e-6, "POI harus tepat di tengah frame selama orbit")
        self.assertLess(d["mat"], 1e-6, "matrix3d CSS harus sama dengan proyeksi AE x*zoom/D")
        self.assertEqual([round(x, 3) for x in d["rot"]], [-12, 12])
        g_dekat, g_poi, g_jauh = d["g"]
        self.assertAlmostEqual(g_poi, 0, places=6)
        self.assertLess(g_dekat * g_jauh, 0, "orbit: depan dan latar bergeser berlawanan arah")
        self.assertGreater(abs(g_dekat), abs(g_jauh))

    def test_dof_naik_sesuai_jarak_dari_fokus(self):
        d = node(self.PRE + """
const j=J({lensa:35,bukaan:45}); const s=j.keadaan(0), c=I.kamera(s,1920,1080,j);
const out=[-1150,-450,0,600,1100,2600].map(z=>{const f=I.infoLapis({z,kompensasi:true},c,s,j);return [z,f.D,f.blur_layar];});
console.log(JSON.stringify({out,fokus:s.fokus,maks:S.kameraPreset.rig.dof.blur_maks_px}));""")
        z0 = [r for r in d["out"] if r[0] == 0][0]
        self.assertAlmostEqual(z0[1], d["fokus"], places=3)
        self.assertEqual(z0[2], 0)
        jauh = [r for r in d["out"] if r[0] >= 0]
        dekat = [r for r in d["out"] if r[0] <= 0][::-1]
        for urut in (jauh, dekat):
            b = [r[2] for r in urut]
            self.assertEqual(b, sorted(b), f"blur harus naik menjauhi fokus: {urut}")
        self.assertTrue(all(r[2] <= d["maks"] + 1e-9 for r in d["out"]))

    def test_rack_focus_dan_rack_zoom_terkunci_waktu(self):
        d = node(self.PRE + """
const j=J({bukaan:40}); j.preset('L01',0,{durasi:4,param:{sudut:10}}).preset('L02',1,{durasi:1,param:{fokus:3000}}).preset('L03',2.5,{durasi:1,param:{lensa:85}});
console.log(JSON.stringify({f:[j.keadaan(0.5).fokus,j.keadaan(2).fokus],l:[j.keadaan(2).lensa,j.keadaan(3.5).lensa],
 tengah:j.keadaan(3).lensa,ulang:j.keadaan(3).lensa===j.keadaan(3).lensa}));""")
        self.assertAlmostEqual(d["f"][1], 3000)
        self.assertAlmostEqual(d["l"][0], 50); self.assertAlmostEqual(d["l"][1], 85)
        self.assertTrue(50 < d["tengah"] < 85 and d["ulang"])

    def test_tabrakan_saluran_sama_ditolak_saluran_beda_boleh(self):
        js = self.PRE + "try{J().preset('L01',0,{durasi:4}).preset('L01',2,{durasi:3});console.log('{\"ok\":1}')}catch(e){console.log(JSON.stringify({err:e.message}))}"
        self.assertIn("bertabrakan", node(js).get("err", ""))
        js = self.PRE + "J().preset('L01',0,{durasi:4}).preset('C02',1,{durasi:1.5}).preset('L02',2,{param:{fokus:2000}});console.log('{\"ok\":1}')"
        self.assertEqual(node(js), {"ok": 1})

    def test_reveal_out_vmax_dan_event(self):
        d = node(self.PRE + """
const k=S.kurva.kurva.reveal_out.titik, e=I.bezier(k[0],k[1],k[2],k[3]);
const j=J(); j.preset('C02',0.2,{durasi:1.6}).preset('C09',2.0);
console.log(JSON.stringify({p:I.pVmax(e),ev:j.events(24)}));""")
        self.assertAlmostEqual(d["p"], 9 / 59, delta=0.01)  # V1 C06: puncak kecepatan di frame 9 dari 59
        self.assertEqual([e["kelas"] for e in d["ev"]], ["kamera.push_halus", "kamera.punch"])
        self.assertEqual(d["ev"][1]["frame"], 48)


@unittest.skipUnless(ADA_NODE, "node tidak ada")
class KameraRasioDanAdaptor(unittest.TestCase):
    """F013 audit agy 10 Des: drift kamera_inti.js meng-hardcode 16:9 (H = W*9/16), events_export.js tanpa init
    window.__timelines, dan adaptor/remotion/Kamera.tsx tanpa tes."""
    PRE = MatematikaKamera.PRE

    def drift_maks_px(self, W, H, opsi):
        d = node(self.PRE + f"""
const j=I.buatJalur(S.kameraPreset,S.kurva,{{}},{json.dumps(opsi)}); let my=0,mx=0;
for(let t=0;t<=60;t+=1/24){{const s=j.keadaan(t);my=Math.max(my,Math.abs(s.y*{H}));mx=Math.max(mx,Math.abs(s.x*{W}));}}
console.log(JSON.stringify({{my,mx}}));""")
        return d["mx"], d["my"]

    def test_drift_px_sama_di_9_16_dan_16_9(self):
        # amp 10 px: x <= 10 px, y <= 0,6 * 10 = 6 px (rumus toolkit/gerak/curves.js drift), apa pun rasio comp
        for W, H, opsi in ((1920, 1080, {"lebar": 1920, "drift": {"amp": 10}}),
                           (1080, 1920, {"lebar": 1080, "tinggi": 1920, "drift": {"amp": 10}}),
                           (1080, 1350, {"lebar": 1080, "tinggi": 1350, "drift": {"amp": 10}})):
            mx, my = self.drift_maks_px(W, H, opsi)
            self.assertLessEqual(my, 6 + 1e-6, (W, H, my)); self.assertGreater(my, 5.5, (W, H, my))
            self.assertLessEqual(mx, 10 + 1e-6, (W, H, mx))

    def test_adaptor_meneruskan_tinggi_comp(self):
        kj = open(os.path.join(AKAR, "adaptor/hyperframes/kamera.js"), encoding="utf-8").read()
        kt = open(os.path.join(AKAR, "adaptor/remotion/Kamera.tsx"), encoding="utf-8").read()
        self.assertRegex(kj, r"buatJalur\([^)]*tinggi:\s*this\.H")
        self.assertRegex(kt, r"lebar:\s*width,\s*tinggi:\s*height")
        self.assertRegex(kt, r"OpsiJalur = \{[^}]*tinggi\?: number")

    def test_events_export_menyiapkan_timelines_sebelum_halaman_dimuat(self):
        js = open(os.path.join(AKAR, "adaptor/hyperframes/events_export.js"), encoding="utf-8").read()
        i = js.find("evaluateOnNewDocument"); g = js.find("await pg.goto(")
        self.assertTrue(0 < i < g, "evaluateOnNewDocument(__timelines) harus sebelum pg.goto")
        self.assertIn("window.__timelines = window.__timelines || {}", js[i:g])

    @unittest.skipUnless(os.environ.get("MG_UJI_PUPPETEER"), "MG_UJI_PUPPETEER tidak diset (butuh Chrome)")
    def test_events_export_cli_pada_templat_tanpa_runtime(self):
        # templat HyperFrames menulis window.__timelines["main"] = tl tanpa membuat objeknya (runtime yang menyediakan)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "index.html")
            open(p, "w").write('<html><body><div id="root"></div><script>'
                               'window.__timelines["main"] = { getChildren: function () { return []; } };</script></body></html>')
            r = subprocess.run(["node", os.path.join(AKAR, "adaptor/hyperframes/events_export.js"), p, "--fps", "24",
                                "--out", os.path.join(d, "ev.json")], capture_output=True, text=True, timeout=120,
                               env=dict(os.environ, PUPPETEER_MODULE=os.environ["MG_UJI_PUPPETEER"]))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(json.load(open(os.path.join(d, "ev.json")))["events"], [])

    @unittest.skipUnless(os.environ.get("MG_UJI_REMOTION_NM"), "MG_UJI_REMOTION_NM=<proyek remotion>/node_modules tidak diset")
    def test_kamera_tsx_typecheck_dan_paritas_dengan_inti(self):
        nm = os.environ["MG_UJI_REMOTION_NM"]
        kt = os.path.join(AKAR, "adaptor/remotion/Kamera.tsx")
        with tempfile.TemporaryDirectory() as d:
            ts = {"compilerOptions": {"target": "ES2020", "module": "ES2020", "moduleResolution": "node", "jsx": "react-jsx",
                                      "strict": True, "noEmit": True, "skipLibCheck": True, "esModuleInterop": True,
                                      "resolveJsonModule": True, "lib": ["ES2020", "DOM"], "types": ["node"],
                                      "typeRoots": [os.path.join(nm, "@types")], "baseUrl": nm, "paths": {"*": [nm + "/*", nm + "/@types/*"]}},
                  "files": [kt]}
            json.dump(ts, open(os.path.join(d, "tsconfig.json"), "w"))
            r = subprocess.run(["node", os.path.join(nm, "typescript/bin/tsc"), "-p", os.path.join(d, "tsconfig.json")],
                               capture_output=True, text=True, timeout=300)
            self.assertEqual(r.returncode, 0, "tsc --noEmit Kamera.tsx:\n" + r.stdout + r.stderr)
            out = os.path.join(d, "kamera.cjs")
            r = subprocess.run([os.path.join(nm, "esbuild/bin/esbuild"), kt, "--bundle", "--format=cjs", "--platform=node",
                                "--external:react", "--external:remotion", "--external:react/jsx-runtime", "--outfile=" + out],
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 0, r.stderr)
            js = (f"const K=require({json.dumps(out)}),I=require('./adaptor/inti/kamera_inti.js'),S=require('./adaptor/inti/spec.gen.js');"
                  "const g=[{kode:'L01',mulai:0.2,durasi:4,param:{sudut:20}},{kode:'C02',mulai:1,durasi:1.5}],o={lebar:1080,tinggi:1920,drift:{amp:10}};"
                  "const a=K.jalurKamera(g,{rotY:-8},o),b=I.buatJalur(S.kameraPreset,S.kurva,{rotY:-8},o);"
                  "b.preset('L01',0.2,{durasi:4,param:{sudut:20}}).preset('C02',1,{durasi:1.5});let m=0;"
                  "for(let t=0;t<=6;t+=1/24){const x=a.keadaan(t),y=b.keadaan(t);for(const k in y)m=Math.max(m,Math.abs(x[k]-y[k]));"
                  "const ca=I.kamera(x,1080,1920,a),cb=I.kamera(y,1080,1920,b);if(I.cssDunia(ca)!==I.cssDunia(cb))m=1e9;}"
                  "console.log(JSON.stringify({m,ev:a.events(24).length===b.events(24).length}));")
            r = subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd=AKAR, env=dict(os.environ, NODE_PATH=nm))
            self.assertEqual(r.returncode, 0, r.stderr)
            hasil = json.loads(r.stdout)
            self.assertLess(hasil["m"], 1e-12, hasil); self.assertTrue(hasil["ev"])


class G11(unittest.TestCase):
    HTML = """<style>#a, #b {{ position:absolute; inset:0 }} .kecil {{ width:400px }}</style>
<video id="a" class="clip" src="assets/aroll_r7.mp4" data-start="0" data-duration="10"></video>
<video id="b" class="clip" src="assets/aroll_fish.mp4" data-start="0" data-duration="10" {izin}></video>
<div class="pip"><video id="c" class="clip kecil" src="assets/aroll_r7.mp4" data-start="2" data-duration="2"></video></div>"""

    def _jalan(self, html):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "index.html"); open(p, "w").write(html)
            return jalan(G11_LINT, p)

    def test_duplikat_turunan_di_luar_target(self):
        r = self._jalan(self.HTML.format(izin=""))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("DUPLIKAT a x b", r.stdout); self.assertIn("UKUR g11_lapisan_duplikat: DI LUAR TARGET", r.stdout)
        self.assertNotIn("DUPLIKAT a x c", r.stdout)  # PiP: induk/geometri beda = catatan, bukan duplikat

    def test_izin_tertulis_dalam_target(self):
        r = self._jalan(self.HTML.format(izin='data-mg-lapis-ganda="transisi lensa 0,3 dtk, ditonton di strip"'))
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_r12_a_fish(self):
        p = os.environ.get("MG_UJI_R12_HTML")
        if not p or not os.path.exists(p):
            self.skipTest("MG_UJI_R12_HTML tidak diset")
        r = jalan(G11_LINT, p)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertRegex(r.stdout, r"DUPLIKAT a-roll x a-fish .*aroll_fish\.mp4")

    def test_r13_tanpa_a_fish(self):
        p = os.environ.get("MG_UJI_R13_HTML")
        if not p or not os.path.exists(p):
            self.skipTest("MG_UJI_R13_HTML tidak diset")
        r = jalan(G11_LINT, p)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_remotion_di_luar_cakupan_tanpa_putusan_palsu(self):
        # F006: dua <Sequence> berurutan (0-60, 120-180) memakai aroll.mp4 yang sama = potong normal, bukan lapisan ganda.
        # Versi lama tidak membaca waktu Sequence dan keluar 1 "DUPLIKAT". Lint ini berlaku untuk HyperFrames saja.
        tsx = """import {Sequence, OffthreadVideo, staticFile} from "remotion";
export const Scene = () => (<>
  <Sequence from={0} durationInFrames={60}>
    <OffthreadVideo src={staticFile("aroll.mp4")} style={{width: "100%", height: "100%"}} />
  </Sequence>
  <Sequence from={120} durationInFrames={60}>
    <OffthreadVideo src={staticFile("aroll.mp4")} style={{width: "100%", height: "100%"}} />
  </Sequence>
</>);
"""
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "Scene.tsx"), "w").write(tsx)
            r = jalan(G11_LINT, d)
            self.assertNotIn("DUPLIKAT", r.stdout)
            self.assertNotIn("DI LUAR TARGET", r.stdout)
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("HyperFrames", r.stdout)

    def test_gerbang_tidak_membaca_sumber_engine(self):
        # R-ENG-02: scripts/gerbang/ = pembaca MP4/WAV/manifest netral. Pengurai HTML/TSX hanya di adaptor/<engine>/lint/.
        for f in sorted(os.listdir(G)):
            if f.endswith(".py"):
                teks = open(os.path.join(G, f), encoding="utf-8").read()
                self.assertNotRegex(teks, r"html\.parser|HTMLParser|\.tsx|OffthreadVideo", f)


def mp4_kecil(mp4, detik=2, ukuran="320x180", audio=True):
    """MP4 kecil sungguhan (serah_gate membaca durasinya untuk memeriksa cakupan lembar_tonton)."""
    suara = ["-f", "lavfi", "-i", f"sine=duration={detik}"] if audio else []
    r = subprocess.run(["ffmpeg", "-nostdin", "-filter_threads", "1", "-v", "error", "-y", "-f", "lavfi",
                        "-i", f"testsrc=size={ukuran}:rate=24:duration={detik}", *suara,
                        "-threads", "1", "-pix_fmt", "yuv420p", mp4], capture_output=True, text=True)
    if r.returncode:
        raise unittest.SkipTest("ffmpeg tidak bisa membuat video sintetis: " + r.stderr[:200])


def bukti_sintetis(d, putusan="TERATASI", audio=True):
    """Proyek sintetis lengkap untuk serah_gate. Mengembalikan (mp4, manifest)."""
    sys.path.insert(0, G)
    from _indera_umum import md5
    mp4 = os.path.join(d, "render", "akhir.mp4"); os.makedirs(os.path.dirname(mp4))
    mp4_kecil(mp4, audio=audio)
    h = md5(mp4); time.sleep(0.01)
    qc = os.path.join(d, "render", "qc"); os.makedirs(qc)
    # tonton penuh (format lembar_tonton.py): seluruh 2 dtk, 4 fps, sel 960 px
    lt = os.path.join(qc, "lembar_tonton"); os.makedirs(lt)
    from _proyek import commit_skill
    from PIL import Image
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-filter_threads", "1", "-threads", "1",
                    "-i", mp4, "-vf", "fps=4,scale=960:540,tile=2x4", "-frames:v", "1", "-threads", "1",
                    os.path.join(lt, "lembar_001.jpg")], check=True)
    json.dump({"alat": "lembar_tonton", "versi": 1, "render": {"md5": h, "durasi": 2.0}, "fps": 4, "lebar_sel": 960,
               "cakupan": {"awal": 0.0, "akhir": 1.75, "frame": 8},
               "lembar": [{"path": "lembar_001.jpg", "t0": 0.0, "t1": 1.75, "sel": 8, "md5": md5(os.path.join(lt, "lembar_001.jpg"))}],
               "crop": []}, open(os.path.join(lt, "lembar_tonton.json"), "w"))
    for n in ("SELURUH.jpg", "akhir.hp.jpg"):
        with Image.open(os.path.join(lt, "lembar_001.jpg")) as img:
            img.thumbnail((300, 400) if "hp" in n else (600, 800))
            img.save(os.path.join(qc, n))
    open(os.path.join(qc, "laporan_audio.md"), "w").write(f"# laporan audio\nrender {h}\nLUFS -14, puncak -1 dBTP\n")
    open(os.path.join(qc, "catatan_tonton.md"), "w").write(
        f"# Catatan tonton editor\nMD5_RENDER: {h}\nPENULIS: sesi-penonton-b\n\nDi 0:00 push-in terasa pas dengan kata kunci, teks terbaca di HP. "
        f"Di 0:01 transisi whip sedikit cepat tapi suara whoosh menutupinya; saya biarkan karena energinya cocok dengan musik. "
        f"Akhir video tenang, logo tahan dua detik.\n")
    open(os.path.join(d, "keluhan.json"), "w").write(json.dumps({"versi": 1, "keluhan": [{"id": "K01", "t": 1.0, "teks": "flash"}]}))
    vd = os.path.join(d, "qc", "keluhan", "K01_0001.00s"); os.makedirs(vd)
    open(os.path.join(vd, "VERDICT.md"), "w").write(f"# VERDICT keluhan K01\nMD5_RENDER: {h}\n\nStrip 24 frame: tidak ada frame putih lagi, potong bersih di f24.\nPUTUSAN: {putusan}\n")
    # strip keluhan + ikatan md5 (format g12_regresi_keluhan.py; temuan A2/B2 F001 putaran 2: serah_gate mewajibkannya)
    sp = os.path.join(vd, "strip.jpg"); shutil.copyfile(os.path.join(qc, "SELURUH.jpg"), sp)
    json.dump({"render_md5": h, "strip_md5": md5(sp), "frame": 24, "t0": 0.0, "t1": 2.0, "fps": 24}, open(os.path.join(vd, "strip.json"), "w"))
    open(os.path.join(qc, "ukur_frame_statis.json"), "w").write(json.dumps({"alat": "frame_statis", "dalam_target": False}))
    man = {"versi": 1, "render": {"path": "../akhir.mp4", "md5": h},
           "skill": {"commit": commit_skill(),
                     "dimuat": ["claude/motion-graphic/SKILL.md", "claude/motion-graphic/references/buku-editor.md",
                                "claude/_bersama/NEGATIF.md"]},
           "pembangun": {"sesi": "sesi-pembangun-a"}, "penonton": {"sesi": "sesi-penonton-b"},
           "tonton": {"lembar_tonton": {"path": "lembar_tonton/lembar_tonton.json"}, "lembar_kontak": [{"path": "SELURUH.jpg", "md5_render": h}], "lembar_hp": {"path": "akhir.hp.jpg", "md5_render": h},
                      "catatan_editor": {"path": "catatan_tonton.md"}},
           "dengar": {"laporan_audio": [{"path": "laporan_audio.md", "md5_render": h}]},
           "keluhan": {"path": "../../keluhan.json"}, "ukur": [{"alat": "frame_statis", "json": "ukur_frame_statis.json"}]}
    mp = os.path.join(qc, "bukti-indera.json"); json.dump(man, open(mp, "w"))
    return mp4, mp


class SerahGate(unittest.TestCase):
    def test_hening_sesuai_brief(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d, audio=False)
            gate = os.path.join(G, "serah_gate.py")
            r = jalan(gate, mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("tanpa trek audio", r.stdout)
            man = json.load(open(mp))
            man["dengar"] = {"laporan_audio": [], "tanpa_trek": "brief meminta video tanpa trek"}
            json.dump(man, open(mp, "w"))
            out = mp + ".result"
            r = jalan(gate, mp4, "--manifest", mp, "--json", out)
            self.assertEqual(r.returncode, 0, r.stdout)
            result = json.load(open(out))
            self.assertEqual(result["review_independen"], "tidak_diverifikasi")
            self.assertEqual(result["persetujuan_pemilik"], "tidak_diverifikasi")

    def test_waktu_dan_gambar(self):
        from PIL import Image
        from pathlib import Path
        from hashlib import md5
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d)
            gate = os.path.join(G, "serah_gate.py")
            qc = Path(mp).parent
            cat = qc/"catatan_tonton.md"
            text = cat.read_text()
            cat.write_text(text.replace("0:01", "98:00"))
            r = jalan(gate, mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("di luar durasi", r.stdout)
            cat.write_text(text)
            (qc/"akhir.hp.jpg").write_bytes(b"fake")
            sheet = qc/"lembar_tonton"/"lembar_001.jpg"
            with Image.open(sheet) as img:
                black = Image.new("RGB", img.size)
            black.save(sheet)
            p = sheet.with_name("lembar_tonton.json")
            j = json.loads(p.read_text())
            j["lembar"][0]["md5"] = md5(sheet.read_bytes()).hexdigest()
            p.write_text(json.dumps(j))
            r = jalan(gate, mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("tonton.lembar_hp", r.stdout)
            self.assertIn("sampel awal lembar tidak cocok", r.stdout)

    def test_bukti_lengkap_diterima_walau_angka_di_luar_target(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d)
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("SERAH: DITERIMA", r.stdout)
            self.assertIn("ukur frame_statis: DI LUAR TARGET", r.stdout)  # dilampirkan, bukan pemblokir

    def test_md5_berbeda_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d)
            time.sleep(0.01); open(mp4, "ab").write(b"render ulang")
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("SERAH: DITOLAK", r.stdout)
            self.assertIn("bukan md5 render ini", r.stdout)
            self.assertIn("VERDICT basi", r.stdout)

    def test_tanpa_lembar_hp_dan_catatan_template_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d)
            m = json.load(open(mp)); del m["tonton"]["lembar_hp"]; json.dump(m, open(mp, "w"))
            cat = os.path.join(os.path.dirname(mp), "catatan_tonton.md")
            h = re.search(r"MD5_RENDER: (\w+)", open(cat).read()).group(1)
            open(cat, "w").write(f"# Catatan tonton editor\nMD5_RENDER: {h}\n\n- 0:00 ...\n")
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1)
            self.assertIn("tonton.lembar_hp", r.stdout); self.assertIn("observasi tidak ada", r.stdout)

    def test_keluhan_tanpa_verdict_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d)
            os.remove(os.path.join(d, "qc", "keluhan", "K01_0001.00s", "VERDICT.md"))
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1); self.assertIn("keluhan K01", r.stdout)

    # F002 audit agy 10 Des: laporan audio harus terikat md5 render yang diserahkan. g01_g10_audio.py --json menulis
    # kunci "render_md5" (md5 MP4 yang diukur); laporan teks lain wajib menyebut md5 render ini.
    def _laporan_audio(self, d, isi, nama="laporan_audio.json"):
        mp4, mp = bukti_sintetis(d)
        qc = os.path.dirname(mp); time.sleep(0.01)
        open(os.path.join(qc, nama), "w").write(isi if isinstance(isi, str) else json.dumps(isi))
        h = json.load(open(mp))["render"]["md5"]
        m = json.load(open(mp)); m["dengar"]["laporan_audio"] = [{"path": nama, "md5_render": h}]; json.dump(m, open(mp, "w"))
        return mp4, mp, h

    def test_laporan_audio_tanpa_md5_render_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h = self._laporan_audio(d, {"video": "OLD_RENDER.mp4", "fps": 24, "hasil": []})
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("SERAH: DITOLAK", r.stdout)
            self.assertIn("dengar.laporan_audio[0]", r.stdout); self.assertIn("tidak terikat md5 render ini", r.stdout)

    def test_laporan_audio_md_tanpa_md5_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h = self._laporan_audio(d, "# laporan audio\nLUFS -14, semua cue terdengar\n", "laporan_audio2.md")
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("tidak terikat md5 render ini", r.stdout)

    def test_laporan_audio_render_md5_cocok_diterima_lain_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp, h = self._laporan_audio(d, {"video": "akhir.mp4", "fps": 24, "render_md5": None})
            p = os.path.join(os.path.dirname(mp), "laporan_audio.json")
            json.dump({"render_md5": h}, open(p, "w"))
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("hasil pengukuran audio kosong", r.stdout)
            json.dump({"render_md5": h, "hasil": {"G1": {"saran": ["NOT RUN"]}}}, open(p, "w"))
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("hasil pengukuran audio kosong", r.stdout)
            # After two failed attempts the owner of the original claim cannot self-clear.
            json.dump({"video": "akhir.mp4", "fps": 24, "render_md5": h,
                       "hasil": {"G1": {"angka": "-14 LUFS"}}}, open(p, "w"))
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp, "--json", mp+".result")
            self.assertEqual(r.returncode, 1, r.stdout)
            event = json.load(open(mp+".result"))["recovery"]
            self.assertEqual(event["state"], "independent")
            tool = os.path.join(AKAR, "..", "..", "tools", "qc_recovery.py")
            subprocess.run([PY, tool, "--root", event["root"], "decide", str(event["id"]),
                            "--decision", "recheck", "--by", "peer", "--basis", "Rerun after measuring audio",
                            "--evidence", p], check=True, capture_output=True)
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("SERAH: DITERIMA", r.stdout)
            json.dump({"video": "akhir.mp4", "fps": 24, "render_md5": "0" * 32}, open(p, "w"))
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 1, r.stdout); self.assertIn("render_md5", r.stdout)

    def test_buat_tidak_menstempel_laporan_audio_yang_tidak_terikat(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d); os.remove(mp)
            qc = os.path.dirname(mp); time.sleep(0.01)
            json.dump({"video": "OLD_RENDER.mp4", "fps": 24}, open(os.path.join(qc, "laporan_audio_lama.json"), "w"))
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--buat", "--proyek", d)
            self.assertEqual(r.returncode, 0, r.stdout)
            la = [x["path"] for x in json.load(open(mp))["dengar"]["laporan_audio"]]
            self.assertNotIn("laporan_audio_lama.json", la); self.assertIn("laporan_audio.md", la)
            self.assertIn("laporan_audio_lama.json", r.stdout)  # dicetak sebagai dilewati, bukan hilang diam-diam

    # F003 audit agy 10 Des: render.sh mencatat butir di luar target di qc/ukur_render.jsonl (JSON Lines). Dilampirkan ke
    # manifest -> serah_gate tidak boleh crash (json.load "Extra data"), dan --buat harus menemukannya.
    def test_ukur_jsonl_dilampirkan_tanpa_crash(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d); qc = os.path.dirname(mp)
            with open(os.path.join(qc, "ukur_render.jsonl"), "w") as f:
                for b in ("gerbang audio: urutan belum terkunci", "gerbang final compose.py --gerbang"):
                    f.write(json.dumps({"waktu": "2026-12-10 10:00:00", "mode": "final", "butir": b, "dalam_target": False}) + "\n")
            open(os.path.join(qc, "ukur_rusak.json"), "w").write("{bukan json")
            m = json.load(open(mp)); m["ukur"] += [{"alat": "render", "json": "ukur_render.jsonl"}, {"alat": "rusak", "json": "ukur_rusak.json"}]
            json.dump(m, open(mp, "w"))
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertNotIn("Traceback", r.stdout + r.stderr)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("ukur render: DI LUAR TARGET", r.stdout); self.assertIn("2 butir", r.stdout)
            self.assertIn("ukur rusak: ukur_rusak.json tidak terbaca", r.stdout)

    def test_buat_menemukan_ukur_render(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d); os.remove(mp); qc = os.path.dirname(mp); time.sleep(0.01)
            open(os.path.join(qc, "ukur_render.jsonl"), "w").write(
                json.dumps({"mode": "final", "butir": "gerbang audio", "dalam_target": False}) + "\n")
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--buat", "--proyek", d)
            self.assertEqual(r.returncode, 0, r.stdout)
            alat = [u["alat"] for u in json.load(open(mp))["ukur"]]
            self.assertIn("render", alat); self.assertIn("frame_statis", alat)
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertNotIn("Traceback", r.stdout + r.stderr); self.assertIn("ukur render: DI LUAR TARGET", r.stdout)

    def test_belum_teratasi_dicetak_sebagai_keputusan_editor(self):
        with tempfile.TemporaryDirectory() as d:
            mp4, mp = bukti_sintetis(d, putusan="BELUM TERATASI")
            r = jalan(os.path.join(G, "serah_gate.py"), mp4, "--manifest", mp)
            self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("KEPUTUSAN EDITOR: diserahkan walau BELUM TERATASI", r.stdout)


def video_sintetis(path, mode, detik=4, fps=24, W=640, H=360):
    import numpy as np, cv2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path], stdin=subprocess.PIPE)
    rng = np.random.default_rng(3)
    latar = cv2.resize((rng.random((H // 8, W // 8, 3)) * 255).astype(np.uint8), (W * 2, H * 2))
    for i in range(detik * fps):
        if mode == "diam":
            f = latar[H // 2:H // 2 + H, W // 2:W // 2 + W].copy()
        else:  # push-in terus + geser: berubah tegas tiap 2 dtk
            z = 1 + 0.12 * i / fps; cw, ch = int(W * 2 / z / 1.4), int(H * 2 / z / 1.4); x0 = int(i * 3) % (W * 2 - cw)
            f = cv2.resize(latar[(H * 2 - ch) // 2:(H * 2 - ch) // 2 + ch, x0:x0 + cw], (W, H))
        if mode.startswith("teks"):  # skala 1080 p: latar gelap bergeser, teks diam
            f = (np.roll(cv2.resize(latar, (W, H)), i * 3, axis=1) * 0.35).astype(np.uint8)
        if mode == "teks_kecil":
            cv2.putText(f, "teks kecil di pojok", (W - 420, H - 40), cv2.FONT_HERSHEY_DUPLEX, 0.9, (120, 120, 120), 1, cv2.LINE_AA)
        if mode == "teks_besar":
            cv2.putText(f, "teks besar terbaca", (260, H // 2), cv2.FONT_HERSHEY_DUPLEX, 4.0, (255, 255, 255), 8, cv2.LINE_AA)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()


@unittest.skipUnless(ADA_MEDIA, "butuh ffmpeg + numpy + cv2")
class AlatUkurSintetis(unittest.TestCase):
    def test_frame_statis_diam_vs_bergerak(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "diam.mp4"), os.path.join(d, "gerak.mp4")
            video_sintetis(a, "diam"); video_sintetis(b, "gerak")
            ra = jalan(os.path.join(G, "frame_statis.py"), a); rb = jalan(os.path.join(G, "frame_statis.py"), b)
            self.assertEqual(ra.returncode, 1, ra.stdout); self.assertIn("DI LUAR TARGET", ra.stdout)
            self.assertEqual(rb.returncode, 0, rb.stdout)
            pb = os.path.join(d, "peta.json"); json.dump({"tahan": [{"t0": 0, "t1": 4, "alasan": "penonton membaca kutipan"}]}, open(pb, "w"))
            self.assertEqual(jalan(os.path.join(G, "frame_statis.py"), a, "--peta-beat", pb).returncode, 0)

    def test_frame_statis_layar_hitam_solid_dan_beku_berderau(self):
        # F001 audit agy 10 Des: frame datar -> ambang push 0,0 -> `m < 0,0` salah -> layar hitam beku lolos DALAM TARGET.
        # Derau temporal (grain/codec) di atas frame beku datar juga bukan "perubahan tegas".
        with tempfile.TemporaryDirectory() as d:
            for nama, src, vf in (("hitam", "color=c=black:s=640x360:r=24:d=4", None),
                                  ("solid", "color=c=0x3355aa:s=640x360:r=24:d=4", None),
                                  ("beku_derau", "color=c=0x202020:s=640x360:r=24:d=4", "noise=alls=6:allf=t")):
                p = os.path.join(d, nama + ".mp4")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src, *(["-vf", vf] if vf else []),
                                "-pix_fmt", "yuv420p", p], check=True)
                j = os.path.join(d, nama + ".json")
                r = jalan(os.path.join(G, "frame_statis.py"), p, "--json", j)
                self.assertEqual(r.returncode, 1, nama + "\n" + r.stdout)
                self.assertIn("UKUR frame_statis: DI LUAR TARGET", r.stdout)
                rs = json.load(open(j))["rentang"]
                self.assertTrue(rs and rs[0]["t0"] <= 0.05 and rs[-1]["t1"] >= 3.9, (nama, rs))

    def test_keterbacaan_kecil_vs_besar(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "kecil.mp4"), os.path.join(d, "besar.mp4")
            video_sintetis(a, "teks_kecil", detik=2, W=1920, H=1080); video_sintetis(b, "teks_besar", detik=2, W=1920, H=1080)
            ra = jalan(os.path.join(G, "keterbacaan_hp.py"), a, "--tiap", "1"); rb = jalan(os.path.join(G, "keterbacaan_hp.py"), b, "--tiap", "1")
            self.assertEqual(ra.returncode, 1, ra.stdout); self.assertIn("kecil (", ra.stdout)
            self.assertEqual(rb.returncode, 0, rb.stdout)
            self.assertTrue(os.path.exists(os.path.join(d, "kecil.hp.jpg")))


R13 = os.environ.get("MG_UJI_R13")


@unittest.skipUnless(R13 and os.path.exists(R13 or "") and ADA_MEDIA, "MG_UJI_R13 tidak diset (atau ffmpeg/numpy/cv2 tidak ada)")
class R13Negatif(unittest.TestCase):
    def test_frame_statis_1_34_sampai_1_46(self):
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "fs.json")
            r = jalan(os.path.join(G, "frame_statis.py"), R13, "--json", j)
            self.assertEqual(r.returncode, 1, r.stdout)
            rs = json.load(open(j))["rentang"]
            dlm = [x for x in rs if x["t1"] > 94 and x["t0"] < 106 and not x["alasan_peta"]]
            self.assertGreaterEqual(sum(min(x["t1"], 106) - max(x["t0"], 94) for x in dlm), 6.0, rs)

    def test_g12_flash_36_2_tanpa_verdict(self):
        with tempfile.TemporaryDirectory() as d:
            arg = [os.path.join(G, "g12_regresi_keluhan.py"), R13, "--keluhan", os.path.join(FIX, "keluhan_r13.json"), "--keluar", d]
            fa = os.environ.get("MG_UJI_FA_R13")
            if fa and os.path.isdir(fa):
                arg += ["--frame-audit", fa]
            r = jalan(*arg)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertRegex(r.stdout, r"K01 @ 0:36\.20 .*VERDICT KOSONG")
            self.assertTrue(os.path.exists(os.path.join(d, "K01_0036.20s", "strip.jpg")))

    def test_keterbacaan_1_24_sampai_1_32(self):
        with tempfile.TemporaryDirectory() as d:
            j = os.path.join(d, "k.json")
            r = jalan(os.path.join(G, "keterbacaan_hp.py"), R13, "--tiap", "0", "--titik", "84,86,88,90,91.5", "--json", j, "--lembar", os.path.join(d, "hp.jpg"))
            self.assertEqual(r.returncode, 1, r.stdout)
            luar = json.load(open(j))["titik_di_luar"]
            self.assertGreaterEqual(len([t for t in luar if 84 <= t <= 92]), 4, luar)


KAM = os.environ.get("MG_UJI_KAMERA_MP4")


@unittest.skipUnless(KAM and os.path.exists(KAM or "") and ADA_MEDIA, "MG_UJI_KAMERA_MP4 tidak diset (render contoh-kamera.html dulu)")
class RenderKamera(unittest.TestCase):
    def test_frame_tidak_statis_dan_lapis_bergerak_berbeda(self):
        import numpy as np
        sys.path.insert(0, G)
        from _indera_umum import baca_frame, probe
        info = probe(KAM)
        fr = list(baca_frame(KAM, 320))
        self.assertEqual(len(fr), info["frame"])
        beda = [float(np.mean(np.abs(fr[i + 1].astype(int) - fr[i].astype(int)))) for i in range(len(fr) - 1)]
        fps = round(info["fps"])
        per_detik = [max(beda[s:s + fps]) for s in range(0, len(beda), fps)]
        self.assertTrue(all(x > 0.3 for x in per_detik), per_detik)  # tiap detik ada frame yang berubah
        r = jalan(os.path.join(G, "frame_statis.py"), KAM)
        self.assertEqual(r.returncode, 0, r.stdout)  # alat ukur frame_statis: tidak ada rentang bingkai sama

    def test_rack_focus_terlihat_di_piksel(self):
        # contoh-kamera.html: fokus di teks dunia (0-1,6 dtk) -> subjek UI (2,8-3,9) -> set tengah (5,1-6).
        # Ketajaman (varians Laplacian) jendela UI harus naik lalu turun; teks dunia tajam di awal, kabur di akhir.
        import cv2
        sys.path.insert(0, G)
        from _indera_umum import frame_di
        def tajam(t, y0, y1, x0, x1):
            f = cv2.cvtColor(frame_di(KAM, t, 960), cv2.COLOR_RGB2GRAY); H, W = f.shape
            return cv2.Laplacian(f[int(H * y0):int(H * y1), int(W * x0):int(W * x1)], cv2.CV_64F).var()
        jendela = [tajam(t, .3, .65, .35, .65) for t in (0.5, 3.0, 5.5)]
        teks = [tajam(t, .75, .9, .3, .7) for t in (0.5, 5.5)]
        self.assertGreater(jendela[1], 10 * jendela[0], jendela)
        self.assertGreater(jendela[1], 10 * jendela[2], jendela)
        self.assertGreater(teks[0], 10 * teks[1], teks)

if __name__ == "__main__":
    unittest.main(verbosity=2)
