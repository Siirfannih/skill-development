#!/usr/bin/env python3
"""ke_pustaka.py: fase 5 pabrik. Komponen Remotion yang lolos pabrik -> adaptor HyperFrames + preset pustaka.

Pabrik tetap menghasilkan komponen Remotion (fase 1-4). Fase 5 menurunkan adaptor HyperFrames lewat skill
remotion-to-hyperframes (lint -> terjemah -> diff frame-per-frame), lalu mendaftarkan preset ke pustaka/INDEX.json.
Sumber kebenaran preset = pustaka/preset/<id>.json; komponen Remotion dan adaptor HF sama-sama turunan.

  ke_pustaka.py rangka <Nama> --id <preset-id> [--r2h <folder skill>]
      1. lint_source.py skill r2h pada kandidat/<Nama>/<Nama>.tsx -> pustaka/hyperframes/<id>/r2h-lint.json
         (blocker = jangan diterjemahkan otomatis; perbaiki komponen atau pakai pola interop skill)
      2. rangka pustaka/hyperframes/<id>/index.html: props zod -> data-composition-variables (nama, tipe, bawaan dari
         .default() atau `p.<prop> ?? <angka>`), GSAP 3.15.0 ber-SRI, timeline kosong terdaftar, wrapper data-mg-segmen
      3. TRANSLATION_NOTES.md berisi hasil lint + daftar langkah yang masih harus dikerjakan
     Sesudahnya: terjemahkan mekanik (skill r2h), beri data-mg-kelas pada tween berbunyi, jalankan
     `npx hyperframes@<adaptor/hyperframes/VERSI> diff <render-remotion.mp4> pustaka/hyperframes/<id>` (tier T2: mean >= 0,95)
     dan simpan summary.json.

  ke_pustaka.py daftar <Nama> --id <preset-id> [--diff summary.json] [--kelas KELAS ...] [--kategori K]
      Spec kandidat (asal "pabrik") dari registry.json + variabel adaptor HF + lint r2h + skor diff, didaftarkan lewat
      pustaka/indeks.py tambah (skema + cek silang). Status siap hanya sesudah demo dirender (pustaka/render_demo.sh).
      Bukti diff ikut repo: summary.json disalin ke pustaka/bukti/diff/<id>.summary.json (bila belum di sana) dan
      diff.log/r2h_lint.log ditulis relatif terhadap claude/motion-graphic, sama dengan kontrak pustaka/indeks.py cek.
      r2h-lint.json yang galat (blockers < 0: lint_source.py tidak jalan) ditolak, bukan dicatat sebagai 0 blocker.

Keluar 0 berhasil, 1 gagal, 2 alat tidak ada (PASANG DULU).
"""
import argparse, json, os, re, shutil, subprocess, sys

PABRIK = os.path.dirname(os.path.abspath(__file__))
MG = os.path.dirname(PABRIK)
sys.path.insert(0, os.path.join(MG, "pustaka"))
import indeks  # noqa: E402

R2H_BAWAAN = os.path.expanduser("~/.claude/skills/remotion-to-hyperframes")
GSAP_CDN = ('<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js" '
            'integrity="sha384-XmJ9SoHtVOHoQUcKvFAzVXwdkKo1Ie3bhmSoIAkcdsHGaIrVJIkmozyq0FJeb/Ly" crossorigin="anonymous"></script>')
PERAN_WARNA = {"latar", "permukaan", "tinta", "redup", "aksen", "aksen2", "teks", "bayang", "warna"}
KATEGORI = {"tipografi": "teks", "gerak_kamera": "kamera", "transisi": "transisi", "ui": "ui", "latar": "latar"}


def blok_kurung(s, i):
    """s[i] == '(' -> indeks penutupnya."""
    d = 0
    for j in range(i, len(s)):
        d += s[j] == "("
        d -= s[j] == ")"
        if d == 0:
            return j
    return -1


def anggota_objek(isi):
    """Pisah 'a: z.x(), b: z.object({...})' tingkat atas -> [(nama, ekspresi)]."""
    isi = re.sub(r"/\*.*?\*/|//[^\n]*", "", isi, flags=re.S)
    out, d, awal = [], 0, 0
    for j, c in enumerate(isi + ","):
        d += c in "([{"
        d -= c in ")]}"
        if c == "," and d == 0:
            bag = isi[awal:j].strip()
            awal = j + 1
            m = re.match(r"(\w+)\s*:\s*(.+)", bag, re.S)
            if m:
                out.append((m.group(1), m.group(2).strip()))
    return out


def props_zod(src, nama):
    m = re.search(r"export\s+const\s+%sPropsSchema\s*=\s*z\.object\(" % re.escape(nama), src)
    if not m:
        return None
    a = m.end() - 1
    z = blok_kurung(src, a)
    isi = src[a + 1:z].strip()
    isi = isi[1:-1] if isi.startswith("{") else isi
    cadangan = dict(re.findall(r"\bp\.(\w+)\s*\?\?\s*(-?[\d.]+)", src))
    var = []

    def satu(nama_v, ekspr, induk=None):
        if ekspr.startswith("z.object("):
            dalam = ekspr[len("z.object("):blok_kurung(ekspr, len("z.object"))].strip()
            for n2, e2 in anggota_objek(dalam[1:-1] if dalam.startswith("{") else dalam):
                satu("%s_%s" % (nama_v, n2), e2, nama_v)
            return
        v = {"id": nama_v, "label": nama_v.replace("_", " ")}
        dflt = re.search(r"\.default\((.+?)\)\s*$", ekspr)
        dasar = re.split(r"\.(?:optional|default|min|max|int|nullable)\(", ekspr)[0]
        kunci = nama_v.split("_")[-1]
        if dasar.startswith("z.number"):
            v["type"] = "number"
            v["default"] = float(dflt.group(1)) if dflt else float(cadangan.get(nama_v, 0))
        elif dasar.startswith("z.boolean"):
            v["type"] = "boolean"
            v["default"] = dflt.group(1).strip() == "true" if dflt else False
        elif dasar.startswith("z.enum"):
            pil = re.findall(r"['\"]([^'\"]+)['\"]", dasar)
            v["type"] = "enum"
            v["options"] = [{"value": p, "label": p} for p in pil]
            v["default"] = dflt.group(1).strip("'\" ") if dflt else (pil[0] if pil else "")
        elif dasar.startswith("z.string") and (kunci in PERAN_WARNA or induk == "tokens" and kunci != "huruf"):
            v["type"] = "color"
            v["default"] = "#FFFFFF"
        elif dasar.startswith("z.string"):
            v["type"] = "string"
            v["default"] = dflt.group(1).strip("'\" ") if dflt else ""
        else:  # array / union / lainnya -> JSON sebagai teks
            v["type"] = "string"
            v["default"] = "[]" if dasar.startswith("z.array") else ""
            v["label"] += " (JSON)"
        var.append(v)

    for n, e in anggota_objek(isi):
        satu(n, e)
    return var


def lint_r2h(r2h, tsx):
    skrip = os.path.join(r2h, "scripts", "lint_source.py")
    if not os.path.isfile(skrip):
        return None
    r = subprocess.run([sys.executable, skrip, tsx, "--json"], capture_output=True, text=True, cwd=MG)
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"blockers": -1, "warnings": -1, "findings": [], "galat": r.stderr[-400:]}


def rangka(a):
    tsx = os.path.join(PABRIK, "kandidat", a.nama, a.nama + ".tsx")
    if not os.path.isfile(tsx):
        print("GAGAL komponen tidak ada: %s" % os.path.relpath(tsx, MG))
        return 1
    lint = lint_r2h(a.r2h, os.path.relpath(tsx, MG))
    if lint is None:
        print("PASANG DULU: skill remotion-to-hyperframes (%s/scripts/lint_source.py) atau --r2h <folder>" % a.r2h)
        return 2
    var = props_zod(open(tsx, encoding="utf-8").read(), a.nama)
    if var is None:
        print("GAGAL %sPropsSchema tidak ditemukan di %s" % (a.nama, os.path.relpath(tsx, MG)))
        return 1
    var.append({"id": "fps", "type": "number", "label": "fps render (samakan dengan --fps)", "default": 24, "min": 12, "max": 60, "step": 1})
    tujuan = os.path.join(MG, "pustaka", "hyperframes", a.id)
    if os.path.exists(tujuan):
        print("GAGAL %s sudah ada (rangka tidak menimpa terjemahan)" % os.path.relpath(tujuan, MG))
        return 1
    os.makedirs(tujuan)
    meta_p = os.path.join(PABRIK, "kandidat", a.nama, "meta.json")
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    w, h = meta.get("width", 1920), meta.get("height", 1080)
    dur = round(meta.get("durasi", 72) / float(meta.get("fps", 24)), 3)
    vj = json.dumps(var, ensure_ascii=False).replace("'", "&#39;")
    open(os.path.join(tujuan, "index.html"), "w", encoding="utf-8").write("""<!doctype html>
<html lang="id" data-composition-variables='{vj}'>
<head>
<meta charset="utf-8">
<!-- Rangka dari pabrik/kandidat/{n}/{n}.tsx oleh pabrik/ke_pustaka.py. BELUM diterjemahkan: ikuti skill remotion-to-hyperframes. -->
{cdn}
<style>html, body {{ margin: 0; width: {w}px; height: {h}px; overflow: hidden; }}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{w}" data-height="{h}">
  <div id="adegan" class="clip" data-mg-segmen="motion_graphic" data-start="0" data-duration="{dur}"></div>
</div>
<script src="lib/mg/spec.gen.js"></script>
<script>
  const V = Object.assign({{}}, ...JSON.parse(document.documentElement.dataset.compositionVariables).map(v => ({{[v.id]: v.default}})),
    (window.__hyperframes && window.__hyperframes.getVariables && window.__hyperframes.getVariables()) || {{}});
  const tl = gsap.timeline({{ paused: true }});
  // TODO terjemahan: mekanik {n}.tsx -> tween GSAP (satu elemen data-mg-kelas = satu tween = satu event).
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = tl;
</script>
</body>
</html>
""".format(vj=vj, n=a.nama, cdn=GSAP_CDN, w=w, h=h, dur=dur))
    json.dump(lint, open(os.path.join(tujuan, "r2h-lint.json"), "w"), ensure_ascii=False, indent=1)
    temuan = "\n".join("- %s %s:%s %s" % (f.get("severity"), f.get("file"), f.get("line"), f.get("rule")) for f in lint.get("findings", [])) or "- (tidak ada)"
    open(os.path.join(tujuan, "TRANSLATION_NOTES.md"), "w", encoding="utf-8").write(
        "# %s: catatan terjemahan Remotion -> HyperFrames\n\nSumber: `pabrik/kandidat/%s/%s.tsx`. Rangka dibuat `pabrik/ke_pustaka.py rangka`.\n\n"
        "## Lint r2h\nblocker %s, peringatan %s.\n\n%s\n\n## Belum dikerjakan\n- terjemahkan mekanik ke timeline GSAP\n"
        "- beri data-mg-kelas pada tween berbunyi\n- `" + indeks.HF_NPX + " diff` terhadap render Remotion, simpan summary.json\n"
        "- `pabrik/ke_pustaka.py daftar %s --id %s --diff <summary.json>`\n" % (a.id, a.nama, a.nama, lint.get("blockers"), lint.get("warnings"), temuan, a.nama, a.id))
    print("rangka: pustaka/hyperframes/%s/ (%d variabel dari props zod; lint r2h blocker=%s)" % (a.id, len(var), lint.get("blockers")))
    return 0


def daftar(a):
    reg = json.load(open(os.path.join(PABRIK, "registry.json")))
    e = next((x for x in reg["komponen"] if x["nama"] == a.nama), None)
    if not e:
        print("GAGAL %s tidak ada di pabrik/registry.json (jalankan fase 1-4 dulu)" % a.nama)
        return 1
    rel_hf = "pustaka/hyperframes/%s/index.html" % a.id
    if not indeks.path_ada(rel_hf):
        print("GAGAL adaptor HF belum ada: %s (jalankan rangka + terjemahan)" % rel_hf)
        return 1
    param = {}
    for v in indeks.variabel_hf(os.path.join(MG, rel_hf)) or []:
        tipe = {"number": "angka", "color": "warna", "boolean": "boolean", "enum": "pilihan"}.get(v.get("type"), "teks")
        p = {"tipe": tipe, "default": v.get("default"), "arti": "%s (prop %s)" % (v.get("label", v["id"]), a.nama)}
        if "min" in v and "max" in v:
            p["rentang"] = [v["min"], v["max"]]
        if tipe == "pilihan":
            p["pilihan"] = [o["value"] if isinstance(o, dict) else o for o in v.get("options", [])]
        param[v["id"]] = p
    K = indeks.Kelas()
    events = []
    for k in a.kelas:
        kan = K.kanonik(k)
        if not kan:
            print("GAGAL kelas event %s tidak ada di spec/sfx-kelas.json" % k)
            return 1
        ev = {"kelas": k, "kapan": "dari pabrik: isi momen pemicu"}
        if K.spec["kelas_event"][kan].get("sfx"):
            ev["sfx"] = K.spec["kelas_event"][kan]["sfx"][:1]
        events.append(ev)
    spec = {
        "id": a.id, "nama": e["nama"], "kategori": a.kategori or KATEGORI.get(e.get("kategori"), "aksen"),
        "fungsi": e.get("fungsi") or e["nama"], "kapan": ["isi dari JSDoc 'Pakai bila' komponen"],
        "parameter": param, "events": events,
        "adaptor": {"hyperframes": {"path": rel_hf, "status": "belum-diuji", "asal": "port-r2h"},
                    "remotion": {"path": "pabrik/kandidat/%s/%s.tsx" % (a.nama, a.nama),
                                 "status": "rusak" if e["status"] == "ditolak" else "jalan", "asal": "pabrik"}},
        "sumber": [{"jenis": "pabrik", "rujukan": e["spec"]}, {"jenis": "pabrik", "rujukan": "pabrik/registry.json",
                                                              "catatan": "status pabrik: %s" % e["status"]}],
        "status": "kandidat", "tingkat_jadi": 40 if e["status"] != "ditolak" else 25, "asal": "pabrik",
    }
    notes = "pustaka/hyperframes/%s/TRANSLATION_NOTES.md" % a.id
    if indeks.path_ada(notes):
        spec["adaptor"]["hyperframes"]["catatan_terjemah"] = notes
    lp = os.path.join(MG, "pustaka", "hyperframes", a.id, "r2h-lint.json")
    if os.path.exists(lp):
        l = json.load(open(lp))
        b, w = l.get("blockers"), l.get("warnings")
        if not isinstance(b, int) or not isinstance(w, int) or b < 0 or w < 0:
            print("GAGAL r2h-lint.json %s tidak sah (blockers=%r, warnings=%r%s): jalankan ulang `ke_pustaka.py rangka` / "
                  "lint_source.py" % (os.path.relpath(lp, MG), b, w, "; " + str(l.get("galat"))[:200] if l.get("galat") else ""))
            return 1
        spec["r2h_lint"] = {"blocker": b, "peringatan": w, "log": os.path.relpath(lp, MG)}
    if a.diff:
        if not os.path.isfile(a.diff):
            print("GAGAL summary diff tidak ada: %s" % a.diff)
            return 1
        s = json.load(open(a.diff))["ssim"]
        # bukti diff ikut repo di pustaka/bukti/diff/ (kontrak indeks.py: path relatif terhadap claude/motion-graphic)
        tujuan = os.path.join(MG, "pustaka", "bukti", "diff", "%s.summary.json" % a.id)
        if os.path.abspath(a.diff) != os.path.abspath(tujuan):
            os.makedirs(os.path.dirname(tujuan), exist_ok=True)
            shutil.copyfile(a.diff, tujuan)
        rel_log = os.path.relpath(tujuan, MG)
        spec["diff"] = {"alat": indeks.HF_NPX + " diff, tier T2 min-mean 0,95", "asli": "render Remotion pabrik/kandidat/%s" % a.nama,
                        "ssim_mean": s["mean"], "ssim_p05": s["p05"], "lulus": s["mean"] >= 0.95, "log": rel_log}
        if s["mean"] >= 0.95:
            spec["adaptor"]["hyperframes"]["status"] = "jalan"
    tmp = os.path.join(MG, "pustaka", "hyperframes", a.id, "spec-pabrik.json")
    indeks.tulis_json(tmp, spec)
    kode = indeks.tambah(tmp)
    os.remove(tmp)
    return kode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rangka"); r.add_argument("nama"); r.add_argument("--id", required=True); r.add_argument("--r2h", default=R2H_BAWAAN)
    d = sub.add_parser("daftar"); d.add_argument("nama"); d.add_argument("--id", required=True); d.add_argument("--diff")
    d.add_argument("--kelas", nargs="*", default=[]); d.add_argument("--kategori", choices=indeks.URUT_KATEGORI)
    a = ap.parse_args()
    return rangka(a) if a.cmd == "rangka" else daftar(a)


if __name__ == "__main__":
    sys.exit(main())
