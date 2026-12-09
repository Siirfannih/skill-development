"""Tes alat/ekspor (paket I7): spec netral -> OTIO/FCP7 XML/EDL, draft CapCut, skrip AE .jsx.

Jalankan dengan venv yang punya opentimelineio + adapter (dan numpy, soundfile, jsonschema; lihat alat/ekspor/README.md):
  CAPCUT_CLI=<capcut-cli>/dist/index.js $MG_EKSPOR_PY -m pytest -q -rs claude/motion-graphic/scripts/tests/test_ekspor.py
Positif: proyek sintetis yang menyandikan nomor frame di gambar dan memakai klik SFX, sehingga posisi klip dan cue di
pratinjau (dirender DARI berkas ekspor yang dibaca ulang) dapat dibaca kembali per frame / per sampel.
Negatif: input rusak harus gagal jelas (EksporGagal / kode keluar 2); berkas ekspor yang digeser harus ditolak cek.
Data nyata Tuntunly r7: set MG_UJI_R7=/path/ke/r7 (dilewati bila tidak ada).
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

otio = pytest.importorskip("opentimelineio")
np = pytest.importorskip("numpy")
pytest.importorskip("soundfile")

EKSPOR = Path(__file__).resolve().parents[2] / "alat" / "ekspor"
sys.path.insert(0, str(EKSPOR))
import adaptor_r7  # noqa: E402
import cek_pratinjau  # noqa: E402
import ke_ae_jsx  # noqa: E402
import ke_capcut  # noqa: E402
import ke_otio  # noqa: E402
import sintetis  # noqa: E402
import spec_netral  # noqa: E402
from spec_netral import EksporGagal, muat_cues, muat_edl, muat_events, muat_srt  # noqa: E402

FPS = 24
ADA_FFMPEG = shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
ADA_NODE = shutil.which("node") is not None
ADA_CAPCUT = ADA_NODE and Path(ke_capcut.CAPCUT_BAWAAN).is_file()
pytestmark = pytest.mark.skipif(not ADA_FFMPEG, reason="ffmpeg/ffprobe tidak ada")


@pytest.fixture(scope="module")
def proyek(tmp_path_factory):
    return sintetis.buat_proyek(tmp_path_factory.mktemp("proyek"), FPS)


def _harap_onset(t_cue):
    return [math.floor(t * FPS + 0.5) / FPS for t in t_cue]


def _cek_onset(wav, t_cue):
    on = sintetis.onset_klik(wav)
    assert len(on) == len(t_cue), (on, t_cue)
    for o, h in zip(on, _harap_onset(t_cue)):
        assert abs(o - h) <= 1 / FPS, (o, h)          # toleransi 1 frame (nyatanya < 1 ms)
    return on


def _cek_frame(mp4, klip, n_frame):
    salah = [f for f in range(n_frame)
             if sintetis.harapan_frame_sumber(klip, FPS, f / FPS) != sintetis.baca_frame_ke(mp4, f, FPS)]
    assert not salah, f"frame tidak cocok di timeline frame {salah[:10]}"


# ------------------------------------------------------------------ OTIO / FCP7 XML / EDL

@pytest.fixture(scope="module")
def hasil_otio(proyek, tmp_path_factory):
    out = tmp_path_factory.mktemp("otio")
    m = ke_otio.ekspor(proyek["edl"], proyek["cues"], proyek["srt"], out, proyek["events"], pratinjau=out / "prat.mp4")
    return m, out


def test_otio_berkas_valid_dan_cek_lulus(hasil_otio):
    m, out = hasil_otio
    assert m["lulus"], m["cek"]
    for k in ("otio", "xml", "edl", "srt"):
        assert Path(m["berkas"][k]).is_file()
    root = ET.parse(m["berkas"]["xml"]).getroot()          # XML terbentuk baik
    assert root.tag == "xmeml"
    assert len(root.findall(".//sequence/marker")) == 5    # satu marker per event
    assert m["filter_level_xml"] == 6                      # 5 cue + VO
    assert m["trek_sfx"] == 2                              # cue 1,9 & 2,0 tumpang tindih
    for c in m["cek"].values():
        assert c["deviasi"]["klip_frame_maks"] <= 1 and c["deviasi"]["cue_frame_maks"] <= 1
    edl = Path(m["berkas"]["edl"]).read_text()
    assert len(re.findall(r"^\d{3}\s", edl, re.M)) == 3


def test_otio_pratinjau_posisi_frame_dan_cue(proyek, hasil_otio):
    m, out = hasil_otio
    n = sum(math.floor(k["out"] * FPS + 0.5) - math.floor(k["in"] * FPS + 0.5) for k in proyek["klip"])
    _cek_frame(out / "prat.mp4", proyek["klip"], n)
    _cek_onset(out / "prat.audio.wav", proyek["t_cue"])


@pytest.mark.parametrize("lebar,tinggi", [(216, 384), (288, 216)])
def test_otio_pratinjau_ikut_rasio_timeline(tmp_path, lebar, tinggi):
    """B2-F006 putaran 2: render_pratinjau meng-hardcode 16:9; proyek 9:16 / 4:3 harus tetap berasio aslinya."""
    p = sintetis.buat_proyek(tmp_path / "proyek", FPS)
    sintetis.buat_video(tmp_path / "proyek" / "sumber.mp4", 12.0, FPS, lebar=lebar, tinggi=tinggi)
    edl = json.loads(p["edl"].read_text()); edl["lebar"], edl["tinggi"] = lebar, tinggi
    p["edl"].write_text(json.dumps(edl, indent=1))
    m = ke_otio.ekspor(p["edl"], p["cues"], p["srt"], tmp_path / "out", p["events"], pratinjau=tmp_path / "out" / "prat.mp4")
    s = next(x for x in spec_netral.ffprobe_json(tmp_path / "out" / "prat.mp4")["streams"] if x["codec_type"] == "video")
    assert abs(s["width"] / s["height"] - lebar / tinggi) < 0.02, (s["width"], s["height"], lebar, tinggi)
    assert max(s["width"], s["height"]) <= 640
    assert m["lulus"], m["cek"]


def test_otio_level_audio_terbawa(hasil_otio):
    m, _ = hasil_otio
    tl = otio.adapters.read_from_file(m["berkas"]["xml"])
    gains = [round(ke_otio._gain_dari_effect(c), 2) for tr in tl.tracks if tr.kind == "Audio" for c in tr.find_clips()]
    assert gains.count(-3.0) == 5 and gains.count(0.0) == 1


def test_otio_cek_menolak_xml_yang_digeser(proyek, hasil_otio, tmp_path):
    """Cek baca ulang harus bisa GAGAL: geser satu klip video 3 frame di XML."""
    m, _ = hasil_otio
    xml = Path(m["berkas"]["xml"]).read_text()
    rusak = tmp_path / "geser.xml"
    # klipitem video kedua mulai di frame 48 (k01 = 48 frame); ubah start/end-nya
    rusak.write_text(xml.replace("<start>48</start>", "<start>51</start>", 1).replace("<end>84</end>", "<end>87</end>", 1))
    edl = muat_edl(proyek["edl"])
    # harapan dibangun dengan marker yang SAMA dengan ekspor; tanpa itu galat "marker 5 != 0" menutupi semua cek lain
    tl, harapan, _ = ke_otio.bangun_timeline(edl, muat_cues(proyek["cues"]), muat_events(proyek["events"]), None)
    assert ke_otio.cek_baca_ulang(Path(m["berkas"]["xml"]), harapan, edl.fps)["galat"] == []   # kontrol positif
    hasil = ke_otio.cek_baca_ulang(rusak, harapan, edl.fps)
    assert any("klip k02" in g for g in hasil["galat"]), hasil["galat"]


@pytest.mark.parametrize("ubah,pesan", [
    (lambda e, c: e["klip"][0].update({"out": 0.5}), "harus >"),
    (lambda e, c: e["klip"][1].update({"t": 1.0}), "tumpang tindih"),
    (lambda e, c: e.update({"sumber": "tidak_ada.mp4"}), "media tidak ada"),
    (lambda e, c: e.update({"klip": []}), "kosong"),
    (lambda e, c: c["cues"][0].pop("event"), "event"),
    (lambda e, c: c["cues"][0].update({"t_mulai": -1}), "t_mulai"),
    (lambda e, c: c["cues"][1].update({"berkas": "hilang.wav"}), "media tidak ada"),
])
def test_input_rusak_gagal_jelas(proyek, tmp_path, ubah, pesan):
    e = json.loads(Path(proyek["edl"]).read_text()); c = json.loads(Path(proyek["cues"]).read_text())
    ubah(e, c)
    d = Path(proyek["edl"]).parent
    pe, pc = d / f"rusak_{tmp_path.name}_edl.json", d / f"rusak_{tmp_path.name}_cues.json"
    pe.write_text(json.dumps(e)); pc.write_text(json.dumps(c))
    try:
        with pytest.raises(EksporGagal, match=pesan):
            ke_otio.ekspor(pe, pc, None, tmp_path / "o")
        r = subprocess.run([sys.executable, str(EKSPOR / "ke_otio.py"), "--edl", str(pe), "--cues", str(pc),
                            "--out", str(tmp_path / "o2")], capture_output=True, text=True)
        assert r.returncode == 2 and "GAGAL (input)" in r.stderr
        assert "LULUS" not in r.stdout
    finally:
        pe.unlink(); pc.unlink()


@pytest.mark.skipif(not (EKSPOR.parents[1] / "spec/schema/edl.schema.json").is_file(), reason="edl.schema.json (I6) belum ada")
def test_edl_format_i6_diterima(proyek, tmp_path):
    """edl.json bentuk spec/schema/edl.schema.json (paket I6): sumber objek, fps pecahan."""
    src = Path(proyek["edl"]).parent / "sumber.mp4"
    d = {"versi": 1, "satuan": "detik", "sumber": {"path": str(src), "fps": "24/1", "sr": 48000, "durasi": 12.0,
                                                    "lebar": 384, "tinggi": 216},
         "klip": [{"id": k["id"], "in": k["in"], "out": k["out"]} for k in proyek["klip"]]}
    p = tmp_path / "edl_i6.json"; p.write_text(json.dumps(d))
    e = muat_edl(p)
    assert e.fps == 24 and e.lebar == 384 and [k.id for k in e.klip] == ["k01", "k02", "k03"]
    m = ke_otio.ekspor(p, proyek["cues"], None, tmp_path / "o")
    assert m["lulus"]
    d["sumber"]["fps"] = "24"                                           # melanggar pola n/d skema I6
    p.write_text(json.dumps(d))
    with pytest.raises(EksporGagal, match="edl.schema.json"):
        muat_edl(p)


def test_srt_rusak_dan_json_rusak(tmp_path):
    p = tmp_path / "x.srt"
    p.write_text("1\n00:00:01,000 -> 00:00:02,000\nhalo\n")
    with pytest.raises(EksporGagal, match="baris waktu|format waktu"):
        muat_srt(p)
    p.write_text("1\n00:00:02,000 --> 00:00:01,000\nhalo\n")
    with pytest.raises(EksporGagal, match="akhir <= awal"):
        muat_srt(p)
    j = tmp_path / "edl.json"
    j.write_text("{rusak")
    with pytest.raises(EksporGagal, match="JSON rusak"):
        muat_edl(j)


# ------------------------------------------------------------------ CapCut

@pytest.mark.skipif(not ADA_CAPCUT, reason="capcut-cli (dist/index.js) atau node tidak ada")
def test_capcut_draft_posisi_gaya_dan_proxy(proyek, tmp_path):
    m = ke_capcut.ekspor(proyek["edl"], proyek["cues"], proyek["srt"], tmp_path, pratinjau=True)
    assert m["lulus"], m["cek"]
    assert m["cek"]["deviasi_frame_maks"] <= 1
    assert not any(k.startswith("error:") for k in m["lint_ringkas"]), m["lint_ringkas"]
    assert m["cek"]["trek"]["Subtitle"] == 2 and m["trek_sfx"] == 2
    d = json.loads((Path(m["draft"]) / "draft_content.json").read_text())
    t = d["materials"]["texts"][0]
    isi = json.loads(t["content"])
    assert isi["text"] == "aku menghabiskan tiga"                     # huruf kecil
    gaya = isi["styles"][0]
    assert gaya["bold"] and gaya["italic"]
    assert t["has_shadow"] and abs(t["shadow_alpha"] - 0.6) < 1e-6
    rgb = gaya["fill"]["content"]["solid"]["color"]
    assert [round(c * 255) for c in rgb] == [0xE7, 0xF3, 0x31]
    seg = next(s for tr in d["tracks"] if tr.get("name") == "Subtitle" for s in tr["segments"])
    assert abs(seg["clip"]["transform"]["y"] - (-0.72)) < 1e-6        # y 86 % dari atas
    # proxy render capcut-cli: frame dan onset
    prox = Path(m["pratinjau"])
    n = sum(math.floor(k["out"] * FPS + 0.5) - math.floor(k["in"] * FPS + 0.5) for k in proyek["klip"])
    _cek_frame(prox, proyek["klip"], n)
    wav = tmp_path / "proxy.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(prox), "-vn", "-ac", "2", "-ar", "48000", str(wav)], check=True)
    _cek_onset(wav, proyek["t_cue"])
    # tidak menulis ke draft store / config pengguna
    assert (tmp_path / "capcut-app-versions.json").exists()


@pytest.mark.skipif(not ADA_CAPCUT, reason="capcut-cli tidak ada")
def test_capcut_cek_menolak_draft_digeser(proyek, tmp_path):
    edl = muat_edl(proyek["edl"])
    gaya = json.loads((EKSPOR / "gaya_subtitle_albertusaxel.json").read_text())
    m = ke_capcut.ekspor(proyek["edl"], proyek["cues"], None, tmp_path)
    p = Path(m["draft"]) / "draft_content.json"
    d = json.loads(p.read_text())
    seg = next(tr for tr in d["tracks"] if tr.get("name") == "SFX 1")["segments"][0]
    seg["target_timerange"]["start"] += int(2 / FPS * 1_000_000)      # geser 2 frame
    p.write_text(json.dumps(d))
    _, harapan = ke_capcut.bangun_spec(edl, muat_cues(proyek["cues"]), None, gaya)
    assert ke_capcut.cek_draft(Path(m["draft"]), harapan, edl.fps)["galat"]


def test_capcut_gaya_rusak(proyek, tmp_path):
    g = tmp_path / "gaya.json"
    g.write_text(json.dumps({"warna": "kuning", "y_pusat": 0.86, "tinggi_font_frac": 0.03}))
    with pytest.raises(EksporGagal, match="RRGGBB"):
        ke_capcut.ekspor(proyek["edl"], None, proyek["srt"], tmp_path / "o", gaya_p=g)


# ------------------------------------------------------------------ After Effects .jsx

def test_matematika_lensa_ae():
    assert round(ke_ae_jsx.aov_deg(50, 36), 2) == 39.60
    assert round(ke_ae_jsx.zoom_px(50, 1920, 36), 2) == 2666.67   # = lebar * lensa / film
    assert round(ke_ae_jsx.aov_deg(35, 36), 2) == 54.43
    idx = ke_ae_jsx.rdp([(t, [2 * t]) for t in range(10)], 0.01)
    assert idx == [0, 9]                                          # garis lurus = 2 kunci


@pytest.mark.skipif(not ADA_NODE, reason="node tidak ada")
def test_ae_jsx_demo_lulus_cek(tmp_path):
    m = ke_ae_jsx.ekspor(EKSPOR / "contoh" / "adegan_demo.json", tmp_path / "demo.jsx", 0.05, cek=True)
    assert m["lulus"], m["cek"]["galat"]
    assert m["cek"]["node_check"]["exit"] == 0
    assert abs(m["aov_deg0"] - 39.5978) < 1e-3 and abs(m["zoom_px0"] - 2666.667) < 1e-2
    assert max(m["cek"]["deviasi_maks"].values()) <= 0.1
    t = m["cek"]["tiruan"]
    assert t["kamera_autoOrient"] == "CAMERA_OR_POINT_OF_INTEREST"
    assert t["jumlah_kunci"]["ADBE Camera Zoom"] > 1                 # rack zoom L03 + push-in
    assert t["jumlah_kunci"]["ADBE Camera Focus Distance"] > 1       # rack focus L02
    assert [x[1].split()[0] for x in t["marker_kamera"]] == ["C02", "L01", "L02", "L03"]
    assert m["dof"] is True


@pytest.mark.skipif(not ADA_NODE, reason="node tidak ada")
@pytest.mark.parametrize("ubah,pesan", [
    (lambda a: a["kamera"]["gerak"].append({"preset": "C99", "mulai": 1}), "tidak dikenal"),
    (lambda a: a["kamera"]["gerak"].append({"preset": "C01", "mulai": 0.5}), "bertabrakan"),   # saluran zoom dipakai C02
    (lambda a: a["kamera"]["gerak"][0]["param"].update({"zoom": 3.0}), "di luar rentang"),
    (lambda a: a["lapis"][0].update({"jenis": "bentuk"}), "jenis"),
    (lambda a: a["lapis"][1].update({"nama": "latar"}), "kembar"),
    (lambda a: a.update({"fps": 0}), "fps"),
])
def test_ae_adegan_rusak_gagal_jelas(tmp_path, ubah, pesan):
    a = json.loads((EKSPOR / "contoh" / "adegan_demo.json").read_text())
    ubah(a)
    p = tmp_path / "adegan.json"
    p.write_text(json.dumps(a))
    with pytest.raises(EksporGagal, match=pesan):
        ke_ae_jsx.ekspor(p, tmp_path / "x.jsx")
    r = subprocess.run([sys.executable, str(EKSPOR / "ke_ae_jsx.py"), str(p), "--out", str(tmp_path / "y.jsx")],
                       capture_output=True, text=True)
    assert r.returncode == 2


@pytest.mark.skipif(not ADA_NODE, reason="node tidak ada")
def test_ae_cek_menolak_jsx_rusak(tmp_path):
    m = ke_ae_jsx.ekspor(EKSPOR / "contoh" / "adegan_demo.json", tmp_path / "ok.jsx")
    s = ke_ae_jsx.sampel((EKSPOR / "contoh" / "adegan_demo.json").resolve())
    ad = ke_ae_jsx.muat_adegan((EKSPOR / "contoh" / "adegan_demo.json").resolve())
    teks = Path(m["jsx"]).read_text()
    sintaks = tmp_path / "sintaks.jsx"; sintaks.write_text(teks.replace("app.endUndoGroup();", "app.endUndoGroup(;"))
    assert "node --check gagal" in ke_ae_jsx.cek_jsx(sintaks, s, ad, 0.05)["galat"]
    nama = tmp_path / "nama.jsx"; nama.write_text(teks.replace("ADBE Camera Zoom", "ADBE Camera Zom"))
    assert any("tiruan" in g for g in ke_ae_jsx.cek_jsx(nama, s, ad, 0.05)["galat"])
    baris = next(b for b in teks.splitlines() if b.startswith("var D = "))
    D = json.loads(baris[len("var D = "):-1])
    for v in D["kunci"]["pos"]["v"]:
        v[0] += 30                                                     # posisi kamera bergeser 30 px
    geser = tmp_path / "geser.jsx"; geser.write_text(teks.replace(baris, "var D = " + json.dumps(D) + ";"))
    assert any("menyimpang" in g for g in ke_ae_jsx.cek_jsx(geser, s, ad, 0.05)["galat"])


# ------------------------------------------------------------------ data nyata Tuntunly r7

R7 = os.environ.get("MG_UJI_R7")


@pytest.mark.skipif(not (R7 and Path(R7, "roughcut/edl_r7_resolved.json").is_file()), reason="set MG_UJI_R7=<folder r7>")
def test_r7_nyata_otio_dan_capcut(tmp_path):
    akar = [Path(R7) / "audio", Path.home() / "sfx", Path.home() / "work/skill-development"]
    info = adaptor_r7.adaptasi(Path(R7), tmp_path / "spec", akar)
    assert info["klip"] == 25 and info["cues"] == 245
    s = tmp_path / "spec"
    m = ke_otio.ekspor(s / "edl.json", s / "cues.json", s / "sub.srt", tmp_path / "otio")
    assert m["lulus"], {k: v["galat"][:3] for k, v in m["cek"].items()}
    assert m["cek"]["xml"]["deviasi"]["klip_frame_maks"] <= 1 and m["cek"]["xml"]["deviasi"]["cue_frame_maks"] <= 1
    if ADA_CAPCUT:
        c = ke_capcut.ekspor(s / "edl.json", s / "cues.json", s / "sub.srt", tmp_path / "capcut")
        assert c["lulus"], (c["cek"]["galat"][:3], c["lint_ringkas"])


# ------------------------------------------------------------------ FIX-B (audit B 10 Des): tes negatif temuan F001-F003, F007

def _tanpa_jsonschema_cli(skrip, args):
    """Jalankan CLI alat/ekspor dengan modul jsonschema diblok (seolah tidak terpasang)."""
    kode = ("import runpy, sys; sys.modules['jsonschema'] = None; "
            f"sys.argv = [{str(skrip)!r}] + {list(map(str, args))!r}; runpy.run_path({str(skrip)!r}, run_name='__main__')")
    return subprocess.run([sys.executable, "-c", kode], capture_output=True, text=True)


def test_f001_validasi_skema_tanpa_jsonschema_pasang_dulu(monkeypatch):
    """F001: jsonschema tidak terpasang tidak boleh membuat validasi skema lewat diam-diam."""
    monkeypatch.setitem(sys.modules, "jsonschema", None)
    with pytest.raises(EksporGagal, match="PASANG DULU"):
        spec_netral.validasi_skema({"rusak": True}, "edl.schema.json", "edl.json")


def test_f001_cli_tanpa_jsonschema_keluar_2(proyek, tmp_path):
    src = Path(proyek["edl"]).parent / "sumber.mp4"
    d = {"versi": 1, "satuan": "detik", "sumber": {"path": str(src), "fps": "24", "sr": 48000, "durasi": 12.0},
         "klip": [{"id": k["id"], "in": k["in"], "out": k["out"]} for k in proyek["klip"]]}   # fps "24" melanggar skema I6
    p = tmp_path / "edl_i6.json"; p.write_text(json.dumps(d))
    r = _tanpa_jsonschema_cli(EKSPOR / "ke_otio.py", ["--edl", p, "--out", tmp_path / "o"])
    assert r.returncode == 2, (r.returncode, r.stdout, r.stderr)
    assert "PASANG DULU" in r.stderr and "jsonschema" in r.stderr
    assert "LULUS" not in r.stdout


# --- F002 cek_pratinjau

def _bingkai(n, seed=0):
    rng = np.random.default_rng(seed)
    return rng.integers(0, 255, (n, cek_pratinjau.H, cek_pratinjau.W)).astype(np.float32)


def test_f002_cek_video_positif_dan_terpotong(proyek):
    edl = muat_edl(proyek["edl"])
    n = int(round(edl.durasi * FPS))
    acu = _bingkai(n)
    assert cek_pratinjau.cek_video(edl, acu.copy(), acu)["galat"] == []
    assert cek_pratinjau.cek_video(edl, acu[:10], acu)["galat"], "pratinjau terpotong harus GAGAL"
    assert cek_pratinjau.cek_video(edl, acu[:0], acu)["galat"], "pratinjau 0 frame harus GAGAL"
    assert cek_pratinjau.cek_video(edl, acu, acu[:10])["galat"], "acuan terpotong harus GAGAL"


def _sfx_klik(cues, dur, sr, geser=0.0):
    x = np.zeros(int(dur * sr), dtype=np.float32)
    for c in cues:
        a = int(round((c.t_mulai + geser) * sr))
        x[a:a + int(0.004 * sr)] = 0.8
    return x


def test_f002_cek_audio_positif_geser_sunyi(proyek):
    sr = 48000
    cues = muat_cues(proyek["cues"])
    stem = _sfx_klik(cues, 6.0, sr)
    ok = cek_pratinjau.cek_audio(cues, stem.copy(), stem, FPS, sr)
    assert ok["galat"] == [] and ok["cue_korelasi_kuat"] == len(cues), ok
    geser = cek_pratinjau.cek_audio(cues, _sfx_klik(cues, 6.0, sr, geser=2 / FPS), stem, FPS, sr)
    assert geser["galat"], "SFX digeser 2 frame harus GAGAL"
    sunyi = cek_pratinjau.cek_audio(cues, np.zeros_like(stem), stem, FPS, sr)
    assert sunyi["galat"], "SFX pratinjau sunyi harus GAGAL"
    hilang = _sfx_klik(cues[1:], 6.0, sr)                                    # satu cue tidak terbawa
    assert cek_pratinjau.cek_audio(cues, hilang, stem, FPS, sr)["galat"], "cue hilang harus GAGAL"


def test_f002_ambigu_landai_tidak_menutupi_lag(proyek):
    """Cue berkelas landai (whoosh) yang tergeser 2 frame tidak boleh dimaafkan hanya karena label 'ambigu'."""
    sr = 48000
    cues = muat_cues(proyek["cues"])
    for c in cues:
        c.kelas = "whoosh"
    stem = _sfx_klik(cues, 6.0, sr)
    hasil = cek_pratinjau.cek_audio(cues, _sfx_klik(cues, 6.0, sr, geser=2 / FPS), stem, FPS, sr)
    assert hasil["galat"], hasil


def test_f002_cakupan_cue_lemah_gagal_kecuali_alasan(proyek):
    sr = 48000
    cues = muat_cues(proyek["cues"])
    stem = _sfx_klik(cues, 6.0, sr)
    rng = np.random.default_rng(5)
    prat = stem.copy()
    a = int(cues[0].t_mulai * sr)
    prat[a:a + int(0.15 * sr)] = rng.standard_normal(int(0.15 * sr)).astype(np.float32) * 0.3   # cue 1 tak berkorelasi
    h = cek_pratinjau.cek_audio(cues, prat, stem, FPS, sr)
    assert h["cue_korelasi_kuat"] < len(cues) and any("cakupan" in g for g in h["galat"]), h
    assert cek_pratinjau.cek_audio(cues, prat, stem, FPS, sr, min_kuat=0.5)["galat"] == []


def test_f002_cli_pratinjau_terpotong_dan_audio_sunyi(proyek, hasil_otio, tmp_path):
    m, out = hasil_otio
    prat, wav = out / "prat.mp4", out / "prat.audio.wav"
    vo = Path(proyek["edl"]).parent / "vo.wav"
    dasar = [sys.executable, str(EKSPOR / "cek_pratinjau.py"), "--edl", str(proyek["edl"])]
    r = subprocess.run(dasar + ["--pratinjau", str(prat), "--acuan", str(prat), "--audio", str(wav), "--vo", str(vo),
                                "--stem-sfx", str(wav), "--cues", str(proyek["cues"]), "--out", str(tmp_path / "ok.json")],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "LULUS" in r.stdout, r.stdout + r.stderr
    potong = tmp_path / "potong.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(prat), "-t", "1.0", "-c", "copy", str(potong)], check=True)
    r = subprocess.run(dasar + ["--pratinjau", str(potong), "--acuan", str(prat), "--out", str(tmp_path / "p.json")],
                       capture_output=True, text=True)
    assert r.returncode == 1 and "LULUS" not in r.stdout, r.stdout + r.stderr
    import soundfile as sf
    sunyi = tmp_path / "sunyi.wav"
    x, sr = sf.read(str(wav)); sf.write(str(sunyi), np.zeros_like(x), sr)
    r = subprocess.run(dasar + ["--pratinjau", str(prat), "--acuan", str(prat), "--audio", str(sunyi), "--vo", str(vo),
                                "--stem-sfx", str(wav), "--cues", str(proyek["cues"]), "--out", str(tmp_path / "s.json")],
                       capture_output=True, text=True)
    assert r.returncode == 1 and "LULUS" not in r.stdout, r.stdout + r.stderr
    r = subprocess.run(dasar + ["--pratinjau", str(prat), "--acuan", str(prat), "--audio", str(wav), "--vo", str(vo),
                                "--stem-sfx", str(wav), "--cues", str(proyek["cues"]), "--min-kuat", "0.5",
                                "--out", str(tmp_path / "a.json")], capture_output=True, text=True)
    assert r.returncode == 2 and "alasan" in r.stderr, "menurunkan --min-kuat tanpa --alasan harus ditolak"


# --- F003 ke_capcut

def test_f003_lint_lulus_aturan():
    assert ke_capcut.lint_lulus(0, {})[0]
    assert ke_capcut.lint_lulus(1, {"warning:caption-too-fast": 3})[0]
    assert not ke_capcut.lint_lulus(1, {"tidak_terbaca": "FATAL: capcut lint crashed"})[0]
    assert not ke_capcut.lint_lulus(0, {"tidak_terbaca": ""})[0]
    assert not ke_capcut.lint_lulus(2, {"error:overlap": 1})[0]
    assert not ke_capcut.lint_lulus(139, {})[0]


@pytest.mark.skipif(not ADA_CAPCUT, reason="capcut-cli (dist/index.js) atau node tidak ada")
def test_f003_lint_crash_non_json_tidak_lulus(proyek, tmp_path, monkeypatch, capsys):
    asli = ke_capcut.capcut

    def palsu(args, cli, env):
        if args[0] == "lint":
            return subprocess.CompletedProcess(["node", cli, *args], 1, "FATAL: capcut lint crashed", "")
        return asli(args, cli, env)
    monkeypatch.setattr(ke_capcut, "capcut", palsu)
    m = ke_capcut.ekspor(proyek["edl"], proyek["cues"], None, tmp_path / "a")
    assert not m["lulus"], m["lint_ringkas"]
    kode = ke_capcut.main(["--edl", str(proyek["edl"]), "--cues", str(proyek["cues"]), "--out", str(tmp_path / "b")])
    out = capsys.readouterr().out
    assert kode == 1 and "LULUS" not in out, out


@pytest.mark.skipif(not ADA_CAPCUT, reason="capcut-cli (dist/index.js) atau node tidak ada")
def test_f003_cek_menolak_source_timerange_digeser(proyek, tmp_path):
    edl = muat_edl(proyek["edl"])
    gaya = json.loads((EKSPOR / "gaya_subtitle_albertusaxel.json").read_text())
    m = ke_capcut.ekspor(proyek["edl"], proyek["cues"], None, tmp_path)
    assert m["lulus"], (m["cek"], m.get("lint_galat"))
    _, harapan = ke_capcut.bangun_spec(edl, muat_cues(proyek["cues"]), None, gaya)
    p = Path(m["draft"]) / "draft_content.json"
    asli = p.read_text()
    for trek in ("Video", "VO", "SFX 1"):
        d = json.loads(asli)
        seg = next(tr for tr in d["tracks"] if tr.get("name") == trek)["segments"][0]
        seg["source_timerange"]["start"] += int(3 / FPS * 1_000_000)          # in-point sumber +3 frame
        p.write_text(json.dumps(d))
        assert ke_capcut.cek_draft(Path(m["draft"]), harapan, edl.fps)["galat"], f"{trek}: source_timerange digeser lolos"
    p.write_text(asli)


# --- F007 ke_otio (VO, in-point cue, ID kembar, sample rate) dan ke_ae_jsx (DOF, roll, lapis 3D)

def _xml_ubah_clip(xml_teks, nama, fn):
    root = ET.fromstring(xml_teks)
    for audio in root.iter("audio"):
        for tr in audio.findall("track"):
            for ci in tr.findall("clipitem"):
                if ci.findtext("name") == nama:
                    fn(tr, ci)
                    return ET.tostring(root, encoding="unicode")
    raise AssertionError(f"clipitem {nama} tidak ada")


def _geser(ci, tag, d):
    e = ci.find(tag); e.text = str(int(e.text) + d)


@pytest.mark.parametrize("kasus", ["vo_geser", "vo_hilang", "cue_in_geser"])
def test_f007_cek_baca_ulang_vo_dan_inpoint_cue(proyek, hasil_otio, tmp_path, kasus):
    m, _ = hasil_otio
    xml = Path(m["berkas"]["xml"]).read_text()
    if kasus == "vo_geser":
        rusak = _xml_ubah_clip(xml, "VO", lambda tr, ci: (_geser(ci, "start", 3), _geser(ci, "end", 3)))
    elif kasus == "vo_hilang":
        rusak = _xml_ubah_clip(xml, "VO", lambda tr, ci: tr.remove(ci))
    else:
        rusak = _xml_ubah_clip(xml, "c1", lambda tr, ci: (_geser(ci, "in", 3), _geser(ci, "out", 3)))
    p = tmp_path / f"{kasus}.xml"; p.write_text(rusak)
    edl = muat_edl(proyek["edl"])
    _, harapan, _ = ke_otio.bangun_timeline(edl, muat_cues(proyek["cues"]), muat_events(proyek["events"]), None)
    assert ke_otio.cek_baca_ulang(Path(m["berkas"]["xml"]), harapan, edl.fps)["galat"] == []   # kontrol positif
    galat = ke_otio.cek_baca_ulang(p, harapan, edl.fps)["galat"]
    harap = {"vo_geser": "VO", "vo_hilang": "VO", "cue_in_geser": "cue c1"}[kasus]
    assert any(g.startswith(harap) for g in galat), f"{kasus} lolos cek baca ulang: {galat}"


@pytest.mark.parametrize("ubah", [
    lambda e, c: e["klip"][1].update({"id": "k01"}),                        # klip kembar
    lambda e, c: c["cues"][1].update({"id": "c1"}),                         # cue kembar
    lambda e, c: c["cues"][0].update({"id": "k02"}),                        # cue = id klip
    lambda e, c: c["cues"][0].update({"id": "VO"}),                         # cue = VO
])
def test_f007_id_kembar_ditolak(proyek, tmp_path, ubah):
    e = json.loads(Path(proyek["edl"]).read_text()); c = json.loads(Path(proyek["cues"]).read_text())
    ubah(e, c)
    d = Path(proyek["edl"]).parent
    pe, pc = d / f"kembar_{tmp_path.name}_edl.json", d / f"kembar_{tmp_path.name}_cues.json"
    pe.write_text(json.dumps(e)); pc.write_text(json.dumps(c))
    try:
        with pytest.raises(EksporGagal, match="kembar"):
            ke_otio.ekspor(pe, pc, None, tmp_path / "o")
    finally:
        pe.unlink(); pc.unlink()


def test_f007_sample_rate_dari_media(proyek, tmp_path):
    import soundfile as sf
    d = Path(proyek["edl"]).parent
    sf.write(str(tmp_path / "vo44.wav"), np.zeros((44100 * 6, 2), dtype=np.float32), 44100, subtype="PCM_16")
    e = json.loads(Path(proyek["edl"]).read_text())
    e["vo"]["berkas"] = str(tmp_path / "vo44.wav")
    pe = d / f"sr_{tmp_path.name}_edl.json"; pe.write_text(json.dumps(e))
    try:
        m = ke_otio.ekspor(pe, proyek["cues"], None, tmp_path / "o")
        sr = {}
        for f in ET.parse(m["berkas"]["xml"]).getroot().iter("file"):
            if f.find("pathurl") is not None and f.find(".//samplerate") is not None:
                sr[Path(f.findtext("pathurl")).name] = f.findtext(".//samplerate")
        assert m["lulus"], m["cek"]
        assert sr.get("vo44.wav") == "44100" and sr.get("klik.wav") == "48000", sr   # per berkas, bukan 48000 tetap
    finally:
        pe.unlink()


@pytest.mark.skipif(not ADA_NODE, reason="node tidak ada")
@pytest.mark.parametrize("kanal,ubah", [
    ("rotz", lambda D: [v.__setitem__(0, v[0] + 45) for v in D["kunci"]["rotz"]["v"]]),
    ("fokus", lambda D: [v.__setitem__(0, v[0] + 1000) for v in D["kunci"]["fokus"]["v"]]),
    ("bukaan", lambda D: [v.__setitem__(0, v[0] + 20) for v in D["kunci"]["bukaan"]["v"]]),
    ("blur", lambda D: [v.__setitem__(0, v[0] + 50) for v in D["kunci"]["blur"]["v"]]),
    ("lapis_z", lambda D: D["lapis"][1]["pos"].__setitem__(2, D["lapis"][1]["pos"][2] + 100)),
    ("lapis_rot", lambda D: D["lapis"][1]["rot"].__setitem__(1, D["lapis"][1]["rot"][1] + 10)),
    ("lapis_skala", lambda D: D["lapis"][0].__setitem__("skala", D["lapis"][0]["skala"] * 1.2)),
    ("dof_mati", lambda D: D.__setitem__("dof", False)),
])
def test_f007_cek_jsx_menolak_dof_roll_lapis(tmp_path, kanal, ubah):
    adegan = (EKSPOR / "contoh" / "adegan_demo.json").resolve()
    m = ke_ae_jsx.ekspor(adegan, tmp_path / "ok.jsx")
    s = ke_ae_jsx.sampel(adegan)
    ad = ke_ae_jsx.muat_adegan(adegan)
    teks = Path(m["jsx"]).read_text()
    assert ke_ae_jsx.cek_jsx(Path(m["jsx"]), s, ad, 0.05)["galat"] == []
    baris = next(b for b in teks.splitlines() if b.startswith("var D = "))
    D = json.loads(baris[len("var D = "):-1])
    ubah(D)
    p = tmp_path / f"{kanal}.jsx"; p.write_text(teks.replace(baris, "var D = " + json.dumps(D) + ";"))
    assert ke_ae_jsx.cek_jsx(p, s, ad, 0.05)["galat"], f"{kanal} diubah tapi cek_jsx lulus"
