"""sintetis.py: proyek uji untuk alat/ekspor (dipakai scripts/tests/test_ekspor.py dan bukti .bukti/I7).

- Video sumber yang MENYANDIKAN nomor framenya sendiri: 12 pita vertikal, pita b putih bila bit b nomor frame = 1.
  Dari frame pratinjau mana pun nomor frame sumber bisa dibaca kembali -> posisi klip terbukti per frame.
- SFX = klik pendek (burst 4 ms) -> onset di audio pratinjau terbaca -> posisi cue terbukti per sampel.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

BIT = 12


def buat_video(path: Path, durasi: float, fps: int = 24, lebar: int = 384, tinggi: int = 216) -> None:
    lum = f"if(gt(mod(floor(N/pow(2\\,floor(X/(W/{BIT})))),2),0),235,16)"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={lebar}x{tinggi}:r={fps}:d={durasi}",
                    "-vf", f"format=gray,geq=lum='{lum}',format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
                    "-g", "1", str(path)], check=True)


def buat_klik(path: Path, sr: int = 48000, durasi: float = 0.25) -> None:
    import numpy as np
    import soundfile as sf
    x = np.zeros(int(sr * durasi), dtype=np.float32)
    n = int(0.004 * sr)
    x[:n] = 0.8 * np.sin(2 * np.pi * 2000 * np.arange(n) / sr)
    sf.write(str(path), np.stack([x, x], 1), sr, subtype="PCM_16")


def buat_vo(path: Path, durasi: float, sr: int = 48000) -> None:
    import numpy as np
    import soundfile as sf
    sf.write(str(path), np.zeros((int(sr * durasi), 2), dtype=np.float32), sr, subtype="PCM_16")


def baca_nomor_frame(png_or_mp4: Path, t: float | None = None) -> int:
    """Nomor frame sumber dari gambar pita (atau dari video pada detik t)."""
    import numpy as np
    args = ["ffmpeg", "-v", "error"]
    if t is not None:
        args += ["-ss", f"{t:.6f}"]
    args += ["-i", str(png_or_mp4), "-frames:v", "1", "-vf", "scale=384:216,format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(args, capture_output=True, check=True).stdout
    img = np.frombuffer(raw, dtype=np.uint8).reshape(216, 384)
    w = 384 / BIT
    return sum((1 << b) for b in range(BIT) if img[108, int(w * b + w / 2)] > 128)


def baca_frame_ke(mp4: Path, f: int, fps: float) -> int:
    """Nomor frame sumber yang tampil di frame timeline f. Seek tepat di awal frame (f/fps): ffmpeg -ss
    mengambil frame pertama dengan pts >= t, jadi t di tengah frame akan memberi frame berikutnya."""
    return baca_nomor_frame(mp4, f / fps)


def onset_klik(wav: Path, ambang: float = 0.2) -> list[float]:
    """Waktu onset setiap klik (detik) di WAV: sampel pertama |x| > ambang setelah hening >= 50 ms."""
    import numpy as np
    import soundfile as sf
    x, sr = sf.read(str(wav), dtype="float32")
    if x.ndim > 1:
        x = np.abs(x).max(1)
    idx = np.flatnonzero(np.abs(x) > ambang)
    out, akhir = [], -10 ** 9
    for i in idx:
        if i - akhir > 0.05 * sr:
            out.append(i / sr)
        akhir = i
    return out


def buat_proyek(dir_: Path, fps: int = 24) -> dict:
    """Tulis proyek uji lengkap ke dir_: sumber.mp4, klik.wav, vo.wav, edl.json, cues.json, sub.srt, events.json."""
    dir_ = Path(dir_); dir_.mkdir(parents=True, exist_ok=True)
    buat_video(dir_ / "sumber.mp4", 12.0, fps)
    buat_klik(dir_ / "klik.wav")
    # tiga klip, potongan tidak berurutan dari sumber; in/out sengaja bukan kelipatan frame
    klip = [{"id": "k01", "in": 1.02, "out": 3.0}, {"id": "k02", "in": 6.5, "out": 8.0}, {"id": "k03", "in": 4.0, "out": 5.51}]
    durasi = sum(k["out"] - k["in"] for k in klip)
    buat_vo(dir_ / "vo.wav", durasi + 0.5)
    edl = {"versi": 1, "nama": "uji", "fps": fps, "lebar": 384, "tinggi": 216, "sumber": "sumber.mp4",
           "klip": klip, "vo": {"berkas": "vo.wav", "t": 0.0}}
    t_cue = [0.5, 1.9, 2.0, 3.47, 4.2]  # 1,9 & 2,0 tumpang tindih -> dua trek SFX
    cues = {"versi": 1, "sumber": {"events": "events.json", "katalog": "-", "kelas": "-", "alat": "sintetis.py"},
            "cues": [{"id": f"c{i + 1}", "event": f"e{i + 1}", "bagian": "utama", "kelas_event": "transisi.cut_keras",
                      "kelas_sfx": "klik", "berkas": "klik.wav", "t_puncak": t, "t_mulai": t, "puncak_ms": 0.0,
                      "level_target_db_vs_vo": -4, "durasi": 0.25, "pitch": 1.0, "gain_db": -3.0, "alasan": "uji"}
                     for i, t in enumerate(t_cue)]}
    events = {"fps": fps, "durasi": durasi, "segmen": [{"t0": 0, "t1": durasi, "jenis": "talking_head"}],
              "events": [{"id": f"e{i + 1}", "frame": int(round(t * fps)), "t": t, "kelas": "transisi.cut_keras",
                          "lapis": "transisi", "wajib_bunyi": True, "sumber": "sintetis"} for i, t in enumerate(t_cue)]}
    srt = "1\n00:00:00,100 --> 00:00:01,200\nAku Menghabiskan Tiga\n\n2\n00:00:01,250 --> 00:00:02,900\nBulan Untuk Belajar\n\n"
    (dir_ / "edl.json").write_text(json.dumps(edl, indent=1))
    (dir_ / "cues.json").write_text(json.dumps(cues, indent=1))
    (dir_ / "events.json").write_text(json.dumps(events, indent=1))
    (dir_ / "sub.srt").write_text(srt)
    return {"edl": dir_ / "edl.json", "cues": dir_ / "cues.json", "srt": dir_ / "sub.srt", "events": dir_ / "events.json",
            "klip": klip, "t_cue": t_cue, "fps": fps}


def harapan_frame_sumber(klip: list[dict], fps: int, t_timeline: float) -> int | None:
    """Frame sumber yang seharusnya tampil pada t_timeline (klip rapat, in di-snap ke frame terdekat)."""
    pos = 0
    for k in klip:
        f_in = math.floor(k["in"] * fps + 0.5)
        n = math.floor(k["out"] * fps + 0.5) - f_in
        f = math.floor(t_timeline * fps + 1e-6)
        if pos <= f < pos + n:
            return f_in + (f - pos)
        pos += n
    return None
