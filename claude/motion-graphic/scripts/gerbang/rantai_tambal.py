#!/usr/bin/env python3
"""Meteran rantai_tambal: berapa lapis skrip tambalan (patch) yang dipakai skrip render proyek sebelum render.

Revisi = diff di SUMBER komposisi (`references/revisi-orkestrasi.md` §3). Tambalan berlapis (skrip patch yang menyunting
keluaran patch sebelumnya) menyembunyikan desain dari sumber: setiap lapis menambah elemen di atas hasil lama, dan setiap
elemen baru membuka tempat cacat baru. Tuntunly R22 = basis R20 + patch_r21 -> r21b -> r21c -> r22 (4 lapis di skrip
render, 14 skrip patch_* di proyek); plat subtitle (K29) dan sorot lepas (K30) lahir dan bertahan di rantai ini.
Batas: maksimal 1 lapis; lebih dari itu dikonsolidasikan ke sumber dulu. Alat ini MELAPOR, tidak menolak; serah_gate
dengan --proyek mencetak PERINGATAN bila > 1 lapis.

Cara hitung: setiap skrip render di proyek (berkas .sh/.bash/Makefile yang memanggil render: `hyperframes render`,
`remotion render`, `render.sh`, `npx ... render`, atau bernama render*/final*) dibaca baris demi baris (komentar dibuang);
setiap pemanggilan skrip yang namanya berisi `patch`/`tambal` (python/node/bash) = satu lapis, urut sesuai baris.
Skrip render yang memanggil skrip render lain ikut diikuti (satu tingkat). Basis yang namanya `basis_*` atau keluaran
patch lain dicatat sebagai petunjuk lapis tersembunyi.

Pakai:  python3 rantai_tambal.py --proyek DIR [--maks 1] [--json out.json]
Keluar: 0 DALAM TARGET (<= maks lapis) · 1 DI LUAR TARGET · 2 folder tidak ada.
"""
import argparse, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _indera_umum import putusan  # noqa: E402

RE_RENDER = re.compile(r"(hyperframes\s+render|remotion\s+render|render\.sh|npx\s+\S+\s+render|ffmpeg\b.*-i\s+\S+\.html)")
RE_PATCH = re.compile(r"(?:python3?|node|bash|sh|\./)?\s*([\w./-]*(?:patch|tambal)[\w.-]*\.(?:py|js|mjs|sh))", re.I)
RE_BASIS = re.compile(r"basis[_-]\w+\.html?")
LEWATI = {"node_modules", ".git", "render", "archive", "_arsip", "__pycache__"}


def baris_kode(p):
    try:
        teks = open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        return []
    return [l.split("#", 1)[0] if not l.lstrip().startswith("#!") else "" for l in teks.splitlines()]


def skrip_render(proyek):
    out = []
    for akar, dirs, files in os.walk(proyek):
        dirs[:] = [d for d in dirs if d not in LEWATI]
        for f in files:
            if not (f.endswith((".sh", ".bash")) or f == "Makefile"):
                continue
            p = os.path.join(akar, f)
            kode = "\n".join(baris_kode(p))
            if RE_RENDER.search(kode) or re.match(r"(render|final)", f):
                out.append(p)
    return sorted(out)


def lapisan(p, proyek, ikuti=True):
    """-> daftar (berkas patch, baris) urut pemanggilan, termasuk dari skrip render yang dipanggil (satu tingkat)."""
    hasil = []
    for i, l in enumerate(baris_kode(p), 1):
        for m in RE_PATCH.finditer(l):
            if re.search(r"\b(python3?|node|bash|sh)\b|^\s*\./", l):
                hasil.append((m.group(1), i))
        if ikuti:
            for m in re.finditer(r"([\w./-]+\.sh)\b", l):
                q = os.path.normpath(os.path.join(proyek, m.group(1)))
                if os.path.isfile(q) and os.path.abspath(q) != os.path.abspath(p) and not RE_PATCH.search(m.group(1)):
                    hasil += [(f"{x} (lewat {os.path.relpath(q, proyek)})", b) for x, b in lapisan(q, proyek, False)]
    return hasil


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--proyek", required=True)
    ap.add_argument("--maks", type=int, default=1, help="lapis tambalan yang masih wajar (bawaan 1)")
    ap.add_argument("--json")
    a = ap.parse_args()
    if not os.path.isdir(a.proyek):
        print(f"GAGAL: folder proyek {a.proyek} tidak ada"); sys.exit(2)
    skrip = skrip_render(a.proyek)
    per = []
    for p in skrip:
        ls = lapisan(p, a.proyek)
        kode = "\n".join(baris_kode(p))
        basis = sorted(set(RE_BASIS.findall(kode)))
        for x, _ in ls:
            q = os.path.join(a.proyek, x.split(" ")[0])
            if os.path.isfile(q):
                basis += [b for b in RE_BASIS.findall("\n".join(baris_kode(q))) if b not in basis]
        per.append({"skrip": os.path.relpath(p, a.proyek), "lapis": len(ls), "patch": [x for x, _ in ls], "basis": sorted(set(basis))})
    semua_patch = []
    for akar, dirs, files in os.walk(a.proyek):
        dirs[:] = [d for d in dirs if d not in LEWATI]
        semua_patch += [os.path.relpath(os.path.join(akar, f), a.proyek) for f in files
                        if re.search(r"(patch|tambal)", f, re.I) and f.endswith((".py", ".js", ".mjs", ".sh"))]
    maks = max([x["lapis"] for x in per], default=0)
    baris = [f"rantai_tambal {a.proyek}", f"  skrip render: {len(per)} · skrip patch di proyek: {len(semua_patch)}",
             f"  lapis terdalam: {maks} (batas {a.maks})"]
    for x in sorted(per, key=lambda x: -x["lapis"]):
        if x["lapis"]:
            baris.append(f"  - {x['skrip']}: {x['lapis']} lapis: {' -> '.join(x['patch'])}"
                         + (f" · basis {', '.join(x['basis'])} (keluaran tambalan lama?)" if x["basis"] else ""))
    saran = []
    if maks > a.maks:
        saran.append("Konsolidasikan rantai ke sumber komposisi: terapkan hasil tambalan ke berkas sumber, hapus lapis "
                     "patch, lalu revisi berikutnya = diff di sumber (revisi-orkestrasi.md §3, 'Rantai tambalan').")
    data = {"proyek": a.proyek, "maks": a.maks, "lapis_terdalam": maks, "skrip": per, "patch": sorted(semua_patch),
            "butir": [x for x in per if x["lapis"] > a.maks]}
    sys.exit(putusan("rantai_tambal", maks <= a.maks, baris, saran, a.json, data))


if __name__ == "__main__":
    main()
