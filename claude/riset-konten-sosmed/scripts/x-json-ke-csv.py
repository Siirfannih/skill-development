#!/usr/bin/env python3
"""x-json-ke-csv: convert X API v2 JSON (tweet lookups, timelines, searches) to the eng-rank CSV.

Output columns (exactly, in this order):
  platform,akun,url,tanggal,likes,replies,reposts,views,
  is_thread_continuation,is_reply,is_repost,teks

Mapping (see SKILL.md for the reasoning):
  akun      includes.users[].username via author_id, else the handle in the tweet's own url.
            "i" and "i/web" are never handles (id-lookup responses carry x.com/i/status/<id>).
            No resolvable author => row dropped, counted as sin_autor on stderr.
  url       https://x.com/<akun>/status/<id>
  tanggal   created_at, verbatim (ISO, UTC)
  likes     public_metrics.like_count
  replies   public_metrics.reply_count
  reposts   public_metrics.retweet_count; quote_count is NOT added unless --quotes-as-reposts
  views     public_metrics.impression_count (eng-rank does not count views)
            (some lookups name retweet_count "repost_count"; both are accepted)
  is_repost                referenced_tweets has type "retweeted"
  is_thread_continuation   type "replied_to" and in_reply_to_user_id == author_id (self-thread)
  is_reply                 type "replied_to" and in_reply_to_user_id != author_id
                           (missing in_reply_to_user_id => treated as reply, counted on stderr)
  teks      note_tweet.text if present (full long post), else text; whitespace collapsed to one line

Input: files or directories (*.txt, *.json). Tool wrappers or trailing notes around the JSON are
ignored: every top-level JSON object carrying "data" or "includes" is read. A tweet seen twice
(search, timeline, id lookup) is kept once: the copy with a resolved author wins, then the one
with metrics, then the highest likes+replies+reposts.
Rows without public_metrics are NOT written to the main CSV (eng-rank would read empty as 0).
They are counted as tanpa_metrics on stderr and, with --tanpa-angka FILE, written there
(columns platform,akun,url,tanggal,teks,alasan). Read-only: never touches the network. Python 3 stdlib only.
Exit 2 when no tweet could be read, or when every tweet lacks public_metrics
(request tweet.fields=public_metrics,created_at,author_id,referenced_tweets,in_reply_to_user_id).
"""
import argparse
import csv
import json
import os
import re
import sys

COLUMNS = ["platform", "akun", "url", "tanggal", "likes", "replies", "reposts", "views",
           "is_thread_continuation", "is_reply", "is_repost", "teks"]
URL_HANDLE = re.compile(r"^https?://(?:www\.)?(?:x|twitter)\.com/([^/]+)/status/", re.I)
NOT_HANDLES = {"i", "web", "intent", "home", "search", "share"}
TANPA_ANGKA_COLUMNS = ["platform", "akun", "url", "tanggal", "teks", "alasan"]
METRIC_KEYS = ("like_count", "reply_count", "retweet_count", "repost_count")


def die(msg):
    sys.stderr.write("x-json-ke-csv: %s\n" % msg)
    sys.exit(2)


def json_objects(text):
    """Yield every top-level JSON object in text that looks like an X API response."""
    dec = json.JSONDecoder(strict=False)  # tolerate raw control characters inside strings
    i = 0
    while True:
        i = text.find("{", i)
        if i < 0:
            return
        try:
            obj, end = dec.raw_decode(text, i)
        except ValueError:
            i += 1
            continue
        if isinstance(obj, dict) and ("data" in obj or "includes" in obj):
            yield obj
        i = end


def input_files(paths):
    for p in paths:
        if os.path.isdir(p):
            for name in sorted(os.listdir(p)):
                if name.endswith((".txt", ".json")):
                    yield os.path.join(p, name)
        else:
            yield p


def num(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def handle_from_url(url):
    m = URL_HANDLE.match(url or "")
    if m and m.group(1).lower() not in NOT_HANDLES:
        return m.group(1)
    return ""


def _engagement(r):
    return r["likes"] + r["replies"] + r["reposts"]


def convert(objs, quotes_as_reposts=False, stats=None, skipped=None):
    """objs: iterable of API response dicts. Returns list of row dicts, one per tweet id.
    Rows without metrics go to `skipped` (list of dicts) instead; rows without a resolvable author are dropped."""
    stats = stats if stats is not None else {}
    skipped = skipped if skipped is not None else []
    users, tweets = {}, []
    for o in objs:
        for u in (o.get("includes") or {}).get("users") or []:
            if u.get("id") and u.get("username"):
                users[str(u["id"])] = u["username"]
        data = o.get("data")
        if isinstance(data, dict):
            data = [data]
        for t in data or []:
            if isinstance(t, dict) and t.get("id"):
                tweets.append(t)
    best = {}  # id -> (rank key, row, has_metrics)
    order = []
    for t in tweets:
        tid = str(t["id"])
        author = str(t.get("author_id") or "")
        akun = users.get(author) or handle_from_url(t.get("url"))
        if akun and not users.get(author):
            stats["akun_dari_url"] = stats.get("akun_dari_url", 0) + 1
        pm = t.get("public_metrics") or {}
        has_metrics = any(k in pm for k in METRIC_KEYS)
        reposts = num(pm.get("retweet_count", pm.get("repost_count")))
        if quotes_as_reposts:
            reposts += num(pm.get("quote_count"))
        refs = {r.get("type") for r in (t.get("referenced_tweets") or []) if isinstance(r, dict)}
        reply_to = str(t.get("in_reply_to_user_id") or "")
        replied = "replied_to" in refs
        is_cont = replied and bool(reply_to) and reply_to == author
        text = ((t.get("note_tweet") or {}).get("text")) or t.get("text") or ""
        row = {
            "platform": "x",
            "akun": akun,
            "url": "https://x.com/%s/status/%s" % (akun, tid) if akun else "",
            "tanggal": t.get("created_at") or "",
            "likes": num(pm.get("like_count")),
            "replies": num(pm.get("reply_count")),
            "reposts": reposts,
            "views": num(pm.get("impression_count")),
            "is_thread_continuation": int(is_cont),
            "is_reply": int(replied and not is_cont),
            "is_repost": int("retweeted" in refs),
            "teks": " ".join(text.split()),
            "_replied_no_recipient": replied and not reply_to,
        }
        key = (bool(akun), has_metrics, _engagement(row), row["views"])
        if tid not in best:
            order.append(tid)
            best[tid] = (key, row, has_metrics)
        else:
            stats["duplikat"] = stats.get("duplikat", 0) + 1
            if key > best[tid][0]:
                best[tid] = (key, row, has_metrics)
    rows = []
    for tid in order:
        _, row, has_metrics = best[tid]
        if not row["akun"]:
            stats["sin_autor"] = stats.get("sin_autor", 0) + 1
            continue
        if not has_metrics:
            stats["tanpa_metrics"] = stats.get("tanpa_metrics", 0) + 1
            skipped.append({"platform": "x", "akun": row["akun"], "url": row["url"], "tanggal": row["tanggal"],
                            "teks": row["teks"], "alasan": "tanpa public_metrics"})
            continue
        if row.pop("_replied_no_recipient"):
            stats["balasan_tanpa_in_reply_to_user_id"] = stats.get("balasan_tanpa_in_reply_to_user_id", 0) + 1
        row.pop("_replied_no_recipient", None)
        rows.append(row)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", nargs="+", help="JSON file(s) or directory of *.txt/*.json (e.g. R1/x-raw/)")
    ap.add_argument("-o", "--out", help="output CSV path (default: stdout)")
    ap.add_argument("--tanpa-angka", metavar="FILE",
                    help="write tweets lacking public_metrics here (platform,akun,url,tanggal,teks,alasan)")
    ap.add_argument("--quotes-as-reposts", action="store_true",
                    help="add quote_count to reposts (default: retweet_count only)")
    a = ap.parse_args(argv)
    objs = []
    for f in input_files(a.input):
        try:
            with open(f, encoding="utf-8") as fh:
                objs.extend(json_objects(fh.read()))
        except OSError as e:
            die("cannot read %s: %s" % (f, e))
    stats, skipped = {}, []
    rows = convert(objs, a.quotes_as_reposts, stats, skipped)
    if a.tanpa_angka and skipped:
        with open(a.tanpa_angka, "w", newline="", encoding="utf-8") as fh:
            tw = csv.DictWriter(fh, fieldnames=TANPA_ANGKA_COLUMNS, lineterminator="\n")
            tw.writeheader()
            tw.writerows(skipped)
    if not rows:
        if stats.get("tanpa_metrics"):
            die("every tweet lacks public_metrics (%d rows): the pull is missing "
                "tweet.fields=public_metrics; re-pull instead of ranking zeros" % stats["tanpa_metrics"])
        die("no usable tweets found in input (expected X API v2 JSON with a data array and a resolvable author)"
            + (" (sin_autor=%d)" % stats["sin_autor"] if stats.get("sin_autor") else ""))
    out = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    w = csv.DictWriter(out, fieldnames=COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    if a.out:
        out.close()
    sys.stderr.write("x-json-ke-csv: %d rows" % len(rows))
    for k in sorted(stats):
        sys.stderr.write(", %s=%d" % (k, stats[k]))
    sys.stderr.write("\n")


if __name__ == "__main__":
    main()
