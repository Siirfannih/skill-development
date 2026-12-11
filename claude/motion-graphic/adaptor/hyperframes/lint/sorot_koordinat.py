#!/usr/bin/env python3
"""LINT ADAPTOR HTML/JS: overlay sorot yang diletakkan dengan koordinat tetap, dibaca dari SUMBER (bukan dari MP4).

Sorot, cincin seleksi, outline fokus, dan kursor penunjuk wajib DITAMBAT ke kotak batas elemen target: posisinya dihitung
dari elemen (getBoundingClientRect / offsetLeft / offsetTop / offsetWidth), atau sorot dipasang sebagai anak elemen target
(position:absolute; inset:-Npx di dalam elemen itu). Koordinat tangan (left:136px; top:338px) tidak ikut bila tata letak,
skala, atau kamera berubah, lalu sorot memotong elemen atau menyelimuti dua elemen sekaligus. Pasangan pasca-render:
scripts/gerbang/sorot_tambat.py (mengukur MP4).

Ditandai (SOROT_KOORDINAT_TETAP): elemen dengan id/kelas berisi sorot|highlight|ring|seleksi|select|outline|fokus|focus|
spotlight, bergaya inline position:absolute + left/top dalam px + border/outline (cincin), DAN tidak ada kode tambatan yang
menyebut id itu (getBoundingClientRect, offsetLeft/Top/Width/Height, tambatSorot/tambat(...)) di berkas yang sama.
Juga dicatat (SOROT_GESER_TETAP): tween GSAP yang menggeser sorot itu dengan angka tetap (x:/y:/left:/top: literal),
yang memindahkan cincin antar-elemen tanpa membaca posisi elemennya.
Dikecualikan: elemen yang berada DI DALAM elemen target (inset/left/top <= 0 px dan width/height 100 %) karena itu sudah
menempel. Izin sadar: komentar `sorot-lint: izinkan <alasan>` dalam 3 baris di atas elemen; dicetak sebagai DIIZINKAN.

Pakai:  python3 adaptor/hyperframes/lint/sorot_koordinat.py <berkas|folder> [...] [--json]
Keluar: 0 BERSIH · 1 ada temuan · 2 tidak ada berkas terbaca.
"""
import json, os, re, sys

EKSTENSI = (".html", ".htm", ".js", ".jsx", ".tsx", ".ts")
RE_NAMA = re.compile(r"(sorot|highlight|ring|seleksi|select|outline|fokus|focus|spotlight)", re.I)
RE_TAG = re.compile(r"<(div|span|svg|i|b)\b([^>]*)>", re.I | re.S)
RE_ATTR = lambda n: re.compile(n + r"\s*=\s*\"([^\"]*)\"", re.I)
RE_TAMBAT = r"(getBoundingClientRect|offset(?:Left|Top|Width|Height)|tambat\w*\s*\()"


def berkas(arg):
    for a in arg:
        if os.path.isdir(a):
            for akar, dirs, files in os.walk(a):
                dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
                for f in files:
                    if f.endswith(EKSTENSI):
                        yield os.path.join(akar, f)
        elif os.path.isfile(a):
            yield a


def px(gaya, prop):
    m = re.search(r"(?:^|;)\s*" + prop + r"\s*:\s*(-?[\d.]+)px", gaya)
    return float(m.group(1)) if m else None


def periksa(p):
    teks = open(p, encoding="utf-8", errors="replace").read()
    baris_ke = lambda i: teks.count("\n", 0, i) + 1
    temuan = []
    for m in RE_TAG.finditer(teks):
        attr = m.group(2)
        idm = RE_ATTR("id").search(attr); kl = RE_ATTR("class").search(attr); st = RE_ATTR("style").search(attr)
        nama = " ".join(x.group(1) for x in (idm, kl) if x)
        if not st or not RE_NAMA.search(nama):
            continue
        g = st.group(1).replace(" ", "")
        if "position:absolute" not in g and "position:fixed" not in g:
            continue
        kiri, atas = px(g, "left"), px(g, "top")
        if kiri is None or atas is None or not re.search(r"(?:^|;)(border|outline)(-\w+)?:", g):
            continue
        if kiri <= 0 and atas <= 0 and "width:100%" in g:
            continue  # cincin di dalam elemen target: sudah menempel
        b = baris_ke(m.start())
        izin = re.search(r"sorot-lint:\s*izinkan\s+(.+)", "\n".join(teks.splitlines()[max(0, b - 4):b]))
        pid = idm.group(1) if idm else None
        tambat = bool(pid and re.search(r"[\"'#]" + re.escape(pid) + r"[\"'][^\n]{0,200}" + RE_TAMBAT, teks)) or \
            bool(pid and re.search(RE_TAMBAT + r"[^\n]{0,200}[\"'#]" + re.escape(pid) + r"[\"']", teks))
        if tambat:
            continue
        geser = []
        if pid:
            for t in re.finditer(r"\.(?:to|fromTo|set)\(\s*[\"']#" + re.escape(pid) + r"[\"'][^;]*?\{([^}]*)\}", teks):
                if re.search(r"\b(x|y|left|top)\s*:\s*-?[\d.]+", t.group(1)):
                    geser.append(baris_ke(t.start()))
        temuan.append({"aturan": "SOROT_KOORDINAT_TETAP", "berkas": p, "baris": b, "id": pid, "left": kiri, "top": atas,
                       "geser_tetap": geser, "izin": izin.group(1).strip() if izin else None})
    return temuan


def main():
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not arg or "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__); sys.exit(0 if arg or "-h" in sys.argv or "--help" in sys.argv else 2)
    fs = list(berkas(arg))
    if not fs:
        print("GAGAL: tidak ada berkas .html/.js terbaca"); sys.exit(2)
    semua = [t for f in fs for t in periksa(f)]
    aktif = [t for t in semua if not t["izin"]]
    for t in semua:
        tag = f"DIIZINKAN ({t['izin']})" if t["izin"] else t["aturan"]
        print(f"{t['berkas']}:{t['baris']}: {tag} #{t['id']} left {t['left']:g}px top {t['top']:g}px"
              + (f" · digeser dengan angka tetap di baris {', '.join(map(str, t['geser_tetap']))} (SOROT_GESER_TETAP)"
                 if t["geser_tetap"] else ""))
    if aktif:
        print("Saran: hitung posisi sorot dari elemen target (getBoundingClientRect pada t render, atau jadikan sorot anak "
              "elemen target dengan inset negatif), satu sorot = satu elemen.")
    print(f"sorot_koordinat: {len(fs)} berkas · {len(aktif)} temuan · {len(semua) - len(aktif)} diizinkan · "
          + ("BERSIH" if not aktif else "ADA TEMUAN"))
    if "--json" in sys.argv:
        print(json.dumps(semua, ensure_ascii=False))
    sys.exit(1 if aktif else 0)


if __name__ == "__main__":
    main()
