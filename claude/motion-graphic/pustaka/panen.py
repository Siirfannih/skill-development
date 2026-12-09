#!/usr/bin/env python3
"""panen.py: memanen satu elemen kustom yang sudah jalan di proyek HyperFrames menjadi PRESET KANDIDAT pustaka.

  python3 pustaka/panen.py <proyek> <elemen> [--id <preset-id>] [--kategori K] [--nama "..."] [--fungsi "..."]
                           [--kelas KELAS_EVENT ...] [--durasi DTK] [--kering]

  <proyek>  folder proyek HyperFrames (berisi index.html) atau path index.html-nya
  <elemen>  id elemen di proyek itu (boleh diawali #), mis. q-tanya

Yang dihasilkan:
  pustaka/kandidat/<id>/index.html  adaptor HyperFrames mandiri: elemen + aturan CSS yang menyentuhnya + baris GSAP
                                    yang menyasarnya (digeser ke t=0) + aset yang dirujuk (disalin)
  pustaka/preset/<id>.json          spec kandidat (asal "panen", sumber "proyek" + md5 index.html proyek),
                                    didaftarkan lewat indeks.py tambah (validasi skema + cek silang)

Panen TIDAK membuat preset siap. Sesudah panen: (1) jadikan angka keras di adaptor variabel data-composition-variables,
lalu salin keluaran `python3 pustaka/indeks.py variabel <adaptor>` ke blok parameter; (2) beri data-mg-kelas pada
elemen yang berbunyi (satu elemen = satu tween); (3) render demo di PC dengan pustaka/render_demo.sh; (4) isi blok demo
dan ubah status ke siap; (5) `python3 pustaka/indeks.py cek`.

Keluar 0 bila berhasil, 1 bila elemen/berkas tidak ditemukan atau validasi gagal, 2 bila jsonschema tidak terpasang.
"""
import argparse, hashlib, json, os, re, shutil, sys

PUSTAKA = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.dirname(PUSTAKA)
sys.path.insert(0, PUSTAKA)
import indeks  # noqa: E402

GSAP_CDN = ('<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js" '
            'integrity="sha384-XmJ9SoHtVOHoQUcKvFAzVXwdkKo1Ie3bhmSoIAkcdsHGaIrVJIkmozyq0FJeb/Ly" crossorigin="anonymous"></script>')
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def elemen_luar(s, eid):
    """Kembalikan (outerHTML, atribut tag pembuka) elemen ber-id eid; None bila tidak ada."""
    m = re.search(r'<([a-zA-Z][\w-]*)\b[^>]*\bid="%s"[^>]*>' % re.escape(eid), s)
    if not m:
        return None, None
    tag, mulai = m.group(1).lower(), m.start()
    if tag in VOID or m.group(0).endswith("/>"):
        return m.group(0), m.group(0)
    dalam, i = 1, m.end()
    pola = re.compile(r"<(/?)%s\b[^>]*?(/?)>" % tag, re.I)
    while dalam:
        n = pola.search(s, i)
        if not n:
            return None, None
        if n.group(1):
            dalam -= 1
        elif not n.group(2):
            dalam += 1
        i = n.end()
    return s[mulai:i], m.group(0)


def atribut(tag, nama):
    m = re.search(r'\b%s="([^"]*)"' % re.escape(nama), tag)
    return m.group(1) if m else None


def aturan_css(s):
    """Aturan tingkat atas dari semua <style>: daftar (selektor, teks aturan). @media dll ikut sebagai satu blok."""
    out = []
    for blok in re.findall(r"<style[^>]*>(.*?)</style>", s, re.S | re.I):
        blok = re.sub(r"/\*.*?\*/", "", blok, flags=re.S)
        i = 0
        while True:
            a = blok.find("{", i)
            if a < 0:
                break
            sel = blok[i:a].strip()
            dalam, j = 1, a + 1
            while dalam and j < len(blok):
                dalam += {"{": 1, "}": -1}.get(blok[j], 0)
                j += 1
            out.append((sel, blok[i:j].strip()))
            i = j
    return out


def baris_gsap(s, penanda):
    """Pernyataan tl.* (boleh banyak baris) di <script> yang menyebut salah satu penanda (#id / .kelas)."""
    hasil = []
    for blok in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", s, re.S | re.I):
        baris = blok.split("\n")
        i = 0
        while i < len(baris):
            b = baris[i]
            if re.match(r"\s*tl\.\w+\(", b):
                stmt, saldo = [b], b.count("(") - b.count(")")
                while saldo > 0 and i + 1 < len(baris):
                    i += 1
                    stmt.append(baris[i])
                    saldo += baris[i].count("(") - baris[i].count(")")
                teks = "\n".join(stmt)
                if any(re.search(r"""["'][^"']*%s(?![\w-])""" % re.escape(p), teks) for p in penanda):
                    hasil.append(teks.strip())
            i += 1
    return hasil


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("proyek")
    ap.add_argument("elemen")
    ap.add_argument("--id")
    ap.add_argument("--kategori", default="aksen", choices=indeks.URUT_KATEGORI)
    ap.add_argument("--nama")
    ap.add_argument("--fungsi")
    ap.add_argument("--kelas", nargs="*", default=[], help="kelas event yang dikeluarkan elemen (spec/sfx-kelas.json)")
    ap.add_argument("--durasi", type=float, help="durasi adaptor (dtk); bawaan data-duration elemen")
    ap.add_argument("--kering", action="store_true", help="hanya cetak ringkasan, tidak menulis")
    a = ap.parse_args()

    html_proyek = a.proyek if a.proyek.endswith(".html") else os.path.join(a.proyek, "index.html")
    if not os.path.isfile(html_proyek):
        print("GAGAL berkas proyek tidak ada: %s" % html_proyek)
        return 1
    dir_proyek = os.path.dirname(os.path.abspath(html_proyek))
    s = open(html_proyek, encoding="utf-8").read()
    eid = a.elemen.lstrip("#")
    luar, buka = elemen_luar(s, eid)
    if not luar:
        print("GAGAL elemen #%s tidak ditemukan di %s" % (eid, html_proyek))
        return 1

    ids = set(re.findall(r'\bid="([^"]+)"', luar))
    kelas_css = set()
    for k in re.findall(r'\bclass="([^"]+)"', luar):
        kelas_css |= set(k.split())
    penanda = ["#" + i for i in ids] + ["." + k for k in kelas_css if k not in ("clip",)]

    css = []
    for sel, teks in aturan_css(s):
        umum = sel.startswith((":root", "@font-face", "@keyframes")) or sel in ("html", "body", "html, body", "*")
        if umum or any(re.search(r"%s(?![\w-])" % re.escape(p), sel) for p in penanda):
            css.append(teks)
    gsap = baris_gsap(s, ["#" + i for i in ids] + ["." + k for k in kelas_css if k != "clip"])

    t0 = float(atribut(buka, "data-start") or 0)
    durasi = a.durasi or float(atribut(buka, "data-duration") or 0) or 3.0
    root = re.search(r'<[^>]*data-composition-id="[^"]*"[^>]*>', s)
    lebar = atribut(root.group(0), "data-width") if root else "1920"
    tinggi = atribut(root.group(0), "data-height") if root else "1080"

    # elemen di adaptor mulai dari 0
    luar0 = luar.replace(buka, re.sub(r'\bdata-start="[^"]*"', 'data-start="0"', buka), 1)
    aset = sorted(set(re.findall(r'\b(?:src|href)="([^"#:]+)"', luar)) |
                  set(re.findall(r"url\(['\"]?([^'\")#:]+)['\"]?\)", "\n".join(css))))
    kelas_mg = sorted(set(re.findall(r'data-mg-kelas="([^"]+)"', luar)) | set(a.kelas))

    pid = a.id or re.sub(r"[^a-z0-9-]+", "-", ("panen-" + eid).lower()).strip("-")
    md5 = hashlib.md5(open(html_proyek, "rb").read()).hexdigest()
    print("elemen #%s: %d id, %d kelas css, %d aturan css, %d pernyataan GSAP, %d aset, t0=%.3f dtk, durasi=%.3f dtk"
          % (eid, len(ids), len(kelas_css), len(css), len(gsap), len(aset), t0, durasi))
    if not gsap:
        print("PERINGATAN tidak ada pernyataan tl.* yang menyasar elemen ini; adaptor akan statis")
    if a.kering:
        return 0

    K = indeks.Kelas()
    events = []
    for k in kelas_mg:
        kan = K.kanonik(k)
        if not kan:
            print("GAGAL kelas event %s tidak ada di spec/sfx-kelas.json" % k)
            return 1
        ev = {"kelas": k, "kapan": "dari panen: periksa waktu dan jumlah tween per elemen bertanda"}
        sfx = K.spec["kelas_event"][kan].get("sfx")
        if sfx:
            ev["sfx"] = sfx[:1]
        events.append(ev)

    rel_adaptor = "pustaka/kandidat/%s/index.html" % pid
    dir_adaptor = os.path.join(AKAR, os.path.dirname(rel_adaptor))
    if os.path.exists(os.path.join(indeks.DIR_PRESET, pid + ".json")) or os.path.exists(dir_adaptor):
        print("GAGAL id %s sudah dipakai (pakai --id lain)" % pid)
        return 1
    os.makedirs(dir_adaptor)
    hilang = []
    for r in aset:
        src = os.path.normpath(os.path.join(dir_proyek, r))
        if os.path.isfile(src) and not r.startswith(".."):
            os.makedirs(os.path.dirname(os.path.join(dir_adaptor, r)) or dir_adaptor, exist_ok=True)
            shutil.copyfile(src, os.path.join(dir_adaptor, r))
        else:
            hilang.append(r)

    adaptor = """<!doctype html>
<html lang="id" data-composition-variables='[]'>
<head>
<meta charset="utf-8">
<!-- Dipanen oleh pustaka/panen.py dari {proyek} #{eid} (md5 index.html {md5}). Kandidat: belum diparameterkan. -->
{cdn}
<style>
html, body {{ margin: 0; width: {w}px; height: {h}px; overflow: hidden; background: #000; }}
{css}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{w}" data-height="{h}">
{el}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  const src = gsap.timeline();
{gsap}
  src.shiftChildren(-{t0});  // waktu proyek -> t=0 adaptor
  tl.add(src, 0);
  window.__timelines = window.__timelines || {{}};
  window.__timelines["main"] = tl;
</script>
</body>
</html>
""".format(proyek=os.path.abspath(html_proyek), eid=eid, md5=md5, cdn=GSAP_CDN, w=lebar, h=tinggi,
           css="\n".join(css), dur=round(durasi, 3), el=luar0,
           gsap="\n".join("  " + re.sub(r"^tl\.", "src.", g) for g in gsap), t0=t0)
    open(os.path.join(AKAR, rel_adaptor), "w", encoding="utf-8").write(adaptor)

    spec = {
        "id": pid, "nama": a.nama or "Panen #%s" % eid, "kategori": a.kategori,
        "fungsi": a.fungsi or "Elemen kustom #%s yang sudah jalan di proyek; dipanen untuk dipakai ulang." % eid,
        "kapan": ["isi sesudah ditinjau: beat apa yang dilayani elemen ini di proyek asal"],
        "parameter": {}, "events": events,
        "adaptor": {"hyperframes": {"path": rel_adaptor, "status": "belum-diuji", "asal": "panen",
                                    "pemakaian": "angka masih keras; jadikan data-composition-variables lalu indeks.py variabel"}},
        "sumber": [{"jenis": "proyek", "rujukan": "%s#%s" % (os.path.abspath(html_proyek), eid),
                    "catatan": "md5 index.html %s; t0 %.3f dtk; %d pernyataan GSAP; aset tidak tersalin: %s"
                               % (md5, t0, len(gsap), ", ".join(hilang) or "-")}],
        "status": "kandidat", "tingkat_jadi": 30, "asal": "panen",
        "catatan": "Dipanen %s. Belum dirender di pustaka; belum diparameterkan." % ("tanpa event (tambahkan data-mg-kelas)" if not events else "dengan event dari data-mg-kelas/--kelas"),
    }
    tmp = os.path.join(dir_adaptor, "spec-panen.json")
    indeks.tulis_json(tmp, spec)
    kode = indeks.tambah(tmp)
    os.remove(tmp)
    if kode != 0:
        shutil.rmtree(dir_adaptor)
        return kode
    print("adaptor:", rel_adaptor)
    if hilang:
        print("PERINGATAN aset tidak tersalin (di luar proyek atau tidak ada):", ", ".join(hilang))
    return 0


if __name__ == "__main__":
    sys.exit(main())
