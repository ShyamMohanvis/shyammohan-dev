"""Side-by-side comparison sheets: original photographs vs the studio renders of the Meshy candidate at matching head angles (system python: numpy, PIL, mediapipe via detect_landmarks.py).

The sign of the head turn is found from the landmarks (nose-tip offset from the cheek midpoint) on each photo and on each render, so the render whose face turns the same way and by
the closest angle is paired with the photo. Outputs go to OUT_DIR (git-ignored; they contain personal photographs, never commit them).
usage: python -P meshy_photo_compare.py <renders_dir> <out_dir>
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

RENDERS, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
ROOT = "D:/shyammohan-dev/assets/character"
PHOTO_LM = json.load(open(ROOT + "/blender_source/_work/photo_landmarks.json"))
PHOTOS = {  # label -> (photo path, landmark key)
    "front": (ROOT + "/facebuilder/photos/T1_01_front_153113.jpg", "20260105_153113.jpg"),
    "left_three_quarter": (ROOT + "/facebuilder/photos/T1_02_left34_153200.jpg", "20260105_153200.jpg"),
    "left_profile": (ROOT + "/facebuilder/photos/T1_03_left_profile_152914.jpg", "20260105_152914.jpg"),
    "right_side": (ROOT + "/facebuilder/photos/T1_04_right_side_152830.jpg", "20260105_152830.jpg"),
}
renders = {}
for a in (55, 62, 72):
    for sg, nm in (("p", "+"), ("m", "-")):
        f = os.path.join(RENDERS, "final_face_%s%d.png" % (sg, a))
        if os.path.exists(f):
            renders["%s%d" % (nm, a)] = f
renders["0"] = os.path.join(RENDERS, "final_face.png")
lm_json = os.path.join(OUT, "render_landmarks.json")
subprocess.run(["python", "-P", "D:/shyammohan-dev/scripts/character/detect_landmarks.py", lm_json, ROOT + "/source/face_landmarker.task", *renders.values()], check=True, capture_output=True)
RL = json.load(open(lm_json))


def turn_sign(L):
    cheeks = (L[234, 0] + L[454, 0]) / 2
    return (L[1, 0] - cheeks) / max(abs(L[454, 0] - L[234, 0]), 1)


def crop(im, L, scale=1.9, size=520):
    x0, y0, x1, y1 = L[:, 0].min(), L[:, 1].min(), L[:, 0].max(), L[:, 1].max()
    cx, cy, half = (x0 + x1) / 2, (y0 + y1) / 2 - 0.05 * (y1 - y0), scale * max(x1 - x0, y1 - y0) / 2
    box = (int(cx - half), int(cy - half), int(cx + half), int(cy + half))
    return im.crop(box).resize((size, size))


render_info = {}
for name, f in renders.items():
    e = RL.get(os.path.basename(f))
    if e and e.get("landmarks"):
        L = np.array(e["landmarks"])[:, :2]
        render_info[name] = (f, L, turn_sign(L))
print("renders with landmarks:", {k: round(v[2], 3) for k, v in render_info.items()})
rows = []
for label, (pp, key) in PHOTOS.items():
    e = PHOTO_LM.get(key)
    if not e or not e.get("landmarks"):
        continue
    L = np.array(e["landmarks"])[:, :2]
    s = turn_sign(L)
    yaw = e["yaw"]
    # candidate renders: same turn direction, closest angle
    best = None
    for name, (f, RLm, rs) in render_info.items():
        ang = abs(int(name))
        score = abs(abs(yaw) - ang) + (1000 if (abs(s) > 0.05 and np.sign(rs) != np.sign(s)) else 0)
        if abs(yaw) < 15:
            score = abs(ang)
        if best is None or score < best[0]:
            best = (score, name, f, RLm)
    photo = crop(Image.open(pp).convert("RGB"), L)
    rend = crop(Image.open(best[2]).convert("RGB"), best[3])
    pair = Image.new("RGB", (1040, 520), "white")
    pair.paste(photo, (0, 0))
    pair.paste(rend, (520, 0))
    pair.save(os.path.join(OUT, "compare_%s.jpg" % label), quality=90)
    rows.append(pair)
    print("%-20s photo yaw %6.1f turn %+.3f  <-> render %s (turn %+.3f)" % (label, yaw, s, best[1], turn_sign(best[3])))
if rows:
    S = Image.new("RGB", (1040 * 2, 520 * ((len(rows) + 1) // 2)), "white")
    for i, r in enumerate(rows):
        S.paste(r, ((i % 2) * 1040, (i // 2) * 520))
    S.save(os.path.join(OUT, "compare_sheet.jpg"), quality=88)
    print("sheet", S.size)
