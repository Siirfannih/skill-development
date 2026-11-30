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
        # no public_metrics -> not in the main CSV (eng-rank would read empty as 0), counted on stderr
        self.assertNotIn("1004", by)
        self.assertIn("tanpa_metrics=1", p.stderr)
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
        self.assertIn("no usable tweets", p.stderr)


class Round1Fixes(unittest.TestCase):
    def test_id_lookup_never_makes_fake_account_i(self):
        # ids_full-style file (no author_id, url x.com/i/status/<id>) sorts first, q_-style copy has the author
        rows, p = rows_of("ids_full_trim.json", "q_overlap_trim.json")
        self.assertNotIn("i", {r["akun"] for r in rows})
        by = {r["url"].rsplit("/", 1)[1]: r for r in rows}
        self.assertEqual(len(rows), 2)
        self.assertEqual(by["2118653222978236814"]["akun"], "alienulis")
        self.assertEqual(by["2120345751347970069"]["akun"], "SitiNurais23yh")
        self.assertEqual(by["2120345751347970069"]["likes"], "122016")
        self.assertIn("duplikat=2", p.stderr)

    def test_id_lookup_order_does_not_matter(self):
        rows, _ = rows_of("q_overlap_trim.json", "ids_full_trim.json")
        self.assertEqual({r["akun"] for r in rows}, {"alienulis", "SitiNurais23yh"})

    def test_repost_count_alias(self):
        o = {"data": [{"id": "7", "author_id": "1", "created_at": "2026-11-01T00:00:00Z", "text": "x",
                       "public_metrics": {"like_count": 1, "repost_count": 4}}],
             "includes": {"users": [{"id": "1", "username": "u"}]}}
        self.assertEqual(conv.convert([o])[0]["reposts"], 4)

    def test_unresolvable_author_is_dropped_and_counted(self):
        p = run(os.path.join(FIX, "ids_full_trim.json"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("sin_autor=2", p.stderr)
        self.assertNotIn("i,", p.stdout)

    def test_handle_i_rejected_from_url(self):
        self.assertEqual(conv.handle_from_url("https://x.com/i/status/1"), "")
        self.assertEqual(conv.handle_from_url("https://x.com/i/web/status/1"), "")
        self.assertEqual(conv.handle_from_url("https://x.com/akun/status/1"), "akun")

    def test_duplicate_prefers_metrics_when_both_resolved(self):
        a = {"data": [{"id": "5", "author_id": "1", "created_at": "2026-11-01T00:00:00Z", "text": "x"}],
             "includes": {"users": [{"id": "1", "username": "u"}]}}
        b = {"data": [{"id": "5", "author_id": "1", "created_at": "2026-11-01T00:00:00Z", "text": "x",
                       "public_metrics": {"like_count": 3}}], "includes": {"users": [{"id": "1", "username": "u"}]}}
        rows = conv.convert([a, b])
        self.assertEqual([r["likes"] for r in rows], [3])

    def test_rows_without_metrics_go_to_tanpa_angka(self):
        with tempfile.TemporaryDirectory() as d:
            ta = os.path.join(d, "tanpa-angka.csv")
            p = run(os.path.join(FIX, "sintetis_edge.json"), "--tanpa-angka", ta)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertNotIn("/1004", p.stdout)
            with open(ta, encoding="utf-8") as fh:
                got = list(csv.DictReader(fh))
            self.assertEqual([g["url"] for g in got], ["https://x.com/akunsatu/status/1004"])
            self.assertEqual(got[0]["teks"], "tanpa metrics dua baris")  # newline collapsed
            self.assertEqual(got[0]["alasan"], "tanpa public_metrics")
            self.assertEqual(list(got[0]), ["platform", "akun", "url", "tanggal", "teks", "alasan"])

    def test_all_rows_without_metrics_exits_2(self):
        p = run(os.path.join(FIX, "sintetis_tanpa_metrics.json"))
        self.assertEqual(p.returncode, 2)
        self.assertIn("tweet.fields=public_metrics", p.stderr)
        self.assertEqual(p.stdout, "")

    def test_raw_control_char_inside_string_still_parsed(self):
        raw = ('{"data":[{"id":"9","author_id":"1","created_at":"2026-11-01T00:00:00Z","text":"a\tb",'
               '"public_metrics":{"like_count":1}}],"includes":{"users":[{"id":"1","username":"u"}]}}')
        raw = raw.replace("\\t", "\t")  # literal tab inside the JSON string (strict JSON rejects it)
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "x.txt")
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(raw)
            p = run(f)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("/status/9", p.stdout)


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
