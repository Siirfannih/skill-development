#!/usr/bin/env python3
"""reach-gate: gate 1 (performance) of social research candidates, computed by code, never by the model.

Reads the R1 candidate CSV (eng-rank schema: platform,akun,url,tanggal,likes,replies,reposts,views,
is_thread_continuation,is_reply,is_repost,teks; extra columns are kept) and writes it with:
  followers     the row's own followers column when filled, else --akun (platform,akun,followers)
  reach_ratio   likes / followers, 4 decimals; empty when either number is missing or invalid
  age_days      hari_ini - tanggal, in UTC days
  gate1_pass    1 when reach_ratio >= bar and 0 <= age_days <= --hari, else 0
  gate1_alasan  empty on pass, else the first failing reason:
                tanpa_likes, angka_tidak_valid, tanpa_followers, tanggal_depan, terlalu_lama, di_bawah_batas
Bar: --batas-kecil (default 0.10) for accounts under --followers-besar (default 50000) followers,
--batas-besar (default 0.03) at or above it.
Only original posts are written (thread continuations, replies and reposts are counted on stderr).
Duplicate (platform, url) rows keep the one with the most likes. Sort: gate1_pass desc,
reach_ratio desc, age_days asc, url: the sorted candidate table that decides what is opened.

Coverage, one stderr line starting with "coverage:":
  posts_seen          rows in the CSV plus rows in --tanpa-angka (posts whose counts did not load)
  posts_with_metrics  rows whose likes is a plain integer
  originals           original rows written
  followers_resolved  originals with a valid followers count
  passed_gate1        originals with gate1_pass = 1
  status              ok | input-required
status is input-required when posts_with_metrics / posts_seen < --min-cakupan (default 0.8),
followers_resolved / originals < --min-cakupan, or passed_gate1 < --min-lolos (default 3).
Exit 0 = ok, 3 = input-required (the CSV is still written so the report can show it), 2 = bad input.

Numbers are plain non-negative integers, as in eng-rank: never "1.2K", "8 rb" or "8.000".
tanggal: ISO date or datetime (Z or offset), compared by UTC date. Python 3 stdlib only; no network.
"""
import argparse
import csv
import re
import sys
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit, urlunsplit

REQUIRED = ["platform", "akun", "url", "tanggal", "likes"]
NEW_COLS = ["followers", "reach_ratio", "age_days", "gate1_pass", "gate1_alasan"]
BOOL_COLS = ("is_thread_continuation", "is_reply", "is_repost")
TRUE = {"1", "true", "yes", "y"}
FALSE = {"", "0", "false", "no", "n"}
INT_RE = re.compile(r"[0-9]+")


def die(msg):
    sys.stderr.write("reach-gate: %s\n" % msg)
    sys.exit(2)


def as_int(v):
    """(int, None) for a plain integer, (None, 'kosong') for empty, (None, 'tidak_valid') otherwise."""
    s = (v or "").strip()
    if s == "":
        return None, "kosong"
    if not INT_RE.fullmatch(s):
        return None, "tidak_valid"
    return int(s), None


def to_bool(v, field, lineno):
    s = (v or "").strip().lower()
    if s in TRUE:
        return True
    if s in FALSE:
        return False
    die("line %d: bad boolean in %s: %r" % (lineno, field, v))


def to_date(v, lineno):
    s = (v or "").strip()
    try:
        if len(s) <= 10:
            return date.fromisoformat(s)
        dt = datetime.fromisoformat(s.replace("Z", "+00:00").replace("z", "+00:00"))
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc)
        return dt.date()
    except ValueError:
        die("line %d: bad tanggal: %r" % (lineno, v))


def akun_key(platform, akun):
    return (platform or "").strip().casefold(), (akun or "").strip().lstrip("@").casefold()


def norm_url(u):
    u = (u or "").strip()
    sp = urlsplit(u)
    if sp.scheme and sp.netloc:
        u = urlunsplit((sp.scheme.lower(), sp.netloc.lower(), sp.path, sp.query, sp.fragment))
    return u.rstrip("/")


def read_csv(path):
    try:
        fh = open(path, newline="", encoding="utf-8-sig")
    except OSError as e:
        die("cannot open %s: %s" % (path, e))
    with fh:
        rd = csv.DictReader(fh)
        rows = [(rd.line_num, r) for r in rd]
        return rd.fieldnames or [], rows


def load_akun(path):
    header, rows = read_csv(path)
    for c in ("platform", "akun", "followers"):
        if c not in header:
            die("%s: missing column %s" % (path, c))
    out = {}
    for _, r in rows:
        out[akun_key(r["platform"], r["akun"])] = (r["followers"] or "").strip()
    return out


def gate(r, followers_raw, d, today, a):
    """Return (followers, reach_ratio, age_days, pass, alasan) for one original row."""
    likes, why_l = as_int(r["likes"])
    fol, why_f = as_int(followers_raw)
    age = (today - d).days
    ratio = ""
    if likes is not None and fol:
        ratio = round(likes / fol, 4)
    if why_l == "kosong":
        reason = "tanpa_likes"
    elif why_l or why_f == "tidak_valid":
        reason = "angka_tidak_valid"
    elif not fol:
        reason = "tanpa_followers"
    elif age < 0:
        reason = "tanggal_depan"
    elif age > a.hari:
        reason = "terlalu_lama"
    else:
        bar = a.batas_besar if fol >= a.followers_besar else a.batas_kecil
        reason = "" if likes / fol >= bar else "di_bawah_batas"
    fol_out = fol if fol is not None else (followers_raw or "").strip()
    return fol_out, ratio, age, 0 if reason else 1, reason


def main():
    ap = argparse.ArgumentParser(prog="reach-gate", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="R1 candidate CSV (UTF-8)")
    ap.add_argument("--akun", help="CSV platform,akun,followers[,dicek]: one follower count per account")
    ap.add_argument("--tanpa-angka", help="R1/tanpa-angka.csv: its rows count as posts seen without metrics")
    ap.add_argument("-o", "--output", help="output CSV (default stdout)")
    ap.add_argument("--hari", type=int, default=30, help="max age in days (default 30)")
    ap.add_argument("--hari-ini", help="reference date YYYY-MM-DD (default: today UTC)")
    ap.add_argument("--batas-kecil", type=float, default=0.10, help="bar under --followers-besar (default 0.10)")
    ap.add_argument("--batas-besar", type=float, default=0.03, help="bar at or above --followers-besar (default 0.03)")
    ap.add_argument("--followers-besar", type=int, default=50000, help="size split in followers (default 50000)")
    ap.add_argument("--min-cakupan", type=float, default=0.8, help="coverage bar (default 0.8)")
    ap.add_argument("--min-lolos", type=int, default=3, help="minimum passing posts (default 3)")
    a = ap.parse_args()
    today = date.fromisoformat(a.hari_ini) if a.hari_ini else datetime.now(timezone.utc).date()

    header, rows = read_csv(a.input)
    missing = [c for c in REQUIRED if c not in header]
    if missing:
        die("missing required column(s): %s" % ", ".join(missing))
    akun = load_akun(a.akun) if a.akun else {}
    tanpa = len(read_csv(a.tanpa_angka)[1]) if a.tanpa_angka else 0

    with_metrics = 0
    not_original = 0
    best = {}
    for ln, r in rows:
        if as_int(r["likes"])[0] is not None:
            with_metrics += 1
        if any(c in header and to_bool(r[c], c, ln) for c in BOOL_COLS):
            not_original += 1
            continue
        d = to_date(r["tanggal"], ln)
        fol_raw = (r.get("followers") or "").strip() or akun.get(akun_key(r["platform"], r["akun"]), "")
        key = (r["platform"].strip().casefold(), norm_url(r["url"]))
        likes = as_int(r["likes"])[0] or 0
        if key in best and likes <= best[key][0]:
            continue
        best[key] = (likes, r, fol_raw, d)

    out = []
    for likes, r, fol_raw, d in best.values():
        fol, ratio, age, ok, why = gate(r, fol_raw, d, today, a)
        row = dict(r)
        row.update(followers=fol, reach_ratio=ratio, age_days=age, gate1_pass=ok, gate1_alasan=why)
        out.append(row)
    out.sort(key=lambda x: x["url"])
    out.sort(key=lambda x: x["age_days"])
    out.sort(key=lambda x: (x["gate1_pass"], x["reach_ratio"] if x["reach_ratio"] != "" else -1.0), reverse=True)

    cols = list(header) + [c for c in NEW_COLS if c not in header]
    fh = open(a.output, "w", newline="", encoding="utf-8") if a.output else sys.stdout
    if fh is sys.stdout:
        sys.stdout.reconfigure(encoding="utf-8", newline="")
    w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(out)
    if fh is not sys.stdout:
        fh.close()

    seen = len(rows) + tanpa
    originals = len(out)
    resolved = sum(1 for x in out if isinstance(x["followers"], int) and x["followers"] > 0)
    passed = sum(x["gate1_pass"] for x in out)
    low = []
    if seen and with_metrics / seen < a.min_cakupan:
        low.append("posts_with_metrics")
    if originals and resolved / originals < a.min_cakupan:
        low.append("followers_resolved")
    if passed < a.min_lolos:
        low.append("passed_gate1")
    status = "input-required" if low or not seen else "ok"
    dup = len(rows) - not_original - originals
    if not_original:
        sys.stderr.write("reach-gate: bukan_asli=%d (thread, reply, repost) tidak ditulis\n" % not_original)
    if dup:
        sys.stderr.write("reach-gate: duplikat=%d baris (platform,url) dibuang\n" % dup)
    reasons = {}
    for x in out:
        if x["gate1_alasan"]:
            reasons[x["gate1_alasan"]] = reasons.get(x["gate1_alasan"], 0) + 1
    if reasons:
        sys.stderr.write("reach-gate: gugur " + " ".join("%s=%d" % kv for kv in sorted(reasons.items())) + "\n")
    sys.stderr.write("coverage: posts_seen=%d posts_with_metrics=%d originals=%d followers_resolved=%d "
                     "passed_gate1=%d status=%s%s\n" % (seen, with_metrics, originals, resolved, passed, status,
                                                        (" below=" + ",".join(low)) if low else ""))
    return 3 if status != "ok" else 0


if __name__ == "__main__":
    sys.exit(main())
