#!/usr/bin/env python3
"""Paket konteks satu tugas pekerja: satu markdown ≤ 6 KB yang menggantikan bacaan dokumen proyek utuh.

    python3 scripts/ops/paket_konteks.py <proyek> --rentang 53.3-80.7 --brief handoff/TASK-b2b.md \
        [--kutip PESAN_V3.md ...] [--bagian 5,7] [--refspec P] [--tema P] [--peta P] [--aset DIR] [-o paket.md] [--maks 6144]

Isi: blok ```gerbang REF-SPEC (+ bagian `--bagian` bila diminta), ringkasan token tema.ts (MEREK, NETRAL, STATUS, HURUF,
RADIUS, AVATAR, GERAK), beat/cue/fokus peta_beat.json di rentang, konteks global dan bagian `--kutip` dengan rentang waktu yang
beririsan (mis. "### b2b · 53.34–66.68"), path aset `assets/ui/` yang namanya disebut di isi itu, dan brief tugas utuh.
Melebihi --maks = keluar 1 dengan ukuran per bagian; tidak ada yang dipotong diam-diam. Pekerja hanya membaca paket ini.
Path relatif dibaca dari folder proyek. Stdlib saja.
"""
import argparse, json, os, re, sys

MAKS = 6144
BLOK = re.compile(r"^```gerbang[ \t]*\n.*?^```[ \t]*$", re.M | re.S)
JUDUL = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
RENTANG_JUDUL = re.compile(r"(\d+(?:[.,]\d+)?)\s*[–-]\s*(\d+(?:[.,]\d+)?)")
TEMA_KUNCI = ("MEREK", "NETRAL", "STATUS", "HURUF", "RADIUS", "AVATAR", "GERAK")
TEMA_CALON = ("src/tema.ts", "src/bersama/tema.ts", "remotion/src/tema.ts", "remotion/src/bersama/tema.ts")
PETA_CALON = ("peta_beat.json", "lego/peta_beat.json")


def _p(proyek, p):
    return p if os.path.isabs(p) else os.path.join(proyek, p)


def _rel(p, proyek):
    r = os.path.relpath(p, proyek)
    return os.path.abspath(p) if r.startswith("..") else r


def _baca(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def rentang(s):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*", s)
    if not m or float(m.group(1)) > float(m.group(2)):
        raise argparse.ArgumentTypeError(f"rentang '{s}' harus T0-T1 dalam detik, T0 ≤ T1")
    return float(m.group(1)), float(m.group(2))


def bagian_md(teks):
    """-> [(level, judul, isi_lengkap_termasuk_judul)] per judul markdown."""
    js = list(JUDUL.finditer(teks)); out = []
    for i, m in enumerate(js):
        lv = len(m.group(1))
        akhir = len(teks)
        for n in js[i + 1:]:
            if len(n.group(1)) <= lv: akhir = n.start(); break
        out.append((lv, m.group(2).strip(), teks[m.start():akhir].rstrip()))
    return out


def refspec(path, nomor):
    t = _baca(path)
    m = BLOK.search(t)
    out = [m.group(0) if m else "(REF-SPEC tanpa blok ```gerbang: nyatakan dulu, references/bedah-referensi.md §9)"]
    for lv, judul, isi in bagian_md(t):
        if lv == 2 and any(re.match(rf"{re.escape(n)}[.\s]", judul) for n in nomor):
            out.append(BLOK.sub("(blok gerbang di atas)", isi))
    return "\n\n".join(out)


def _objek(src, mulai):
    """Teks seimbang {…} atau null mulai dari indeks `mulai` (setelah '=')."""
    s = src[mulai:].lstrip()
    if s.startswith("null"): return "null"
    if not s.startswith("{"): return s.split(";", 1)[0].split("\n", 1)[0].strip()
    d = 0
    for i, c in enumerate(s):
        d += c == "{"; d -= c == "}"
        if d == 0: return s[: i + 1]
    return s


def tema(path):
    src = _baca(path)
    tanpa_kom = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    tanpa_kom = re.sub(r"(?<!:)//[^\n]*", "", tanpa_kom)
    out = []
    for k in TEMA_KUNCI:
        m = re.search(rf"export const {k}\b[^=]*=", tanpa_kom)
        if not m:
            out.append(f"- {k}: (tidak ada)"); continue
        isi = re.sub(r"\s+", " ", _objek(tanpa_kom, m.end())).replace("{ ", "{").replace(" }", "}")
        out.append(f"- {k}: `{isi}`")
    return "\n".join(out)


def _dalam(t, t0, t1):
    return isinstance(t, (int, float)) and t0 <= t <= t1


def _iris(a0, a1, t0, t1):
    """Beririsan dengan isi (bukan hanya bersentuhan di tepi)."""
    return a0 is not None and a1 is not None and a0 < t1 and a1 > t0


def peta(path, t0, t1):
    with open(path, encoding="utf-8") as f: P = json.load(f)
    baris = []
    for b in P.get("beat", []):
        if _dalam(b.get("t"), t0, t1):
            baris.append(f"- beat {b['t']:.2f} · {b.get('sebab', '')}" + (f" · niat: {b['niat']}" if b.get("niat") else ""))
    V = P.get("visual") or {}
    fok = [f for f in V.get("fokus", []) if _dalam(f.get("t"), t0, t1)]
    if fok:
        baris.append(f"- visual.toleransi_dtk: {V.get('toleransi_dtk')}")
        baris += [f"- fokus {f['t']:.2f} · {f.get('elemen')} · {f.get('aksi')} · {f.get('sebab', '')}"
                  + (f" · kotak {f['kotak']}" if f.get("kotak") else "") for f in fok]
    M = P.get("musik") or {}
    cue = [c for c in M.get("cue", []) if _iris(c.get("t0"), c.get("t1"), t0, t1)]
    if cue:
        baris.append(f"- musik: kejernihan_min_db {M.get('kejernihan_min_db')} ({M.get('kejernihan_dasar', '')}) · "
                     f"toleransi {M.get('toleransi_dtk')} dtk / {M.get('toleransi_db')} dB")
        baris += [f"- cue {c['t0']}–{c['t1']} · {c.get('berkas')} · {c.get('niat')}"
                  + (f" · hit {c['hit']}" if c.get("hit") else "") + (f" · loop: {c['loop']}" if c.get("loop") else "") for c in cue]
    return "\n".join(baris) or f"(tidak ada beat/fokus/cue di {t0}–{t1} dtk)"


def kutip(path, t0, t1):
    # Keep untimed context once. A subheading inherits the nearest timed parent.
    text = _baca(path)
    headings = list(JUDUL.finditer(text))
    out = [text[:headings[0].start()] if headings else text]
    stack = {}
    for index, heading in enumerate(headings):
        level = len(heading.group(1))
        stack = {k:v for k,v in stack.items() if k < level}
        match = RENTANG_JUDUL.search(heading.group(2))
        if match:
            stack[level] = _iris(*(float(x.replace(",", ".")) for x in match.groups()), t0, t1)
        if not stack or stack[max(stack)]:
            end = headings[index+1].start() if index+1 < len(headings) else len(text)
            out.append(text[heading.start():end])
    return "".join(out)


def aset(akar, proyek, teks):
    if not os.path.isdir(akar): return ""
    hasil = []
    for d, _, fs in os.walk(akar):
        for fn in sorted(fs):
            stem = os.path.splitext(fn)[0]
            if fn in teks or (len(stem) >= 4 and re.search(rf"(?<![\w-]){re.escape(stem)}(?![\w-])", teks)):
                hasil.append("- " + _rel(os.path.join(d, fn), proyek))
    return "\n".join(sorted(hasil))


def cari(proyek, calon):
    for c in calon:
        if os.path.exists(os.path.join(proyek, c)): return os.path.join(proyek, c)
    return None


def susun(a):
    pr = a.proyek; t0, t1 = a.rentang
    rs = _p(pr, a.refspec); tm = _p(pr, a.tema) if a.tema else cari(pr, TEMA_CALON)
    pt = _p(pr, a.peta) if a.peta else cari(pr, PETA_CALON); br = _p(pr, a.brief)
    for nama, p in (("REF-SPEC", rs), ("brief", br)):
        if not os.path.exists(p): sys.exit(f"GAGAL: {nama} {p} tidak ada")
    nomor = [n.strip() for n in (a.bagian or "").split(",") if n.strip()]
    bag = [("Gerbang dan REF-SPEC", f"Sumber: {_rel(rs, pr)}\n\n" + refspec(rs, nomor)),
           ("Token tema", (f"Sumber: {_rel(tm, pr)}\n" + tema(tm)) if tm else "(tema.ts tidak ada: salin templates/sistem-desain/tema.ts)"),
           (f"Peta beat {t0}–{t1} dtk", (f"Sumber: {_rel(pt, pr)}\n" + peta(pt, t0, t1)) if pt else "(peta_beat.json tidak ada: references/peta-beat.md)")]
    for k in a.kutip or []:
        kp = _p(pr, k)
        if not os.path.exists(kp): sys.exit(f"GAGAL: --kutip {kp} tidak ada")
        isi = kutip(kp, t0, t1)
        bag.append((f"Kutipan {_rel(kp, pr)}", isi or f"(tidak ada judul dengan rentang waktu yang beririsan {t0}–{t1})"))
    brief = _baca(br)
    teks_semua = "\n".join(b for _, b in bag) + "\n" + brief
    bag.append((f"Aset UI ({_rel(_p(pr, a.aset), pr)})", aset(_p(pr, a.aset), pr, teks_semua) or "(tidak ada aset yang disebut)"))
    bag.append((f"Brief tugas ({_rel(br, pr)})", brief.strip()))
    kepala = (f"# Paket konteks · {os.path.basename(os.path.abspath(pr))} · {t0}–{t1} dtk\n"
              "Baca hanya paket ini. Yang tidak ada di sini: tanya pengirim brief, jangan membuka dokumen proyek utuh.\n")
    teks = kepala + "".join(f"\n## {j}\n{isi}\n" for j, isi in bag)
    return teks, [(j, len(isi.encode())) for j, isi in bag]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("proyek"); ap.add_argument("--rentang", type=rentang, required=True); ap.add_argument("--brief", required=True)
    ap.add_argument("--kutip", action="append"); ap.add_argument("--bagian", help="nomor bagian ## REF-SPEC, mis. 5,7")
    ap.add_argument("--refspec", default="REF-SPEC.md"); ap.add_argument("--tema"); ap.add_argument("--peta")
    ap.add_argument("--aset", default="assets/ui"); ap.add_argument("-o", "--out"); ap.add_argument("--maks", type=int, default=MAKS)
    a = ap.parse_args(argv)
    teks, ukuran = susun(a)
    n = len(teks.encode())
    if n > a.maks:
        rinci = "\n".join(f"  {b:>6} B  {j}" for j, b in ukuran)
        print(f"GAGAL: paket {n} B > batas {a.maks} B. Persempit --rentang, kurangi --kutip/--bagian, atau ringkas brief.\n{rinci}", file=sys.stderr)
        return 1
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f: f.write(teks)
        print(f"paket {n} B → {a.out}")
    else:
        sys.stdout.write(teks)
    return 0


if __name__ == "__main__":
    sys.exit(main())
