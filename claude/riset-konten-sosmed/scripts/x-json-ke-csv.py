#!/usr/bin/env python3
"""x-json-ke-csv: convert X API v2 JSON (tweet lookups, timelines, searches) to the eng-rank CSV.

Output columns (exactly, in this order):
  platform,akun,url,tanggal,likes,replies,reposts,views,
  is_thread_continuation,is_reply,is_repost,teks

Mapping (see SKILL.md for the reasoning):
  akun      includes.users[].username via author_id (fallback: handle in the tweet's own url, then id:<author_id>)
  url       https://x.com/<akun>/status/<id>
  tanggal   created_at, verbatim (ISO, UTC)
  likes     public_metrics.like_count
  replies   public_metrics.reply_count
  reposts   public_metrics.retweet_count; quote_count is NOT added unless --quotes-as-reposts
  views     public_metrics.impression_count (eng-rank does not count views)
  is_repost                referenced_tweets has type "retweeted"
  is_thread_continuation   type "replied_to" and in_reply_to_user_id == author_id (self-thread)
  is_reply                 type "replied_to" and in_reply_to_user_id != author_id
                           (missing in_reply_to_user_id => treated as reply, counted on stderr)
  teks      note_tweet.text if present (full long post), else text; whitespace collapsed to one line

Input: files or directories (*.txt, *.json). Tool wrappers or trailing notes around the JSON are
ignored: every top-level JSON object carrying "data" or "includes" is read. A tweet seen twice
(search plus timeline) is kept once. Read-only: never touches the network. Python 3 stdlib only.
Exit 2 when no tweet could be read.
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


def die(msg):
    sys.stderr.write("x-json-ke-csv: %s\n" % msg)
    sys.exit(2)


def json_objects(text):
    """Yield every top-level JSON object in text that looks like an X API response."""
    dec = json.JSONDecoder()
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


def convert(objs, quotes_as_reposts=False, stats=None):
    """objs: iterable of API response dicts. Returns list of row dicts (first occurrence of an id wins)."""
    stats = stats if stats is not None else {}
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
    rows, seen = [], set()
    for t in tweets:
        tid = str(t["id"])
        if tid in seen:
            stats["duplikat"] = stats.get("duplikat", 0) + 1
            continue
        seen.add(tid)
        author = str(t.get("author_id") or "")
        akun = users.get(author)
        if not akun:
            m = URL_HANDLE.match(t.get("url") or "")
            akun = m.group(1) if m else ("id:" + author if author else "")
            stats["akun_tanpa_includes"] = stats.get("akun_tanpa_includes", 0) + 1
        pm = t.get("public_metrics") or {}
        if not pm:
            stats["tanpa_metrics"] = stats.get("tanpa_metrics", 0) + 1
        reposts = num(pm.get("retweet_count"))
        if quotes_as_reposts:
            reposts += num(pm.get("quote_count"))
        refs = {r.get("type") for r in (t.get("referenced_tweets") or []) if isinstance(r, dict)}
        reply_to = str(t.get("in_reply_to_user_id") or "")
        is_repost = "retweeted" in refs
        replied = "replied_to" in refs
        if replied and not reply_to:
            stats["balasan_tanpa_in_reply_to_user_id"] = stats.get("balasan_tanpa_in_reply_to_user_id", 0) + 1
        is_cont = replied and bool(reply_to) and reply_to == author
        is_reply = replied and not is_cont
        text = ((t.get("note_tweet") or {}).get("text")) or t.get("text") or ""
        rows.append({
            "platform": "x",
            "akun": akun,
            "url": "https://x.com/%s/status/%s" % (akun, tid) if not akun.startswith("id:") else (t.get("url") or ""),
            "tanggal": t.get("created_at") or "",
            "likes": num(pm.get("like_count")),
            "replies": num(pm.get("reply_count")),
            "reposts": reposts,
            "views": num(pm.get("impression_count")),
            "is_thread_continuation": int(is_cont),
            "is_reply": int(is_reply),
            "is_repost": int(is_repost),
            "teks": " ".join(text.split()),
        })
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", nargs="+", help="JSON file(s) or directory of *.txt/*.json (e.g. R1/x-raw/)")
    ap.add_argument("-o", "--out", help="output CSV path (default: stdout)")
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
    stats = {}
    rows = convert(objs, a.quotes_as_reposts, stats)
    if not rows:
        die("no tweets found in input (expected X API v2 JSON with a data array)")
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
