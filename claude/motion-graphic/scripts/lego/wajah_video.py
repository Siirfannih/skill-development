#!/usr/bin/env python3
"""Kotak wajah per frame sebuah video (MediaPipe FaceLandmarker, satu wajah), untuk cek kartu vs wajah di gerbang final.

  <python persepsi> wajah_video.py video.mp4 keluar.json [--model face_landmarker.task]

Setiap frame video dibaca (beri video sampel, mis. 4 fps; gerbang.py membuatnya dari dasar lego). Keluaran:
{w, h, data: [{t, kotak: [x, y, w, h] px atau null}]}. Asal: projects/siirfan-claude-edit/lego/wajah_cepat.py.
Butuh interpreter dengan mediapipe (bukan mg-venv); gerbang.py memanggilnya lewat PERSEPSI_PY.
"""
import argparse, json, os
import cv2, mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--model", default=os.path.expanduser("~/work/persepsi/models/face_landmarker.task"))
a = ap.parse_args()
cap = cv2.VideoCapture(a.video); fps = cap.get(cv2.CAP_PROP_FPS) or 4
W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=a.model), running_mode=vision.RunningMode.VIDEO, num_faces=1))
data, i = [], 0
while True:
    ok, fr = cap.read()
    if not ok: break
    res = fl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(i * 1000 / fps))
    row = {"t": round(i / fps, 3), "kotak": None}
    if res.face_landmarks:
        L = res.face_landmarks[0]; xs = [p.x for p in L]; ys = [p.y for p in L]
        x0, y0, x1, y1 = min(xs) * W, min(ys) * H, max(xs) * W, max(ys) * H
        row["kotak"] = [round(x0), round(y0), round(x1 - x0), round(y1 - y0)]
    data.append(row); i += 1
json.dump({"w": W, "h": H, "fps": fps, "data": data}, open(a.out, "w"))
print(f"{len(data)} frame, wajah di {sum(1 for r in data if r['kotak'])}")
