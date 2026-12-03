"""Compose the Step-5 comparison set: original photo | reconstruction (same camera) | 50% blend, identical crop for each.

usage: compare_v04.py OUT_DIR      env FIT_WORK, RENDERS (dir of head_v05_*.png)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

W, R, OUT = os.environ["FIT_WORK"], os.environ["RENDERS"], sys.argv[1]
det = json.load(open(os.path.join(W, "photo_landmarks.json")))
det.update({"20251230_170035.jpg": json.load(open(os.path.join(W, "glasses_landmarks.json")))[
    "face_front_glasses_black_01__20251230_170035__unmirrored.jpg"]})
SETS = [  # (file stem, render key, photo, crop scale around the landmark bbox, panel size, title)
    ("compare_v05_1_front", "front", "20260105_153113.jpg", 1.9, (560, 700), "FRONT"),
    ("compare_v05_2_45deg", "left34", "20260105_153200.jpg", 1.9, (560, 700), "45 DEG (subject's left, 52 deg)"),
    ("compare_v05_3_profile", "profile", "20260105_152914.jpg", 1.9, (560, 700), "SIDE PROFILE (63 deg)"),
    ("compare_v05_4_closeup", "front", "20260105_153113.jpg", 1.05, (640, 640), "CLOSE-UP, same camera, cropped"),
    ("compare_v05_5_glasses", "glasses_front", "20251230_170035.jpg", 1.5, (560, 700), "FRONT WITH GLASSES (photo not used in the fit)"),
]
os.makedirs(OUT, exist_ok=True)
for stem, key, photo, scale, (pw, ph_), title in SETS:
    rp = os.path.join(R, f"head_v05_{key}.png")
    if not os.path.exists(rp):
        print("missing", rp)
        continue
    pimg = Image.open(os.path.join(W, "unmirrored", photo)).convert("RGB")
    rimg = Image.open(rp).convert("RGB").resize(pimg.size, Image.LANCZOS)
    pts = np.array(det[photo]["landmarks"])[:, :2]
    cx, cy = (pts.min(0) + pts.max(0)) / 2
    half = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1])) * scale / 2
    box = (int(cx - half * pw / ph_), int(cy - half), int(cx + half * pw / ph_), int(cy + half))
    panels = [im.crop(box).resize((pw, ph_), Image.LANCZOS) for im in (pimg, rimg)]
    panels.append(Image.blend(panels[0], panels[1], 0.5))
    sheet = Image.new("RGB", (pw * 3 + 8, ph_ + 34), (24, 24, 24))
    for i, (im, lab) in enumerate(zip(panels, ("ORIGINAL PHOTO (true orientation)", "RECONSTRUCTION, same camera", "50% BLEND (registration)"))):
        sheet.paste(im, (i * (pw + 4), 34))
        ImageDraw.Draw(sheet).text((8 + i * (pw + 4), 10), lab, fill=(235, 235, 235))
    ImageDraw.Draw(sheet).text((pw * 2 - 40, 10), title, fill=(255, 220, 90))
    sheet.save(os.path.join(OUT, stem + ".jpg"), quality=92)
    print("wrote", stem, sheet.size)
