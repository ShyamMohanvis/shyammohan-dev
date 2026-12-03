"""Compose  photo | fitted render | 50% blend  columns for the views listed.  usage: compare_sheet.py TAG OUT.jpg id [id ...]"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

WORK = os.environ["FIT_WORK"]
tag, out, *ids = sys.argv[1:]
det = json.load(open(os.path.join(WORK, "photo_landmarks.json")))
PW, PH = int(os.environ.get("PW", 340)), int(os.environ.get("PH", 420))
cols = []
for pid in ids:
    name = pid + ".jpg"
    photo = Image.open(os.path.join(WORK, "unmirrored", name)).convert("RGB")
    ren = Image.open(os.path.join(WORK, f"render_{tag}", pid + ".png")).convert("RGBA").resize(photo.size, Image.LANCZOS)
    pts = np.array(det[name]["landmarks"])[:, :2]
    cx, cy = pts.mean(axis=0)
    half = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1])) * 0.95
    box = (int(cx - half * PW / PH), int(cy - half), int(cx + half * PW / PH), int(cy + half))
    a = ren.getchannel("A")
    grey = Image.new("RGB", photo.size, (205, 205, 208))
    flat = Image.composite(ren.convert("RGB"), grey, a)
    blend = Image.composite(Image.blend(photo, ren.convert("RGB"), 0.55), photo, a)
    col = Image.new("RGB", (PW, PH * 3 + 4), (20, 20, 20))
    for r, im in enumerate((photo, flat, blend)):
        col.paste(im.crop(box).resize((PW, PH)), (0, r * (PH + 2)))
    ImageDraw.Draw(col).text((6, 6), pid[9:], fill=(255, 255, 0))
    cols.append(col)
sheet = Image.new("RGB", (PW * len(cols) + 2 * (len(cols) - 1), cols[0].height), (20, 20, 20))
for i, c in enumerate(cols):
    sheet.paste(c, (i * (PW + 2), 0))
sheet.save(out, quality=90)
print(sheet.size)
