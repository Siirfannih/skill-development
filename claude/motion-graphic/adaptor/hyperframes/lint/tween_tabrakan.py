#!/usr/bin/env python3
"""LINT ADAPTOR HyperFrames: tabrakan tween GSAP di sumber HTML (bukan alat ukur MP4; QC hasil tetap membaca MP4/WAV).

Dua tween pada timeline yang sama, target yang sama, properti yang sama, dan waktu beririsan saling menimpa per frame:
gerak yang satu tampak meloncat balik atau beku. Lint ini membaca semua panggilan `<timeline>.to/from/fromTo/set(...)`
di <script> inline, termasuk panggilan multi-baris, rantai `.to().to()`, variabel timeline apa pun
(`const x = gsap.timeline(...)`), target variabel DOM, durasi/posisi berupa ekspresi dengan konstanta dari sumber
(mis. `12 / FPS` dengan `const FPS = 30;`), dan posisi relatif GSAP (`"<"`, `">"`, `"+=0.2"`, `"<0.1"`, tanpa posisi).
Panggilan yang waktunya tidak bisa dipastikan (mis. memakai indeks perulangan) dihitung "tak terpecahkan" dan dicetak,
bukan dianggap bersih. Panggilan di dalam fungsi/perulangan dibandingkan hanya dengan panggilan di badan fungsi yang sama
(satu iterasi = satu elemen). `overwrite: true|"auto"` dicatat sebagai tabrakan yang ditangani GSAP.

Pakai:  python3 adaptor/hyperframes/lint/tween_tabrakan.py <index.html> [--runtime] [--abaikan "#a,#b"] [--json]
        --runtime: muat halaman di Chrome (lint/tl_dump.js, butuh node + puppeteer-core) dan baca tween nyata dari
        window.__timelines: wajib untuk template yang waktunya dihitung saat jalan (kata, variabel, perulangan).
Keluar: 0 BERSIH (semua panggilan terpecahkan, tanpa tabrakan) · 1 TABRAKAN · 2 berkas tak terbaca, TIDAK TERBACA (ada GSAP,
        0 tween terpecahkan), atau TIDAK LENGKAP (sebagian panggilan tak terpecahkan: pakai --runtime).
Asal: perbaikan temuan F001/F007 audit gemini v3 (parser per baris = 0 tween terbaca = LULUS palsu).
"""
import ast
import json
import math
import re
import sys

ALIAS = {"scaleX": "scale", "scaleY": "scale", "rotationZ": "rotation", "rotate": "rotation", "autoAlpha": "opacity"}
BUKAN_PROPERTI = {"duration", "ease", "immediateRender", "transformOrigin", "stagger", "onUpdate", "onComplete", "onStart",
                  "overwrite", "repeat", "yoyo", "delay", "repeatDelay", "paused", "id", "data", "callbackScope",
                  "onReverseComplete", "onRepeat", "lazy", "inherit", "runBackwards", "startAt", "keyframes"}
GSAP_BAWAAN_DURASI = 0.5  # GSAP 3: duration bawaan 0,5 dtk (gsap.defaults)
EPS = 1e-3


def buang_komentar(s):
    """Ganti komentar JS dengan spasi (baris baru dipertahankan, jadi offset/baris tetap); hormati string & template."""
    out, i, n = list(s), 0, len(s)
    while i < n:
        c = s[i]
        if c in "\"'`":
            j = i + 1
            while j < n and s[j] != c:
                j += 2 if s[j] == "\\" else 1
            i = j + 1
        elif s.startswith("//", i):
            j = s.find("\n", i); j = n if j < 0 else j
            for k in range(i, j): out[k] = " "
            i = j
        elif s.startswith("/*", i):
            j = s.find("*/", i + 2); j = n if j < 0 else j + 2
            for k in range(i, j):
                if out[k] != "\n": out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def tutup(s, i):
    """i = indeks setelah kurung buka; kembalikan indeks kurung tutup pasangannya (hormati string/template/kurung lain)."""
    d, n = 1, len(s)
    while i < n:
        c = s[i]
        if c in "\"'`":
            j = i + 1
            while j < n and s[j] != c:
                j += 2 if s[j] == "\\" else 1
            i = j + 1; continue
        if c in "([{": d += 1
        elif c in ")]}":
            d -= 1
            if d == 0: return i
        i += 1
    return -1


def pisah(s, sep=","):
    """Pisah di tingkat teratas (di luar kurung dan string)."""
    out, d, buf, i, n = [], 0, [], 0, len(s)
    while i < n:
        c = s[i]
        if c in "\"'`":
            j = i + 1
            while j < n and s[j] != c:
                j += 2 if s[j] == "\\" else 1
            buf.append(s[i:j + 1]); i = j + 1; continue
        if c in "([{": d += 1
        elif c in ")]}": d -= 1
        if c == sep and d == 0:
            out.append("".join(buf)); buf = []
        else:
            buf.append(c)
        i += 1
    if "".join(buf).strip(): out.append("".join(buf))
    return [x.strip() for x in out]


FUNGSI = {"Math.min": min, "Math.max": max, "Math.round": round, "Math.floor": math.floor, "Math.ceil": math.ceil,
          "Math.abs": abs, "Math.sqrt": math.sqrt}


def nilai(expr, konst):
    """Evaluasi aman ekspresi angka JS sederhana. None bila tidak bisa dipastikan."""
    if expr is None: return None
    e = expr.strip()
    if not e or re.search(r"[?`]|=>|\bfunction\b", e): return None
    for k in FUNGSI:
        e = e.replace(k, k.replace(".", "_"))
    e = e.replace("Math.PI", "3.141592653589793")
    try:
        t = ast.parse(e, mode="eval")
    except SyntaxError:
        return None
    fung = {k.replace(".", "_"): v for k, v in FUNGSI.items()}

    def ev(x):
        if isinstance(x, ast.Expression): return ev(x.body)
        if isinstance(x, ast.Constant) and isinstance(x.value, (int, float)) and not isinstance(x.value, bool): return float(x.value)
        if isinstance(x, ast.Name):
            if x.id in konst: return konst[x.id]
            raise ValueError(x.id)
        if isinstance(x, ast.UnaryOp) and isinstance(x.op, (ast.UAdd, ast.USub)):
            v = ev(x.operand); return v if isinstance(x.op, ast.UAdd) else -v
        if isinstance(x, ast.BinOp) and isinstance(x.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow)):
            a, b = ev(x.left), ev(x.right)
            return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b, ast.Div: a / b if b else float("nan"),
                    ast.Mod: a % b if b else float("nan"), ast.Pow: a ** b}[type(x.op)]
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id in fung and not x.keywords:
            return float(fung[x.func.id](*[ev(a) for a in x.args]))
        raise ValueError(ast.dump(x)[:40])
    try:
        v = ev(t)
        return v if math.isfinite(v) else None
    except (ValueError, ZeroDivisionError, TypeError, OverflowError):
        return None


def konstanta(js):
    """const/let/var NAMA = <ekspresi angka> di tingkat mana pun (nama yang dideklarasi ulang dengan nilai beda dibuang)."""
    konst, ganda = {}, set()
    for m in re.finditer(r"\b(?:const|let|var)\s+", js):
        akhir = js.find(";", m.end()); akhir = len(js) if akhir < 0 else akhir
        for dek in pisah(js[m.end():akhir]):
            mm = re.match(r"([A-Za-z_$][\w$]*)\s*=\s*(.+)$", dek, re.S)
            if not mm: continue
            v = nilai(mm.group(2), konst)
            if v is None: continue
            if mm.group(1) in konst and konst[mm.group(1)] != v: ganda.add(mm.group(1))
            konst[mm.group(1)] = v
    for g in ganda: konst.pop(g, None)
    return konst


def objek(s):
    """{a: 1, b: x} -> dict kunci -> teks nilai (tingkat teratas saja)."""
    s = s.strip()
    if not (s.startswith("{") and s.endswith("}")): return None
    d = {}
    for bag in pisah(s[1:-1]):
        if not bag or bag.startswith("..."): continue
        kv = pisah(bag, ":")
        k = kv[0].strip().strip("\"'")
        if re.match(r"^[A-Za-z_$][\w$]*$", k): d[k] = ":".join(kv[1:]).strip() if len(kv) > 1 else k
    return d


def target_teks(s):
    s = s.strip()
    if s.startswith("[") and s.endswith("]"): return [t for x in pisah(s[1:-1]) for t in target_teks(x)]
    m = re.match(r"^([\"'])(.*)\1$", s, re.S)
    if m: return [x.strip() for x in m.group(2).split(",")]  # "#a, #b" = dua target
    return ["var:" + re.sub(r"\s+", "", s)]


def rentang_fungsi(js):
    """Rentang badan fungsi/arrow/perulangan: panggilan di dalamnya berjalan per iterasi/per elemen."""
    out = []
    for m in re.finditer(r"=>\s*|\bfunction\b[^{]*|\bfor\s*\(", js):
        if js[m.start():m.start() + 3] == "for":
            k = tutup(js, m.end());
            if k < 0: continue
            j = k + 1
            while j < len(js) and js[j].isspace(): j += 1
            if j < len(js) and js[j] == "{":
                out.append((j, tutup(js, j + 1)))
            continue
        j = m.end()
        while j < len(js) and js[j].isspace(): j += 1
        if j < len(js) and js[j] == "{":
            out.append((j, tutup(js, j + 1)))
        else:  # badan ekspresi: sampai kurung penutup yang membungkusnya
            d, k = 0, j
            while k < len(js):
                c = js[k]
                if c in "([{": d += 1
                elif c in ")]}":
                    if d == 0: break
                    d -= 1
                elif c == ";" and d == 0: break
                k += 1
            out.append((j, k))
    return [r for r in out if r[1] > r[0]]


def cari_tabrakan(tw):
    """Pasangan tween pada timeline+target(+lingkup fungsi) sama, properti sama, waktu beririsan."""
    tabrakan = []
    kel = {}
    for w in tw:
        kel.setdefault((w["tl"], w["target"], w["lingkup"]), []).append(w)
    for ws in kel.values():
        ws.sort(key=lambda w: (w["t0"], w["baris"]))
        for i, a in enumerate(ws):
            for b in ws[i + 1:]:
                sama = sorted(set(a["props"]) & set(b["props"]))
                if not sama: continue
                if a["t1"] - a["t0"] > EPS and b["t1"] - b["t0"] > EPS:
                    iris = b["t0"] < a["t1"] - EPS and a["t0"] < b["t1"] - EPS
                else:  # set (durasi 0) di dalam tween lain = nilai set ditimpa tween di frame berikutnya
                    tw0, z = (a, b) if a["t1"] - a["t0"] > EPS else (b, a)
                    iris = tw0["t1"] - tw0["t0"] > EPS and tw0["t0"] + EPS < z["t0"] < tw0["t1"] - EPS
                if iris:
                    tabrakan.append({"tl": a["tl"], "target": a["target"], "props": sama, "a": [a["t0"], a["t1"], a["baris"]],
                                     "b": [b["t0"], b["t1"], b["baris"]], "ditangani_overwrite": a["overwrite"] or b["overwrite"],
                                     "dalam_fungsi": a["lingkup"] is not None})
    return tabrakan


def pindai(html, abaikan=()):
    skrip = [(m.start(1), m.group(1)) for m in re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S | re.I)]
    baris_dari = lambda off: html.count("\n", 0, off) + 1
    tw, tak, catatan = [], [], []
    ada_gsap = False
    for off0, mentah in skrip:
        js = buang_komentar(mentah)
        if "gsap" not in js: continue
        ada_gsap = True
        konst = konstanta(js)
        tlvar = set(re.findall(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*gsap\.timeline\s*\(", js))
        tlvar |= set(re.findall(r"\b([A-Za-z_$][\w$]*)\s*=\s*gsap\.timeline\s*\(", js))
        if not tlvar: catatan.append("ada gsap tetapi tidak ada `gsap.timeline(...)` (tween global tidak diperiksa)")
        label = {}
        for m in re.finditer(r"\b([A-Za-z_$][\w$]*)\s*\.\s*addLabel\s*\(\s*([\"'])([^\"']+)\2\s*,\s*([^)]*)\)", js):
            v = nilai(m.group(4), konst)
            if v is not None: label[(m.group(1), m.group(3))] = v
        fungsi = rentang_fungsi(js)
        panggil = []
        pola = re.compile(r"\b(" + "|".join(map(re.escape, sorted(tlvar))) + r")\s*\.\s*(to|from|fromTo|set)\s*\(") if tlvar else None
        mulai = [(m.start(), m.group(1), m.group(2), m.end()) for m in pola.finditer(js)] if pola else []
        dilihat = set()
        for st, tv, jenis, buka in mulai:
            while True:  # rantai .to(...).to(...)
                if buka in dilihat: break
                dilihat.add(buka)
                k = tutup(js, buka)
                if k < 0: tak.append({"baris": baris_dari(off0 + st), "alasan": "kurung tidak tertutup"}); break
                panggil.append((st, tv, jenis, js[buka:k]))
                mm = re.match(r"\s*\.\s*(to|from|fromTo|set)\s*\(", js[k + 1:])
                if not mm: break
                st, jenis, buka = k + 1, mm.group(1), k + 1 + mm.end()
        panggil.sort(key=lambda p: p[0])
        akhir_tl, sebelum = {}, {}
        for st, tv, jenis, argteks in panggil:
            ln = baris_dari(off0 + st)
            args = pisah(argteks)
            fn = [r for r in fungsi if r[0] <= st < r[1]]
            lingkup = max(fn, key=lambda r: r[0])[0] if fn else None
            n_obj = 2 if jenis == "fromTo" else 1
            if len(args) < 1 + n_obj:
                tak.append({"baris": ln, "alasan": f"{jenis}: argumen kurang"}); continue
            ob = [objek(a) for a in args[1:1 + n_obj]]
            if any(o is None for o in ob):
                tak.append({"baris": ln, "alasan": f"{jenis}: objek vars bukan literal"}); continue
            vars_ = ob[-1]
            props = {ALIAS.get(k, k) for o in ob for k in o if k not in BUKAN_PROPERTI}
            pos_teks = args[1 + n_obj] if len(args) > 1 + n_obj else None
            dur = 0.0 if jenis == "set" else (nilai(vars_["duration"], konst) if "duration" in vars_ else GSAP_BAWAAN_DURASI)
            if dur is None:
                tak.append({"baris": ln, "alasan": f"duration tak terpecahkan: {vars_['duration']}"}); akhir_tl[tv] = None; continue
            if "stagger" in vars_:
                tak.append({"baris": ln, "alasan": "stagger: jumlah elemen tidak diketahui dari sumber"}); akhir_tl[tv] = None; continue
            if "delay" in vars_:
                dl = nilai(vars_["delay"], konst)
                if dl is None: tak.append({"baris": ln, "alasan": "delay tak terpecahkan"}); continue
            else:
                dl = 0.0
            ujung = akhir_tl.get(tv, 0.0)
            sb = sebelum.get(tv)
            t0 = None
            if pos_teks is None:
                t0 = ujung
            else:
                ms = re.match(r"^([\"'])(.*)\1$", pos_teks.strip(), re.S)
                if ms:
                    p = ms.group(2).strip()
                    mr = re.match(r"^([<>])?\s*(\+=|-=)?\s*([-+]?[\d.]+)?$", p)
                    if mr and (mr.group(1) or mr.group(2)):
                        acuan = ujung if not mr.group(1) else (None if sb is None else (sb[0] if mr.group(1) == "<" else sb[1]))
                        geser = float(mr.group(3) or 0) * (-1 if mr.group(2) == "-=" else 1)
                        t0 = None if acuan is None else acuan + geser
                    elif (tv, p) in label:
                        t0 = label[(tv, p)]
                else:
                    t0 = nilai(pos_teks, konst)
            if t0 is None:
                tak.append({"baris": ln, "alasan": f"posisi tak terpecahkan: {pos_teks}" + (" (dalam fungsi/perulangan)" if lingkup is not None else "")})
                akhir_tl[tv] = None if lingkup is None else akhir_tl.get(tv); continue
            t0 += dl
            t1 = t0 + dur
            if lingkup is None and akhir_tl.get(tv, 0.0) is not None:
                akhir_tl[tv] = max(akhir_tl.get(tv, 0.0), t1)
            sebelum[tv] = (t0, t1)
            ow = str(vars_.get("overwrite", "")).strip("\"' ")
            for t in target_teks(args[0]):
                if t in abaikan: continue
                tw.append({"tl": tv, "target": t, "lingkup": lingkup, "props": sorted(props), "t0": round(t0, 4), "t1": round(t1, 4),
                           "baris": ln, "jenis": jenis, "overwrite": ow in ("true", "auto")})
    tabrakan = cari_tabrakan(tw)
    return {"ada_gsap": ada_gsap, "tween": tw, "tak_terpecahkan": tak, "tabrakan": tabrakan, "catatan": catatan}


def main():
    a = [x for x in sys.argv[1:]]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); sys.exit(0 if a else 2)
    abaikan = set()
    if "--abaikan" in a:
        abaikan = set(x.strip() for x in a[a.index("--abaikan") + 1].split(",")); del a[a.index("--abaikan"):a.index("--abaikan") + 2]
    js_out = "--json" in a; a = [x for x in a if x != "--json"]
    try:
        html = open(a[0], encoding="utf-8").read()
    except (OSError, IndexError) as e:
        print(f"LINT ADAPTOR tween_tabrakan: berkas tidak terbaca ({e})"); sys.exit(2)
    if "--runtime" in a:  # waktu nyata dari halaman (template berbasis data/perulangan): node tl_dump.js
        import os, subprocess
        a = [x for x in a if x != "--runtime"]
        try:
            pr = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tl_dump.js"), a[0]],
                                capture_output=True, text=True, timeout=180)
        except FileNotFoundError:
            print("PASANG DULU: node (untuk --runtime)"); sys.exit(2)
        if pr.returncode:
            print(pr.stderr.strip() or "tl_dump.js gagal"); sys.exit(2)
        d = json.loads(pr.stdout)
        tw = [dict(w, lingkup=None, baris="runtime", jenis="?", props=sorted({ALIAS.get(p, p) for p in w["props"]}))
              for w in d["tween"] if w["target"] not in abaikan]
        r = {"ada_gsap": d["gsap"], "tween": tw, "tak_terpecahkan": [], "tabrakan": cari_tabrakan(tw),
             "catatan": ["mode --runtime: waktu dari window.__timelines di Chrome (" + ", ".join(d["timelines"]) + ")"]
                        + ["galat halaman: " + g for g in d.get("galat_halaman", [])]}
    else:
        r = pindai(html, abaikan)
    nyata = [h for h in r["tabrakan"] if not h["ditangani_overwrite"]]
    if not r["ada_gsap"]: status, kode = "TIDAK ADA GSAP (tidak ada yang diperiksa)", 0
    elif not r["tween"]: status, kode = "TIDAK TERBACA (ada GSAP, 0 tween terpecahkan: tidak bisa dinyatakan bersih)", 2
    elif nyata: status, kode = "TABRAKAN", 1
    elif r["tak_terpecahkan"]:
        status, kode = (f"TIDAK LENGKAP ({len(r['tak_terpecahkan'])} panggilan tak terpecahkan; tidak bisa dinyatakan bersih,"
                        " jalankan dengan --runtime)"), 2
    else: status, kode = "BERSIH", 0
    if js_out:
        print(json.dumps({**r, "status": status}, ensure_ascii=False, indent=1))
    else:
        print(f"lint adaptor HyperFrames ({'timeline nyata di Chrome' if r['catatan'] and 'runtime' in r['catatan'][0] else 'sumber GSAP'}, bukan MP4) · {a[0]}")
        print(f"  tween terpecahkan: {len(r['tween'])} · tak terpecahkan: {len(r['tak_terpecahkan'])} · tabrakan: {len(nyata)}"
              f" · ditangani overwrite: {len(r['tabrakan']) - len(nyata)}")
        for c in r["catatan"]: print("  catatan:", c)
        for t in r["tak_terpecahkan"][:12]: print(f"  tak terpecahkan baris {t['baris']}: {t['alasan']}")
        if len(r["tak_terpecahkan"]) > 12: print(f"  ... {len(r['tak_terpecahkan']) - 12} lagi (--json)")
        for h in r["tabrakan"]:
            tag = "ditangani overwrite" if h["ditangani_overwrite"] else "TABRAKAN"
            print(f"  {tag} {h['target']} [{','.join(h['props'])}] {h['a'][0]:.3f}-{h['a'][1]:.3f} dtk (baris {h['a'][2]}) x "
                  f"{h['b'][0]:.3f}-{h['b'][1]:.3f} dtk (baris {h['b'][2]})" + (" · per iterasi fungsi" if h["dalam_fungsi"] else ""))
        if nyata:
            print("  saran: geser tween kedua ke akhir yang pertama, gabungkan ke satu tween, atau pisahkan properti ke elemen pembungkus.")
        print("LINT ADAPTOR tween_tabrakan:", status)
    sys.exit(kode)


if __name__ == "__main__":
    main()
