"""Repair the FaceBuilder albedo: measured colour correction against the front photo and the grey smear under the chin.

Colour: per-channel gains (linear light) are the median photo/texture ratio over 38 skin points at matching positions
(tex_samples_v02.json: UV <-> front-photo pixel pairs from hl_tex_samples.py). Smear: a polygon in texture pixels is inpainted from its
surroundings and given the stubble grain of a clean jaw patch, so the repair does not look airbrushed.
usage: python -P fix_texture_v03.py [IN.png] [OUT.png]
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(r"D:\shyammohan-dev\assets\character")
src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "textures/facebuilder/facebuilder_shyam_albedo_4096_v02.png"
dst = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "textures/facebuilder/facebuilder_shyam_albedo_4096_v03.png"
samples = json.load(open(ROOT / "blender_source/_work/tex_samples_v02.json"))
rgba = np.asarray(Image.open(src).convert("RGBA"))
tex = rgba[..., :3].astype(np.float32) / 255
photo = np.asarray(Image.open(ROOT / "facebuilder/photos/T1_01_front_153113.jpg").convert("RGB")).astype(np.float32) / 255
to_lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
to_srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.clip(c, 0, None), 1 / 2.4) - 0.055)


def patch(img, x, y, r):
    x, y = int(round(x)), int(round(y))
    return img[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3).mean(0)


T = np.array([patch(tex, s["uv"][0] * 4096, (1 - s["uv"][1]) * 4096, 6) for s in samples])
P = np.array([patch(photo, *s["photo_px"], 5) for s in samples])
ratio = to_lin(P) / to_lin(T)
gain = np.median(ratio, axis=0)
print("per-channel linear gain (median of %d points): %s  spread (std) %s" % (len(samples), gain.round(3), ratio.std(0).round(3)))

# --- chin smear: polygon (texture pixels) -> inpaint + grain
OX, OY = 1300, 1900
poly = np.array([(735, 520), (870, 540), (945, 610), (950, 760), (930, 860), (840, 912), (700, 912), (540, 905), (455, 865), (435, 800), (490, 735), (640, 610)]) + (OX, OY)
mask = np.zeros(tex.shape[:2], np.uint8)
cv2.fillPoly(mask, [poly.astype(np.int32)], 255)
mask = cv2.dilate(mask, np.ones((15, 15), np.uint8))
# gradient fill: jaw-skin colour at the top blending into the pinker neck skin at the bottom (inpainting would drag in the black sweater below)
top_c = np.median(tex[OY + 600:OY + 760, OX + 100:OX + 350].reshape(-1, 3), axis=0)
bot_c = np.median(tex[OY + 860:OY + 940, OX + 1150:OX + 1450].reshape(-1, 3), axis=0)
yy = np.clip((np.arange(4096, dtype=np.float32) - (OY + 520)) / (912 - 520), 0, 1)
yy = yy * yy * (3 - 2 * yy)
yy = yy * 0.3                                   # mostly jaw-skin colour, only a hint of the pinker neck
fill = top_c[None, None, :] * (1 - yy[:, None, None]) + bot_c[None, None, :] * yy[:, None, None]
fill = np.broadcast_to(fill, tex.shape).astype(np.float32)
ref = tex[2380:2780, 2260:2660]                                  # clean jaw skin with stubble to the right of the smear
grain = ref - cv2.GaussianBlur(ref, (0, 0), 6)
rng = np.random.default_rng(3)
big = np.zeros_like(tex)
for ty in range(0, 4096, 400):
    for tx in range(0, 4096, 400):
        g = grain[::-1 if rng.random() < .5 else 1, ::-1 if rng.random() < .5 else 1]
        h, w = min(400, 4096 - ty), min(400, 4096 - tx)
        big[ty:ty + h, tx:tx + w] = g[:h, :w]
soft = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 11)[..., None]
tex = tex * (1 - soft) + np.clip(fill + big * 1.5, 0, 1) * soft

# --- colour correction (linear light), then back to sRGB
lin = to_lin(tex) * gain
out = np.clip(to_srgb(lin), 0, 1)
Image.fromarray((np.dstack([out, rgba[..., 3:4] / 255]) * 255 + 0.5).astype(np.uint8), "RGBA").save(dst)
dbg = (tex[OY:OY + 1100, OX:OX + 1600] * 255).astype(np.uint8)
Image.fromarray(dbg).save(dst.with_name(dst.stem + "_chin_check.jpg"), quality=90)
print("wrote", dst)
