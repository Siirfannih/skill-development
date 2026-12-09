#!/usr/bin/env python3
"""LINT ADAPTOR HTML/CSS: pola latar yang rawan terlihat murahan, dibaca dari SUMBER (bukan alat ukur MP4).
Banding/spotlight pada hasil render diukur dari MP4 oleh alat QC pasca-render; lint ini hanya menangkap polanya lebih awal.

Aturan (temuan F002 audit gemini v3; ambang dari toolkit/latar/latar_gen.py versi gemini, berlabel ASUMSI, belum diukur):
  CENTERED_RADIAL_SPOT   radial-gradient berpusat di tengah frame (20-80 % kedua sumbu, `at center`, atau TANPA posisi =
                         tengah menurut CSS) dengan < 8 stop warna: membentuk spotlight/blob tengah.
  COARSE_RADIAL_STOPS    radial-gradient lembut hanya 2-3 stop: rawan cincin dan banding.
  DARK_VIGNETTE_RADIAL   vignette radial dari pusat transparan ke gelap di tengah frame.
  GRID_OPACITY           garis grid tipis (stop <= 3 px pada linear/repeating gradient) dengan alfa > 0,20.
  GRAIN_OPACITY          lapisan grain/noise (selektor/kelas berisi grain|noise, atau feTurbulence) dengan opacity > 0,025.
Dikecualikan: pola titik/garis kecil berulang (semua posisi stop dalam px <= 6 px = tekstur, bukan cahaya), bentuk
bertepi keras (dua stop berurutan berjarak <= 2 px = cakram/lingkaran padat), gradien pada properti mask (potongan bentuk),
dan bayangan pada objek kecil (aturan CSS dengan width dan height eksplisit <= 600 px).
Izin sadar: tulis `latar-lint: izinkan <alasan>` di komentar dalam 3 baris di atas gradien; dicetak sebagai DIIZINKAN.
Membaca lintas baris (gradien multi-baris) dan berkas .html/.css/.tsx/.jsx/.ts/.js/.py.

Pakai:  python3 adaptor/hyperframes/lint/latar_lint.py <berkas|folder> [...] [--json]
Keluar: 0 BERSIH · 1 ada temuan · 2 tidak ada berkas terbaca.
"""
import json
import os
import re
import sys

STOP_HALUS_MIN = 8        # ASUMSI dari latar_gen.py gemini (gradien halus 11 stop Gaussian)
GRID_ALFA_MAKS = 0.20     # ASUMSI dari latar_gen.py gemini GRID_OPACITY_MAX
GRAIN_ALFA_MAKS = 0.025   # ASUMSI dari latar_gen.py gemini GRAIN_MAX
OBJEK_MAKS_PX = 600       # ASUMSI: aturan CSS dengan width DAN height eksplisit <= 600 px = objek, bukan latar frame
EKSTENSI = (".html", ".htm", ".css", ".tsx", ".jsx", ".ts", ".js", ".py")
WARNA = re.compile(r"#[0-9a-fA-F]{3,8}\b|(?:rgba?|hsla?|oklch|oklab|lch|lab|hwb|color)\([^)]*\)|\btransparent\b|\b(?:white|black|red|blue|green|yellow|orange|gray|grey|currentColor)\b")
BENTUK = re.compile(r"^\s*(?:circle|ellipse|closest-side|closest-corner|farthest-side|farthest-corner|at\b|[\d.]+(?:px|%|em|vw|vh)\b)", re.I)


def tutup(s, i):
    d = 1
    while i < len(s):
        c = s[i]
        if c == "(": d += 1
        elif c == ")":
            d -= 1
            if d == 0: return i
        i += 1
    return -1


def pisah(s):
    out, d, buf = [], 0, []
    for c in s:
        if c == "(": d += 1
        elif c == ")": d -= 1
        if c == "," and d == 0: out.append("".join(buf).strip()); buf = []
        else: buf.append(c)
    if "".join(buf).strip(): out.append("".join(buf).strip())
    return out


def alfa(w):
    m = re.match(r"(?:rgba?|hsla?|oklch|oklab|lch|lab|hwb|color)\(([^)]*)\)", w.strip(), re.I)
    if m:
        if "/" in m.group(1):
            v = m.group(1).split("/")[-1].strip()
            try: return float(v.rstrip("%")) / (100 if v.endswith("%") else 1)
            except ValueError: return 1.0
        p = [x for x in re.split(r"[,\s]+", m.group(1).strip()) if x]
        if len(p) >= 4 and "," in m.group(1):
            try: return float(p[3].rstrip("%")) / (100 if p[3].endswith("%") else 1)
            except ValueError: return 1.0
    if w.lower() == "transparent": return 0.0
    m = re.match(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{4})$", w)
    if m: return int(m.group(1)[6:], 16) / 255 if len(m.group(1)) == 8 else int(m.group(1)[3] * 2, 16) / 255
    return 1.0


def posisi_px(stop):
    return [float(x) for x in re.findall(r"(-?[\d.]+)px", WARNA.sub("", stop))]


def stop_dari(args):
    return [a for a in args if WARNA.search(a)]


def izin(teks, off):
    awal = teks.rfind("\n", 0, off)
    for _ in range(3):
        awal = teks.rfind("\n", 0, max(awal, 0))
    m = re.search(r"latar-lint:\s*izinkan\s+([^*\n]+)", teks[max(awal, 0):off])
    return m.group(1).strip(" -*/>") if m else None


def periksa(path):
    teks = open(path, encoding="utf-8", errors="ignore").read()
    baris = lambda off: teks.count("\n", 0, off) + 1
    temuan = []

    def catat(off, aturan, detail, saran):
        iz = izin(teks, off)
        temuan.append({"berkas": path, "baris": baris(off), "aturan": aturan, "detail": detail, "saran": saran, "izin": iz})

    for m in re.finditer(r"(repeating-)?(radial|linear|conic)-gradient\s*\(", teks, re.I):
        k = tutup(teks, m.end())
        if k < 0: continue
        isi = re.sub(r"\s+", " ", teks[m.end():k])
        args = pisah(isi)
        stops = stop_dari(args)
        px = [v for s in stops for v in posisi_px(s)]
        tekstur = bool(px) and len(px) >= len(stops) - 1 and max(abs(v) for v in px) <= 6 and not re.search(r"\d%", " ".join(stops))
        keras = any(abs(b - a) <= 2 for a, b in zip(px, px[1:])) if len(px) >= 2 else False
        jenis = m.group(2).lower()
        awal_dek = max(teks.rfind(";", 0, m.start()), teks.rfind("{", 0, m.start()), teks.rfind("\n\n", 0, m.start()))
        properti = teks[awal_dek + 1:m.start()].split(":")[0].strip().lower()
        if "mask" in properti:
            continue  # mask = bentuk/potongan, bukan cahaya
        blok_a, blok_b = teks.rfind("{", 0, m.start()), teks.find("}", m.start())
        blok = teks[blok_a:blok_b] if blok_a >= 0 and blok_b > 0 else ""
        uk = [float(x) for x in re.findall(r"(?<![-\w])(?:width|height)\s*:\s*([\d.]+)px", blok)]
        if len(uk) >= 2 and max(uk) <= OBJEK_MAKS_PX:
            continue  # bayangan pada objek kecil (cakram, tombol), bukan pencahayaan frame
        if jenis == "radial" and not tekstur and not keras and not m.group(1):
            kepala = args[0] if args and (BENTUK.match(args[0]) or not WARNA.search(args[0])) else ""
            pm = re.search(r"\bat\s+(-?[\d.]+)%\s+(-?[\d.]+)%", kepala)
            if pm: px_, py_ = float(pm.group(1)), float(pm.group(2)); tengah = 20 <= px_ <= 80 and 20 <= py_ <= 80; tempat = f"{px_:g}% {py_:g}%"
            elif re.search(r"\bat\b", kepala):
                kata = re.search(r"\bat\s+([a-z ]+)", kepala.lower()); kata = kata.group(1).strip() if kata else ""
                tengah = kata in ("center", "center center", "50%", ""); tempat = "at " + kata
            else: tengah, tempat = True, "tanpa posisi (CSS: tengah)"
            vignette = len(stops) >= 2 and alfa(WARNA.search(stops[0]).group(0)) < 0.05 and alfa(WARNA.search(stops[-1]).group(0)) > 0.3
            if tengah and vignette:
                catat(m.start(), "DARK_VIGNETTE_RADIAL", f"vignette radial di tengah ({tempat}), {len(stops)} stop",
                      "matikan vignette di layar UI terang, atau gelapkan tepi dengan gradien linear lembut per sisi")
            elif tengah and len(stops) < STOP_HALUS_MIN:
                catat(m.start(), "CENTERED_RADIAL_SPOT", f"radial-gradient di tengah ({tempat}) dengan {len(stops)} stop",
                      "taruh sumber cahaya di tepi/luar frame dengan falloff >= 8 stop, atau biarkan latar rata + tekstur halus")
            elif 2 <= len(stops) <= 3:
                catat(m.start(), "COARSE_RADIAL_STOPS", f"radial-gradient lembut hanya {len(stops)} stop ({tempat})",
                      "tambah stop sepanjang kurva falloff (>= 8) supaya tidak muncul cincin/banding di encode")
        if jenis in ("linear", "repeating") or m.group(1):
            tipis = [s for s in stops if posisi_px(s) and max(abs(v) for v in posisi_px(s)) <= 3 and alfa(WARNA.search(s).group(0)) > 0]
            for s in tipis:
                a = alfa(WARNA.search(s).group(0))
                if a > GRID_ALFA_MAKS:
                    catat(m.start(), "GRID_OPACITY", f"garis grid tipis alfa {a:.2f} > {GRID_ALFA_MAKS}",
                          f"turunkan alfa garis ke <= {GRID_ALFA_MAKS} (grid latar harus nyaris tak terlihat)"); break
    for m in re.finditer(r"([^{}]*(?:grain|noise)[^{}]*)\{([^}]*)\}", teks, re.I):
        om = re.search(r"(?<![-\w])opacity\s*:\s*([\d.]+)", m.group(2))
        if om and float(om.group(1)) > GRAIN_ALFA_MAKS:
            catat(m.start(2), "GRAIN_OPACITY", f"lapisan grain/noise opacity {float(om.group(1)):g} > {GRAIN_ALFA_MAKS}",
                  f"turunkan opacity grain ke <= {GRAIN_ALFA_MAKS}; grain di atas itu terbaca sebagai kotor/noise encode")
    return temuan


def kumpulkan(jalur):
    for p in jalur:
        if os.path.isdir(p):
            for akar, dirs, fs in os.walk(p):
                dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "lib")]
                for f in sorted(fs):
                    if f.endswith(EKSTENSI): yield os.path.join(akar, f)
        elif os.path.isfile(p):
            yield p


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); sys.exit(0 if a else 2)
    js = "--json" in a; a = [x for x in a if x != "--json"]
    berkas = list(kumpulkan(a))
    if not berkas:
        print("LINT ADAPTOR latar: tidak ada berkas terbaca"); sys.exit(2)
    semua = [t for b in berkas for t in periksa(b)]
    nyata = [t for t in semua if not t["izin"]]
    if js:
        print(json.dumps({"berkas": len(berkas), "temuan": semua}, ensure_ascii=False, indent=1))
    else:
        print(f"lint adaptor HTML/CSS (sumber, bukan MP4) · {len(berkas)} berkas · temuan {len(nyata)} · diizinkan {len(semua) - len(nyata)}")
        print(f"  ambang ASUMSI (latar_gen.py gemini, belum diukur): stop halus >= {STOP_HALUS_MIN}, alfa grid <= {GRID_ALFA_MAKS}, grain <= {GRAIN_ALFA_MAKS}")
        for t in semua:
            tag = f"DIIZINKAN ({t['izin']})" if t["izin"] else t["aturan"]
            print(f"  {t['berkas']}:{t['baris']} {tag}: {t['detail']}" + ("" if t["izin"] else f"\n      saran: {t['saran']}"))
        print("LINT ADAPTOR latar:", "BERSIH" if not nyata else f"{len(nyata)} TEMUAN")
    sys.exit(1 if nyata else 0)


if __name__ == "__main__":
    main()
