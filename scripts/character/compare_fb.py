"""Like-for-like comparison sheets: photo | v05 bare head | FaceBuilder head | silhouettes (v05 orange, FaceBuilder cyan on the photo).

Identical camera (each head rendered from the camera registered to that photo), identical lighting and exposure, identical crop.
usage: compare_fb.py OUT_DIR       env FIT_WORK, V05_DIR, FB_DIR, PHOTOS, [FB_PREFIX=fb]
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, V05, FB, PH, OUT = os.environ["FIT_WORK"], os.environ["V05_DIR"], os.environ["FB_DIR"], os.environ["PHOTOS"], sys.argv[1]
PFX = os.environ.get("FB_PREFIX", "fb")
det = json.load(open(os.path.join(W, "photo_landmarks.json")))
NO_LM = {"153119", "152839"}
os.makedirs(OUT, exist_ok=True)
manifest = json.load(open(os.path.join(FB, f"{PFX}_manifest.json")))
GREY = (205, 205, 208)


def over_grey(im):
    base = Image.new("RGB", im.size, GREY)
    base.paste(im.convert("RGB"), mask=im.getchannel("A"))
    return base


def edge(alpha):
    a = alpha.point(lambda v: 255 if v > 127 else 0)
    return ImageChops.subtract(a.filter(ImageFilter.MaxFilter(5)), a.filter(ImageFilter.MinFilter(5)))


made = []
for pid in sorted(manifest):
    photo_file = next((f for f in os.listdir(PH) if f.endswith(f"_{pid}.jpg")), None)
    v05p = os.path.join(V05, f"v05bare_20260105_{pid}.png")
    if not photo_file or not os.path.exists(v05p):
        print("skip", pid, "(photo or v05 render missing)")
        continue
    photo = Image.open(os.path.join(PH, photo_file)).convert("RGB")
    a = Image.open(v05p).convert("RGBA").resize(photo.size, Image.LANCZOS)
    b = Image.open(os.path.join(FB, manifest[pid])).convert("RGBA").resize(photo.size, Image.LANCZOS)
    lm = det.get(f"20260105_{pid}.jpg", {}).get("landmarks")
    if lm and pid not in NO_LM:
        pts = np.array(lm)[:, :2]
        cx, cy = (pts.min(0) + pts.max(0)) / 2
        half = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1])) * 1.9 / 2
    else:                                                 # fall back to the FaceBuilder render's own silhouette
        bb = b.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox() or (0, 0, photo.width, photo.height)
        cx, cy, half = (bb[0] + bb[2]) / 2, bb[1] + (bb[3] - bb[1]) * 0.30, (bb[3] - bb[1]) * 0.30
    pw, ph = 520, 650
    box = (int(cx - half * pw / ph), int(cy - half), int(cx + half * pw / ph), int(cy + half))
    sil = photo.copy()
    sil.paste((255, 150, 40), mask=edge(a.getchannel("A")))
    sil.paste((40, 220, 255), mask=edge(b.getchannel("A")))
    panels = [im.crop(box).resize((pw, ph), Image.LANCZOS) for im in (photo, over_grey(a), over_grey(b), sil)]
    sheet = Image.new("RGB", (pw * 4 + 12, ph + 30), (24, 24, 24))
    for i, (im, lab) in enumerate(zip(panels, ("PHOTO", "v05 (MPFB2 fit), bare", "FaceBuilder head", "SILHOUETTES v05 / FaceBuilder"))):
        sheet.paste(im, (i * (pw + 4), 30))
        ImageDraw.Draw(sheet).text((8 + i * (pw + 4), 10), lab, fill=(235, 235, 235))
    ImageDraw.Draw(sheet).text((pw * 4 - 190, 10), photo_file[:-4], fill=(255, 220, 90))
    path = os.path.join(OUT, f"compare_fb_{pid}.jpg")
    sheet.save(path, quality=92)
    made.append(path)
print("wrote", len(made), "comparison sheets to", OUT)
