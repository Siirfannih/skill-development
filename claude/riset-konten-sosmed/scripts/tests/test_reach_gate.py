import csv
import io
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "reach-gate.py")
HEADER = "platform,akun,url,tanggal,likes,replies,reposts,views,is_thread_continuation,is_reply,is_repost,teks"
TODAY = "2026-12-01"


def row(akun, n, likes, tanggal="2026-11-27", flags="0,0,0", platform="instagram"):
    return "%s,%s,https://www.instagram.com/p/%s/,%s,%s,10,0,,%s,t" % (platform, akun, n, tanggal, likes, flags)


class Gate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, text):
        p = os.path.join(self.tmp.name, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def run_gate(self, rows, akun=None, header=HEADER, extra=()):
        args = [sys.executable, SCRIPT, self.write("kandidat.csv", "\n".join([header] + rows) + "\n"),
                "--hari-ini", TODAY]
        if akun is not None:
            args += ["--akun", self.write("akun.csv", "platform,akun,followers,dicek\n" + "\n".join(akun) + "\n")]
        p = subprocess.run(args + list(extra), capture_output=True, text=True)
        out = list(csv.DictReader(io.StringIO(p.stdout))) if p.returncode in (0, 3) else []
        return p, out

    def by_url(self, out):
        return {r["url"].rstrip("/").rsplit("/", 1)[1]: r for r in out}

    def test_reference_carousel_passes_with_script_numbers(self):
        # 2373 likes, 8000 followers, 4 days old: the worked example in evals/cases/rks-001
        p, out = self.run_gate([row("ref", "A", 2373), row("b", "B", 900), row("c", "C", 800)],
                               akun=["instagram,ref,8000,2026-12-01", "instagram,b,5000,", "instagram,c,4000,"])
        self.assertEqual(p.returncode, 0, p.stderr)
        r = self.by_url(out)["A"]
        self.assertEqual((r["followers"], r["reach_ratio"], r["age_days"], r["gate1_pass"], r["gate1_alasan"]),
                         ("8000", "0.2966", "4", "1", ""))
        self.assertIn("coverage: posts_seen=3 posts_with_metrics=3 originals=3 followers_resolved=3 "
                      "passed_gate1=3 status=ok", p.stderr)

    def test_bar_depends_on_account_size(self):
        akun = ["instagram,kecil,49999,", "instagram,besar,50000,", "instagram,pas,10000,"]
        p, out = self.run_gate([row("kecil", "K", 4999), row("besar", "B1", 1500), row("pas", "P", 1000)],
                               akun=akun)
        by = self.by_url(out)
        self.assertEqual((by["K"]["gate1_pass"], by["K"]["gate1_alasan"]), ("0", "di_bawah_batas"))  # 9.998 % < 10 %
        self.assertEqual(by["B1"]["gate1_pass"], "1")  # 3 % at 50K
        self.assertEqual(by["P"]["gate1_pass"], "1")  # exactly 10 % passes
        p, out = self.run_gate([row("besar", "B2", 1499)], akun=akun)
        self.assertEqual(self.by_url(out)["B2"]["gate1_alasan"], "di_bawah_batas")

    def test_age_window(self):
        p, out = self.run_gate([row("a", "OLD", 5000, "2026-10-31"), row("a", "EDGE", 5000, "2026-11-01"),
                                row("a", "FUT", 5000, "2026-12-02T01:00:00Z")], akun=["instagram,a,1000,"])
        by = self.by_url(out)
        self.assertEqual((by["OLD"]["age_days"], by["OLD"]["gate1_alasan"]), ("31", "terlalu_lama"))
        self.assertEqual((by["EDGE"]["age_days"], by["EDGE"]["gate1_pass"]), ("30", "1"))
        self.assertEqual(by["FUT"]["gate1_alasan"], "tanggal_depan")

    def test_row_followers_wins_and_account_key_normalised(self):
        header = HEADER + ",followers"
        rows = [row("@Ref", "R", 300) + ",1000", row("Ref", "S", 300) + ","]
        p, out = self.run_gate(rows, akun=["instagram,ref,100000,"], header=header)
        by = self.by_url(out)
        self.assertEqual((by["R"]["followers"], by["R"]["gate1_pass"]), ("1000", "1"))
        self.assertEqual((by["S"]["followers"], by["S"]["gate1_alasan"]), ("100000", "di_bawah_batas"))
        self.assertEqual(out[0]["url"], "https://www.instagram.com/p/R/")  # header keeps followers once
        self.assertEqual(p.stdout.splitlines()[0].count("followers"), 1)

    def test_missing_followers_is_input_required_not_pass(self):
        p, out = self.run_gate([row("a", "1", 500), row("b", "2", 500), row("c", "3", 500)],
                               akun=["instagram,a,1000,"])
        self.assertEqual(p.returncode, 3)
        self.assertEqual(self.by_url(out)["2"]["gate1_alasan"], "tanpa_followers")
        self.assertIn("status=input-required below=followers_resolved,passed_gate1", p.stderr)

    def test_invalid_numbers_are_not_coerced(self):
        p, out = self.run_gate([row("a", "1", "1.2K"), row("b", "2", 500)], akun=["instagram,a,1000,",
                                                                                 "instagram,b,8 rb,"])
        by = self.by_url(out)
        self.assertEqual((by["1"]["gate1_alasan"], by["1"]["reach_ratio"]), ("angka_tidak_valid", ""))
        self.assertEqual((by["2"]["gate1_alasan"], by["2"]["followers"]), ("angka_tidak_valid", "8 rb"))
        self.assertIn("posts_with_metrics=1", p.stderr)

    def test_only_originals_written_and_duplicates_kept_once(self):
        rows = [row("a", "1", 500), row("a", "1", 700), row("a", "T", 900, flags="1,0,0"),
                row("a", "RP", 900, flags="0,0,1"), row("a", "RE", 900, flags="0,1,0")]
        p, out = self.run_gate(rows, akun=["instagram,a,1000,"])
        self.assertEqual([r["likes"] for r in out], ["700"])
        self.assertIn("bukan_asli=3", p.stderr)
        self.assertIn("duplikat=1", p.stderr)

    def test_sorted_by_pass_then_ratio_then_age(self):
        rows = [row("a", "LOW", 50), row("a", "MID_OLD", 300, "2026-11-11"), row("a", "MID_NEW", 300),
                row("a", "HIGH", 600)]
        p, out = self.run_gate(rows, akun=["instagram,a,1000,"])
        self.assertEqual([r["url"].rstrip("/").rsplit("/", 1)[1] for r in out], ["HIGH", "MID_NEW", "MID_OLD", "LOW"])

    def test_posts_without_metrics_count_against_coverage(self):
        tanpa = self.write("tanpa.csv", "platform,akun,url,tanggal,teks,alasan\n" +
                           "".join("instagram,x,https://www.instagram.com/p/T%d/,,t,login\n" % i for i in range(2)))
        rows = [row("a", str(i), 500) for i in range(4)]
        p, out = self.run_gate(rows, akun=["instagram,a,1000,"], extra=["--tanpa-angka", tanpa])
        self.assertEqual(p.returncode, 3)
        self.assertIn("posts_seen=6 posts_with_metrics=4", p.stderr)
        self.assertIn("below=posts_with_metrics", p.stderr)

    def test_missing_column_exits_2(self):
        p, _ = self.run_gate(["instagram,a,u,2026-11-30"], header="platform,akun,url,tanggal")
        self.assertEqual(p.returncode, 2)
        self.assertIn("missing required column(s): likes", p.stderr)


if __name__ == "__main__":
    unittest.main()
