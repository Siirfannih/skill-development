"""Cek otomatis keluaran make_draft.py. Jalankan: python3 test_make_draft.py"""
import json
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRESET = HERE / "presets" / "subtitle-yellow-italic.json"
SRT = HERE / "samples" / "sample.srt"


def run(out, *extra, srt=SRT):
    return subprocess.run(
        [sys.executable, str(HERE / "make_draft.py"), "--preset", str(PRESET),
         "--srt", str(srt), "--out", str(out), *extra],
        capture_output=True, text=True)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def expected_timings():
    """Dibaca terpisah dari parser skrip, supaya salah parse ketahuan."""
    found = re.findall(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", SRT.read_text(encoding="utf-8"))

    def us(h, m, s, ms):
        return ((int(h) * 3600 + int(m) * 60 + int(s)) * 1000 + int(ms)) * 1000

    return [(us(*g[:4]), us(*g[4:]) - us(*g[:4])) for g in found]


def box(kind, payload):
    return struct.pack(">I4s", len(payload) + 8, kind) + payload


def fake_mp4(path, seconds, width, height):
    mvhd = box(b"mvhd", bytes(12) + struct.pack(">II", 1000, seconds * 1000) + bytes(80))
    tkhd = box(b"tkhd", bytes(40) + struct.pack(">9i", 65536, 0, 0, 0, 65536, 0, 0, 0, 1 << 30)
               + struct.pack(">II", width << 16, height << 16))
    path.write_bytes(box(b"ftyp", b"isom") + box(b"moov", mvhd + box(b"trak", tkhd)))


class TextOnlyDraft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / "draft"
        result = run(cls.out)
        if result.returncode:
            raise AssertionError(result.stderr)
        cls.draft = load(cls.out / "draft_info.json")
        cls.track = cls.draft["tracks"][0]
        cls.texts = {m["id"]: m for m in cls.draft["materials"]["texts"]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_files_are_valid_json_and_mirrored(self):
        self.assertEqual(load(self.out / "draft_content.json"), self.draft)
        meta = load(self.out / "draft_meta_info.json")
        self.assertEqual(meta["tm_duration"], self.draft["duration"])
        self.assertEqual(meta["draft_name"], "draft")

    def test_canvas(self):
        self.assertEqual((self.draft["canvas_config"]["width"], self.draft["canvas_config"]["height"],
                          self.draft["fps"]), (1920, 1080, 24))

    def test_one_text_track_only(self):
        self.assertEqual([t["type"] for t in self.draft["tracks"]], ["text"])
        self.assertEqual(self.draft["materials"]["videos"], [])

    def test_segment_count_and_timing_in_microseconds(self):
        got = [(s["target_timerange"]["start"], s["target_timerange"]["duration"]) for s in self.track["segments"]]
        self.assertEqual(len(got), 7)
        self.assertEqual(got, expected_timings())
        self.assertEqual(self.draft["duration"], 18_000_000)

    def test_style_values_from_preset(self):
        for seg in self.track["segments"]:
            material = self.texts[seg["material_id"]]
            content = json.loads(material["content"])
            style = content["styles"][0]
            for got, want in zip(style["fill"]["content"]["solid"]["color"], (232 / 255, 244 / 255, 32 / 255)):
                self.assertAlmostEqual(got, want)
            self.assertEqual(material["text_color"], "#E8F420")
            self.assertTrue(style["italic"])
            self.assertTrue(style["bold"])
            self.assertEqual(style["size"], 5.0)
            self.assertEqual(material["font_size"], 5.0)
            self.assertEqual(material["alignment"], 1)
            self.assertEqual(seg["clip"]["transform"], {"x": 0.0, "y": -0.8})
            self.assertTrue(material["has_shadow"])
            self.assertEqual(material["shadow_alpha"], 0.5)
            self.assertAlmostEqual(material["shadow_smoothing"], 0.75)
            self.assertAlmostEqual(style["shadows"][0]["diffuse"], 25 / 600)
            self.assertEqual(style["range"], [0, len(content["text"])])

    def test_lowercase_and_line_wrap(self):
        lines = []
        for seg in self.track["segments"]:
            text = json.loads(self.texts[seg["material_id"]]["content"])["text"]
            self.assertEqual(text, text.lower())
            lines.append(text.split("\n"))
        self.assertEqual([len(x.split()) for x in lines[1]], [6, 6])
        for entry in lines:
            for line in entry:
                self.assertTrue(3 <= len(line.split()) <= 7, line)

    def test_hard_cut_no_animation_and_refs_resolve(self):
        materials = self.draft["materials"]
        self.assertEqual(materials["material_animations"], [])
        self.assertEqual(materials["transitions"], [])
        ids = {m["id"] for group in materials.values() for m in group}
        for seg in self.track["segments"]:
            self.assertIn(seg["material_id"], ids)
            self.assertTrue(set(seg["extra_material_refs"]) <= ids)


class Options(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def test_video_track_below_text(self):
        video = self.dir / "clip.mp4"
        fake_mp4(video, 30, 1280, 720)
        result = run(self.dir / "d", "--video", str(video))
        self.assertEqual(result.returncode, 0, result.stderr)
        draft = load(self.dir / "d" / "draft_info.json")
        self.assertEqual([t["type"] for t in draft["tracks"]], ["video", "text"])
        material = draft["materials"]["videos"][0]
        self.assertEqual((material["duration"], material["width"], material["height"]), (30_000_000, 1280, 720))
        self.assertEqual(material["path"], str(video))
        self.assertEqual(draft["duration"], 30_000_000)

    def test_font_path_override(self):
        run(self.dir / "d", "--font-path", "/Users/x/Library/Fonts/a.otf")
        material = load(self.dir / "d" / "draft_info.json")["materials"]["texts"][0]
        self.assertEqual(material["font_path"], "/Users/x/Library/Fonts/a.otf")
        self.assertEqual(json.loads(material["content"])["styles"][0]["font"]["path"], material["font_path"])

    def test_seed_copies_app_version_markers(self):
        seed = self.dir / "seed.json"
        seed.write_text(json.dumps({"version": 360000, "new_version": "171.0.0",
                                    "platform": {"app_source": "cc", "app_version": "9.5.0", "os": "mac"},
                                    "tracks": [{"type": "video"}]}))
        run(self.dir / "d", "--seed", str(seed))
        draft = load(self.dir / "d" / "draft_info.json")
        self.assertEqual(draft["new_version"], "171.0.0")
        self.assertEqual(draft["platform"]["app_version"], "9.5.0")
        self.assertEqual([t["type"] for t in draft["tracks"]], ["text"])

    def test_refuses_to_overwrite(self):
        (self.dir / "d").mkdir()
        (self.dir / "d" / "keep.txt").write_text("x")
        result = run(self.dir / "d")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual([p.name for p in (self.dir / "d").iterdir()], ["keep.txt"])

    def test_rejects_overlap_and_empty_srt(self):
        for body in ("1\n00:00:00,000 --> 00:00:02,000\na\n\n2\n00:00:01,000 --> 00:00:03,000\nb\n", "bukan srt\n"):
            srt = self.dir / "bad.srt"
            srt.write_text(body)
            result = run(self.dir / "bad-out", srt=srt)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse((self.dir / "bad-out").exists())


if __name__ == "__main__":
    unittest.main()
