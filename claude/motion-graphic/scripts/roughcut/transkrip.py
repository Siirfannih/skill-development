#!/usr/bin/env python3
"""Langkah 1 rough cut: ambil suara dari rekaman mentah dan transkrip per kata (faster-whisper, lokal).

  python3 transkrip.py mentah.mp4 --out DIR [--model medium] [--bahasa id]

Keluar: DIR/sumber.wav (mono float, sample rate asli sumber) dan DIR/transkrip.json
  {"sumber", "model", "bahasa", "durasi", "sr", "kata": [{"w", "s", "e", "p"}], "segmen": [{"s", "e", "teks"}]}
`p` = probabilitas kata dari Whisper (dipakai sebagai confidence). VAD dimatikan dan, untuk bahasa id, prompt
disfluensi dari `engines/talking-head-reels/scripts/transcribe.py` dipakai supaya eee/emm tidak dibuang Whisper.
Model dibaca dari cache Hugging Face lokal; tidak ada data yang dikirim keluar.
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path

import numpy as np
import soundfile as sf

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "engines/talking-head-reels/scripts"))


def probe(path):
    """fps video (pecahan, dari ffprobe), sample rate audio, durasi, start_time tiap stream."""
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=index,codec_type,r_frame_rate,avg_frame_rate,sample_rate,start_time,duration,width,height",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    st = json.loads(out)["streams"]
    v = next((s for s in st if s["codec_type"] == "video" and s.get("avg_frame_rate", "0/0") != "0/0"), None)
    a = next((s for s in st if s["codec_type"] == "audio"), None)
    if a is None:
        raise SystemExit(f"FAIL: {path} tidak punya stream audio")
    info = {"sr": int(a["sample_rate"]), "a_start": float(a.get("start_time", 0) or 0),
            "durasi": float(a.get("duration") or 0)}
    if v is not None:
        n, d = (int(x) for x in v["r_frame_rate"].split("/"))
        info.update(fps_num=n, fps_den=d, fps=n / d, v_start=float(v.get("start_time", 0) or 0),
                    w=int(v["width"]), h=int(v["height"]), v_durasi=float(v.get("duration") or 0))
    return info


def ambil_suara(mentah, wav):
    info = probe(mentah)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mentah), "-map", "0:a:0", "-ac", "1",
                    "-ar", str(info["sr"]), "-c:a", "pcm_f32le", str(wav)], check=True)
    return info


def transkrip(wav, model="medium", bahasa="id", threads=8):
    from faster_whisper import WhisperModel
    import transcribe as th  # pilih_prompt: prompt disfluensi bahasa id
    x, sr = sf.read(wav, dtype="float32")
    x = x.mean(1) if x.ndim > 1 else x
    if sr != 16000:  # Whisper butuh 16 kHz; resample lewat ffmpeg supaya tanpa dependensi tambahan
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                           capture_output=True, check=True).stdout
        x16 = np.frombuffer(b, np.float32)
    else:
        x16 = x
    m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=threads)
    segs, info = m.transcribe(x16, language=bahasa, beam_size=5, word_timestamps=True, vad_filter=False,
                              condition_on_previous_text=False, initial_prompt=th.pilih_prompt(m, x16, bahasa, None))
    kata, segmen = [], []
    for s in segs:
        segmen.append({"s": round(s.start, 3), "e": round(s.end, 3), "teks": s.text.strip()})
        for w in s.words or []:
            kata.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)})
    return {"model": model, "bahasa": info.language, "kata": kata, "segmen": segmen}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mentah"); ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="medium"); ap.add_argument("--bahasa", default="id")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    info = ambil_suara(a.mentah, f"{a.out}/sumber.wav")
    tr = transkrip(f"{a.out}/sumber.wav", a.model, a.bahasa)
    tr.update(sumber=str(Path(a.mentah).resolve()), durasi=info["durasi"], sr=info["sr"], detik_proses=round(time.time() - t0, 1))
    json.dump(tr, open(f"{a.out}/transkrip.json", "w"), ensure_ascii=False, indent=1)
    print(f"transkrip: {len(tr['kata'])} kata, {tr['detik_proses']} dtk -> {a.out}/transkrip.json")


if __name__ == "__main__":
    main()
