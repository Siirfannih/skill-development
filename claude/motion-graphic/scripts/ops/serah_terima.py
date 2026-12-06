#!/usr/bin/env python3
"""Serah-terima antarsesi: SERAH.md ≤ 2 KB di folder proyek, supaya sesi lanjutan (setelah limit/kuota) tidak memuat ulang semuanya.

    python3 scripts/ops/serah_terima.py tulis <proyek> --sekarang "…" --berikut "…" [--base REF] [--gerbang keluaran.txt|.json]
                                        [--path P ...] [--keputusan "…" ...] [--maks 2048]
    python3 scripts/ops/serah_terima.py baca <proyek>

`tulis` mengisi: langkah sekarang/berikut, berkas yang berubah sejak base (`git diff --stat`, termasuk belum di-commit) dan commit
terakhir di proyek, temuan gerbang terakhir (keluaran `compose.py --gerbang` teks atau --json; dihitung per cek + 5 baris pertama),
path kunci, dan keputusan terbuka. Base default = base di SERAH.md sebelumnya, lalu HEAD. Daftar panjang diringkas terang-terangan
("+N lainnya", "5 dari 56"); bila tetap > --maks, keluar 1 dengan ukuran per bagian, tanpa memotong diam-diam.
Sesi lanjutan membaca `baca` + paket konteks (`paket_konteks.py`) saja. Stdlib saja.
"""
import argparse, collections, json, os, re, subprocess, sys

MAKS = 2048
MAKS_BERKAS = 10
MAKS_TEMUAN = 5


def git(proyek, *args):
    r = subprocess.run(["git", "-C", proyek, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def base_lama(serah):
    if os.path.exists(serah):
        m = re.search(r"^base: (\S+)", open(serah, encoding="utf-8").read(), re.M)
        if m: return m.group(1)
    return None


def berubah(proyek, base):
    st = git(proyek, "diff", "--stat=100", base, "--", ".")
    baru = git(proyek, "ls-files", "--others", "--exclude-standard", "--", ".") or ""
    baris = [l.strip() for l in (st or "").splitlines() if l.strip()]
    ringkas = baris.pop() if baris and "changed" in baris[-1] else "tidak ada perubahan terlacak"
    out = baris[:MAKS_BERKAS]
    if len(baris) > MAKS_BERKAS: out.append(f"+{len(baris) - MAKS_BERKAS} berkas lainnya (git diff --stat {base} -- .)")
    b = [l for l in baru.splitlines() if l and os.path.basename(l) != "SERAH.md"]
    if b: out.append(f"belum dilacak: {len(b)} berkas, mis. " + ", ".join(b[:3]))
    return ringkas, out


def gerbang(path):
    if path.endswith(".json"):
        J = json.load(open(path, encoding="utf-8"))
        tem = J.get("temuan", [])
        baris = [f"GAGAL {t.get('cek')} {t.get('pesan', '')}" for t in tem]
        kepala = "LULUS" if J.get("lulus") else f"GAGAL ({len(tem)} temuan)"
    else:
        teks = open(path, encoding="utf-8").read().splitlines()
        baris = [l for l in teks if l.startswith("GAGAL ")]
        akhir = [l for l in teks if l.startswith("GERBANG FINAL:")]
        kepala = akhir[-1].split(":", 1)[1].split("·")[0].strip() if akhir else f"{len(baris)} temuan"
    per = collections.Counter(l.split()[1] for l in baris if len(l.split()) > 1)
    out = [f"{kepala} · per cek: " + (", ".join(f"{k} {v}" for k, v in sorted(per.items())) or "-")]
    out += [(l if len(l) <= 140 else l[:137] + "…") for l in baris[:MAKS_TEMUAN]]
    if len(baris) > MAKS_TEMUAN: out.append(f"({MAKS_TEMUAN} dari {len(baris)}; selengkapnya: {path})")
    return out


def tulis(a):
    pr = os.path.abspath(a.proyek); serah = os.path.join(pr, "SERAH.md")
    if git(pr, "rev-parse", "--git-dir") is None: sys.exit(f"GAGAL: {pr} bukan di dalam repo git")
    base = a.base or base_lama(serah) or "HEAD"
    sha = git(pr, "rev-parse", "--short", base)
    if sha is None: sys.exit(f"GAGAL: base {base} tidak dikenal git")
    ringkas, berkas = berubah(pr, base)
    akhir = git(pr, "log", "-1", "--format=%h %ad %s", "--date=short", "--", ".") or "(belum ada commit di proyek)"
    bag = [("Langkah", [f"sekarang: {a.sekarang}", f"berikut: {a.berikut}"]),
           (f"Berubah sejak {sha}", [ringkas] + berkas + [f"commit terakhir: {akhir[:110]}"])]
    if a.gerbang:
        if not os.path.exists(a.gerbang): sys.exit(f"GAGAL: --gerbang {a.gerbang} tidak ada")
        bag.append(("Gerbang terakhir", gerbang(a.gerbang)))
    if a.path: bag.append(("Path kunci", a.path))
    bag.append(("Keputusan terbuka", a.keputusan or ["(tidak ada)"]))
    teks = (f"# SERAH · {os.path.basename(pr)}\nbase: {git(pr, 'rev-parse', base)}\n"
            "Lanjut: baca berkas ini + paket konteks tugas (scripts/ops/paket_konteks.py); jangan memuat ulang dokumen proyek utuh.\n"
            + "".join(f"\n## {j}\n" + "\n".join(f"- {x}" for x in isi) + "\n" for j, isi in bag))
    n = len(teks.encode())
    if n > a.maks:
        rinci = "\n".join(f"  {len(chr(10).join(isi).encode()):>5} B  {j}" for j, isi in bag)
        print(f"GAGAL: SERAH.md {n} B > batas {a.maks} B. Ringkas --sekarang/--berikut/--keputusan atau kurangi --path.\n{rinci}", file=sys.stderr)
        return 1
    with open(serah, "w", encoding="utf-8") as f: f.write(teks)
    print(f"SERAH.md {n} B → {serah}")
    return 0


def baca(a):
    p = os.path.join(a.proyek, "SERAH.md")
    if not os.path.exists(p):
        print(f"belum ada serah-terima: {p} (tulis dengan `serah_terima.py tulis`)", file=sys.stderr); return 1
    sys.stdout.write(open(p, encoding="utf-8").read()); return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0]); sub = ap.add_subparsers(dest="mode", required=True)
    t = sub.add_parser("tulis"); t.add_argument("proyek")
    t.add_argument("--sekarang", required=True); t.add_argument("--berikut", required=True); t.add_argument("--base")
    t.add_argument("--gerbang"); t.add_argument("--path", action="append"); t.add_argument("--keputusan", action="append")
    t.add_argument("--maks", type=int, default=MAKS)
    b = sub.add_parser("baca"); b.add_argument("proyek")
    a = ap.parse_args(argv)
    return tulis(a) if a.mode == "tulis" else baca(a)


if __name__ == "__main__":
    sys.exit(main())
