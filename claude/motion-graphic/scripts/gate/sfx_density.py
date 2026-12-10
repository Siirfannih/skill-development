#!/usr/bin/env python3
"""Pengukur Lantai E24 (pilar sound design, guide/sfx/FAMILI.md §0): SFX menandai momen cerita dan gerak
yang terlihat, tiap cue berlabel `pilar` (bed, transisi, tick, taktil, aksen), tanpa spam.

Semua temuan di bawah dicetak sebagai CATATAN (informasi; selera dan bentuk isian ada di telinga dan mata) dan keluar 0.
Keluar 1 hanya untuk masukan rusak (berkas cue/video tak terbaca). --ketat (atau KETAT=1) mengembalikan keluar 1 bila ada catatan.

CATATAN dicetak bila:
  - pilar bed  : hanya dengan --bed (pemilik memintanya): tidak ada cue `pilar: bed` dengan `dur`, atau bed menutupi < 90 % durasi.
                 Tanpa --bed, bed tidak diwajibkan; cue `pilar: bed` tanpa --bed dicatat sebagai bed tanpa izin
  - tick       : cue `pilar: tick` (klik per kata KT/UI) tanpa variasi (>= 2 file varian atau playbackRate berbeda),
                 `rate` di luar 0,95–1,05, atau > 8 tick dalam 2 dtk
  - kepadatan  : cue/dtk > --max-density (default 1,2) atau > 1,5 x --ref-density (SFX berlabel di kiblat, bukan onset musiknya)
  - per kata   : cue berperan kata/word/tick yang TIDAK berlabel `pilar: tick` lebih dari 8, atau > 20 % cue (lapisan klik
                 yang tidak disengaja); peran slam/penekanan/kunci/hero (satu bunyi untuk satu kata besar) tidak dihitung
  - rentetan   : > 5 cue non-tick non-bed dalam jendela 2 dtk (rentetan sejenis dibuat satu cue panjang, mis. rattle)
  - dengar     : cue tanpa `dengar` (label earshot describe file itu) — file harus didengar sebelum dipakai
  - peran      : cue tanpa `peran` dan `alasan`; satu peran = satu file (kecuali tick, yang justru wajib bervariasi)
  - spam       : whoosh < 1 dtk; dua bunyi < 100 ms (Lantai E24)
  - palet      : file/label dari palet terlarang (kayu, koin, kartun, 8-bit, noise/sinus, rope-creak, whoosh kasar SFXIrfan)
DILAPORKAN juga: cakupan event visual dan celah tanpa SFX — beri --min-coverage/--max-gap
bila kiblat memang padat bunyi.

Pakai:
  python3 sfx_density.py render.mp4 cues.json [--ref-density 0.65] [--max-density 1.2] [--min-coverage 0] [--max-gap 0] [--ketat]
cues: JSON list [{"t": detik, ...}] atau {"cues": [...]} / {"placed": [...]}; atau tabel Markdown yang kolom
pertamanya detik (| 12.40 | ...). Dua arah yang dicatat: terlalu jarang, dan berisik (bunyi per kata).
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

FPS, W, H = 30, 192, 108


def load_cues(path):
    """Kembalikan list dict {t, peran, alasan, file}. Tabel Markdown: kolom pertama detik; kolom lain dicari
    lewat judul (peran/role, alasan/reason/terikat, file)."""
    txt = open(path, encoding="utf-8").read()
    if path.endswith(".md"):
        out, head = [], None
        for line in txt.splitlines():
            cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
            if not line.strip().startswith("|") or len(cells) < 2:
                continue
            if re.match(r"^[0-9]+(?:[.,][0-9]+)?$", cells[0]):
                row = dict(zip(head or [], cells)) if head else {}
                pick = lambda *ks: next((v for k, v in row.items() for q in ks if q in k.lower()), "")
                out.append(dict(pilar=pick("pilar").lower(), dur=0.0, rate=1.0, t=float(cells[0].replace(",", ".")), peran=pick("peran", "role"),
                                alasan=pick("alasan", "reason"), file=pick("file"), dengar=pick("dengar", "earshot")))
            elif not set(cells[0]) <= set("-: "):
                head = cells
        return sorted(out, key=lambda c: c["t"])
    d = json.loads(txt)
    if isinstance(d, dict):
        d = d.get("cues") or d.get("placed") or d.get("sfx") or []
    out = []
    for c in d:
        if not isinstance(c, dict):
            out.append(dict(t=float(c), peran="", alasan="", file="", dengar="", pilar="", dur=0.0, rate=1.0)); continue
        t = c.get("t", c.get("time", c.get("start")))
        if t is None:
            continue
        out.append(dict(t=float(t), peran=str(c.get("peran") or c.get("role") or ""),
                        alasan=str(c.get("alasan") or c.get("reason") or ""),
                        file=str(c.get("file") or c.get("src") or c.get("path") or ""),
                        dengar=str(c.get("dengar") or c.get("earshot") or ""),
                        pilar=str(c.get("pilar") or "").strip().lower(),
                        dur=float(c.get("dur") or c.get("durasi") or 0.0),
                        rate=float(c.get("rate") or c.get("playbackRate") or 1.0)))
    return sorted(out, key=lambda c: c["t"])


WHOOSH = re.compile(r"whoosh|woosh|swoosh|swish|whip", re.I)
# Batas kata (\b / pemisah nama file) supaya "Business" tidak terbaca "sine" dan "Hollywood" tidak terbaca "wood".
# laser/sci-fi TIDAK dilarang: `Lasertransision` dan `ES_Scifi…Glitch` adalah fungsi yang Irfan tetapkan.
_B = r"(?:^|(?<=[\s_/.\-(),]))"
_E = r"(?=$|[\s_/.\-(),0-9])"
FORBIDDEN_SFX = [
    ("kayu/woodblock", re.compile(_B + r"(?:wood(?:en|block)?|kayu)" + _E, re.I)),
    ("thock/felt knock", re.compile(_B + r"(?:thock|felt[ _-]*(?:knock|thock))" + _E, re.I)),
    ("koin", re.compile(_B + r"(?:coins?|koin)" + _E, re.I)),
    ("logam", re.compile(_B + r"(?:metal(?:lic)?|logam)" + _E, re.I)),
    ("kartun", re.compile(_B + r"(?:cartoon|kartun)" + _E, re.I)),
    ("langkah kaki", re.compile(_B + r"(?:foot[ _-]*steps?|langkah[ _-]*kaki)" + _E, re.I)),
    ("8-bit", re.compile(_B + r"8[ _-]*bit" + _E, re.I)),
    ("noise mentah", re.compile(_B + r"(?:(?:white|pink)[ _-]*noise|noise[ _-]*generator)" + _E, re.I)),
    ("sinus sintetis", re.compile(_B + r"(?:sine(?:[ _-]*wave)?|sinus)" + _E, re.I)),
    ("rope-creak", re.compile(_B + r"rope[ _-]*creak" + _E, re.I)),
    ("bank sintetis", re.compile(_B + r"sfx[ _-]*render" + _E, re.I)),
    # whoosh kasar di pustaka SFXIrfan (Asset/musik; daftar larangan guide/sfx/FAMILI.json `larangan`): serangan mendadak / desis > 10 kHz
    ("whoosh kasar", re.compile(_B + r"(?:" + "|".join(
        re.escape(os.path.splitext(x["nama"])[0]) for x in json.load(open(os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "..", "guide", "sfx", "FAMILI.json"), encoding="utf-8"))
        .get("larangan", {}).get("berkas", [])) + r")" + _E, re.I)),
]


def bed_issues(cues, dur, diminta=False):
    """Pilar 1 opsional: bed hanya bila pemilik memintanya (--bed); lalu harus menutupi >= 90 % durasi."""
    beds = [c for c in cues if c.get("pilar") == "bed"]
    if not diminta:
        return ["cue `pilar: bed` ada tanpa --bed: bed ambien hanya atas permintaan pemilik proyek"] if beds else []
    if not beds:
        return ["pilar bed tidak ada (cue `pilar: bed` + `dur`, mis. room tone/projector hum, sepanjang video)"]
    spans = sorted((c["t"], c["t"] + c.get("dur", 0.0)) for c in beds)
    if not any(b - a > 0 for a, b in spans):
        return ["pilar bed tanpa `dur` (durasi cue bed wajib ditulis)"]
    covered, end = 0.0, 0.0
    for a, b in spans:
        a = max(a, end)
        if b > a:
            covered += b - a
            end = b
    if dur and covered < 0.9 * dur:
        return [f"pilar bed menutupi {covered:.1f}/{dur:.1f} dtk (< 90 %)"]
    return []


def tick_issues(cues):
    """Pilar 3: klik per kata KT/UI boleh, asal bervariasi (>= 2 file varian atau rate berbeda) dan rate 0,95–1,05."""
    ticks = [c for c in cues if c.get("pilar") == "tick"]
    issues = []
    bad_rate = [c for c in ticks if not 0.95 <= c.get("rate", 1.0) <= 1.05]
    if bad_rate:
        issues.append(f"{len(bad_rate)} tick dengan playbackRate di luar 0,95–1,05 (mis. {bad_rate[0]['rate']})")
    if len(ticks) >= 3:
        files = {c["file"].split("/")[-1] for c in ticks}
        rates = [c.get("rate", 1.0) for c in ticks]
        if len(files) < 2 and max(rates) - min(rates) < 0.02:
            issues.append(f"{len(ticks)} tick tanpa variasi (satu file, rate sama): putar >= 2 varian atau rate 0,95–1,05")
    ts = np.array([c["t"] for c in ticks])
    burst = max((int(((ts >= t) & (ts < t + 2.0)).sum()) for t in ts), default=0)
    if burst > 8:
        issues.append(f"rentetan {burst} tick dalam 2 dtk (maks 8)")
    return issues


def forbidden_palette_issues(cues, izinkan=()):
    """Return forbidden final-palette matches from file names or heard labels. `izinkan` = label famili yang dibuka
    keputusan proyek (REF-SPEC/kiblat memakai famili itu); palet terlarang adalah bawaan, bukan hukum."""
    issues = []
    for cue in cues:
        evidence = f"{cue.get('file', '')} {cue.get('dengar', '')}"
        for label, pattern in FORBIDDEN_SFX:
            if label in izinkan:
                continue
            if pattern.search(evidence):
                issues.append(f"{cue.get('t', 0):.2f}s {label}: {cue.get('file', '')}")
                break
    return issues


def spam_check(cues):
    """Whoosh dari peran/file/dengar berjarak >= 1 dtk (Lantai E24)."""
    issues = []
    wh = [c for c in cues if WHOOSH.search(f"{c['peran']} {c['file']} {c.get('dengar', '')}")]
    for a, b in zip(wh, wh[1:]):
        if b["t"] - a["t"] < 1.0:
            issues.append(f"whoosh {a['t']:.2f} & {b['t']:.2f} dtk (< 1 dtk)")
    return issues


def role_issues(cues):
    """Satu peran = satu file sepanjang video, dan satu file = satu peran: bunyi yang sama selalu
    berarti hal yang sama. Varian file (nama sama, akhiran _1/_2/-v2) dihitung file yang berbeda."""
    by_role, by_file = {}, {}
    for c in cues:
        r, f = c["peran"].strip().lower(), c["file"].split("/")[-1]
        if not r or not f:
            continue
        by_role.setdefault(r, set()).add(f)
        by_file.setdefault(f, set()).add(r)
    issues = [f"peran '{r}' memakai {len(fs)} file: {', '.join(sorted(fs))[:120]}" for r, fs in by_role.items() if len(fs) > 1]
    issues += [f"file {f} dipakai {len(rs)} peran: {', '.join(sorted(rs))}" for f, rs in by_file.items() if len(rs) > 1]
    return issues


def flam_issues(cues, min_gap=0.10):
    """Dua bunyi < 100 ms terdengar flam/numpuk: objek yang masuk <= 2 frame berjarak dihitung satu event."""
    ts = [c["t"] for c in cues]
    return [f"{a:.2f} & {b:.2f} dtk (< {int(min_gap * 1000)} ms)" for a, b in zip(ts, ts[1:]) if b - a < min_gap]


def object_issues(cues, objects_path, tol=0.10):
    """1 SFX untuk 1 objek/visual: setiap objek yang muncul/bergerak di daftar objek wajib punya cue
    dalam +-tol dtk, kecuali `senyap: true` + `alasan`. Daftar objek ditulis dari build (bukan kata subtitle/KT)."""
    with open(objects_path, encoding="utf-8") as fh:
        d = json.load(fh)
    d = d.get("objects", d) if isinstance(d, dict) else d
    ts = np.array([c["t"] for c in cues]) if cues else np.array([])
    miss = []
    for o in d:
        if o.get("senyap") and str(o.get("alasan", "")).strip():
            continue
        t = float(o.get("t", o.get("start", 0)))
        if not len(ts) or np.min(np.abs(ts - t)) > tol:
            miss.append(f"{t:.2f}s {o.get('objek') or o.get('name') or '?'}")
    return miss, len(d)


def visual_events(video):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    d = np.abs(np.diff(fr, axis=0)).mean((1, 2))
    on = np.maximum(0, d - np.concatenate([[0], d[:-1]]))
    thr = np.median(on) + 3 * np.median(np.abs(on - np.median(on))) + 0.6
    ev = [i + 1 for i in range(1, len(on) - 1) if on[i] > thr and on[i] >= on[i - 1] and on[i] >= on[i + 1]]
    merged = []
    for e in ev:
        if not merged or e - merged[-1] > 4:
            merged.append(e)
    return np.array(merged) / FPS, len(fr) / FPS


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("cues")
    ap.add_argument("--min-density", type=float, default=0.0)
    ap.add_argument("--max-density", type=float, default=0.0, help="0 = kepadatan hanya dilaporkan (tidak ada batas jumlah; batasnya spam)")
    ap.add_argument("--objects", help="daftar objek/visual yang muncul atau bergerak [{t, objek, senyap?, alasan?}]")
    ap.add_argument("--ref-density", type=float, default=0.0, help="SFX berlabel/dtk di kiblat (kartu §7)")
    ap.add_argument("--min-coverage", type=float, default=0.0)
    ap.add_argument("--max-gap", type=float, default=0.0, help="0 = celah hanya dilaporkan")
    ap.add_argument("--izinkan-palet", default="", help="label palet terlarang yang dibuka keputusan proyek, dipisah koma (mis. \"kayu/woodblock,koin\")")
    ap.add_argument("--bed", action="store_true", help="pemilik meminta bed ambien untuk proyek ini: wajibkan dan ukur cakupannya")
    ap.add_argument("--json")
    ap.add_argument("--ketat", action="store_true", help="catatan membuat keluar 1 (juga KETAT=1)")
    a = ap.parse_args()

    all_rows = load_cues(a.cues)
    cue_rows = [c for c in all_rows if c.get("pilar") != "bed"]  # bed: lapisan kontinu, bukan event
    ev_rows = [c for c in cue_rows if c.get("pilar") != "tick"]  # event non-tick: rentetan & kepadatan
    cues = np.array([c["t"] for c in cue_rows])
    no_role = [c for c in cue_rows if not c["peran"].strip() or not c["alasan"].strip()]
    spam = spam_check(cue_rows)
    forbidden = forbidden_palette_issues(all_rows, {s.strip() for s in a.izinkan_palet.split(',') if s.strip()})
    ev, dur = visual_events(a.video)
    density = len(cues) / dur if dur else 0.0
    covered = [e for e in ev if len(cues) and np.min(np.abs(cues - e)) <= 5 / FPS]
    coverage = 100.0 * len(covered) / len(ev) if len(ev) else 100.0
    edges = np.concatenate([[0.0], cues, [dur]])
    gaps = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        n = int(((ev > lo) & (ev < hi)).sum())
        if hi - lo > (a.max_gap or 3.0) and n:
            gaps.append((round(float(lo), 2), round(float(hi), 2), n))
    fails = []
    cap = min(x for x in (a.max_density, 1.5 * a.ref_density if a.ref_density else 0) if x) if (a.max_density or a.ref_density) else 0
    if cap and density > cap:
        fails.append(f"kepadatan {density:.2f}/dtk > {cap:.2f} (spam; kiblat {a.ref_density or '-'}/dtk)")
    per_kata = [c for c in cue_rows if c.get("pilar") != "tick" and re.search(r"kata|word|tick", c["peran"], re.I) and not re.search(r"triad|kunci|slam|penekanan|emph|hero", c["peran"], re.I)]
    if len(per_kata) > 8 or (cue_rows and len(per_kata) > 0.2 * len(cue_rows)):
        fails.append(f"{len(per_kata)} cue bunyi per kata (maks 8 dan <= 20 %)")
    ev_t = np.array([c["t"] for c in ev_rows])
    burst = max((int(((ev_t >= t) & (ev_t < t + 2.0)).sum()) for t in ev_t), default=0)
    if burst > 5:
        fails.append(f"rentetan {burst} cue dalam 2 dtk (maks 5)")
    no_ear = [c for c in cue_rows if not c["dengar"].strip()]
    if no_ear:
        fails.append(f"{len(no_ear)} cue tanpa `dengar` (file belum didengar, mis. {no_ear[0]['t']:.2f} dtk)")
    if a.min_density and density < a.min_density:
        fails.append(f"kepadatan {density:.2f}/dtk < {a.min_density}")
    if coverage < a.min_coverage:
        fails.append(f"cakupan {coverage:.0f} % < {a.min_coverage:.0f} %")
    if gaps and a.max_gap:
        fails.append(f"{len(gaps)} celah > {a.max_gap} dtk tanpa SFX padahal ada gerak")
    if no_role:
        fails.append(f"{len(no_role)} cue tanpa peran/alasan (mis. {no_role[0]['t']:.2f} dtk)")
    if spam:
        fails.append(f"{len(spam)} spam SFX: " + "; ".join(spam[:4]))
    roles = role_issues(ev_rows)
    fails += bed_issues(all_rows, dur, a.bed)
    fails += tick_issues(cue_rows)
    if roles:
        fails.append(f"{len(roles)} peran tidak konsisten: " + "; ".join(roles[:3]))
    flam = flam_issues(cue_rows)
    if flam:
        fails.append(f"{len(flam)} bunyi bertumpuk: " + "; ".join(flam[:3]))
    if a.objects:
        miss, n_obj = object_issues(cue_rows, a.objects)
        if miss:
            fails.append(f"{len(miss)}/{n_obj} objek tanpa SFX: " + "; ".join(miss[:4]))
    if forbidden:
        fails.append(f"{len(forbidden)} SFX dari palet terlarang: " + "; ".join(forbidden[:4]))

    print(f"durasi {dur:.1f} dtk · cue {len(cues)} · kepadatan {density:.2f}/dtk · event visual {len(ev)} "
          f"· cakupan {coverage:.0f} % (info) · celah tanpa SFX terpanjang "
          f"{max((h - l for l, h, _ in gaps), default=0):.1f} dtk")
    for lo, hi, n in gaps[:15]:
        print(f"  tanpa SFX {lo:6.2f}-{hi:6.2f} dtk ({hi - lo:.1f} dtk, {n} event visual) — boleh bila disengaja")
    print("tidak ada catatan" if not fails else "CATATAN: " + "; ".join(fails))
    if a.json:
        json.dump(dict(duration=dur, cues=len(cues), density=density, events=len(ev), coverage=coverage,
                       gaps=gaps, no_role=len(no_role), spam=spam, forbidden=forbidden, catatan=fails), open(a.json, "w"), indent=1)
    sys.exit(1 if fails and (a.ketat or os.environ.get("KETAT") == "1") else 0)


if __name__ == "__main__":
    main()
