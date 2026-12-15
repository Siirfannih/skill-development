#!/usr/bin/env python3
"""Brief pekerja lahir dari skill: kerangka brief yang mewajibkan pekerja memuat skill dan keputusan proyek SEBELUM tugas.

Orkestrator tidak menulis brief pekerja bebas (`references/revisi-orkestrasi.md` §4). Brief yang hanya menunjuk laporan
putaran lalu dan skrip gerbang membuat pekerja tidak pernah membaca SKILL.md, buku-editor, atau NEGATIF; aturan yang
tidak dibaca tidak bisa ditaati. Alat ini menulis bagian wajib brief; orkestrator hanya mengisi berkas --tugas (rasa
keseluruhan, temuan, prinsip, pembagian kerja: format §4) yang disalin utuh ke bagian akhir.

Isi brief, urut:
  0. Identitas: proyek, peran (pembangun | penonton), commit skill (git HEAD repo ini), render sumber bila ada.
  1. Muat dulu, urut: SKILL.md, references/buku-editor.md, NEGATIF (_bersama/NEGATIF.md), DECISIONS.md proyek,
     kunci taste, REF-SPEC proyek (bila ada), keluhan.json (pembangun; penonton menerimanya SESUDAH berburu cacat).
     Tiap berkas dengan md5 8 digit supaya pekerja dan gerbang merujuk versi yang sama.
  2. Bukti muat: blok `skill` + `pembangun`/`penonton` yang disalin ke manifest bukti-indera (serah_gate memeriksanya).
  3. Peran penonton: tonton penuh lewat lembar_tonton.py (semua lembar + crop), rubrik editor, catatan ber-PENULIS.
  4. Tugas: isi --tugas apa adanya.
Proyek tanpa DECISIONS.md atau kunci taste = proyek warisan: brief revisi DITOLAK (keluar 1); jalankan dengan
--isi-warisan untuk brief backfill fase 1-2 dari video terakhir yang disetujui.

Pakai:  python3 scripts/ops/brief_pekerja.py --proyek DIR --tugas TUGAS.md [--peran pembangun|penonton]
            [--render R.mp4] [--refspec P] [--keluhan P] [--putaran R23] [-o BRIEF.md] [--isi-warisan]
Keluar: 0 brief ditulis · 1 proyek warisan belum diisi · 2 masukan tidak ada.
"""
import argparse, hashlib, json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gerbang"))
from _proyek import MG, REPO, cari_decisions, cari_taste, commit_skill, syarat_proyek  # noqa: E402

RUBRIK = """Rubrik editor (cara pandang, bukan ambang; tulis temuan dengan timestamp dan crop/lembar yang menunjukkannya):
- Satu fokus per momen: satu objek jelas paling penting, tidak ada dua elemen sama berat.
- Overlay menempel: sorot, panah, kursor, label menempel ke elemen yang ditunjuk dan ikut bergerak bersamanya.
- Tidak ada elemen murah: plat atau halo di belakang teks, kotak kosong, garis dekoratif, efek tanpa sebab (NEGATIF 4, 6, 10).
- Teks terbaca tanpa plat: kontras datang dari komposisi (posisi, ukuran, latar yang ditenangkan), bukan dari kotak lokal.
- Gerak bermakna: tiap gerak kamera dan transisi punya sebab yang bisa diucapkan.
- Regresi: bandingkan dengan versi sebelumnya (bila ada lembarnya); yang berubah tanpa butir keputusan ditandai."""


def md5_8(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:8]


def cari_refspec(proyek, nama):
    for c in (os.path.join(proyek, "REF-SPEC.json"), os.path.join(proyek, "ref-spec.json"),
              os.path.join(MG, "spec", "ref-spec", f"{nama}.json")):
        if os.path.isfile(c):
            return c
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--proyek", required=True)
    ap.add_argument("--tugas", required=True, help="markdown tugas dari orkestrator (format revisi-orkestrasi.md §4)")
    ap.add_argument("--peran", choices=("pembangun", "penonton"), default="pembangun")
    ap.add_argument("--render", help="render yang menjadi dasar putaran ini / yang ditonton penonton")
    ap.add_argument("--refspec"); ap.add_argument("--keluhan"); ap.add_argument("--putaran", default="")
    ap.add_argument("--isi-warisan", action="store_true", help="brief backfill fase 1-2 untuk proyek warisan")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    proyek = os.path.abspath(a.proyek)
    if not os.path.isdir(proyek) or not os.path.isfile(a.tugas):
        print(f"GAGAL: proyek {a.proyek} atau tugas {a.tugas} tidak ada"); sys.exit(2)
    nama = os.path.basename(proyek.rstrip("/"))
    warisan = syarat_proyek(proyek)
    if warisan and not a.isi_warisan:
        for m in warisan:
            print(f"DITOLAK: {m}")
        print("Proyek warisan: revisi menunggu fase 1-2. Buat brief backfill: tambahkan --isi-warisan (dan --render "
              "<video terakhir yang disetujui>).")
        sys.exit(1)
    commit = commit_skill() or "TIDAK-DIKETAHUI"
    muat = [("SKILL.md", os.path.join(MG, "SKILL.md")), ("buku-editor.md", os.path.join(MG, "references", "buku-editor.md")),
            ("NEGATIF.md", os.path.join(os.path.dirname(MG), "_bersama", "NEGATIF.md")),
            ("kontrak-wajib.md", os.path.join(MG, "references", "kontrak-wajib.md"))]
    if a.peran == "pembangun":
        muat.append(("revisi-orkestrasi.md", os.path.join(MG, "references", "revisi-orkestrasi.md")))
    d, t = cari_decisions(proyek), cari_taste(proyek)
    if d:
        muat.append(("DECISIONS.md proyek", d))
    if t:
        muat.append(("kunci taste", t))
    rs = a.refspec or cari_refspec(proyek, nama)
    if rs:
        muat.append(("REF-SPEC", rs))
    kel = a.keluhan or (os.path.join(proyek, "keluhan.json") if os.path.isfile(os.path.join(proyek, "keluhan.json")) else None)
    if kel and a.peran == "pembangun":
        muat.append(("keluhan.json", kel))
    rel = lambda p: os.path.relpath(p, REPO) if os.path.abspath(p).startswith(REPO + os.sep) else p
    L = [f"# BRIEF {a.putaran or ''} · {nama} · peran {a.peran}".replace("  ", " "),
         f"Dibuat scripts/ops/brief_pekerja.py · skill commit `{commit}`" + (f" · render `{a.render}`" if a.render else ""),
         "", "## 1. Muat dulu, urut (sebelum membaca tugas)", ""]
    for i, (lbl, p) in enumerate(muat, 1):
        L.append(f"{i}. {lbl}: `{rel(p)}` (md5 {md5_8(p)})")
    L += ["", "Baca utuh. Butir NEGATIF [mutlak] dan keputusan di DECISIONS.md menang atas isi tugas; bila tugas "
          "bertentangan, tulis pertentangannya di laporan, jangan diam-diam memilih. Baris \"dugaan\" di DECISIONS.md "
          "bukan keputusan; keluhan dikerjakan menurut `tafsir` dan `acuan`-nya (revisi-orkestrasi.md §3).", ""]
    dimuat = [rel(p) for _, p in muat]
    blok = {"skill": {"commit": commit, "dimuat": dimuat}}
    blok["penonton" if a.peran == "penonton" else "pembangun"] = {"sesi": "ISI: id sesi/agen kamu"}
    L += ["## 2. Bukti muat (salin ke manifest bukti-indera)", "",
          "serah_gate menolak manifest tanpa blok `skill` (commit + daftar dimuat) dan tanpa id sesi pembangun dan penonton "
          "yang berbeda. Id sesi: Claude Code = session id (`/status`, atau nama berkas transkrip di "
          "`~/.claude*/projects/<proyek>/<id>.jsonl`); headless `claude -p --output-format stream-json` = `session_id` di "
          "pesan pertama (type system/init); agen lain = id run-nya.", "", "```json", json.dumps(blok, ensure_ascii=False, indent=1), "```", ""]
    n = 3
    if a.isi_warisan:
        L += [f"## {n}. Proyek warisan: isi fase 1-2 dulu", "",
              f"Proyek ini belum lengkap: {'; '.join(warisan) or '-'}.",
              f"Tonton video terakhir yang disetujui pemilik{f' (`{a.render}`)' if a.render else ''} dengan lembar_tonton.py, lalu:",
              "- DECISIONS.md: lima baris fase 1 (subjek, penonton, tugas video, terjemahan kata gaya, \"video ini bukan ...\") "
              "dan keputusan selera yang sudah terlihat di video itu (huruf, warna, subtitle, sorot UI, kamera, transisi).",
              "- Kunci taste (`taste-workflow.md`): style frame per jenis adegan, diambil dari video itu, untuk disetujui pemilik.",
              "Revisi baru dikerjakan setelah keduanya ada dan pemilik menyetujui kunci taste.", ""]
        n += 1
    if a.peran == "penonton":
        L += [f"## {n}. Peran penonton steril", "",
              "Kamu tidak ikut membangun. Tonton SELURUH render, bukan hanya rentang yang berubah:",
              f"1. `python3 claude/motion-graphic/scripts/gerbang/lembar_tonton.py {a.render or '<render.mp4>'} --out <qc>/lembar_tonton` "
              "lalu buka SEMUA lembar berurutan dan semua crop 100 %. Tambahkan klip rentang yang berubah bila ada.",
              "2. Berburu cacat dengan rubrik di bawah, TANPA daftar keluhan. Daftar keluhan diuji ulang sesudahnya, terpisah.",
              "3. Jalankan meteran pendukung (angka + lokasi untuk dilihat, bukan putusan): `halo_teks.py`, `sorot_tambat.py`, "
              "`kedip.py`, `keterbacaan_hp.py`.",
              "4. Tulis catatan tonton: baris `MD5_RENDER: <md5>` dan `PENULIS: <id sesi kamu>`, temuan per timestamp.", "", RUBRIK, ""]
        n += 1
    L += [f"## {n}. Tugas (dari orkestrator)", "",
          open(a.tugas, encoding="utf-8").read().strip(), ""]
    teks = "\n".join(L)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(teks)
        print(f"brief ditulis: {a.out} ({len(teks.encode())} byte, {len(muat)} berkas wajib dimuat, commit {commit[:8]})")
    else:
        print(teks)


if __name__ == "__main__":
    main()
