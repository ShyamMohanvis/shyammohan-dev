"""Stage the selected original photographs for FaceBuilder with FAITHFUL metadata. Originals are only read.

Operations on the pixels (the only ones): rotate to upright according to the EXIF Orientation tag, then flip horizontally (every original is a
mirror-view selfie, see CAMERA_AUDIT), re-encode as JPEG (quality 97, 4:4:4).  No crop, no resize.
EXIF: copied from the original; ONLY Orientation (6 -> 1, because the pixels are now upright) and ExifImageWidth/Length (to match the
upright pixels) are changed.  Focal length, 35mm-equivalent focal length and DigitalZoomRatio are left exactly as the camera wrote them.
Pillow does not carry the embedded EXIF thumbnail; that is the one other difference.

usage: prepare_facebuilder_photos.py OUT_DIR       env FIT_WORK
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageOps

OUT = sys.argv[1]
W = os.environ["FIT_WORK"]
ORIG = "D:/shyammohan-dev/assets/character/references/original_photos/"
PHOTOS = [  # (tier, order, role, photo id)
    ("T1", "01", "front", "20260105_153113"),
    ("T1", "02", "left34", "20260105_153200"),
    ("T1", "03", "left_profile", "20260105_152914"),
    ("T1", "04", "right_side", "20260105_152830"),
    ("T1", "05", "right_profile", "20260105_153119"),
    ("T2", "06", "left34_b", "20260105_153208"),
    ("T2", "07", "front_b_check_exif", "20260105_153107"),
]
HINTS = {  # MediaPipe landmark index -> (label, colour); starting hints only
    133: ("eye in R", (255, 80, 80)), 362: ("eye in L", (255, 80, 80)), 33: ("eye out R", (255, 160, 60)), 263: ("eye out L", (255, 160, 60)),
    55: ("brow in R", (240, 220, 60)), 285: ("brow in L", (240, 220, 60)), 46: ("brow out R", (200, 220, 60)), 276: ("brow out L", (200, 220, 60)),
    168: ("bridge", (80, 220, 120)), 1: ("nose tip", (60, 255, 140)), 2: ("subnasale", (60, 220, 200)),
    98: ("alar R", (60, 200, 255)), 327: ("alar L", (60, 200, 255)),
    61: ("mouth R", (120, 140, 255)), 291: ("mouth L", (120, 140, 255)), 0: ("lip top", (200, 120, 255)), 17: ("lip bottom", (255, 120, 220)),
    152: ("chin", (255, 255, 255)),
}
NO_HINTS = {"20260105_153119", "20260105_152839"}
det = json.load(open(os.path.join(W, "photo_landmarks.json")))
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "guides"), exist_ok=True)
rows = []
for tier, order, role, pid in PHOTOS:
    src = Image.open(ORIG + pid + ".jpg")
    exif = src.getexif()
    upright = ImageOps.mirror(ImageOps.exif_transpose(src).convert("RGB"))
    w, h = upright.size
    exif[0x0112] = 1
    ifd = exif.get_ifd(0x8769)
    ifd[0xA002], ifd[0xA003] = w, h                      # nothing else is touched
    name = f"{tier}_{order}_{role}_{pid[-6:]}.jpg"
    upright.save(os.path.join(OUT, name), quality=97, exif=exif, subsampling=0)
    yaw = det.get(pid + ".jpg", {}).get("yaw")
    rows.append(dict(file=name, tier=tier, role=role, photo=pid, size=[w, h], yaw_deg=None if yaw is None else round(abs(yaw), 1),
                     hints=pid not in NO_HINTS and det.get(pid + ".jpg", {}).get("landmarks") is not None))
    g = upright.copy()
    dr = ImageDraw.Draw(g)
    if rows[-1]["hints"]:
        lm = np.array(det[pid + ".jpg"]["landmarks"])[:, :2]
        for k, (lab, col) in HINTS.items():
            x, y = lm[k]
            dr.ellipse((x - 7, y - 7, x + 7, y + 7), outline=col, width=3)
            dr.text((x + 10, y - 8), lab, fill=col)
    else:
        dr.rectangle((0, 0, w, 70), fill=(0, 0, 0))
        dr.text((20, 22), "no landmark hints for this photo: rely on FaceBuilder Auto Align and the written pin plan", fill=(255, 220, 90))
    g.resize((w // 2, h // 2), Image.LANCZOS).save(os.path.join(OUT, "guides", name.replace(".jpg", "_guide.jpg")), quality=88)
json.dump(rows, open(os.path.join(OUT, "photo_set.json"), "w"), indent=1)
print(len(rows), "photos staged in", OUT)

sys.path.insert(0, "C:/Users/SHYAMM~1/AppData/Local/Temp/claude/D--shyammohan-dev/fb3fcd55-92f3-474e-ba29-5e8d6e9ca938/scratchpad/pylib")
import exifread  # noqa: E402

bad = 0
for r in rows:
    with open(os.path.join(OUT, r["file"]), "rb") as f:
        t = exifread.process_file(f, details=True, strict=False)
    got = (str(t.get("EXIF FocalLength")), str(t.get("EXIF FocalLengthIn35mmFilm")), str(t.get("EXIF DigitalZoomRatio")), str(t.get("Image Orientation")),
           str(t.get("EXIF ExifImageWidth")), str(t.get("EXIF ExifImageLength")))
    ok = got == ("321/100", "25", "6/5", "Horizontal (normal)", str(r["size"][0]), str(r["size"][1]))
    bad += 0 if ok else 1
    print(("OK  " if ok else "BAD ") + r["file"], got)
print("EXIF check:", "as intended (focal tags untouched)" if not bad else f"{bad} problems")
