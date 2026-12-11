#!/usr/bin/env python3
"""Tulis PETA.md: peta repo supaya model membuka hanya file yang dibutuhkan.

Bagian atas (RUTE) ditulis tangan di sini: pekerjaan → file yang dibuka, berurutan. Bagian bawah dibuat otomatis dari
isi file: judul + kalimat pertama tiap referensi/guide, baris pertama docstring/komentar tiap skrip, dan `description`
tiap SKILL.md. Karena dibuat dari file, ringkasannya tidak basi selama skrip ini dijalankan setelah file berubah.

  python3 tools/peta.py          tulis ulang PETA.md
  python3 tools/peta.py --check  keluar 1 bila PETA.md tidak sama dengan isi repo (dipanggil doctor.sh); tidak menulis
  python3 tools/peta.py --help   bantuan ini
"""
import argparse, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MG = "claude/motion-graphic"

RUTE = f"""## Cara membaca (ringkas; pintunya `AGENTS.md`)

- Urutan otoritas: kalimat di `AGENTS.md` (kata Irfan → NEGATIF [mutlak] → `DECISIONS.md` & `taste/<slug>/index.html` → `{MG}/references/kontrak-wajib.md`).
- Satu skill end-to-end video: panggil `{MG}/SKILL.md` (alur editor 5 fase: rough cut oleh skrip, fast edit, full edit, evaluasi, review pemilik).
- Worker cukup memuat `taste/<slug>/index.html` + `{MG}/references/kontrak-wajib.md` + task beat-nya (`~15–20k` token).

## Rute: pekerjaan → buka ini (urut, berhenti bila cukup)

| Pekerjaan | Buka | Jangan buka |
|---|---|---|
| Sesi produksi video (end-to-end) | `{MG}/SKILL.md` (alur editor + `NEGATIF v2`) → `projects/<proyek>/DECISIONS.md` → `{MG}/references/kontrak-wajib.md` → buka rujukan fase seperlunya | `archive/v1-legacy/`, `PETA.md` selebihnya, `cookbook/CATALOG.md` utuh, `_vault/` |
| Awal sesi lainnya | `AGENTS.md` → `PETA.md` (file ini) | `archive/v1-legacy/` |
| Fase 1 · Rough cut (skrip dulu, model hanya memeriksa) | `{MG}/references/roughcut.md` → `{MG}/scripts/roughcut/roughcut.py` → baca `cek_model/` saja | memotong ulang dengan tangan sebelum skrip jalan |
| Fase 2 · Fast edit: cerita, gaya, layout, teks, preset | `{MG}/references/buku-editor.md` → `{MG}/references/taste-workflow.md` → `{MG}/spec/ref-spec/<proyek>.json` → `taste/<slug>/index.html` → `{MG}/references/teks.md` → `{MG}/references/visual-motion.md` → `{MG}/references/peta-beat.md` → `{MG}/pustaka/README.md` + `{MG}/pustaka/INDEX.json` (preset siap sebelum menulis kode baru); latar HTML/CSS: `{MG}/toolkit/latar/LIBRARY.md` → `toolkit/latar/latar_gen.py generate`; referensi baru: `{MG}/references/bedah-referensi.md` | berkas audio/engine sebelum gaya terkunci |
| Fase 3 · Full edit: kamera, transisi, engine, suara | `{MG}/references/kamera.md` + `{MG}/references/build-engines.md` + `{MG}/references/kontrak-wajib.md` (HyperFrames: `pabrik/hyperframes/`, `adaptor/hyperframes/`, lint sumber pra-render `adaptor/hyperframes/lint/` `tween_tabrakan.py` + `latar_lint.py` (= `latar_gen.py audit`), bukan meteran; Remotion: `toolkit/`, `pabrik/registry.json`) → `{MG}/references/audio-workflow.md` → `{MG}/references/audio-editor.md` (event → `turunkan_cue.py` → `mix_cues.py`) | merombak engine proyek yang sudah berjalan tanpa izin |
| Fase 4 · Evaluasi: tonton, dengar, meteran, uji ulang keluhan, serah | `{MG}/references/delivery-gate.md` → `{MG}/scripts/gerbang/lembar_tonton.py` (tonton penuh, penonton steril) → `{MG}/scripts/gerbang/` (meteran) → `{MG}/scripts/gerbang/serah_gate.py` (`--proyek DIR`) | menganggap angka meteran sebagai putusan, pembangun menonton karyanya sendiri |
| Fase 5 · Review pemilik, revisi, panen preset, ekspor NLE | `{MG}/references/revisi-orkestrasi.md` → `{MG}/scripts/ops/brief_pekerja.py` → `{MG}/pustaka/panen.py` → `{MG}/alat/ekspor/README.md` | rantai banyak Head bertingkat, menimpa keputusan terkunci `DECISIONS.md`, brief pekerja ditulis bebas, tambalan berlapis |
| Sesi produksi desain statis (carousel, poster, cover) | `claude/vibedesign/DESIGN-CORE.md` → `projects/<proyek>/` (`BRIEF.md`, `RESEP.md`, `DECISIONS.md`, `TAHAP.md`) → `claude/vibedesign/cookbook/BEDAH.md` | skill video |
| Tulisan konten (caption, hook, copy carousel) | `claude/script-workshop/SKILL.md` | skill video |
| Proyek dengan PRD/QUEUE | `claude/autopilot-prd/SKILL.md` | — |
| Mengubah skill | `claude/skill-steward/SKILL.md` → `python3 tools/sumber_cek.py` dan `python3 tools/peta.py` | menulis nama, tanggal, atau cerita gagal di file instruksi |
"""


def first_sentence(text):
    text = re.sub(r"^---.*?---", "", text, flags=re.S)
    title, body = "", []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            if body:
                break
            continue
        if s.startswith("#") and not title:
            title = s.lstrip("# ").strip(); continue
        if s.startswith(("|", "```", "<!--", ">")):
            if body:
                break
            continue
        body.append(s)
    para = " ".join(body)
    para = re.sub(r"\*\*|`", "", para)
    m = re.match(r"(.{20,220}?[.!?])(\s|$)", para)
    sent = m.group(1) if m else para[:200]
    return title, sent


def skill_desc(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"^description:\s*(.+)$", t, flags=re.M)
    return (m.group(1).strip().strip('"').replace('\\"', '"')[:220]) if m else first_sentence(t)[1]


def script_desc(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    m = re.search(r'"""\s*(.+?)(?:\n\s*\n|""")', t, flags=re.S)
    if m:
        return " ".join(m.group(1).split())[:200]
    for line in t.splitlines()[:8]:
        s = line.strip()
        if s.startswith(("//", "#")) and not s.startswith("#!") and len(s) > 4:
            return s.lstrip("/# ").strip()[:200]
    return ""


def bersih(s):
    """Buang tanda sumber dari judul file proyek supaya PETA tetap berisi instruksi saja."""
    return re.sub(r"\s*\([^()]*Irfan[^()]*\d[^()]*\)", "", s)


def rel(p):
    return os.path.relpath(p, ROOT)


def table(rows, head=("File", "Isi / kapan dibuka")):
    out = [f"| {head[0]} | {head[1]} |", "|---|---|"]
    out += [f"| `{a}` | {b.replace('|', '/')} |" for a, b in rows]
    return "\n".join(out)


WAJIB_RUTE = {"Fase 1 · Rough cut": [f"`{MG}/references/roughcut.md`"],
              "Fase 2 · Fast edit": [f"`{MG}/references/visual-motion.md`", "`taste/<slug>/index.html`"],
              "Fase 4 · Evaluasi": [f"`{MG}/scripts/gerbang/serah_gate.py`"],
              "Sesi produksi video": [f"`{MG}/SKILL.md`", f"`{MG}/references/kontrak-wajib.md`"]}


def jaga_rute(rute=None):
    """Baris Rute yang wajib memuat file tertentu; regenerasi berhenti bila salah satunya hilang dari RUTE."""
    rute = RUTE if rute is None else rute
    kurang = []
    for awal, files in WAJIB_RUTE.items():
        baris = next((b for b in rute.splitlines() if b.startswith(f"| {awal}")), None)
        kurang += [f"baris '{awal}' tidak ada"] if baris is None else [f"baris '{awal}' tanpa {x}" for x in files if x not in baris]
    return kurang


def build():
    kurang = jaga_rute()
    if kurang:
        sys.exit("PETA.md tidak ditulis, RUTE di tools/peta.py kehilangan rujukan wajib: " + "; ".join(kurang))
    parts = ["# PETA repo skill-development",
             "",
             "Dibuat oleh `tools/peta.py` dari isi file; jangan diedit tangan (ubah RUTE di skrip itu). Tujuannya: model membuka hanya file yang dibutuhkan pekerjaan. Bila file berubah, jalankan `python3 tools/peta.py`; `tools/doctor.sh` menandai peta yang basi.",
             "", RUTE]
    skills = []
    for d in sorted(os.listdir(os.path.join(ROOT, "claude"))):
        p = os.path.join(ROOT, "claude", d, "SKILL.md")
        if os.path.exists(p):
            skills.append((rel(p), skill_desc(p)))
    parts += ["## Skill aktif (`claude/`)", "", table(skills, ("Skill", "Pakai saat")), ""]
    groups = [
        ("motion-graphic · pintu produksi", [f"{MG}/SKILL.md", f"{MG}/MIGRASI-LANTAI.md", "claude/_bersama/NEGATIF.md"]),
        ("motion-graphic · inti dan kamus referensi (opsional di sesi produksi)", [f"{MG}/cookbook/INDEX.md", f"{MG}/cookbook/00-core-invariants.md", f"{MG}/cookbook/CATALOG.md", f"{MG}/cookbook/README.md"]),
        ("motion-graphic · references (cabang; dibuka saat SKILL.md atau RUTE menyuruh)", sorted(
            f"{MG}/references/{f}" for f in os.listdir(os.path.join(ROOT, MG, "references")) if f.endswith(".md"))),
        ("motion-graphic · guide (rasa per urusan)", sorted(
            f"{MG}/guide/{d}/{f}" for d in os.listdir(os.path.join(ROOT, MG, "guide")) if os.path.isdir(os.path.join(ROOT, MG, "guide", d))
            for f in os.listdir(os.path.join(ROOT, MG, "guide", d)) if f.endswith(".md"))),
        ("motion-graphic · templates", sorted(
            os.path.join(r, f).replace(ROOT + "/", "") for r, _, fs in os.walk(os.path.join(ROOT, MG, "templates"))
            for f in fs if f.endswith(".md"))),
    ]
    for name, files in groups:
        rows = []
        for f in files:
            p = os.path.join(ROOT, f)
            if os.path.exists(p):
                title, sent = first_sentence(open(p, encoding="utf-8").read())
                rows.append((f, f"**{title}** — {sent}" if title else sent))
        parts += [f"## {name}", "", table(rows), ""]
    rows = []
    sd = os.path.join(ROOT, MG, "scripts")
    for r, _, fs in sorted(os.walk(sd)):
        if "tests" in r or "__pycache__" in r or "node_modules" in r:
            continue
        for f in sorted(fs):
            if f.endswith((".py", ".sh", ".ts", ".tsx")):
                rows.append((rel(os.path.join(r, f)), script_desc(os.path.join(r, f))))
    parts += ["## motion-graphic · skrip (alat dan gerbang)", "", table(rows), ""]
    rows = []
    for f in sorted(os.listdir(os.path.join(ROOT, "tools"))):
        p = os.path.join(ROOT, "tools", f)
        if os.path.isfile(p):
            rows.append((rel(p), script_desc(p) if f.endswith((".py", ".sh")) else first_sentence(open(p, encoding="utf-8", errors="ignore").read())[1]))
    parts += ["## tools/ (perawatan repo)", "", table(rows), ""]
    rows = []
    for d in sorted(os.listdir(os.path.join(ROOT, "projects"))):
        if not os.path.isdir(os.path.join(ROOT, "projects", d)):
            continue
        st = os.path.join(ROOT, "projects", d, "STATUS.md")
        dec = os.path.join(ROOT, "projects", d, "DECISIONS.md")
        src = st if os.path.exists(st) else dec if os.path.exists(dec) else None
        rows.append((f"projects/{d}/", (bersih(first_sentence(open(src, encoding="utf-8").read())[0]) if src else "")
                     + (" · mulai dari STATUS.md" if os.path.exists(st) else "")))
    parts += ["## projects/ (keputusan per video; buka hanya proyekmu sendiri, isinya bukan aturan untuk video lain)", "", table(rows, ("Proyek", "Isi")), ""]
    top = [("AGENTS.md", "pintu: invarian, urutan otoritas, tabel rute"),
           ("steward/", "keadaan perawatan skill: backlog, kotak masuk pelajaran, laporan perubahan; bukan aturan"),
           ("SUMBER.md, claude/<skill>/SUMBER.md", "asal-usul aturan; bukan instruksi, jangan dibuka saat mengerjakan tugas"),
           ("experimental/", "alur sampingan yang belum terbukti; bukan aturan"), ("archive/", "skill lama; jangan dimuat")]
    parts += ["## Lain-lain", "", table(top), ""]
    return "\n".join(parts).rstrip() + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Tulis PETA.md dari isi repo.")
    ap.add_argument("--check", action="store_true", help="tidak menulis; keluar 1 bila PETA.md basi")
    args = ap.parse_args()
    out = os.path.join(ROOT, "PETA.md")
    new = build()
    if args.check:
        cur = open(out, encoding="utf-8").read() if os.path.exists(out) else ""
        print("PETA.md terbaru" if cur == new else "PETA.md basi: jalankan python3 tools/peta.py")
        sys.exit(0 if cur == new else 1)
    open(out, "w", encoding="utf-8").write(new)
    print(f"PETA.md ditulis ({new.count(chr(10))} baris)")
