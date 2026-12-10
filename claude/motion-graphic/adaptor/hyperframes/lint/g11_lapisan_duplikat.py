#!/usr/bin/env python3
"""LINT ADAPTOR HyperFrames: G11 lapisan footage duplikat (E-sound-transisi.md §3.5, §6.4 G11), dibaca dari index.html.

Ini lint SUMBER engine (HTML HyperFrames), bukan alat ukur MP4 bebas engine; karena itu tinggal di adaptor/hyperframes/lint/
(dipindah dari scripts/gerbang/ setelah F006 audit agy 10 Des, R-ENG-02). Cakupan: HyperFrames/HTML saja. Folder Remotion
ditolak (keluar 2): versi lama tidak membaca waktu <Sequence> dan menandai potongan berurutan dari satu video sebagai
duplikat (positif palsu). Untuk Remotion, lapisan ganda dilihat di strip/lembar kontak render (bukti tonton serah_gate).

Mekanisme bug yang diukur (R11/R12 `#a-fish`): footage yang sama dipasang dua kali pada GEOMETRI yang sama (keduanya
menutup frame), salah satunya turunan (lensa cembung `_fish`, `_blur`, ...), lalu di-crossfade. Pusat bingkai identik,
tepi berbeda: latar terbaca terpotong dan bergerak sendiri ("2 layer"). Target E §6.4: 0 pasangan.

Pasangan dihitung bila SEMUA benar:
  1. sumber sama: akar nama sama setelah membuang ekstensi, versi (_r7, _v2) dan akhiran turunan (_fish, _blur, _lens,
     _fisheye, _fx, _copy, _dup, _bg, _fill), ATAU (--cek-media) durasi + fps + ukuran berkas media identik (ffprobe);
  2. tumpang tindih waktu: [data-start, data-start + data-duration) beririsan;
  3. geometri sama: induk DOM sama, dan deklarasi posisi/ukuran (CSS dari aturan yang mengenai elemen + style inline)
     identik atau kedua id disebut dalam satu daftar selektor (mis. `#a-roll, #a-fish { inset: 0 }`).
Pasangan sumber sama yang geometrinya BERBEDA (blur-fill di belakang video kecil, picture-in-picture) dicetak sebagai
catatan dan tidak dihitung: itu pola komposisi, bukan lapisan duplikat. Pasangan yang memang disengaja dinyatakan
dengan atribut `data-mg-lapis-ganda="<alasan>"` pada salah satu elemen dan tetap dicetak.

LAPORAN filter pada footage (tidak memengaruhi putusan G11, tidak pernah membuat keluar 1): `filter`/`backdrop-filter` CSS
(selain `none`) pada <video> atau pembungkus langsungnya, dari style inline atau aturan <style> yang mengenai elemen itu,
dicetak sebagai `FILTER-FOOTAGE` dengan saran. Alasan dan pengecualian: references/kamera.md §"Footage dan filter CSS".
Pengecualian: elemen atau pembungkus ber-`data-dof="paksa"` (rig kamera kamera.js: blur DOF pada lapis video yang dipilih
sadar) dicetak sebagai catatan. Filter yang dipasang lewat JS saat runtime (gsap.to(el, {filter}), kamera.js) tidak terbaca.

Pakai:  python3 adaptor/hyperframes/lint/g11_lapisan_duplikat.py <index.html> [--cek-media] [--json out.json]
Keluar: 0 DALAM TARGET · 1 DI LUAR TARGET · 2 masukan tidak ada / di luar cakupan (folder, berkas bukan HTML).
"""
import argparse, json, os, re, subprocess, sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts", "gerbang"))
from _indera_umum import putusan  # noqa: E402  (format keluaran sama dengan alat ukur: UKUR ... + saran)

FILTER_PROP = ("filter", "-webkit-filter", "backdrop-filter", "-webkit-backdrop-filter")
TURUNAN = ("fish", "fisheye", "blur", "blurred", "lens", "fx", "copy", "dup", "bg", "fill", "glow", "neg")
GEOM = ("position", "inset", "top", "left", "right", "bottom", "width", "height", "object-fit", "transform-origin")


def akar(src):
    b = os.path.splitext(os.path.basename(src.split("?")[0]))[0].lower()
    bagian = re.split(r"[_\-.]", b)
    while len(bagian) > 1 and (bagian[-1] in TURUNAN or re.fullmatch(r"[rv]\d+", bagian[-1])):
        bagian.pop()
    return "_".join(bagian)


KOSONG = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Pengurai(HTMLParser):
    """Mengumpulkan <video src> beserta rantai induknya (tag#id.kelas) dan isi <style>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.video, self.css, self._dalam_style, self._tumpuk = [], [], False, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "video" and a.get("src"):
            a["_baris"] = self.getpos()[0]
            a["_induk"] = tuple(x[1] for x in self._tumpuk)
            a["_pembungkus"] = (self._tumpuk[-1][0], self._tumpuk[-1][2]) if self._tumpuk else None
            self.video.append(a)
        if tag == "style":
            self._dalam_style = True
        if tag not in KOSONG:
            self._tumpuk.append((tag, f"{tag}#{a.get('id') or ''}.{'.'.join(sorted((a.get('class') or '').split()))}", a))

    def handle_endtag(self, tag):
        if tag == "style":
            self._dalam_style = False
        for i in range(len(self._tumpuk) - 1, -1, -1):
            if self._tumpuk[i][0] == tag:
                del self._tumpuk[i:]
                break

    def handle_data(self, data):
        if self._dalam_style:
            self.css.append(data)


def aturan_css(css):
    out = []
    for sel, isi in re.findall(r"([^{}@]+)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", css, flags=re.S)):
        sels = [s.strip() for s in sel.split(",") if s.strip()]
        dek = {}
        for d in isi.split(";"):
            if ":" in d:
                k, v = d.split(":", 1); dek[k.strip().lower()] = " ".join(v.split())
        out.append((sels, dek))
    return out


def cocok(sel, el, tag_el="video"):
    """Selektor sederhana: bagian terakhir (compound) dicocokkan ke tag/#id/.kelas elemen."""
    last = sel.split()[-1]
    m = re.fullmatch(r"([a-zA-Z0-9]*)((?:[#.][\w\-]+)*)", last)
    if not m:
        return False
    tag, rest = m.group(1), m.group(2)
    if tag and tag != tag_el:
        return False
    kelas = set((el.get("class") or "").split())
    for jenis, nama in re.findall(r"([#.])([\w\-]+)", rest):
        if jenis == "#" and el.get("id") != nama:
            return False
        if jenis == "." and nama not in kelas:
            return False
    return bool(tag or rest)


def geometri(el, aturan):
    g = {}
    for sels, dek in aturan:
        if any(cocok(s, el) for s in sels):
            g.update({k: v for k, v in dek.items() if k in GEOM})
    for d in (el.get("style") or "").split(";"):
        if ":" in d:
            k, v = d.split(":", 1)
            if k.strip().lower() in GEOM:
                g[k.strip().lower()] = " ".join(v.split())
    return g


def filter_el(el, aturan, tag_el="video"):
    """Deklarasi filter/backdrop-filter (selain none) yang mengenai elemen: aturan <style> lalu style inline."""
    f = {}
    for sels, dek in aturan:
        if any(cocok(s, el, tag_el) for s in sels):
            f.update({k: v for k, v in dek.items() if k in FILTER_PROP})
    for d in (el.get("style") or "").split(";"):
        if ":" in d:
            k, v = d.split(":", 1)
            if k.strip().lower() in FILTER_PROP:
                f[k.strip().lower()] = " ".join(v.split())
    return {k: v for k, v in f.items() if v and not v.lower().startswith("none")}


def filter_footage(video, aturan):
    """-> (temuan, dikecualikan): filter CSS pada <video> atau pembungkus langsungnya."""
    temuan, kecuali = [], []
    for v in video:
        target = [("video", v, filter_el(v, aturan))]
        if v.get("_pembungkus"):
            tag_p, attr_p = v["_pembungkus"]
            target.append((f"pembungkus <{tag_p}>", attr_p, filter_el(attr_p, aturan, tag_p)))
        rig = v.get("data-dof") == "paksa" or bool(v.get("_pembungkus") and v["_pembungkus"][1].get("data-dof") == "paksa")
        for letak, el, f in target:
            if not f:
                continue
            butir = {"video": v.get("id") or v["src"], "baris": v["_baris"], "letak": letak,
                     "id": el.get("id") or "", "filter": f}
            (kecuali if rig else temuan).append(butir)
    return temuan, kecuali


def satu_selektor(a, b, aturan):
    ia, ib = a.get("id"), b.get("id")
    return bool(ia and ib) and any((f"#{ia}" in sels and f"#{ib}" in sels) for sels, _ in aturan)


def media_info(path):
    if not os.path.exists(path):
        return None
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate,width,height,nb_frames:format=duration", "-of", "json", path],
                       capture_output=True, text=True)
    if r.returncode:
        return None
    d = json.loads(r.stdout); s = d["streams"][0]
    return (s.get("r_frame_rate"), s.get("nb_frames"), round(float(d["format"].get("duration", 0)), 2))


def ukur_html(path, cek_media):
    p = Pengurai(); p.feed(open(path, encoding="utf-8").read())
    aturan = aturan_css("\n".join(p.css))
    dasar = os.path.dirname(os.path.abspath(path))
    info = {}
    if cek_media:
        import shutil
        if not shutil.which("ffprobe"):
            print("PASANG DULU: sudo apt install ffmpeg (ffprobe untuk --cek-media)"); sys.exit(2)
        for v in p.video:
            info[v["src"]] = media_info(os.path.join(dasar, v["src"]))
    pasangan, catatan = [], []
    vs = p.video
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            a, b = vs[i], vs[j]
            sama_nama = akar(a["src"]) == akar(b["src"])
            ia, ib = info.get(a["src"]), info.get(b["src"])
            sama_media = bool(ia and ib and ia == ib and a["src"] != b["src"])
            if not (sama_nama or sama_media):
                continue
            a0, b0 = float(a.get("data-start", 0)), float(b.get("data-start", 0))
            a1 = a0 + float(a.get("data-duration", 1e9)); b1 = b0 + float(b.get("data-duration", 1e9))
            irisan = min(a1, b1) - max(a0, b0)
            if irisan <= 0:
                continue
            ga, gb = geometri(a, aturan), geometri(b, aturan)
            # geometri sama = induk sama DAN deklarasi posisi/ukuran sama (atau satu daftar selektor)
            sama_geom = a["_induk"] == b["_induk"] and (satu_selektor(a, b, aturan) or ga == gb)
            butir = {"a": a.get("id") or a["src"], "b": b.get("id") or b["src"], "src": [a["src"], b["src"]],
                     "baris": [a["_baris"], b["_baris"]], "irisan_dtk": round(irisan, 3),
                     "dasar": "nama" if sama_nama else "media identik (ffprobe)", "geometri_sama": sama_geom,
                     "izin": a.get("data-mg-lapis-ganda") or b.get("data-mg-lapis-ganda")}
            (pasangan if sama_geom and not butir["izin"] else catatan).append(butir)
    return len(vs), pasangan, catatan, filter_footage(vs, aturan)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("sumber", help="index.html HyperFrames")
    ap.add_argument("--cek-media", action="store_true", help="bandingkan durasi/fps/frame media dengan ffprobe")
    ap.add_argument("--json")
    a = ap.parse_args()
    if not os.path.exists(a.sumber):
        print(f"GAGAL: {a.sumber} tidak ada"); sys.exit(2)
    if os.path.isdir(a.sumber) or not a.sumber.lower().endswith((".html", ".htm")):
        print(f"DI LUAR CAKUPAN: {a.sumber} bukan index.html. Lint G11 ini hanya untuk HyperFrames/HTML; untuk Remotion "
              "periksa lapisan ganda di strip/lembar kontak render (scripts/gerbang/frame_statis.py --strip, bukti tonton serah_gate).")
        sys.exit(2)
    n, pas, cat, (flt, flt_ok) = ukur_html(a.sumber, a.cek_media); jenis = "HyperFrames/HTML, lint adaptor"
    baris = [f"g11_lapisan_duplikat {a.sumber} ({jenis})",
             f"  elemen video terbaca: {n} · pasangan sumber sama + waktu beririsan: {len(pas) + len(cat)}",
             f"  lapisan duplikat (geometri sama, tanpa izin): {len(pas)} (target E §6.4: 0)"]
    if n == 0:
        baris.append("  CATATAN: 0 elemen video terbaca; bila komposisi memakai footage, periksa cara pemasangannya (alat ini tidak lolos palsu: hasilnya hanya berlaku untuk elemen yang terbaca)")
    for x in pas:
        baris.append(f"    DUPLIKAT {x['a']} x {x['b']} · {x['src'][0]} / {x['src'][1]} · irisan {x['irisan_dtk']} dtk · dasar {x['dasar']}"
                     + (f" · baris {x['baris'][0]}/{x['baris'][1]}" if 'baris' in x else ""))
    for x in cat:
        why = f"izin: {x['izin']}" if x["izin"] else "geometri beda (blur-fill/PiP)"
        baris.append(f"    catatan {x['a']} x {x['b']} · {x['src'][0]} · irisan {x['irisan_dtk']} dtk · {why}")
    baris.append(f"  laporan filter CSS pada footage (tidak memengaruhi putusan): {len(flt)}")
    for x in flt:
        isi = "; ".join(f"{k}: {v}" for k, v in x["filter"].items())
        baris.append(f"    FILTER-FOOTAGE {x['video']} (baris {x['baris']}) · {x['letak']}{' #' + x['id'] if x['id'] and x['letak'] != 'video' else ''} · {isi}")
    for x in flt_ok:
        baris.append(f"    catatan filter {x['video']} · {x['letak']} · rig kamera data-dof=\"paksa\" (dipilih sadar)")
    saran = []
    if flt:
        saran.append("Filter CSS pada footage (FILTER-FOOTAGE): warna/blur footage diurus di pre-grade FFmpeg atau shader runtime, "
                     "bukan CSS di <video>; alasannya di references/kamera.md §\"Footage dan filter CSS\". Bila memang dipilih "
                     "(mis. blur DOF lewat rig), pakai data-dof=\"paksa\" dan periksa di render, bukan di pratinjau.")
    if pas:
        saran.append("Satu footage, satu lapisan. Efek lensa/blur dipasang sebagai perlakuan pada lapisan itu sendiri "
                     "(HyperFrames: npx hyperframes media-treatment) atau diganti gerak kamera yang menggerakkan wajah dan latar "
                     "bersama (C09 punch / C01 zoom mikro, references/kamera.md).")
        saran.append("Hapus berkas turunan yang tidak dipakai dari assets/ supaya tidak terpasang lagi (E §3.5: aroll_fish.mp4 148 MB tertinggal).")
        saran.append("Bila tumpukan memang disengaja, tulis alasannya di atribut data-mg-lapis-ganda dan tonton strip 24 fps di sambungannya.")
    sys.exit(putusan("g11_lapisan_duplikat", not pas, baris, saran, a.json,
                     {"sumber": a.sumber, "elemen_video": n, "duplikat": pas, "catatan": cat,
                      "filter_footage": flt, "filter_footage_dikecualikan": flt_ok}))


if __name__ == "__main__":
    main()
