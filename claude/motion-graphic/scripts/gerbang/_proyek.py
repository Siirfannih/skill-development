"""Bantuan bersama serah_gate.py dan scripts/ops/brief_pekerja.py: syarat proyek (DECISIONS + kunci taste) dan blok skill.

Proyek siap direvisi bila punya `DECISIONS.md` (fase 1) DAN kunci taste (fase 2). Kunci taste dicari di:
  <proyek>/taste/index.html · <proyek>/taste/*/index.html · <repo>/taste/<nama folder proyek>/index.html ·
  path yang ditulis di DECISIONS.md pada baris `taste: <path>` (relatif ke proyek atau repo).
Proyek warisan (dibangun sebelum alur lima fase) diisi dulu dari video terakhir yang disetujui: SKILL.md fase 5.
"""
import hashlib, glob, os, re, subprocess

MG = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # claude/motion-graphic
REPO = os.path.dirname(os.path.dirname(MG))
RE_COMMIT = re.compile(r"^[0-9a-f]{7,40}$")
# berkas skill yang wajib dimuat pekerja sebelum butir tugas (dicocokkan dengan nama berkas di skill.dimuat)
WAJIB_DIMUAT = ("SKILL.md", "buku-editor.md", "NEGATIF.md")


def cari_decisions(proyek):
    p = os.path.join(proyek, "DECISIONS.md")
    return p if os.path.isfile(p) else None


def cari_taste(proyek):
    calon = [os.path.join(proyek, "taste", "index.html")] + sorted(glob.glob(os.path.join(proyek, "taste", "*", "index.html")))
    calon.append(os.path.join(REPO, "taste", os.path.basename(os.path.abspath(proyek).rstrip("/")), "index.html"))
    d = cari_decisions(proyek)
    if d:
        for m in re.finditer(r"^\s*[-*]?\s*taste:\s*`?([^`\s]+)`?", open(d, encoding="utf-8", errors="replace").read(), re.M | re.I):
            for dasar in (proyek, REPO):
                q = os.path.join(dasar, m.group(1))
                calon.append(os.path.join(q, "index.html") if os.path.isdir(q) else q)
    for c in calon:
        if os.path.isfile(c):
            return c
    return None


def syarat_proyek(proyek):
    """-> daftar masalah (kosong = proyek punya DECISIONS.md + kunci taste)."""
    m = []
    if not cari_decisions(proyek):
        m.append(f"proyek {proyek}: DECISIONS.md tidak ada (proyek warisan: isi fase 1 dari video terakhir yang disetujui "
                 "sebelum revisi; SKILL.md fase 5)")
    if not cari_taste(proyek):
        m.append(f"proyek {proyek}: kunci taste tidak ada (taste/index.html di proyek, taste/<slug>/index.html di repo, atau "
                 "baris `taste: <path>` di DECISIONS.md; isi fase 2 dari video terakhir yang disetujui)")
    return m


def commit_skill():
    try:
        r = subprocess.run(["git", "-C", MG, "rev-parse", "HEAD"], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    except OSError:
        return None


def cek_blok_skill(s):
    """Blok manifest `skill: {commit, dimuat: [...]}` -> daftar masalah."""
    if not isinstance(s, dict):
        return ["skill: blok tidak ada (brief pekerja dibuat scripts/ops/brief_pekerja.py; salin blok `skill` dari brief ke "
                "manifest)"]
    m = []
    c = str(s.get("commit") or "")
    actual = commit_skill()
    if not RE_COMMIT.fullmatch(c):
        m.append(f"skill.commit {c!r} bukan sha git (7-40 heksadesimal huruf kecil)")
    elif not actual or not actual.startswith(c):
        m.append("skill.commit tidak cocok dengan checkout pemeriksa. Periksa kembali pada versi pembuat paket.")
    dm = s.get("dimuat")
    if not isinstance(dm, list) or not dm:
        m.append("skill.dimuat kosong (daftar berkas skill + proyek yang dimuat pekerja)")
    else:
        nama = {os.path.basename(str(x)) for x in dm}
        wajib = WAJIB_DIMUAT
        mode = s.get("mode", "full")
        if mode in ("focused-v1", "focused-v2"):
            paths = [os.path.join(MG, "SKILL.md"), os.path.join(MG, "references", "routes", "worker.md")]
            if mode == "focused-v1":
                paths.append(os.path.join(MG, "..", "_bersama", "NEGATIF.md"))
            else:
                required = {os.path.relpath(p, REPO) for p in paths}
                if not required.issubset(str(p) for p in dm):
                    m.append("jalur paket focused-v2 tidak cocok")
            wajib = [os.path.basename(p) for p in paths]
        elif mode == "full":
            paths = [os.path.join(MG, "SKILL.md"), os.path.join(MG, "references", "buku-editor.md"),
                     os.path.join(MG, "..", "_bersama", "NEGATIF.md")] if "sha256" in s else []
        else:
            paths = []
            m.append("skill.mode tidak dikenal")
        for path in paths:
            try:
                with open(path,"rb") as stream:
                    expected = hashlib.sha256(stream.read()).hexdigest()
            except OSError:
                m.append("sumber paket tidak tersedia: " + os.path.basename(path))
                continue
            if not isinstance(s.get("sha256"),dict) or s["sha256"].get(os.path.basename(path)) != expected:
                m.append("bukti paket tidak cocok: "+os.path.basename(path))
        kurang = [w for w in wajib if w not in nama]
        if kurang:
            m.append(f"skill.dimuat tidak memuat {', '.join(kurang)} (pekerja wajib memuatnya sebelum butir tugas)")
    return m
