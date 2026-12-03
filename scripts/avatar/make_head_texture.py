import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from avatar_params import *

im = Image.open(PHOTO).convert("RGB")
crop = im.crop((CROP_X0, CROP_Y0, CROP_X1, CROP_Y1))
tw, th = int((CROP_X1 - CROP_X0) * TEX_SCALE), int((CROP_Y1 - CROP_Y0) * TEX_SCALE)
crop = crop.resize((tw, th), Image.LANCZOS)
arr = np.asarray(crop).astype(np.float32)

# face ellipse in texel space
cx, cy = (720 - CROP_X0) * TEX_SCALE, (305 - CROP_Y0) * TEX_SCALE
rx, ry = 122 * TEX_SCALE, 190 * TEX_SCALE
yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
t = np.clip((1.0 - d) / 0.22, 0, 1)
mask = t * t * (3 - 2 * t)            # 1 inside, smoothly 0 at the ellipse edge

# colour-matched fill: blur the photo inside the ellipse and spread it outward (normalised convolution)
def blur(a, r):
    chans = [Image.fromarray(np.clip(a[..., i], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)) for i in range(a.shape[-1])]
    return np.stack([np.asarray(c).astype(np.float32) for c in chans], -1)

inner = (d < 0.8).astype(np.float32)
num = blur(arr * inner[..., None], 60)
den = blur(np.repeat((inner * 255.0)[..., None], 3, -1), 60) / 255.0
fill = num / np.maximum(den, 1e-3)
fallback = np.array([150, 106, 84], np.float32)
w_fill = np.clip(den[..., 0] * 6.0, 0, 1)[..., None]
fill = fill * w_fill + fallback * (1 - w_fill)
# by the edge of the projected region the fill must equal the flat colour, or a seam shows
tt = np.clip((d - 1.0) / 0.28, 0, 1)
w_out = (tt * tt * (3 - 2 * tt))[..., None]
fill = fill * (1 - w_out) + fallback * w_out

# warm the extension slightly so neck and ears do not go muddy
face = arr * mask[..., None] + fill * (1 - mask[..., None])

tex = np.empty((TEX, TEX, 3), np.float32)
tex[:] = fallback
tex[0:th, 0:tw] = face
# the strip used for faces that do not look at the camera: the average of the fill, vertical gradient
tex[:, int(0.93 * TEX):] = fallback

out = Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8))
path = SCRATCH + "/head_albedo.png"
out.save(path)
print("saved", path, out.size)
# a preview with the landmarks drawn
from PIL import ImageDraw
pv = out.copy(); dr = ImageDraw.Draw(pv)
for k in ("eye_L", "eye_R", "nose_tip"):
    px, py = LM[k]; u, v = photo_to_uv(px, py); X, Y = u * TEX, (1 - v) * TEX
    dr.ellipse([X - 5, Y - 5, X + 5, Y + 5], outline=(0, 255, 0), width=2)
pv.resize((512, 512)).save(SCRATCH + "/head_albedo_preview.png")
