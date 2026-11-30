import csv
import datetime
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
SCRIPT = os.path.join(HERE, "..", "x-json-ke-csv.py")
ENG_RANK = os.environ.get("ENG_RANK", "/home/irfan/work/agent-ops-perbaikan/bin/eng-rank")
COLUMNS = "platform,akun,url,tanggal,likes,replies,reposts,views,is_thread_continuation,is_reply,is_repost,teks".split(",")

spec = importlib.util.spec_from_file_location("conv", SCRIPT)
conv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(conv)


def run(*args):
    p = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)
    return p


def rows_of(*files, extra=()):
    p = run(*[os.path.join(FIX, f) for f in files], *extra)
    assert p.returncode == 0, p.stderr
    return list(csv.DictReader(io.StringIO(p.stdout))), p


class Converter(unittest.TestCase):
    def test_header_exact(self):
        p = run(os.path.join(FIX, "timeline_adamprabata.json"))
        self.assertEqual(p.stdout.splitlines()[0], ",".join(COLUMNS))

    def test_basic_mapping(self):
        rows, _ = rows_of("timeline_adamprabata.json")
        self.assertEqual(len(rows), 3)
        r = rows[0]
        self.assertEqual(r["platform"], "x")
        self.assertEqual(r["akun"], "AdamPrabata")
        self.assertEqual(r["url"], "https://x.com/AdamPrabata/status/2127039892224168128")
        self.assertEqual(r["tanggal"], "2026-11-29T14:00:03.000Z")
        self.assertEqual((r["likes"], r["replies"], r["reposts"], r["views"]), ("105", "2", "17", "4003"))
        self.assertEqual((r["is_thread_continuation"], r["is_reply"], r["is_repost"]), ("0", "0", "0"))

    def test_quote_is_original_and_quote_count_not_in_reposts(self):
        rows, _ = rows_of("timeline_adamprabata.json")
        q = [r for r in rows if r["url"].endswith("2127009688072192263")][0]
        self.assertEqual(q["reposts"], "117")  # retweet_count only; quote_count=9 excluded
        self.assertEqual((q["is_reply"], q["is_repost"], q["is_thread_continuation"]), ("0", "0", "0"))
        rows2, _ = rows_of("timeline_adamprabata.json", extra=["--quotes-as-reposts"])
        q2 = [r for r in rows2 if r["url"].endswith("2127009688072192263")][0]
        self.assertEqual(q2["reposts"], "126")

    def test_self_thread_is_continuation_not_reply(self):
        rows, _ = rows_of("timeline_alienulis_wrapped.txt")  # wrapper noise around JSON
        c = [r for r in rows if r["url"].endswith("2123705186267095407")][0]
        self.assertEqual((c["is_thread_continuation"], c["is_reply"], c["is_repost"]), ("1", "0", "0"))

    def test_reply_to_other_retweet_and_missing_fields(self):
        rows, p = rows_of("sintetis_edge.json")
        by = {r["url"].rsplit("/", 1)[1]: r for r in rows}
        self.assertEqual(by["1001"]["is_repost"], "1")
        self.assertEqual((by["1002"]["is_reply"], by["1002"]["is_thread_continuation"]), ("1", "0"))
        # replied_to without in_reply_to_user_id: conservative = reply, and reported
        self.assertEqual((by["1003"]["is_reply"], by["1003"]["is_thread_continuation"]), ("1", "0"))
        self.assertIn("balasan_tanpa_in_reply_to_user_id=1", p.stderr)
        # no public_metrics -> zeros; newline in text collapsed to one line
        self.assertEqual((by["1004"]["likes"], by["1004"]["views"]), ("0", "0"))
        self.assertEqual(by["1004"]["teks"], "tanpa metrics dua baris")
        # author missing from includes -> handle from tweet url
        self.assertEqual(by["1005"]["akun"], "akuntiga")
        self.assertEqual(by["1005"]["reposts"], "3")

    def test_note_tweet_full_text_preferred(self):
        rows, _ = rows_of("search_creator.json")
        long_ = max(rows, key=lambda r: len(r["teks"]))
        self.assertGreater(len(long_["teks"]), 400)
        self.assertNotIn("\n", long_["teks"])

    def test_dedup_across_files_and_directory_input(self):
        rows, p = rows_of("timeline_adamprabata.json", "timeline_adamprabata.json")
        self.assertEqual(len(rows), 3)
        self.assertIn("duplikat=3", p.stderr)
        d = run(FIX)
        self.assertEqual(d.returncode, 0, d.stderr)

    def test_no_tweets_exits_2(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("tidak ada json di sini")
        try:
            p = run(f.name)
        finally:
            os.unlink(f.name)
        self.assertEqual(p.returncode, 2)
        self.assertIn("no tweets", p.stderr)


@unittest.skipUnless(os.path.exists(ENG_RANK), "eng-rank not found (set ENG_RANK)")
class EndToEnd(unittest.TestCase):
    def test_converter_output_runs_in_eng_rank(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "kandidat.csv")
            p = run(FIX, "-o", out)
            self.assertEqual(p.returncode, 0, p.stderr)
            e = subprocess.run([sys.executable, ENG_RANK, out, "--hari", "30", "--hari-ini", "2026-11-29"],
                               capture_output=True, text=True)
            self.assertEqual(e.returncode, 0, e.stderr)
            rank = list(csv.DictReader(io.StringIO(e.stdout)))
            self.assertGreater(len(rank), 0)
            self.assertIn("skor_outlier", rank[0])
            urls = {r["url"] for r in rank}
            # retweet 1001, replies 1002/1003 and the self-thread continuation never reach the ranking
            self.assertNotIn("https://x.com/akunsatu/status/1001", urls)
            self.assertNotIn("https://x.com/akunsatu/status/1002", urls)
            self.assertNotIn("https://x.com/alienulis/status/2123705186267095407", urls)
            # engagement = likes + replies + reposts (quote_count excluded)
            r5 = [r for r in rank if r["url"].endswith("/1005")][0]
            self.assertEqual(r5["engagement"], str(7 + 2 + 3))


if __name__ == "__main__":
    unittest.main()
