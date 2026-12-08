#!/usr/bin/env python3
"""Preset subtitle (JSON) + .srt -> folder draft CapCut desktop.

Hanya pustaka standar, tanpa jaringan, tanpa AI. Format draft CapCut tidak
resmi dan tidak terdokumentasi; baca README.md sebelum memakai hasilnya.
"""
import argparse
import json
import math
import os
import re
import struct
import sys
import time
import uuid
from pathlib import Path

ALIGN = {"left": 0, "center": 1, "right": 2}
TIME = r"(\d+):(\d{2}):(\d{2})[,.](\d{3})"
SEED_KEYS = ("version", "new_version", "platform", "last_modified_platform")
MATERIAL_GROUPS = (
    "audio_balances", "audio_effects", "audio_fades", "audios", "beats", "canvases", "chromas",
    "color_curves", "drafts", "effects", "handwrites", "hsl", "images", "log_color_wheels",
    "loudnesses", "manual_deformations", "material_animations", "material_colors", "placeholders",
    "plugin_effects", "primary_color_wheels", "realtime_denoises", "shapes", "smart_crops",
    "sound_channel_mappings", "speeds", "stickers", "tail_leaders", "text_templates", "texts",
    "time_marks", "transitions", "video_effects", "video_trackings", "videos", "vocal_beautifys",
    "vocal_separations",
)


def new_id():
    return str(uuid.uuid4()).upper()


# --- SRT ---------------------------------------------------------------------

def to_us(hours, minutes, seconds, millis):
    return ((int(hours) * 3600 + int(minutes) * 60 + int(seconds)) * 1000 + int(millis)) * 1000


def parse_srt(text):
    """Daftar (mulai_us, selesai_us, teks), urut waktu, tanpa tumpang tindih."""
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        lines = block.split("\n")
        for index, line in enumerate(lines):
            match = re.match(rf"\s*{TIME}\s*-->\s*{TIME}", line)
            if not match:
                continue
            start, end = to_us(*match.groups()[:4]), to_us(*match.groups()[4:])
            body = re.sub(r"<[^>]*>|\{\\[^}]*\}", "", " ".join(lines[index + 1:])).strip()
            if end <= start:
                raise ValueError(f"waktu selesai tidak lebih besar dari mulai: {line.strip()}")
            if body:
                cues.append((start, end, body))
            break
    if not cues:
        raise ValueError("tidak ada entri subtitle yang bisa dibaca di .srt")
    cues.sort()
    for before, after in zip(cues, cues[1:]):
        if after[0] < before[1]:
            raise ValueError(f"subtitle tumpang tindih pada {after[0] / 1e6:.3f} dtk: '{after[2]}'")
    return cues


def wrap(text, max_words):
    """Bagi rata ke baris-baris berisi paling banyak max_words kata."""
    words = text.split()
    count = math.ceil(len(words) / max_words)
    size, extra = divmod(len(words), count)
    lines, position = [], 0
    for index in range(count):
        step = size + (1 if index < extra else 0)
        lines.append(" ".join(words[position:position + step]))
        position += step
    return "\n".join(lines)


# --- video -------------------------------------------------------------------

def boxes(handle, start, end):
    """Telusuri box MP4/MOV: (jenis, awal_isi, akhir)."""
    position = start
    while position + 8 <= end:
        handle.seek(position)
        size, kind = struct.unpack(">I4s", handle.read(8))
        header = 8
        if size == 1:
            size, header = struct.unpack(">Q", handle.read(8))[0], 16
        elif size == 0:
            size = end - position
        if size < header:
            return
        yield kind, position + header, position + size
        position += size


def probe_video(path):
    """(durasi_us, lebar, tinggi) dari header MP4/MOV."""
    duration = width = height = 0
    with open(path, "rb") as handle:
        for kind, start, end in boxes(handle, 0, os.path.getsize(path)):
            if kind != b"moov":
                continue
            for child, child_start, child_end in boxes(handle, start, end):
                if child == b"mvhd":
                    handle.seek(child_start)
                    data = handle.read(32)
                    if data[0] == 1:
                        scale, length = struct.unpack(">IQ", data[20:32])
                    else:
                        scale, length = struct.unpack(">II", data[12:20])
                    duration = length * 1_000_000 // scale
                elif child == b"trak" and not width:
                    for leaf, leaf_start, leaf_end in boxes(handle, child_start, child_end):
                        if leaf != b"tkhd":
                            continue
                        handle.seek(leaf_end - 44)  # matriks 36 byte + lebar + tinggi
                        a, b = struct.unpack(">ii", handle.read(8))
                        handle.seek(leaf_end - 8)
                        w, h = (value >> 16 for value in struct.unpack(">II", handle.read(8)))
                        if w and h:  # trak audio bernilai 0
                            width, height = (h, w) if a == 0 and b else (w, h)
    if not (duration and width and height):
        raise ValueError(f"tidak bisa membaca durasi/ukuran video (hanya MP4/MOV): {path}")
    return duration, width, height


# --- draft -------------------------------------------------------------------

def rgb(hex_color):
    return [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def find_font(preset, override):
    """(nama, path). Path kosong = CapCut memakai font bawaannya."""
    if override:
        return Path(override).stem, override
    for font in preset["fonts"]:
        for candidate in font["paths"]:
            path = os.path.expanduser(candidate)
            if os.path.isfile(path):
                return font["name"], path
    return "", ""


def text_material(text, preset, font_name, font_path):
    style, shadow = preset["text"], preset["shadow"]
    size = style["capcut_font_size"]
    angle = math.radians(shadow["angle"])
    run = {
        "range": [0, len(text.encode("utf-16-le")) // 2],  # satuan UTF-16
        "size": size,
        "bold": style["bold"],
        "italic": style["italic"],
        "underline": False,
        "fill": {"alpha": 1.0, "content": {"render_type": "solid",
                                           "solid": {"alpha": 1.0, "color": rgb(style["color"])}}},
        "strokes": [],
        "shadows": [{
            "alpha": shadow["alpha"],
            "angle": shadow["angle"],
            "distance": shadow["distance"],
            "diffuse": shadow["blur"] / 600,
            "content": {"solid": {"color": rgb(shadow["color"])}},
        }],
    }
    if font_path:
        run["font"] = {"id": "", "path": font_path}
    return {
        "id": new_id(),
        "type": "text",
        "content": json.dumps({"styles": [run], "text": text}, ensure_ascii=False),
        "alignment": ALIGN[style["align"]],
        "font_size": size,
        "font_name": font_name,
        "font_title": font_name or "none",
        "font_path": font_path,
        "font_id": "",
        "font_resource_id": "",
        "fonts": [],
        "text_color": style["color"],
        "text_alpha": 1.0,
        "global_alpha": 1.0,
        "italic_degree": 0,
        "underline": False,
        "typesetting": 0,
        "letter_spacing": 0.0,
        "line_spacing": 0.02,
        "line_feed": 1,
        "line_max_width": style["max_line_width"],
        "force_apply_line_max_width": False,
        "check_flag": 7 | 32,  # 32 = ada bayangan
        "has_shadow": True,
        "shadow_color": shadow["color"],
        "shadow_alpha": shadow["alpha"],
        "shadow_angle": shadow["angle"],
        "shadow_distance": shadow["distance"],
        "shadow_smoothing": shadow["blur"] * 3 / 100,
        "shadow_point": {"x": math.cos(angle) * 0.18 * shadow["distance"],
                         "y": math.sin(angle) * 0.18 * shadow["distance"]},
    }


def segment(material_id, start, duration, source, speeds, x=0.0, y=0.0, render_index=0):
    speed = {"id": new_id(), "type": "speed", "mode": 0, "speed": 1.0, "curve_speed": None}
    speeds.append(speed)
    return {
        "id": new_id(),
        "material_id": material_id,
        "target_timerange": {"start": start, "duration": duration},
        "source_timerange": source,
        "extra_material_refs": [speed["id"]],
        "clip": {"alpha": 1.0, "rotation": 0.0, "scale": {"x": 1.0, "y": 1.0},
                 "transform": {"x": x, "y": y}, "flip": {"horizontal": False, "vertical": False}},
        "uniform_scale": {"on": True, "value": 1.0},
        "speed": 1.0,
        "volume": 1.0,
        "last_nonzero_volume": 1.0,
        "visible": True,
        "reverse": False,
        "common_keyframes": [],
        "keyframe_refs": [],
        "render_index": render_index,
        "track_render_index": render_index,
        "track_attribute": 0,
        "enable_adjust": True,
        "enable_color_curves": True,
        "enable_color_wheels": True,
        "enable_lut": True,
    }


def track(kind, segments):
    return {"id": new_id(), "type": kind, "name": "", "is_default_name": True,
            "attribute": 0, "flag": 0, "segments": segments}


def build_draft(preset, cues, name, video=None, font_override=None, seed=None):
    canvas, style = preset["canvas"], preset["text"]
    materials = {group: [] for group in MATERIAL_GROUPS}
    tracks = []
    duration = cues[-1][1]

    if video:
        path = os.path.abspath(video)
        length, width, height = probe_video(path)
        material = {
            "id": new_id(), "type": "video", "path": path, "material_name": os.path.basename(path),
            "duration": length, "width": width, "height": height, "category_name": "local",
            "local_material_id": str(uuid.uuid4()), "check_flag": 63487, "crop_ratio": "free", "crop_scale": 1.0,
            "crop": {"upper_left_x": 0.0, "upper_left_y": 0.0, "upper_right_x": 1.0, "upper_right_y": 0.0,
                     "lower_left_x": 0.0, "lower_left_y": 1.0, "lower_right_x": 1.0, "lower_right_y": 1.0},
        }
        materials["videos"].append(material)
        tracks.append(track("video", [segment(material["id"], 0, length, {"start": 0, "duration": length},
                                              materials["speeds"])]))
        duration = max(duration, length)

    font_name, font_path = find_font(preset, font_override)
    segments = []
    for start, end, body in cues:
        if style["lowercase"]:
            body = body.lower()
        material = text_material(wrap(body, style["max_words_per_line"]), preset, font_name, font_path)
        materials["texts"].append(material)
        segments.append(segment(material["id"], start, end - start, None, materials["speeds"],
                                style["position_x"], style["position_y"], render_index=14000))
    tracks.append(track("text", segments))

    platform = {"app_source": "cc", "os": "mac"}
    draft = {
        "id": new_id(), "name": name, "duration": duration, "fps": canvas["fps"],
        "canvas_config": {"width": canvas["width"], "height": canvas["height"], "ratio": "original"},
        "version": 360000, "new_version": "110.0.0",
        "platform": platform, "last_modified_platform": platform,
        "color_space": 0, "create_time": 0, "update_time": 0, "source": "default",
        "config": {"maintrack_adsorb": True, "video_mute": False},
        "keyframes": {k: [] for k in ("adjusts", "audios", "effects", "filters", "handwrites",
                                      "stickers", "texts", "videos")},
        "keyframe_graph_list": [], "relationships": [], "materials": materials, "tracks": tracks,
    }
    if seed:
        draft.update({key: seed[key] for key in SEED_KEYS if key in seed})
    return draft


def build_meta(draft):
    now = int(time.time() * 1_000_000)
    return {
        "draft_id": new_id(), "draft_name": draft["name"],
        # path folder di Mac tidak diketahui saat draft dibuat; dibiarkan kosong
        "draft_fold_path": "", "draft_root_path": "", "draft_cover": "",
        "draft_is_invisible": False, "draft_materials": [{"type": t, "value": []} for t in (0, 1, 2, 3, 6, 7, 8)],
        "draft_new_version": "", "draft_removable_storage_device": "",
        "tm_draft_create": now, "tm_draft_modified": now, "tm_draft_removed": 0,
        "tm_duration": draft["duration"],
    }


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--preset", required=True, help="file preset JSON")
    parser.add_argument("--srt", required=True, help="file subtitle .srt (UTF-8)")
    parser.add_argument("--out", required=True, help="folder draft baru (harus belum ada atau kosong)")
    parser.add_argument("--video", help="opsional: MP4/MOV untuk track video")
    parser.add_argument("--font-path", help="opsional: path file font di komputer yang menjalankan CapCut")
    parser.add_argument("--seed", help="opsional: draft_info.json proyek kosong buatan CapCut-mu "
                                       "(hanya penanda versinya yang disalin)")
    args = parser.parse_args(argv)

    out = Path(args.out)
    try:
        if out.exists() and (not out.is_dir() or any(out.iterdir())):
            raise ValueError(f"{out} sudah ada isinya; pilih folder baru")
        draft = build_draft(
            read_json(args.preset),
            parse_srt(Path(args.srt).read_text(encoding="utf-8-sig")),
            out.resolve().name,
            video=args.video,
            font_override=args.font_path,
            seed=read_json(args.seed) if args.seed else None,
        )
    except (OSError, ValueError) as error:
        sys.exit(f"gagal: {error}")

    out.mkdir(parents=True, exist_ok=True)
    # Mac membaca draft_info.json, Windows draft_content.json; isinya sama.
    for filename, data in (("draft_info.json", draft), ("draft_content.json", draft),
                           ("draft_meta_info.json", build_meta(draft))):
        (out / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    texts = draft["materials"]["texts"]
    print(f"draft: {out} | {len(texts)} subtitle | {draft['duration'] / 1e6:.2f} dtk")
    print(f"font: {texts[0]['font_path'] or 'tidak ditemukan, CapCut memakai font bawaan (lihat README)'}")


if __name__ == "__main__":
    main()
