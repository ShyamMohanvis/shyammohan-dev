"""MediaPipe Face Landmarker on a list of images -> JSON of pixel landmarks (478) + head pose + blendshapes.

usage: detect_landmarks.py OUT.json MODEL.task IMG [IMG ...]     (env RETRY_CROPS=1 tries zoomed crops when the full frame fails)
Landmarks are in the pixel frame of the ORIGINAL image even when a crop was used.
"""
import json
import math
import os
import sys

import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
from PIL import Image, ImageOps

out_path, model, *images = sys.argv[1:]
opts = vision.FaceLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=model), output_face_blendshapes=True,
    output_facial_transformation_matrixes=True, num_faces=1,
    min_face_detection_confidence=0.15, min_face_presence_confidence=0.15)
lm = vision.FaceLandmarker.create_from_options(opts)


def run(rgb):
    return lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))


def crops(w, h):
    """Zoomed windows over the frame, largest first (profile faces are small and the detector misses them)."""
    for frac in (0.62, 0.45, 0.33):
        cw, ch = int(w * frac), int(h * frac)
        for oy in np.linspace(0, h - ch, 4):
            for ox in np.linspace(0, w - cw, 3):
                yield int(ox), int(oy), cw, ch


results = {}
for path in images:
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    rgb = np.asarray(img)
    h, w = rgb.shape[:2]
    res, ox, oy, sx, sy, how = run(rgb), 0, 0, 1.0, 1.0, "full"
    if not res.face_landmarks and os.environ.get("RETRY_CROPS"):
        best = None
        for x0, y0, cw, ch in crops(w, h):
            sub = np.asarray(img.crop((x0, y0, x0 + cw, y0 + ch)).resize((cw * 2, ch * 2), Image.LANCZOS))
            r = run(sub)
            if r.face_landmarks:
                pts = np.array([[p.x, p.y] for p in r.face_landmarks[0]])
                span = float(np.ptp(pts[:, 0]) * np.ptp(pts[:, 1]))
                inside = bool(pts.min() > 0.02 and pts.max() < 0.98)   # whole face inside the window
                score = span * (1.0 if inside else 0.3)
                if best is None or score > best[0]:
                    best = (score, r, x0, y0, cw * 2, ch * 2, cw, ch)
        if best:
            _, res, ox, oy, pw, ph, cw, ch = best
            sx, sy, how = cw / pw, ch / ph, "crop"
            sx, sy = sx * pw / 1.0, sy * ph / 1.0   # normalised -> original px below
            how = f"crop@{ox},{oy},{cw}x{ch}"
            scale_w, scale_h = cw, ch
    if not res.face_landmarks:
        results[os.path.basename(path)] = dict(w=w, h=h, landmarks=None)
        continue
    if how == "full":
        scale_w, scale_h = w, h
    pts = [[ox + p.x * scale_w, oy + p.y * scale_h, p.z * scale_w] for p in res.face_landmarks[0]]
    m = np.array(res.facial_transformation_matrixes[0])[:3, :3]
    m = m / np.linalg.norm(m, axis=0)
    bs = {c.category_name: round(c.score, 3) for c in res.face_blendshapes[0]}
    results[os.path.basename(path)] = dict(
        w=w, h=h, how=how, landmarks=pts,
        yaw=math.degrees(math.atan2(m[0][2], m[2][2])), pitch=math.degrees(math.asin(max(-1, min(1, -m[1][2])))),
        smile=(bs["mouthSmileLeft"] + bs["mouthSmileRight"]) / 2, jaw_open=bs["jawOpen"])
json.dump(results, open(out_path, "w"))
print({k: (v["how"] if v["landmarks"] else "NO FACE") for k, v in results.items()})
