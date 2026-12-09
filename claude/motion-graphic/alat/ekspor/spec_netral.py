"""spec_netral.py: pemuat bersama untuk alat/ekspor/* (spec netral -> proyek editor manusia).

Membaca dan memvalidasi:
  - edl.json   : rough cut netral. Antarmuka minimal I7 (lihat README.md §Masukan), menunggu
                 spec/schema/edl.schema.json paket I6; bentuk `segments` gaya r7 (src_in/src_out) juga diterima.
  - cues.json  : spec/schema/cues.schema.json (keluaran scripts/audio/turunkan_cue.py).
  - events.json: spec/schema/events.schema.json (opsional; jadi marker).
  - .srt       : subtitle.

Semua waktu di spec dalam DETIK. fps diambil dari edl.json; bila kosong dibaca dari sumber video (ffprobe),
tidak pernah di-hardcode. Galat input selalu `EksporGagal` dengan pesan yang menyebut berkas dan butirnya.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

AKAR_SKILL = Path(__file__).resolve().parents[2]  # claude/motion-graphic
SKEMA = AKAR_SKILL / "spec" / "schema"


class EksporGagal(Exception):
    """Input rusak atau tidak konsisten. Alat keluar dengan kode 2 dan pesan ini."""


class PasangDulu(EksporGagal):
    """Alat/paket yang dibutuhkan tidak terpasang. Tidak pernah dilewati diam-diam: alat keluar 2 dengan 'PASANG DULU: ...'."""

    def __init__(self, paket: str, perintah: str):
        super().__init__(f"PASANG DULU: {perintah} ({paket} tidak terpasang; validasi/ekspor tidak dijalankan)")


def cetak_galat(e: EksporGagal) -> None:
    """Pesan galat CLI seragam (stderr): PASANG DULU apa adanya, galat input diawali 'GAGAL (input)'."""
    import sys
    print(str(e) if isinstance(e, PasangDulu) else f"GAGAL (input): {e}", file=sys.stderr)


# ---------------------------------------------------------------- util

def baca_json(path: Path, nama: str) -> dict:
    path = Path(path)
    if not path.is_file():
        raise EksporGagal(f"{nama}: berkas tidak ada: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise EksporGagal(f"{nama}: JSON rusak di {path}: {e}") from e


def validasi_skema(data: dict, skema_nama: str, nama: str) -> None:
    """Validasi dengan JSON Schema. jsonschema WAJIB: bila tidak terpasang -> PasangDulu (kode keluar 2), bukan dilewati."""
    try:
        import jsonschema  # type: ignore
    except ImportError as e:
        raise PasangDulu("jsonschema", "pip install jsonschema") from e
    skema = json.loads((SKEMA / skema_nama).read_text(encoding="utf-8"))
    v = jsonschema.Draft202012Validator(skema)
    err = sorted(v.iter_errors(data), key=lambda e: list(e.path))
    if err:
        e = err[0]
        lok = "/".join(str(p) for p in e.path) or "(akar)"
        raise EksporGagal(f"{nama}: tidak sesuai {skema_nama} di {lok}: {e.message} (+{len(err) - 1} galat lain)")


def ffprobe_json(path: Path) -> dict:
    if not shutil.which("ffprobe"):
        raise PasangDulu("ffprobe", "apt install ffmpeg / brew install ffmpeg (ffprobe dibutuhkan untuk membaca fps/durasi media)")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise EksporGagal(f"ffprobe gagal membaca {path}: {r.stderr.strip()[:300]}")
    return json.loads(r.stdout)


def fps_media(path: Path) -> Fraction | None:
    info = ffprobe_json(path)
    for s in info.get("streams", []):
        if s.get("codec_type") == "video":
            num, _, den = s.get("r_frame_rate", "0/1").partition("/")
            if int(den or 1) and int(num):
                return Fraction(int(num), int(den or 1))
    return None


def durasi_media(path: Path) -> float:
    info = ffprobe_json(path)
    return float(info.get("format", {}).get("duration") or 0.0)


def info_video(path: Path) -> dict:
    info = ffprobe_json(path)
    for s in info.get("streams", []):
        if s.get("codec_type") == "video":
            return {"lebar": int(s["width"]), "tinggi": int(s["height"])}
    return {}


_DUR_CACHE: dict = {}


def frame_tersedia(path: Path, mulai: float, fps: Fraction) -> int:
    """Jumlah frame utuh yang tersedia di berkas sejak detik `mulai` (pembulatan ke frame tidak boleh melewati akhir berkas)."""
    if path not in _DUR_CACHE:
        _DUR_CACHE[path] = durasi_media(path)
    return max(1, int(math.floor((_DUR_CACHE[path] - mulai) * float(fps) + 1e-6)))


def ke_frame(t: float, fps: Fraction) -> int:
    """Detik -> frame terdekat (pembulatan setengah ke atas, stabil untuk x.5)."""
    return int(math.floor(t * float(fps) + 0.5 + 1e-9))


def angka(v, nama: str, minimum: float | None = None) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise EksporGagal(f"{nama}: harus angka berhingga, didapat {v!r}")
    if minimum is not None and v < minimum:
        raise EksporGagal(f"{nama}: harus >= {minimum}, didapat {v}")
    return float(v)


def _path(p: str, dasar: Path, nama: str, wajib_ada: bool) -> Path:
    if not isinstance(p, str) or not p:
        raise EksporGagal(f"{nama}: path kosong")
    q = Path(p).expanduser()
    if not q.is_absolute():
        q = (dasar / q).resolve()
    if wajib_ada and not q.is_file():
        raise EksporGagal(f"{nama}: media tidak ada: {q}")
    return q


# ---------------------------------------------------------------- EDL

@dataclass
class Klip:
    id: str
    sumber: Path
    t_in: float      # detik di sumber
    t_out: float
    t: float         # posisi di timeline (detik)
    catatan: str = ""

    @property
    def durasi(self) -> float:
        return self.t_out - self.t_in


@dataclass
class Edl:
    fps: Fraction
    lebar: int
    tinggi: int
    klip: list[Klip]
    vo: dict | None            # {"berkas": Path, "t": detik, "in": detik, "durasi": detik|None}
    marker: list[dict] = field(default_factory=list)
    nama: str = "ekspor"
    path: Path | None = None

    @property
    def durasi(self) -> float:
        return max((k.t + k.durasi for k in self.klip), default=0.0)


def muat_edl(path: Path, cek_media: bool = True) -> Edl:
    path = Path(path)
    d = baca_json(path, "edl.json")
    dasar = path.parent
    if isinstance(d.get("sumber"), dict):  # spec/schema/edl.schema.json (paket I6): sumber = {path, fps "n/d", sr, durasi, lebar, tinggi}
        validasi_skema(d, "edl.schema.json", "edl.json")
        s = d["sumber"]
        d = dict(d, sumber=s["path"])
        d.setdefault("fps", s.get("fps"))
        if s.get("lebar") and s.get("tinggi"):
            d.setdefault("lebar", s["lebar"]); d.setdefault("tinggi", s["tinggi"])
    if "klip" in d:
        mentah = d["klip"]
        sumber_umum = d.get("sumber")
    elif "segments" in d:  # gaya r7 / I6 awal: {"source": ..., "segments": [{src_in, src_out}]}
        mentah = [{"id": f"k{i + 1:02d}", "sumber": s.get("sumber") or d.get("source"), "in": s.get("src_in"),
                   "out": s.get("src_out"), "t": s.get("out_in"), "catatan": s.get("text", "")}
                  for i, s in enumerate(d["segments"])]
        sumber_umum = d.get("source")
    else:
        raise EksporGagal(f"edl.json: tidak ada daftar 'klip' (atau 'segments') di {path}")
    if not isinstance(mentah, list) or not mentah:
        raise EksporGagal("edl.json: daftar klip kosong")

    klip: list[Klip] = []
    for i, k in enumerate(mentah):
        if not isinstance(k, dict):
            raise EksporGagal(f"edl.json: klip[{i}] bukan objek")
        src = k.get("sumber") or sumber_umum
        if src is None:
            raise EksporGagal(f"edl.json: klip[{i}] tanpa 'sumber'")
        t_in = angka(k.get("in"), f"edl.json klip[{i}].in", 0)
        t_out = angka(k.get("out"), f"edl.json klip[{i}].out", 0)
        if t_out <= t_in:
            raise EksporGagal(f"edl.json: klip[{i}] out ({t_out}) harus > in ({t_in})")
        klip.append(Klip(id=str(k.get("id") or f"k{i + 1:02d}"), sumber=_path(src, dasar, f"edl.json klip[{i}].sumber", cek_media),
                         t_in=t_in, t_out=t_out, t=-1.0 if k.get("t") is None else angka(k["t"], f"edl.json klip[{i}].t", 0),
                         catatan=str(k.get("catatan", ""))))

    # fps: dari edl, kalau tidak ada dari sumber pertama
    if d.get("fps"):
        fps = Fraction(str(d["fps"])).limit_denominator(1001)
    else:
        f = fps_media(klip[0].sumber) if cek_media else None
        if f is None:
            raise EksporGagal("edl.json: fps tidak ada dan tidak bisa dibaca dari sumber")
        fps = f
    if fps <= 0:
        raise EksporGagal(f"edl.json: fps tidak sah: {fps}")

    # posisi timeline: kosong = berurutan rapat; diberi = dicek tidak tumpang tindih
    t = 0.0
    for k in klip:
        if k.t < 0:
            k.t = t
        t = k.t + k.durasi
    urut = sorted(klip, key=lambda k: k.t)
    satu_frame = 1.0 / float(fps)
    for a, b in zip(urut, urut[1:]):
        if b.t < a.t + a.durasi - satu_frame / 2:
            raise EksporGagal(f"edl.json: klip {a.id} ({a.t:.3f}-{a.t + a.durasi:.3f}) tumpang tindih dengan {b.id} (mulai {b.t:.3f})")

    lebar, tinggi = d.get("lebar"), d.get("tinggi")
    if not (lebar and tinggi):
        iv = info_video(klip[0].sumber) if cek_media else {}
        lebar, tinggi = iv.get("lebar", 1920), iv.get("tinggi", 1080)

    vo = None
    if d.get("vo"):
        v = d["vo"]
        vo = {"berkas": _path(v.get("berkas"), dasar, "edl.json vo.berkas", cek_media),
              "t": angka(v.get("t", 0.0), "edl.json vo.t", 0), "in": angka(v.get("in", 0.0), "edl.json vo.in", 0),
              "durasi": None if v.get("durasi") is None else angka(v["durasi"], "edl.json vo.durasi", 0),
              "gain_db": angka(v.get("gain_db", 0.0), "edl.json vo.gain_db")}
        if vo["durasi"] is None:
            vo["durasi"] = (durasi_media(vo["berkas"]) - vo["in"]) if cek_media else sum(k.durasi for k in klip)
    return Edl(fps=fps, lebar=int(lebar), tinggi=int(tinggi), klip=urut, vo=vo, marker=list(d.get("marker", [])),
               nama=str(d.get("nama") or path.stem), path=path)


# ---------------------------------------------------------------- cues

@dataclass
class Cue:
    id: str
    event: str
    berkas: Path
    t_mulai: float
    t_puncak: float
    mulai_dalam_berkas: float
    durasi: float
    pitch: float
    gain_db: float | None      # gain timeline bila diketahui (bukan level_target_db_vs_vo)
    kelas: str
    alasan: str


def muat_cues(path: Path, cek_media: bool = True, pakai_skema: bool = True) -> list[Cue]:
    path = Path(path)
    d = baca_json(path, "cues.json")
    if pakai_skema:
        validasi_skema(d, "cues.schema.json", "cues.json")
    if not isinstance(d.get("cues"), list):
        raise EksporGagal("cues.json: tidak ada daftar 'cues'")
    dasar = path.parent
    out = []
    for i, c in enumerate(d["cues"]):
        nm = f"cues.json cue[{i}]"
        if not c.get("event"):
            raise EksporGagal(f"{nm}: cue tanpa event ditolak (cues.schema.json)")
        out.append(Cue(id=str(c.get("id") or f"c{i + 1:03d}"), event=str(c["event"]),
                       berkas=_path(c.get("berkas"), dasar, f"{nm}.berkas", cek_media),
                       t_mulai=angka(c.get("t_mulai"), f"{nm}.t_mulai", 0), t_puncak=angka(c.get("t_puncak"), f"{nm}.t_puncak"),
                       mulai_dalam_berkas=angka(c.get("mulai_dalam_berkas", 0.0), f"{nm}.mulai_dalam_berkas", 0),
                       durasi=angka(c.get("durasi"), f"{nm}.durasi", 1e-6), pitch=angka(c.get("pitch", 1.0), f"{nm}.pitch", 1e-6),
                       gain_db=None if c.get("gain_db") is None else angka(c["gain_db"], f"{nm}.gain_db"),
                       kelas=str(c.get("kelas_sfx", "")), alasan=str(c.get("alasan", ""))))
    return out


def lajur_cue(cues: list[Cue], fps: Fraction) -> list[list[Cue]]:
    """Bagi cue yang tumpang tindih ke beberapa trek (greedy, urut waktu) supaya tiap trek bebas tabrakan di grid frame."""
    lajur: list[list[Cue]] = []
    akhir: list[int] = []
    for c in sorted(cues, key=lambda c: (c.t_mulai, c.id)):
        f0 = ke_frame(c.t_mulai, fps)
        f1 = f0 + max(1, ke_frame(c.durasi / c.pitch, fps))
        for i, a in enumerate(akhir):
            if f0 >= a:
                lajur[i].append(c)
                akhir[i] = f1
                break
        else:
            lajur.append([c])
            akhir.append(f1)
    return lajur


# ---------------------------------------------------------------- SRT

_SRT_WAKTU = re.compile(r"(\d+):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d+):(\d{2}):(\d{2})[,.](\d{3})")


def muat_srt(path: Path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        raise EksporGagal(f"subtitle: berkas tidak ada: {path}")
    teks = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    out = []
    for blok in re.split(r"\n\s*\n", teks.strip()):
        baris = [b for b in blok.split("\n") if b.strip()]
        if not baris:
            continue
        idx = next((i for i, b in enumerate(baris) if "-->" in b), None)
        if idx is None:
            raise EksporGagal(f"subtitle {path.name}: blok tanpa baris waktu: {blok[:60]!r}")
        m = _SRT_WAKTU.search(baris[idx])
        if not m:
            raise EksporGagal(f"subtitle {path.name}: format waktu rusak: {baris[idx]!r}")
        g = [int(x) for x in m.groups()]
        t0 = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        t1 = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        if t1 <= t0:
            raise EksporGagal(f"subtitle {path.name}: akhir <= awal di {baris[idx]!r}")
        out.append({"t0": t0, "t1": t1, "teks": " ".join(baris[idx + 1:]).strip()})
    if not out:
        raise EksporGagal(f"subtitle {path.name}: tidak ada cue")
    return out


def tulis_srt(sub: list[dict], path: Path) -> None:
    def w(t: float) -> str:
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    Path(path).write_text("".join(f"{i}\n{w(s['t0'])} --> {w(s['t1'])}\n{s['teks']}\n\n" for i, s in enumerate(sub, 1)),
                          encoding="utf-8")


# ---------------------------------------------------------------- events -> marker

def muat_events(path: Path) -> list[dict]:
    d = baca_json(Path(path), "events.json")
    validasi_skema(d, "events.schema.json", "events.json")
    return [{"t": float(e["t"]), "nama": e["id"], "catatan": f"{e['kelas']} | {e.get('sumber', '')}".strip(" |"),
             "kelas": e["kelas"]} for e in d["events"]]


def marker_dari_cues(cues: list[Cue]) -> list[dict]:
    """Satu marker per event pemicu (t = t_puncak cue utama pertama) bila events.json tidak diberikan."""
    seen, out = set(), []
    for c in sorted(cues, key=lambda c: c.t_puncak):
        if c.event in seen:
            continue
        seen.add(c.event)
        out.append({"t": max(0.0, c.t_puncak), "nama": c.event, "catatan": c.alasan[:120], "kelas": c.kelas})
    return out
