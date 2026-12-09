#!/usr/bin/env python3
"""ke_ae_jsx.py: adegan netral (kamera-preset + lapis z + gerak) -> skrip ExtendScript .jsx untuk After Effects.

Skrip yang dihasilkan (File > Scripts > Run Script File di AE) membuat:
  - comp (lebar x tinggi, fps, durasi dari adegan)
  - lapis 3D: solid / teks / berkas (gambar atau video), posisi [W/2+x, H/2+y, z], rotasi, skala (kompensasi z),
    anchor di tengah
  - kamera DUA SIMPUL (auto-orient ke Point of Interest), Zoom dari lensa mm (zoom = W/2 / tan(AoV/2),
    AoV = 2 atan(film/2/lensa)), Depth of Field (fokus, aperture, blur level) bila bukaan > 0
  - keyframe kamera: posisi, POI, zoom, Z rotation, fokus, aperture, blur. Disampel per frame dari
    adaptor/inti/kamera_inti.js (lewat _sampel_kamera.js, node) lalu dirampingkan (Ramer-Douglas-Peucker) dengan
    toleransi --toleransi px; interpolasi LINEAR. Kurva asli (bezier, log zoom) jadi rangkaian kunci linear.
  - marker di lapis kamera per gerak (kode preset, nama, potong) dan marker comp dari adegan.marker
Matematika kamera TIDAK ditulis ulang di sini: satu sumber = kamera_inti.js.

Pakai: ke_ae_jsx.py adegan.json --out adegan.jsx [--toleransi 0.05] [--cek]
--cek: node --check atas .jsx (dibungkus fungsi) + jalankan .jsx di tiruan objek AE (_tiruan_ae.js) dan bandingkan
       SEMUA kanal kamera yang ditulis dengan sampel kamera per frame: posisi, POI, zoom, Z rotation (roll), dan bila DOF
       aktif fokus, aperture, blur level (selisih maks per kanal dilaporkan; > toleransi kanal x2 = gagal); juga
       lapis 3D (posisi, rotasi, skala kompensasi z, in/out) terhadap adegan.
Kode keluar: 0 lulus, 1 cek gagal, 2 input rusak.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_netral import EksporGagal, PasangDulu, angka, baca_json, cetak_galat  # noqa: E402

DIR = Path(__file__).resolve().parent
JENIS = ("solid", "teks", "berkas")


def aov_deg(lensa_mm: float, film_mm: float = 36.0) -> float:
    """Sudut pandang horizontal AE (derajat). 50 mm / film 36 mm -> 39,598 derajat."""
    return 2 * math.degrees(math.atan(film_mm / 2 / lensa_mm))


def zoom_px(lensa_mm: float, lebar: int, film_mm: float = 36.0) -> float:
    return (lebar / 2) / math.tan(math.radians(aov_deg(lensa_mm, film_mm)) / 2)


def rdp(titik: list[tuple[float, list[float]]], tol: float) -> list[int]:
    """Ramer-Douglas-Peucker pada deret (t, vektor). Kembalikan indeks yang dipertahankan."""
    if len(titik) <= 2:
        return list(range(len(titik)))
    keep = {0, len(titik) - 1}
    tumpuk = [(0, len(titik) - 1)]
    while tumpuk:
        a, b = tumpuk.pop()
        ta, va = titik[a]; tb, vb = titik[b]
        dmax, imax = -1.0, -1
        for i in range(a + 1, b):
            ti, vi = titik[i]
            u = (ti - ta) / (tb - ta) if tb > ta else 0
            d = max(abs(vi[k] - (va[k] + (vb[k] - va[k]) * u)) for k in range(len(vi)))
            if d > dmax:
                dmax, imax = d, i
        if dmax > tol:
            keep.add(imax)
            tumpuk += [(a, imax), (imax, b)]
    return sorted(keep)


def muat_adegan(path: Path) -> dict:
    d = baca_json(path, "adegan")
    for k in ("lebar", "tinggi", "fps", "durasi"):
        angka(d.get(k), f"adegan.{k}", 1e-6)
    if not isinstance(d.get("lapis", []), list):
        raise EksporGagal("adegan.lapis harus daftar")
    nama = set()
    for i, L in enumerate(d.get("lapis", [])):
        if L.get("jenis") not in JENIS:
            raise EksporGagal(f"adegan.lapis[{i}].jenis harus salah satu {JENIS}, didapat {L.get('jenis')!r}")
        if not L.get("nama") or L["nama"] in nama:
            raise EksporGagal(f"adegan.lapis[{i}].nama kosong atau kembar")
        nama.add(L["nama"])
        for k in ("x", "y", "z", "rx", "ry", "rz"):
            if k in L:
                angka(L[k], f"adegan.lapis[{i}].{k}")
        if L["jenis"] == "berkas":
            p = Path(L.get("berkas", ""))
            if not p.is_absolute():
                p = (path.parent / p).resolve()
            if not p.is_file():
                raise EksporGagal(f"adegan.lapis[{i}].berkas tidak ada: {p}")
            L["berkas"] = str(p)
    for i, g in enumerate((d.get("kamera") or {}).get("gerak", [])):
        if "kunci" not in g:
            if not g.get("preset"):
                raise EksporGagal(f"adegan.kamera.gerak[{i}]: 'preset' atau 'kunci' wajib")
            angka(g.get("mulai"), f"adegan.kamera.gerak[{i}].mulai", 0)
    return d


def sampel(path: Path) -> dict:
    if not shutil.which("node"):
        raise PasangDulu("node", "pasang Node >= 18 (dibutuhkan untuk kamera_inti.js)")
    r = subprocess.run(["node", str(DIR / "_sampel_kamera.js"), str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        pesan = r.stderr.strip().splitlines()
        inti = next((x for x in pesan if x.startswith("Error")), pesan[-1] if pesan else "?")
        raise EksporGagal(f"kamera_inti menolak adegan: {inti}")
    return json.loads(r.stdout)


def _js(v) -> str:
    return json.dumps(v, ensure_ascii=False)


def _hex_rgb(h: str) -> list[float]:
    h = h.lstrip("#")
    if len(h) != 6:
        raise EksporGagal(f"warna harus #RRGGBB: #{h}")
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]


def toleransi_kanal(tol: float) -> dict:
    """Toleransi perampingan RDP per kanal (satu sumber untuk bangun_jsx dan cek_jsx)."""
    return {"pos": tol, "poi": tol, "zoom": tol, "rotz": 0.01, "fokus": tol, "bukaan": 0.01, "blur": 0.1}


def harapan_lapis(ad: dict, s: dict) -> list[dict]:
    """Transform lapis 3D yang harus tertulis di .jsx (dipakai bangun_jsx dan cek_jsx)."""
    W, H, dur = ad["lebar"], ad["tinggi"], ad["durasi"]
    out = []
    for L, info in zip(ad.get("lapis", []), s["lapis"]):
        sk = round(info["skala"] * 100, 4)
        out.append({"nama": L["nama"], "posisi": [W / 2 + L.get("x", 0), H / 2 + L.get("y", 0), L.get("z", 0)],
                    "rotasi": [L.get("rx", 0), L.get("ry", 0), L.get("rz", 0)], "skala": [sk, sk, sk],
                    "masuk": L.get("mulai", 0), "keluar": L.get("selesai", dur)})
    return out


def bangun_jsx(ad: dict, s: dict, tol: float) -> tuple[str, dict]:
    W, H, fps, dur = ad["lebar"], ad["tinggi"], ad["fps"], ad["durasi"]
    ox, oy = W / 2, H / 2
    fr = s["frame"]
    ts = [f["t"] for f in fr]
    kanal = {
        "pos": [[f["C"][0] + ox, f["C"][1] + oy, f["C"][2]] for f in fr],
        "poi": [[f["POI"][0] + ox, f["POI"][1] + oy, f["POI"][2]] for f in fr],
        "zoom": [[f["Z"]] for f in fr],
        "rotz": [[-f["roll"]] for f in fr],  # roll kamera_inti (+ = isi searah jarum jam) = kamera AE berputar berlawanan
        "fokus": [[f["fokus"]] for f in fr],
        "bukaan": [[f["bukaan"]] for f in fr],
        "blur": [[f["blur"]] for f in fr],
    }
    toleransi = toleransi_kanal(tol)
    kunci = {}
    for k, v in kanal.items():
        if max(max(abs(x[i] - v[0][i]) for i in range(len(x))) for x in v) < 1e-9:
            kunci[k] = {"t": [0.0], "v": [v[0]]}  # konstan: satu nilai
            continue
        idx = rdp(list(zip(ts, v)), toleransi[k])
        kunci[k] = {"t": [round(ts[i], 6) for i in idx], "v": [[round(x, 4) for x in v[i]] for i in idx]}
    dof = any(f["bukaan"] > 0 for f in fr)
    lapis = []
    for L, info in zip(ad.get("lapis", []), s["lapis"]):
        e = {"nama": L["nama"], "jenis": L["jenis"], "pos": [ox + L.get("x", 0), oy + L.get("y", 0), L.get("z", 0)],
             "rot": [L.get("rx", 0), L.get("ry", 0), L.get("rz", 0)], "skala": round(info["skala"] * 100, 4),
             "lebar": int(L.get("lebar", W)), "tinggi": int(L.get("tinggi", H)), "warna": _hex_rgb(L.get("warna", "#FFFFFF")),
             "teks": L.get("teks", ""), "ukuran": L.get("ukuran", 96), "font": L.get("font", ""), "berkas": L.get("berkas", ""),
             "mulai": L.get("mulai", 0), "selesai": L.get("selesai", dur)}
        lapis.append(e)
    marker_kam = [{"t": g["mulai"], "teks": f"{g['kode']} {g['nama']}" + (f" | potong {g['potong']:.3f}" if g.get("potong") is not None else "")}
                  for g in s["gerakan"]]
    marker_comp = [{"t": float(m["t"]), "teks": str(m.get("teks") or m.get("nama", ""))} for m in ad.get("marker", [])]
    data = {"nama": ad.get("nama", "adegan_mg"), "W": W, "H": H, "fps": fps, "dur": dur, "kunci": kunci, "dof": dof,
            "lapis": lapis, "marker_kam": marker_kam, "marker_comp": marker_comp}
    jsx = TEMPLAT.replace("/*DATA*/", "var D = " + _js(data) + ";")
    ringkas = {k: len(v["t"]) for k, v in kunci.items()}
    return jsx, {"kunci_per_properti": ringkas, "frame_sampel": len(fr), "dof": dof, "lapis": len(lapis),
                 "aov_deg0": s["aov_deg0"], "zoom_px0": s["zoom_px0"], "gerakan": s["gerakan"]}


# ExtendScript (ES3): tanpa let/const/arrow/JSON. Data disuntik sebagai literal objek.
TEMPLAT = r"""// Dibuat oleh claude/motion-graphic/alat/ekspor/ke_ae_jsx.py dari adegan netral. Jalankan: File > Scripts > Run Script File.
// Kamera dua simpul + lensa + DOF + keyframe disampel dari adaptor/inti/kamera_inti.js. Aman diedit setelah jadi.
(function () {
/*DATA*/
  function prop(grup, nama) { var p = grup.property(nama); if (!p) { throw new Error("properti tidak ada: " + nama); } return p; }
  function pasang(p, k) {
    if (k.t.length === 1) { p.setValue(k.v[0].length === 1 ? k.v[0][0] : k.v[0]); return; }
    var nilai = [];
    for (var i = 0; i < k.v.length; i++) { nilai.push(k.v[i].length === 1 ? k.v[i][0] : k.v[i]); }
    p.setValuesAtTimes(k.t, nilai);
    for (var j = 1; j <= p.numKeys; j++) { p.setInterpolationTypeAtKey(j, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR); }
  }
  app.beginUndoGroup("MG ekspor: " + D.nama);
  var comp = app.project.items.addComp(D.nama, D.W, D.H, 1.0, D.dur, D.fps);
  // lapis dari belakang ke depan (urutan tumpuk 2D tidak berpengaruh pada lapis 3D, hanya kerapian panel)
  for (var i = 0; i < D.lapis.length; i++) {
    var L = D.lapis[i], ly;
    if (L.jenis === "solid") {
      ly = comp.layers.addSolid(L.warna, L.nama, L.lebar, L.tinggi, 1.0, D.dur);
    } else if (L.jenis === "teks") {
      ly = comp.layers.addText(L.teks);
      var tp = ly.property("Source Text"), td = tp.value;
      td.fontSize = L.ukuran; td.fillColor = L.warna; td.justification = ParagraphJustification.CENTER_JUSTIFY;
      if (L.font) { td.font = L.font; }
      tp.setValue(td);
      ly.name = L.nama;
    } else {
      var item = app.project.importFile(new ImportOptions(new File(L.berkas)));
      ly = comp.layers.add(item);
      ly.name = L.nama;
    }
    ly.threeDLayer = true;
    var tr = ly.property("ADBE Transform Group");
    if (L.jenis === "teks") {
      var r = ly.sourceRectAtTime(0, false);
      prop(tr, "ADBE Anchor Point").setValue([r.left + r.width / 2, r.top + r.height / 2, 0]);
    }
    prop(tr, "ADBE Position").setValue(L.pos);
    prop(tr, "ADBE Rotate X").setValue(L.rot[0]);
    prop(tr, "ADBE Rotate Y").setValue(L.rot[1]);
    prop(tr, "ADBE Rotate Z").setValue(L.rot[2]);
    prop(tr, "ADBE Scale").setValue([L.skala, L.skala, L.skala]);
    ly.inPoint = L.mulai; ly.outPoint = L.selesai;
  }
  var cam = comp.layers.addCamera("Kamera MG", [D.W / 2, D.H / 2]);
  cam.autoOrient = AutoOrientType.CAMERA_OR_POINT_OF_INTEREST;   // dua simpul: kamera menghadap POI
  var ct = cam.property("ADBE Transform Group");
  pasang(prop(ct, "ADBE Position"), D.kunci.pos);
  pasang(prop(ct, "ADBE Anchor Point"), D.kunci.poi);             // Anchor Point kamera = Point of Interest
  pasang(prop(ct, "ADBE Rotate Z"), D.kunci.rotz);
  var co = cam.property("ADBE Camera Options Group");
  pasang(prop(co, "ADBE Camera Zoom"), D.kunci.zoom);
  if (D.dof) {
    prop(co, "ADBE Camera Depth of Field").setValue(1);
    pasang(prop(co, "ADBE Camera Focus Distance"), D.kunci.fokus);
    pasang(prop(co, "ADBE Camera Aperture"), D.kunci.bukaan);
    pasang(prop(co, "ADBE Camera Blur Level"), D.kunci.blur);
  }
  for (var m = 0; m < D.marker_kam.length; m++) { cam.property("Marker").setValueAtTime(D.marker_kam[m].t, new MarkerValue(D.marker_kam[m].teks)); }
  for (var n = 0; n < D.marker_comp.length; n++) { comp.markerProperty.setValueAtTime(D.marker_comp[n].t, new MarkerValue(D.marker_comp[n].teks)); }
  comp.openInViewer();
  app.endUndoGroup();
})();
"""


def cek_jsx(jsx_path: Path, s: dict, ad: dict, tol: float) -> dict:
    hasil = {"node_check": None, "tiruan": None, "galat": []}
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "cek.js"
        js.write_text("function __bungkus__(){\n" + jsx_path.read_text(encoding="utf-8") + "\n}\n", encoding="utf-8")
        r = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True)
        hasil["node_check"] = {"exit": r.returncode, "stderr": r.stderr[-500:]}
        if r.returncode != 0:
            hasil["galat"].append("node --check gagal")
            return hasil
    r = subprocess.run(["node", str(DIR / "_tiruan_ae.js"), str(jsx_path)], capture_output=True, text=True)
    if r.returncode != 0:
        hasil["galat"].append("jsx gagal di tiruan AE: " + r.stderr[-400:])
        return hasil
    rek = json.loads(r.stdout)
    hasil["tiruan"] = {"comp": rek["comp"], "lapis": len(rek["lapis"]), "kamera_autoOrient": rek["kamera"]["autoOrient"],
                       "jumlah_kunci": {k: len(v) for k, v in rek["kamera"]["kunci"].items()}, "marker_kamera": rek["kamera"]["marker"]}
    # bandingkan nilai kunci yang ditulis (interpolasi linear) dengan sampel per frame
    off = [s["lebar"] / 2, s["tinggi"] / 2, 0]
    tk = toleransi_kanal(tol)
    acuan = {"ADBE Position": (lambda f: [f["C"][i] + off[i] for i in range(3)], tk["pos"]),
             "ADBE Anchor Point": (lambda f: [f["POI"][i] + off[i] for i in range(3)], tk["poi"]),
             "ADBE Camera Zoom": (lambda f: [f["Z"]], tk["zoom"]),
             "ADBE Rotate Z": (lambda f: [-f["roll"]], tk["rotz"])}
    dof = any(f["bukaan"] > 0 for f in s["frame"])
    if dof:
        acuan.update({"ADBE Camera Focus Distance": (lambda f: [f["fokus"]], tk["fokus"]),
                      "ADBE Camera Aperture": (lambda f: [f["bukaan"]], tk["bukaan"]),
                      "ADBE Camera Blur Level": (lambda f: [f["blur"]], tk["blur"])})
        if rek["kamera"].get("dof") != 1:
            hasil["galat"].append("Depth of Field kamera tidak diaktifkan padahal adegan memakai bukaan > 0")
    dev = {}
    for nama, (fn, tol_k) in acuan.items():
        keys = rek["kamera"]["kunci"].get(nama) or []
        if not keys:
            hasil["galat"].append(f"kunci {nama} tidak tertulis"); continue
        kt = [k[0] for k in keys]; kv = [k[1] if isinstance(k[1], list) else [k[1]] for k in keys]
        mx = 0.0
        for f in s["frame"]:
            t = f["t"]
            if len(kt) == 1:
                v = kv[0]
            else:
                j = max(0, min(len(kt) - 2, next((i for i in range(len(kt) - 1) if kt[i + 1] >= t - 1e-9), len(kt) - 2)))
                u = 0 if kt[j + 1] == kt[j] else (t - kt[j]) / (kt[j + 1] - kt[j])
                u = min(max(u, 0), 1)
                v = [kv[j][i] + (kv[j + 1][i] - kv[j][i]) * u for i in range(len(kv[j]))]
            a = fn(f)
            mx = max(mx, max(abs(v[i] - a[i]) for i in range(len(a))))
        dev[nama] = round(mx, 4)
        if mx > tol_k * 2 + 1e-3:
            hasil["galat"].append(f"{nama} menyimpang {mx:.4f} > {tol_k * 2}")
    hasil["deviasi_maks"] = dev
    # lapis 3D: urutan, nama, 3D, posisi, rotasi, skala (kompensasi z), in/out persis seperti adegan
    harap = harapan_lapis(ad, s)
    lap = rek.get("lapis", [])
    if [L["nama"] for L in lap] != [L["nama"] for L in harap]:
        hasil["galat"].append(f"lapis {[L['nama'] for L in lap]} != adegan {[L['nama'] for L in harap]}")
    dev_lapis = 0.0
    for L, h in zip(lap, harap):
        if not L.get("tigaD"):
            hasil["galat"].append(f"lapis {h['nama']} bukan 3D")
        for k in ("posisi", "rotasi", "skala"):
            v = L.get(k)
            if not isinstance(v, list) or len(v) != len(h[k]):
                hasil["galat"].append(f"lapis {h['nama']}.{k} tidak tertulis"); continue
            d = max(abs(float(v[i]) - h[k][i]) for i in range(len(v)))
            dev_lapis = max(dev_lapis, d)
            if d > 1e-3:
                hasil["galat"].append(f"lapis {h['nama']}.{k} menyimpang {d:.4f} ({v} != {h[k]})")
        for k in ("masuk", "keluar"):
            if abs(float(L.get(k) or 0) - h[k]) > 1e-6:
                hasil["galat"].append(f"lapis {h['nama']}.{k} {L.get(k)} != {h[k]}")
    hasil["deviasi_lapis_maks"] = round(dev_lapis, 6)
    if not rek["kamera"].get("interp_linear"):
        hasil["galat"].append("ada kunci kamera tanpa interpolasi LINEAR (perampingan RDP mengandaikan linear)")
    if rek["kamera"]["autoOrient"] != "CAMERA_OR_POINT_OF_INTEREST":
        hasil["galat"].append("kamera bukan dua simpul")
    return hasil


def ekspor(adegan_p, out_p, tol=0.05, cek=False) -> dict:
    adegan_p = Path(adegan_p).resolve()
    ad = muat_adegan(adegan_p)
    s = sampel(adegan_p)
    jsx, info = bangun_jsx(ad, s, tol)
    out_p = Path(out_p); out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(jsx, encoding="utf-8")
    m = {"alat": "alat/ekspor/ke_ae_jsx.py", "jsx": str(out_p), **info, "toleransi_px": tol,
         "aov_cek_python": round(aov_deg(ad.get("kamera", {}).get("awal", {}).get("lensa", 50), s["film_mm"]), 4)}
    if cek:
        m["cek"] = cek_jsx(out_p, s, ad, tol)
        m["lulus"] = not m["cek"]["galat"]
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("adegan"); ap.add_argument("--out", required=True)
    ap.add_argument("--toleransi", type=float, default=0.05, help="toleransi perampingan kunci (px / unit properti)")
    ap.add_argument("--cek", action="store_true")
    a = ap.parse_args(argv)
    try:
        m = ekspor(a.adegan, a.out, a.toleransi, a.cek)
    except EksporGagal as e:
        cetak_galat(e); return 2
    print(json.dumps({k: v for k, v in m.items() if k != "gerakan"}, ensure_ascii=False, indent=1))
    if a.cek:
        print("LULUS" if m["lulus"] else "GAGAL: " + "; ".join(m["cek"]["galat"]))
        return 0 if m["lulus"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
