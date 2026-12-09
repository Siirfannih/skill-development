#!/usr/bin/env python3
"""ke_otio.py: spec netral (edl.json + cues.json + subtitle .srt + events.json) -> timeline untuk editor manusia.

OpenTimelineIO dipakai sebagai poros. Keluaran di --out:
  <nama>.otio      timeline poros (dibaca ulang oleh semua langkah cek)
  <nama>.xml       Final Cut Pro 7 XML (xmeml) untuk Premiere Pro / DaVinci Resolve: V1 video, A1 VO, A2.. SFX,
                   marker sequence per event, level audio per klip (filter "Audio Levels")
  <nama>.edl       CMX3600, hanya trek video (batas format: satu trek video)
  <nama>.srt       subtitle samping (Premiere: File > Import > SRT jadi trek caption)
  manifest.json    apa yang ditulis, angka klip/cue, peringatan (apa yang tidak terbawa)

Cek (selalu jalan): .otio dan XML dibaca ulang (adapter OTIO fcp_xml) dan dibandingkan dengan input: posisi timeline,
in-point sumber, dan panjang setiap klip video, klip VO, dan cue SFX, plus jumlah marker (toleransi 1 frame). ID klip/cue
kembar ditolak sebagai input rusak. Gagal = kode keluar 1.
--pratinjau F.mp4: render pratinjau resolusi rendah DARI timeline hasil baca ulang XML (bukan dari input),
untuk membuktikan posisi di berkas ekspor benar.

Pakai (Python dengan opentimelineio + otio-fcp-adapter + otio-cmx3600-adapter + jsonschema; lihat README.md):
  $MG_EKSPOR_PY alat/ekspor/ke_otio.py --edl edl.json --cues cues.json --srt sub.srt --out DIR [--events events.json]
Sample rate XML: --sample-rate, bila kosong dibaca dari berkas VO (atau cue pertama) lewat ffprobe.
Kode keluar: 0 lulus, 1 cek baca-ulang gagal, 2 input rusak atau paket belum terpasang (PASANG DULU).
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_netral import (Cue, Edl, EksporGagal, PasangDulu, cetak_galat, durasi_media, ffprobe_json,  # noqa: E402
                         frame_tersedia, ke_frame, lajur_cue, marker_dari_cues, muat_cues, muat_edl, muat_events, muat_srt,
                         tulis_srt, info_video)

try:
    import opentimelineio as otio
except ImportError:  # pragma: no cover
    print("PASANG DULU: pip install opentimelineio otio-fcp-adapter otio-cmx3600-adapter (opentimelineio tidak terpasang)",
          file=sys.stderr)
    sys.exit(2)

WARNA_MARKER = {"transisi": "RED", "kamera": "BLUE", "teks": "GREEN", "objek": "YELLOW"}


def url(p: Path) -> str:
    return "file://" + quote(str(Path(p).resolve()))


def rt(frames: int, rate: float) -> "otio.opentime.RationalTime":
    return otio.opentime.RationalTime(frames, rate)


def _media_ref(path: Path, rate: float, durasi_cache: dict) -> "otio.schema.ExternalReference":
    if path not in durasi_cache:
        durasi_cache[path] = durasi_media(path)
    n = int(math.floor(durasi_cache[path] * rate + 1e-6))
    return otio.schema.ExternalReference(target_url=url(path), available_range=otio.opentime.TimeRange(rt(0, rate), rt(n, rate)))


def _isi_trek(trek, item_list, rate):
    """item_list: [(frame_mulai, item)] urut; celah diisi Gap."""
    pos = 0
    for f0, item in item_list:
        if f0 < pos:
            raise EksporGagal(f"tabrakan di trek {trek.name}: {item.name} mulai frame {f0} < {pos}")
        if f0 > pos:
            trek.append(otio.schema.Gap(source_range=otio.opentime.TimeRange(rt(0, rate), rt(f0 - pos, rate))))
        trek.append(item)
        pos = f0 + int(item.source_range.duration.value)


def bangun_timeline(edl: Edl, cues: list[Cue], marker: list[dict], sub: list[dict] | None) -> tuple:
    rate = float(edl.fps)
    tl = otio.schema.Timeline(name=edl.nama)
    tl.global_start_time = rt(0, rate)
    tl.metadata["mg"] = {"fps": str(edl.fps), "lebar": edl.lebar, "tinggi": edl.tinggi, "alat": "alat/ekspor/ke_otio.py"}
    cache: dict = {}
    harapan = {"klip": [], "vo": [], "cue": [], "marker": []}
    peringatan = []
    # nama klip di XML = id: id kembar (antar klip, antar cue, atau klip vs cue vs "VO") membuat cek baca ulang
    # memeriksa klip yang salah, jadi ditolak sebagai input rusak
    dilihat: dict = {}
    for asal, i in [("klip", k.id) for k in edl.klip] + [("cue", c.id) for c in cues] + ([("vo", "VO")] if edl.vo else []):
        if i in dilihat:
            raise EksporGagal(f"id kembar '{i}' ({dilihat[i]} dan {asal}): id klip, cue, dan 'VO' harus unik")
        dilihat[i] = asal

    v1 = otio.schema.Track(name="V1 video", kind=otio.schema.TrackKind.Video)
    items = []
    for k in edl.klip:
        f_in = ke_frame(k.t_in, edl.fps)
        n = min(ke_frame(k.t_out, edl.fps) - f_in, frame_tersedia(k.sumber, f_in / rate, edl.fps))
        f_t = ke_frame(k.t, edl.fps)
        c = otio.schema.Clip(name=k.id, media_reference=_media_ref(k.sumber, rate, cache),
                             source_range=otio.opentime.TimeRange(rt(f_in, rate), rt(n, rate)))
        c.metadata["mg"] = {"catatan": k.catatan[:200]}
        items.append((f_t, c))
        harapan["klip"].append({"id": k.id, "t": k.t, "in": k.t_in, "out": k.t_out, "f_t": f_t, "f_in": f_in, "n": n,
                                "sumber": str(k.sumber)})
    _isi_trek(v1, items, rate)
    tl.tracks.append(v1)

    if edl.vo:
        a1 = otio.schema.Track(name="A1 VO", kind=otio.schema.TrackKind.Audio)
        vo = edl.vo
        n = min(ke_frame(vo["durasi"], edl.fps), frame_tersedia(vo["berkas"], ke_frame(vo["in"], edl.fps) / rate, edl.fps))
        c = otio.schema.Clip(name="VO", media_reference=_media_ref(vo["berkas"], rate, cache),
                             source_range=otio.opentime.TimeRange(rt(ke_frame(vo["in"], edl.fps), rate), rt(n, rate)))
        c.metadata["mg"] = {"gain_db": vo.get("gain_db", 0.0)}
        _isi_trek(a1, [(ke_frame(vo["t"], edl.fps), c)], rate)
        tl.tracks.append(a1)
        harapan["vo"].append({"id": "VO", "f_t": ke_frame(vo["t"], edl.fps), "f_in": ke_frame(vo["in"], edl.fps), "n": n})

    for i, lajur in enumerate(lajur_cue(cues, edl.fps)):
        tr = otio.schema.Track(name=f"A{i + 2} SFX {i + 1}", kind=otio.schema.TrackKind.Audio)
        items = []
        for cu in lajur:
            src_dur = max(cu.durasi - cu.mulai_dalam_berkas, 1e-3)
            f_src = ke_frame(cu.mulai_dalam_berkas, edl.fps)
            n = min(max(1, ke_frame(src_dur / cu.pitch, edl.fps)), frame_tersedia(cu.berkas, f_src / rate, edl.fps))
            f0 = ke_frame(cu.t_mulai, edl.fps)
            c = otio.schema.Clip(name=cu.id, media_reference=_media_ref(cu.berkas, rate, cache),
                                 source_range=otio.opentime.TimeRange(rt(f_src, rate), rt(n, rate)))
            c.metadata["mg"] = {"event": cu.event, "gain_db": cu.gain_db, "pitch": cu.pitch, "kelas_sfx": cu.kelas,
                                "t_puncak": cu.t_puncak, "alasan": cu.alasan[:160]}
            if abs(cu.pitch - 1.0) > 1e-6:
                c.effects.append(otio.schema.LinearTimeWarp(time_scalar=cu.pitch))
                peringatan.append(f"{cu.id}: pitch {cu.pitch} (varispeed) hanya di .otio; FCP7 XML/Premiere memutar pitch 1.0")
            if cu.gain_db is None:
                peringatan.append(f"{cu.id}: tanpa gain_db (cues.json hanya punya level_target_db_vs_vo); level 0 dB, atur di mixer")
            items.append((f0, c))
            harapan["cue"].append({"id": cu.id, "t_mulai": cu.t_mulai, "f0": f0, "f_in": f_src, "n": n, "trek": tr.name})
        _isi_trek(tr, items, rate)
        tl.tracks.append(tr)

    for m in marker:
        f = ke_frame(float(m["t"]), edl.fps)
        lapis = str(m.get("kelas", "")).split(".")[0]
        mk = otio.schema.Marker(name=str(m["nama"])[:60], marked_range=otio.opentime.TimeRange(rt(f, rate), rt(0, rate)),
                                color=WARNA_MARKER.get(lapis, "PURPLE"))
        mk.metadata["mg"] = {"catatan": str(m.get("catatan", ""))[:200], "kelas": m.get("kelas", "")}
        tl.tracks.markers.append(mk)
        harapan["marker"].append({"nama": mk.name, "t": float(m["t"]), "f": f})
    if sub:
        tl.metadata["mg"]["subtitle"] = sub
    return tl, harapan, peringatan


# ---------------------------------------------------------------- FCP7 XML: lengkapi yang tidak ditulis adapter

def _filter_level(gain_db: float) -> ET.Element:
    lin = 10 ** (gain_db / 20.0)
    f = ET.Element("filter")
    e = ET.SubElement(f, "effect")
    for tag, val in (("name", "Audio Levels"), ("effectid", "audiolevels"), ("effectcategory", "audiolevels"),
                     ("effecttype", "audiolevels"), ("mediatype", "audio")):
        ET.SubElement(e, tag).text = val
    p = ET.SubElement(e, "parameter", {"authoringApp": "PremierePro"})
    for tag, val in (("parameterid", "level"), ("name", "Level"), ("valuemin", "0"), ("valuemax", "3.98109"),
                     ("value", f"{lin:.6f}")):
        ET.SubElement(p, tag).text = val
    return f


def lengkapi_xml(path: Path, tl, sample_rate: int, sr_per_berkas: dict | None = None) -> int:
    """Tambah (1) <media><audio> pada <file> audio supaya Premiere mengenali berkas WAV/MP3 sebagai audio, dengan
    sample rate, kedalaman, dan jumlah kanal MILIK berkas itu (sr_per_berkas: path -> info_audio(); sample_rate hanya
    cadangan bila berkas tidak terbaca),
    (2) filter Audio Levels per klip audio dari metadata gain_db. Kembalikan jumlah filter level yang ditulis."""
    from urllib.parse import unquote, urlparse
    sr_per_berkas = sr_per_berkas or {}
    tree = ET.parse(path)
    root = tree.getroot()
    gain = {}
    for tr in tl.tracks:
        if tr.kind == otio.schema.TrackKind.Audio:
            for c in tr.find_clips():
                g = (c.metadata.get("mg") or {}).get("gain_db")
                if g is not None:
                    gain[c.name] = float(g)
    files = {f.get("id"): f for f in root.iter("file") if f.find("pathurl") is not None}
    n = 0
    for audio in root.iter("audio"):
        for track in audio.findall("track"):
            for ci in track.findall("clipitem"):
                f = ci.find("file")
                fid = f.get("id") if f is not None else None
                full = files.get(fid)
                if full is not None:
                    # adapter fcp_xml menulis <media><audio/></media> KOSONG: isi samplecharacteristics + channelcount
                    # dari berkasnya sendiri (ffprobe), bukan angka tetap
                    media = full.find("media")
                    media = ET.SubElement(full, "media") if media is None else media
                    a = media.find("audio")
                    a = ET.SubElement(media, "audio") if a is None else a
                    pu = full.findtext("pathurl") or ""
                    pp = str(Path(unquote(urlparse(pu).path)).resolve()) if pu.startswith("file:") else pu
                    info = sr_per_berkas.get(pp) or {}
                    if a.find("samplecharacteristics") is None:
                        sc = ET.SubElement(a, "samplecharacteristics")
                        ET.SubElement(sc, "depth").text = str(info.get("depth") or 16)   # 16 = cadangan untuk codec tanpa kedalaman (aac/float)
                        ET.SubElement(sc, "samplerate").text = str(info.get("sr") or sample_rate)
                    if a.find("channelcount") is None:
                        ET.SubElement(a, "channelcount").text = str(info.get("kanal") or 2)
                nm = ci.findtext("name")
                if nm in gain and ci.find("filter") is None:
                    ci.append(_filter_level(gain[nm]))
                    n += 1
    tree.write(path, encoding="UTF-8", xml_declaration=True)
    return n


# ---------------------------------------------------------------- cek baca ulang

def _posisi_klip(tl) -> dict:
    out = {}
    for ti, tr in enumerate(tl.tracks):
        for i, it in enumerate(tr):
            if isinstance(it, otio.schema.Clip):
                r = tr.range_of_child_at_index(i)
                out.setdefault(it.name, []).append({"trek": tr.name, "kind": tr.kind, "f_t": int(round(r.start_time.value)),
                                                    "n": int(round(r.duration.value)),
                                                    "f_in": int(round(it.source_range.start_time.value)), "ti": ti})
    return out


def cek_baca_ulang(path: Path, harapan: dict, fps: Fraction, adapter: str | None = None) -> dict:
    tl = otio.adapters.read_from_file(str(path), adapter_name=adapter) if adapter else otio.adapters.read_from_file(str(path))
    pos = _posisi_klip(tl)
    galat, dev = [], {"klip_frame_maks": 0, "cue_frame_maks": 0}
    for k in harapan["klip"]:
        p = [x for x in pos.get(k["id"], []) if x["kind"] == otio.schema.TrackKind.Video]
        if len(p) != 1:
            galat.append(f"klip {k['id']} " + ("hilang" if not p else f"muncul {len(p)} kali")); continue
        p = p[0]
        d = max(abs(p["f_t"] - k["t"] * float(fps)), abs(p["f_in"] - k["in"] * float(fps)),
                abs(p["f_in"] + p["n"] - k["out"] * float(fps)))
        dev["klip_frame_maks"] = max(dev["klip_frame_maks"], round(d, 3))
        if d > 1.0:
            galat.append(f"klip {k['id']} bergeser {d:.2f} frame")
    for c in harapan["cue"]:
        p = [x for x in pos.get(c["id"], []) if x["kind"] == otio.schema.TrackKind.Audio]
        if len(p) != 1:
            galat.append(f"cue {c['id']} " + ("hilang" if not p else f"muncul {len(p)} kali")); continue
        p = p[0]
        # posisi timeline terhadap detik input; in-point sumber dan panjang terhadap frame yang ditulis
        d = max(abs(p["f_t"] - c["t_mulai"] * float(fps)), abs(p["f_in"] - c["f_in"]), abs(p["n"] - c["n"]))
        dev["cue_frame_maks"] = max(dev["cue_frame_maks"], round(d, 3))
        if d > 1.0:
            galat.append(f"cue {c['id']} bergeser {d:.2f} frame")
    for v in harapan.get("vo", []):
        p = [x for x in pos.get(v["id"], []) if x["kind"] == otio.schema.TrackKind.Audio]
        if len(p) != 1:
            galat.append("VO " + ("hilang" if not p else f"muncul {len(p)} kali")); continue
        p = p[0]
        d = max(abs(p["f_t"] - v["f_t"]), abs(p["f_in"] - v["f_in"]), abs(p["n"] - v["n"]))
        dev["vo_frame_maks"] = max(dev.get("vo_frame_maks", 0), round(d, 3))
        if d > 1.0:
            galat.append(f"VO bergeser {d:.2f} frame")
    n_marker = len(tl.tracks.markers)
    if adapter != "cmx_3600" and n_marker != len(harapan["marker"]):
        galat.append(f"marker {n_marker} != {len(harapan['marker'])}")
    return {"berkas": path.name, "klip_terbaca": sum(len(v) for v in pos.values()), "marker_terbaca": n_marker,
            "deviasi": dev, "galat": galat}


# ---------------------------------------------------------------- pratinjau dari timeline baca ulang

def _path_dari_ref(ref) -> Path:
    from urllib.parse import unquote, urlparse
    u = ref.target_url
    return Path(unquote(urlparse(u).path)) if u.startswith("file:") else Path(u)


def _gain_dari_effect(clip) -> float:
    for e in clip.effects:
        fx = e.metadata.get("fcp_xml") if hasattr(e.metadata, "get") else None
        if fx is not None and fx.get("effectid") == "audiolevels":
            try:
                prm = fx["parameter"]
                prm = list(prm) if isinstance(prm, (list, otio.core._core_utils.AnyVector)) else [prm]
                for p in prm:
                    if p.get("parameterid") == "level":
                        return 20 * math.log10(max(float(p["value"]), 1e-6))
            except (KeyError, TypeError, ValueError):
                pass
    return 0.0


def render_pratinjau(xml_path: Path, out: Path, sisi: int = 640, sr: int = 48000, rasio: tuple | None = None) -> dict:
    """Render dari XML yang DIBACA ULANG: video (trim+concat, celah hitam) + audio (VO + SFX ditempel per sampel).

    Ukuran pratinjau ikut rasio timeline (`rasio` = (lebar, tinggi) edl; tanpa itu dari klip video pertama via ffprobe),
    sisi terpanjang = `sisi`. Dulu tetap 16:9 sehingga proyek 9:16 / 4:3 terdistorsi (temuan B2 F006 putaran 2).
    Sumber dengan rasio lain diskalakan utuh lalu diberi bingkai hitam, tidak ditarik."""
    import numpy as np
    import soundfile as sf
    tl = otio.adapters.read_from_file(str(xml_path))
    rate = None
    vid = []
    aud = []
    for tr in tl.tracks:
        for i, it in enumerate(tr):
            r = tr.range_of_child_at_index(i)
            rate = rate or r.start_time.rate
            if not isinstance(it, otio.schema.Clip):
                continue
            ent = {"src": _path_dari_ref(it.media_reference), "t": r.start_time.to_seconds(), "d": r.duration.to_seconds(),
                   "in": it.source_range.start_time.to_seconds()}
            if tr.kind == otio.schema.TrackKind.Video:
                vid.append(ent)
            else:
                ent["gain_db"] = _gain_dari_effect(it)
                aud.append(ent)
    vid.sort(key=lambda e: e["t"])
    total = max([e["t"] + e["d"] for e in vid + aud] or [0])
    if not rasio and vid:
        iv = info_video(Path(vid[0]["src"]))
        rasio = (iv.get("lebar"), iv.get("tinggi"))
    if not rasio or not all(rasio):
        raise EksporGagal("pratinjau: rasio timeline tidak diketahui (edl lebar/tinggi kosong dan tidak ada klip video)")
    rw, rh = rasio
    lebar, tinggi = (sisi, int(round(sisi * rh / rw / 2) * 2)) if rw >= rh else (int(round(sisi * rw / rh / 2) * 2), sisi)
    # video: satu filtergraph, celah = warna hitam
    args, fl, label, pos, idx = [], [], [], 0.0, 0
    for e in vid:
        if e["t"] > pos + 1e-6:
            fl.append(f"color=black:s={lebar}x{tinggi}:r={rate}:d={e['t'] - pos:.6f}[g{idx}]"); label.append(f"[g{idx}]")
        args += ["-ss", f"{e['in']:.6f}", "-t", f"{e['d']:.6f}", "-i", str(e["src"])]
        fl.append(f"[{idx}:v]scale={lebar}:{tinggi}:force_original_aspect_ratio=decrease,pad={lebar}:{tinggi}:(ow-iw)/2:(oh-ih)/2,"
                  f"setsar=1,fps={rate},setpts=PTS-STARTPTS,trim=duration={e['d']:.6f}[v{idx}]")
        label.append(f"[v{idx}]"); idx += 1; pos = e["t"] + e["d"]
    fl.append("".join(label) + f"concat=n={len(label)}:v=1:a=0[vout]")
    wav = out.with_suffix(".audio.wav")
    # audio: tempel sampel (tepat sampel, tanpa pembulatan filter ffmpeg)
    buf = np.zeros((int(math.ceil(total * sr)) + sr, 2), dtype=np.float32)
    cache = {}
    for e in aud:
        if e["src"] not in cache:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(e["src"]), "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"],
                                 capture_output=True, check=True).stdout
            cache[e["src"]] = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
        x = cache[e["src"]]
        a = int(round(e["in"] * sr)); n = int(round(e["d"] * sr)); s = int(round(e["t"] * sr))
        seg = x[a:a + n] * (10 ** (e["gain_db"] / 20))
        buf[s:s + len(seg)] += seg
    sf.write(str(wav), buf[: int(math.ceil(total * sr))], sr, subtype="FLOAT")
    cmd = ["ffmpeg", "-v", "error", "-y", *args, "-i", str(wav), "-filter_complex", ";".join(fl), "-map", "[vout]",
           "-map", f"{idx}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p", "-c:a", "aac",
           "-b:a", "160k", "-shortest", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg pratinjau gagal: " + r.stderr[-800:])
    return {"pratinjau": str(out), "audio": str(wav), "klip_video": len(vid), "klip_audio": len(aud), "durasi": round(total, 3),
            "fps": rate}


# ---------------------------------------------------------------- utama

def info_audio(path: Path) -> dict:
    """{sr, kanal, depth} stream audio pertama (ffprobe); {} bila tidak ada audio."""
    for s in ffprobe_json(path).get("streams", []):
        if s.get("codec_type") == "audio" and s.get("sample_rate"):
            depth = int(s.get("bits_per_sample") or s.get("bits_per_raw_sample") or 0)
            return {"sr": int(s["sample_rate"]), "kanal": int(s.get("channels") or 0) or None, "depth": depth or None}
    return {}


def sr_media(path: Path) -> int | None:
    return info_audio(path).get("sr")


def ekspor(edl_p, cues_p, srt_p, out_dir, events_p=None, pratinjau=None, cek_media=True, sample_rate=None) -> dict:
    edl = muat_edl(Path(edl_p), cek_media=cek_media)
    cues = muat_cues(Path(cues_p), cek_media=cek_media) if cues_p else []
    if sample_rate is None:
        # tidak di-hardcode: dari VO, lalu cue pertama; tanpa audio sama sekali nilai ini hanya untuk trek sunyi pratinjau
        sumber_sr = ([edl.vo["berkas"]] if edl.vo else []) + [c.berkas for c in cues[:1]]
        sample_rate = next((r for r in (sr_media(p) for p in sumber_sr) if r), None) if cek_media else None
        sample_rate = sample_rate or 48000
    sub = muat_srt(Path(srt_p)) if srt_p else None
    marker = muat_events(Path(events_p)) if events_p else marker_dari_cues(cues)
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    tl, harapan, peringatan = bangun_timeline(edl, cues, marker, sub)
    nama = edl.nama
    p_otio, p_xml, p_edl, p_srt = (out_dir / f"{nama}.{e}" for e in ("otio", "xml", "edl", "srt"))
    otio.adapters.write_to_file(tl, str(p_otio))
    otio.adapters.write_to_file(tl, str(p_xml), adapter_name="fcp_xml")
    sr_berkas = {}
    if cek_media:
        for p in ([edl.vo["berkas"]] if edl.vo else []) + sorted({c.berkas for c in cues}):
            sr_berkas[str(Path(p).resolve())] = info_audio(p)
    n_level = lengkapi_xml(p_xml, tl, sample_rate, sr_berkas)
    vtl = otio.schema.Timeline(name=nama, tracks=[tl.tracks[0].deepcopy()])
    vtl.global_start_time = tl.global_start_time
    otio.adapters.write_to_file(vtl, str(p_edl), adapter_name="cmx_3600")
    if sub:
        tulis_srt(sub, p_srt)
    cek = {"otio": cek_baca_ulang(p_otio, harapan, edl.fps), "xml": cek_baca_ulang(p_xml, harapan, edl.fps)}
    h_edl = {"klip": harapan["klip"], "cue": [], "marker": []}
    cek["edl"] = cek_baca_ulang(p_edl, h_edl, edl.fps, adapter="cmx_3600")
    peringatan_tetap = ["CMX3600 .edl: hanya V1 (format satu trek video); audio dan marker tidak ikut",
                        "subtitle tidak masuk XML: impor .srt terpisah (Premiere: trek caption)",
                        "teks/gaya subtitle, kamera, dan efek gerak tidak ada di XML/EDL: pakai ke_capcut.py / ke_ae_jsx.py"]
    m = {"alat": "alat/ekspor/ke_otio.py", "otio_versi": otio.__version__, "fps": str(edl.fps), "lebar": edl.lebar,
         "tinggi": edl.tinggi, "durasi": round(edl.durasi, 3), "klip": len(edl.klip), "cue": len(cues),
         "trek_sfx": sum(1 for t in tl.tracks if t.name.startswith("A") and "SFX" in t.name), "marker": len(marker),
         "subtitle": len(sub or []), "filter_level_xml": n_level, "sample_rate": sample_rate,
         "berkas": {k: str(v) for k, v in (("otio", p_otio), ("xml", p_xml), ("edl", p_edl)) if v.exists()},
         "cek": cek, "peringatan": peringatan_tetap + sorted(set(peringatan))[:40],
         "peringatan_jumlah": len(peringatan)}
    if sub:
        m["berkas"]["srt"] = str(p_srt)
    if pratinjau:
        m["pratinjau"] = render_pratinjau(p_xml, Path(pratinjau), sr=sample_rate, rasio=(edl.lebar, edl.tinggi))
    m["lulus"] = not any(c["galat"] for c in cek.values())
    (out_dir / "manifest.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--edl", required=True)
    ap.add_argument("--cues")
    ap.add_argument("--srt")
    ap.add_argument("--events")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pratinjau", help="path MP4 pratinjau yang dirender dari XML hasil baca ulang")
    ap.add_argument("--sample-rate", type=int, help="bawaan: dibaca dari berkas VO / cue pertama (ffprobe)")
    a = ap.parse_args(argv)
    try:
        m = ekspor(a.edl, a.cues, a.srt, a.out, a.events, a.pratinjau, sample_rate=a.sample_rate)
    except EksporGagal as e:
        cetak_galat(e)
        return 2
    for k, c in m["cek"].items():
        print(f"cek {k}: klip_terbaca={c['klip_terbaca']} marker={c['marker_terbaca']} deviasi={c['deviasi']} galat={c['galat'][:5]}")
    print(f"klip={m['klip']} cue={m['cue']} trek_sfx={m['trek_sfx']} marker={m['marker']} subtitle={m['subtitle']} "
          f"level_xml={m['filter_level_xml']} peringatan={m['peringatan_jumlah']}")
    if "pratinjau" in m:
        print("pratinjau:", m["pratinjau"]["pratinjau"])
    print("LULUS" if m["lulus"] else "GAGAL: cek baca ulang")
    return 0 if m["lulus"] else 1


if __name__ == "__main__":
    sys.exit(main())
