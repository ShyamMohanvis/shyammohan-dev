"""Close-up sheets (face, eyes, forehead and hair) from the front photo camera: photo | FaceBuilder render | 50% blend.

The crops are taken from a 2x render (3072x4096) of the same camera, boxes derived from the solved front pins
(pins 0-7 eyes, 8-11 brows, 0-25 whole face); nothing is retouched. usage: python -P make_fb_closeups.py RENDER_2X OUT_DIR
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUTPUT = Path(r"D:\shyammohan-dev\assets\character\facebuilder\output")
PHOTO = Path(r"D:\shyammohan-dev\assets\character\facebuilder\photos\T1_01_front_153113.jpg")
render_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)

state = np.load(OUTPUT / "state.npz")
meta = json.load(open(OUTPUT / "state.npz.json", encoding="utf-8"))
h = meta["views"][0]["h"]
pins = state["pins0"].copy()
pins[:, 1] = h - pins[:, 1]                       # image rows from the top

photo = Image.open(PHOTO).convert("RGB")
render = Image.open(render_path).convert("RGBA")
scale = render.width / photo.width
photo2 = photo.resize(render.size, Image.LANCZOS)
GREY = (205, 205, 208)
flat = Image.new("RGB", render.size, GREY)
flat.paste(render.convert("RGB"), mask=render.getchannel("A"))
blend = Image.composite(Image.blend(photo2, render.convert("RGB"), 0.5), photo2, render.getchannel("A"))


def box(points, pad_x, pad_top, pad_bottom):
    x0, y0 = points.min(0)
    x1, y1 = points.max(0)
    return (x0 - pad_x, y0 - pad_top, x1 + pad_x, y1 + pad_bottom)


eyes, brows, face = pins[0:8], pins[8:12], pins[0:26]
bx = {
    "face": box(face[:24], 120, 330, 120),
    "eyes": box(eyes, 140, 90, 90),
    "forehead_hair": (brows[:, 0].min() - 260, brows[:, 1].min() - 560, brows[:, 0].max() + 260, brows[:, 1].min() + 60),
}
for name, (x0, y0, x1, y1) in bx.items():
    crop = tuple(int(round(v * scale)) for v in (max(0, x0), max(0, y0), min(photo.width, x1), min(photo.height, y1)))
    tiles = [im.crop(crop) for im in (photo2, flat, blend)]
    th = 900
    tiles = [t.resize((int(t.width * th / t.height), th), Image.LANCZOS) for t in tiles]
    sheet = Image.new("RGB", (sum(t.width for t in tiles) + 8, th + 28), (20, 20, 20))
    x = 0
    for label, t in zip(("PHOTO", "FACEBUILDER RENDER", "50% BLEND"), tiles):
        sheet.paste(t, (x, 28))
        ImageDraw.Draw(sheet).text((x + 8, 8), "%s   %s close-up" % (label, name), fill=(235, 235, 235))
        x += t.width + 4
    path = out_dir / ("closeup_%s.jpg" % name)
    sheet.save(path, quality=92)
    flat.crop(crop).save(out_dir / ("render_%s_2x.png" % name))
    print(path, crop)
