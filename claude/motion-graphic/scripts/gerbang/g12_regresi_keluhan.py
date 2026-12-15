#!/usr/bin/env python3
"""G12 alat ukur regresi keluhan (E-sound-transisi.md §6.4 G12): setiap keluhan yang pernah disampaikan diuji ulang
pada render INI, frame demi frame, dan diputus oleh editor.

Kenapa: di R12/R13 keluhan "flash di 36 dtk" sudah disampaikan, render berikutnya dikirim tanpa ada yang menonton
ulang detik itu; frame_audit c04 tetap "(belum diperiksa)". Angka otomatis tidak bisa memutus keluhan rasa; yang
bisa diukur adalah apakah tiap keluhan SUDAH ditonton ulang dan diputus untuk render yang sama (md5).

Masukan `keluhan.json` di folder proyek (format: spec/schema/bukti-indera.schema.json#/$defs/berkasKeluhan):
  {"versi": 1, "keluhan": [{"id": "K01", "t": 36.2, "teks": "flash putih tiba-tiba", "dari": "Irfan", "rentang_dtk": 0.5}]}
Opsional per keluhan: "atribut", "tafsir", "acuan" (references/revisi-orkestrasi.md §3); bila ada, ditulis di VERDICT
supaya putusan dinilai terhadap acuan itu. Tidak mengubah status maupun kode keluar.
Tidak ada keluhan = tulis {"versi": 1, "keluhan": []} (berkas tetap wajib, supaya "tidak ada" adalah keputusan).

Per keluhan alat ini menulis `<keluar>/<id>_<t>s/`:
  strip.jpg   semua frame t +- rentang pada fps asli render (fps dari ffprobe; render 24 fps = 24 frame per dtk),
              frame terdekat t diberi bingkai merah;
  strip.json  ikatan strip ke render: {"render_md5", "strip_md5", "frame", "t0", "t1", "fps"}. serah_gate menolak keluhan
              yang strip-nya hilang, bukan JPEG, 0 frame, lebih tua dari render, atau tidak terikat md5 render ini
              (temuan A2/B2 F001 putaran 2: VERDICT tulisan tangan tanpa strip sempat diterima);
  VERDICT.md  templat terikat `MD5_RENDER:`; editor menulis apa yang terlihat lalu `PUTUSAN: TERATASI` atau
              `PUTUSAN: BELUM TERATASI`. VERDICT dengan md5 lain dipindah ke VERDICT.prev.md (basi, diperiksa ulang).
Keluhan yang jendelanya (t +- rentang) jatuh di luar durasi render (revisi memangkas video) TIDAK TERUKUR: tidak ada strip,
status `di_luar_durasi`, hasil DI LUAR TARGET. Petakan ulang `t` di keluhan.json ke timeline render ini lalu ukur ulang;
alat tidak menebak frame penggantinya (temuan A2 F004 putaran 2: dulu crash IndexError).
Dalam target hanya bila SEMUA keluhan berputusan TERATASI untuk md5 render ini dan bercatatan. --frame-audit
menambahkan status potongan frame_audit yang menutup tiap timestamp (angka pendukung, bukan syarat).

Pakai:  python3 g12_regresi_keluhan.py render.mp4 --keluhan proyek/keluhan.json [--keluar dir] [--frame-audit dir] [--json out]
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET · 2 alat/masukan tidak ada.
"""
import argparse, glob, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import baca_frame, fmt_t, md5, probe, putusan, tulis_lembar, wajib_alat  # noqa: E402

TEMPLAT = """# VERDICT keluhan {id} @ {tt}
MD5_RENDER: {md5}
KELUHAN: {teks}
{acuan}STRIP: {strip}

(belum diperiksa)

Tonton strip frame demi frame (dan putar ulang detiknya di pemutar). Tulis yang terlihat dengan kata sendiri:
apakah yang dikeluhkan masih ada, berubah bentuk, atau pindah ke frame lain. Lalu baris terakhir salah satu:
PUTUSAN: TERATASI
PUTUSAN: BELUM TERATASI
"""
ACUAN = "TAFSIR/ACUAN (nilai putusan terhadap ini, bukan terhadap versi lama): "
RE_PUTUSAN = re.compile(r"^PUTUSAN:\s*(TERATASI|BELUM TERATASI)\s*$", re.M)


def baca_keluhan(path):
    d = json.load(open(path, encoding="utf-8"))
    ks = d.get("keluhan") if isinstance(d, dict) else d
    if not isinstance(ks, list):
        raise ValueError("keluhan.json harus {\"keluhan\": [...]}")
    out = []
    for i, k in enumerate(ks):
        if "t" not in k:
            raise ValueError(f"keluhan #{i + 1} tanpa t (dtk)")
        out.append({"id": str(k.get("id") or f"K{i + 1:02d}"), "t": float(k["t"]), "teks": str(k.get("teks", "")).strip(),
                    "dari": k.get("dari"), "rentang": float(k.get("rentang_dtk", 0.5)),
                    **{f: " ".join(str(k[f]).split()) for f in ("atribut", "tafsir", "acuan") if k.get(f)}})
    return out


def baris_acuan(k):
    """Satu baris tafsir + acuan untuk VERDICT; kosong bila keluhan.json tidak memuatnya."""
    isi = [f"{f}: {k[f]}" for f in ("atribut", "tafsir", "acuan") if k.get(f)]
    return ACUAN + " · ".join(isi) + "\n" if isi else ""


def status_verdict(vp, h):
    """(status, putusan, catatan): status kosong | basi | diputus."""
    if not os.path.exists(vp):
        return "kosong", None, ""
    teks = open(vp, encoding="utf-8").read()
    m = re.search(r"^MD5_RENDER:\s*([0-9a-f]+)", teks, re.M)
    if not m or m.group(1) != h:
        return "basi", None, ""
    ps = RE_PUTUSAN.findall(teks)
    # catatan editor = baris di luar templat
    templat = set(l.strip() for l in TEMPLAT.splitlines())
    catatan = [l for l in teks.splitlines() if l.strip() and l.strip() not in templat
               and not re.match(r"^(# VERDICT|MD5_RENDER:|KELUHAN:|STRIP:|PUTUSAN:|TAFSIR/ACUAN \()", l.strip())]
    if "(belum diperiksa)" in teks or len(ps) != 1:
        return "kosong", None, " ".join(catatan)
    return "diputus", ps[0], " ".join(catatan)


def potongan_frame_audit(fa, t):
    for d in sorted(glob.glob(os.path.join(fa, "c*_*-*s"))):
        m = re.search(r"_(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)s$", d)
        if m and float(m.group(1)) <= t < float(m.group(2)) + 1e-6:
            vp = os.path.join(d, "VERDICT.md")
            teks = open(vp, encoding="utf-8").read() if os.path.exists(vp) else ""
            p = re.findall(r"^PUTUSAN:\s*(LULUS|GAGAL)", teks, re.M)
            st = "belum diperiksa" if ("(belum diperiksa)" in teks or not p) else p[-1]
            return os.path.basename(d), st
    return None, "tidak ada potongan"


def tulis_strip(mp4, info, k, keluar, h):
    """Tulis strip.jpg + strip.json (ikatan md5). -> (path strip, jumlah frame); (None, 0) bila jendela di luar durasi."""
    np, cv2 = wajib_alat("numpy", "cv2")
    fps = info["fps"]
    t0 = max(0.0, k["t"] - k["rentang"]); t1 = min(info["durasi"], k["t"] + k["rentang"])
    if t1 - t0 < 0.5 / fps:  # jendela kosong: keluhan setelah akhir render (atau sebelum 0)
        return None, 0
    f0 = int(round(t0 * fps))
    im, lab = [], []
    fpus = int(round(k["t"] * fps))
    for j, g in enumerate(baca_frame(mp4, 320, gray=False, ss=f0 / fps, t=(t1 - t0) + 0.5 / fps)):
        f = f0 + j
        g = g.copy()
        if f == fpus:
            cv2.rectangle(g, (0, 0), (g.shape[1] - 1, g.shape[0] - 1), (255, 40, 40), 4)
        im.append(g); lab.append(f"f{f} {fmt_t(f / fps)}")
    if not im:
        return None, 0
    tulis_lembar(im, lab, keluar, kolom=6)
    with open(os.path.splitext(keluar)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump({"render_md5": h, "strip_md5": md5(keluar), "frame": len(im), "t0": round(t0, 4), "t1": round(t1, 4),
                   "fps": fps, "alat": "g12_regresi_keluhan.py"}, f, ensure_ascii=False, indent=1)
    return keluar, len(im)


def singkirkan_strip_lama(d):
    """strip dari render lain di folder keluhan dipindah ke strip.prev.* (bukan bukti render ini)."""
    for ext in ("jpg", "json"):
        p = os.path.join(d, f"strip.{ext}")
        if os.path.exists(p):
            os.replace(p, os.path.join(d, f"strip.prev.{ext}"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mp4")
    ap.add_argument("--keluhan", required=True, help="keluhan.json proyek")
    ap.add_argument("--keluar", help="folder strip + VERDICT (bawaan: <folder keluhan.json>/qc/keluhan)")
    ap.add_argument("--frame-audit", help="folder audit frame_audit.py (opsional, angka pendukung)")
    ap.add_argument("--json")
    a = ap.parse_args()
    for p in (a.mp4, a.keluhan):
        if not os.path.exists(p):
            print(f"GAGAL: {p} tidak ada" + ("  (tulis {\"versi\": 1, \"keluhan\": []} bila memang tidak ada keluhan)" if p == a.keluhan else ""))
            sys.exit(2)
    wajib_alat("ffmpeg", "numpy", "cv2")
    try:
        ks = baca_keluhan(a.keluhan)
    except (ValueError, json.JSONDecodeError) as e:
        print(f"GAGAL: {a.keluhan}: {e}"); sys.exit(2)
    keluar = a.keluar or os.path.join(os.path.dirname(os.path.abspath(a.keluhan)), "qc", "keluhan")
    info = probe(a.mp4); h = md5(a.mp4)
    hasil = []
    for k in ks:
        d = os.path.join(keluar, f"{k['id']}_{k['t']:07.2f}s")
        os.makedirs(d, exist_ok=True)
        sp, n = tulis_strip(a.mp4, info, k, os.path.join(d, "strip.jpg"), h)
        vp = os.path.join(d, "VERDICT.md")
        if not n:
            singkirkan_strip_lama(d)
            hasil.append({**k, "status": "di_luar_durasi", "putusan": None, "catatan": "", "strip": None, "frame_strip": 0,
                          "verdict": vp, **({"frame_audit": (None, "tidak diukur")} if a.frame_audit else {})})
            continue
        st, pt, cat = status_verdict(vp, h)
        if st == "basi":
            os.replace(vp, os.path.join(d, "VERDICT.prev.md"))
        if st in ("basi",) or not os.path.exists(vp):
            open(vp, "w", encoding="utf-8").write(TEMPLAT.format(id=k["id"], tt=fmt_t(k["t"]), md5=h, teks=k["teks"], acuan=baris_acuan(k), strip=sp))
        x = {**k, "status": st, "putusan": pt, "catatan": cat, "strip": sp, "frame_strip": n, "verdict": vp}
        if a.frame_audit:
            x["frame_audit"] = potongan_frame_audit(a.frame_audit, k["t"])
        hasil.append(x)
    ok = [x for x in hasil if x["status"] == "diputus" and x["putusan"] == "TERATASI" and x["catatan"]]
    baris = [f"g12_regresi_keluhan {a.mp4}",
             f"  md5 {h} · fps {info['fps']:g} (ffprobe) · keluhan: {len(ks)} · diputus TERATASI dengan catatan: {len(ok)}/{len(ks)}"]
    for x in hasil:
        s = {"kosong": "VERDICT KOSONG", "basi": "VERDICT BASI (md5 lain, diperiksa ulang)",
             "di_luar_durasi": f"DI LUAR DURASI render ({fmt_t(info['durasi'])}): TIDAK TERUKUR"}.get(x["status"]) or \
            (f"PUTUSAN {x['putusan']}" + ("" if x["catatan"] else " tanpa catatan tonton"))
        fa = f" · frame_audit {x['frame_audit'][0]}: {x['frame_audit'][1]}" if "frame_audit" in x else ""
        baris.append(f"    {x['id']} @ {fmt_t(x['t'])} \"{x['teks'][:60]}\" · strip {x['frame_strip']} frame · {s}{fa}")
        baris.append(f"       {x['verdict']}")
    saran = []
    for x in hasil:
        if x in ok:
            continue
        if x["status"] == "di_luar_durasi":
            saran.append(f"{x['id']} {fmt_t(x['t'])}: di luar durasi render ({fmt_t(info['durasi'])}), tidak ada frame untuk "
                         "ditonton. Bagian itu mungkin terpotong atau bergeser di revisi: petakan ulang t di keluhan.json ke "
                         "timeline render ini (diff/edl revisi), lalu jalankan ulang. Keluhan yang tidak terukur tetap di luar target.")
        elif x["putusan"] == "BELUM TERATASI":
            saran.append(f"{x['id']} {fmt_t(x['t'])}: keluhan masih terlihat. Perbaiki sumbernya (bukan ditutup efek), render, lalu tonton strip baru.")
        else:
            saran.append(f"{x['id']} {fmt_t(x['t'])}: buka {x['strip']}, tonton frame demi frame dan putar ulang detik itu; "
                         f"tulis yang terlihat dengan kata sendiri di VERDICT.md lalu PUTUSAN. Keluhan tanpa putusan = belum diuji ulang.")
        if x.get("frame_audit") and x["frame_audit"][1] == "belum diperiksa":
            saran.append(f"  potongan frame_audit {x['frame_audit'][0]} yang menutup detik ini juga belum diperiksa.")
    if not ks:
        baris.append("  0 keluhan tercatat (keputusan tertulis di keluhan.json)")
    sys.exit(putusan("g12_regresi_keluhan", len(ok) == len(ks), baris, saran, a.json,
                     {"mp4": a.mp4, "md5": h, "keluhan": hasil}))


if __name__ == "__main__":
    main()
