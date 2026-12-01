"""Retint the Meshy blazer from charcoal toward the slate grey of the photographs (#4e5a62) in a COPY of the base colour map (the original stays untouched).

The jacket texels are found through the geometry (triangles in the jacket height band whose colour is a dark, low-saturation grey and not hair, trousers, shoes, shirt, skin),
splatted into UV space, dilated and softened. Inside the mask the colour is remapped in linear light so the median texel becomes the target colour and the fabric's own
luminance variation (weave, folds, shadows) is kept. Run with system python: python -P meshy_retint.py <dump.npz> <image_0.jpg> <out.jpg> [target_hex] [strength]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

dump, src, out = sys.argv[1:4]
target_hex = sys.argv[4] if len(sys.argv) > 4 else "4e5a62"
strength = float(sys.argv[5]) if len(sys.argv) > 5 else 0.9
Z = np.load(dump)
V, T, UV, col = Z["V"], Z["T"], Z["UV"], Z["col"].astype(np.float32)
img = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
H, W = img.shape[:2]
lum = col @ np.array([0.2126, 0.7152, 0.0722])
sat = col.max(1) - col.min(1)
x, y, z = V[:, 0], V[:, 1], V[:, 2]
cand = (z > -0.32) & (z < 0.64) & (lum > 0.09) & (lum < 0.32) & (sat < 0.12) & (np.abs(x) < 0.34)
tri_ok = cand[T].sum(1) >= 2
tri_z = z[T].mean(1)
tri_ok &= (tri_z > -0.32) & (tri_z < 0.64)
# whole UV islands that are mostly jacket are tinted completely (this catches the dark baked blemishes inside them)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
nv = len(V)
rows = np.concatenate([T[:, 0], T[:, 1], T[:, 2]])
cols = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
ncomp, labels = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
tri_comp = labels[T[:, 0]]
cnt = np.maximum(np.bincount(tri_comp, minlength=ncomp), 1)
frac = np.bincount(tri_comp, weights=tri_ok.astype(float), minlength=ncomp) / cnt
comp_z = np.bincount(tri_comp, weights=tri_z, minlength=ncomp) / cnt
fill_comp = (frac > 0.45) & (comp_z > -0.32) & (comp_z < 0.64)
before = int(tri_ok.sum())
tri_ok |= fill_comp[tri_comp] & (tri_z > -0.32) & (tri_z < 0.64)
print("UV islands: %d, tinted islands: %d, triangles %d -> %d" % (ncomp, int(fill_comp.sum()), before, int(tri_ok.sum())))
print("jacket candidate triangles: %d of %d" % (tri_ok.sum(), len(T)))
# splat the triangle corners, edge midpoints and centroid into UV space
tu = UV[T[tri_ok]]                                       # (n, 3, 2)
pts = [tu[:, 0], tu[:, 1], tu[:, 2], (tu[:, 0] + tu[:, 1]) / 2, (tu[:, 1] + tu[:, 2]) / 2, (tu[:, 0] + tu[:, 2]) / 2, tu.mean(1)]
P = np.concatenate(pts, 0)
ix = np.clip((P[:, 0] * W).astype(int), 0, W - 1)
iy = np.clip(((1 - P[:, 1]) * H).astype(int), 0, H - 1)          # glTF UV origin is the top-left corner of the image: v is flipped relative to Blender
mask = np.zeros((H, W), bool)
mask[iy, ix] = True
mask = ndimage.binary_closing(ndimage.binary_dilation(mask, iterations=3), iterations=4)
holes = ndimage.binary_fill_holes(mask) & ~mask                  # dark baked patches inside a jacket island: fill the small holes so they follow the tint
lab, n = ndimage.label(holes)
if n:
    area = ndimage.sum(holes, lab, range(1, n + 1))
    small = np.isin(lab, 1 + np.flatnonzero(area < 8000))
    mask |= small
    print("filled %d small holes" % int((area < 8000).sum()))
# the texel colour must itself be a jacket colour (drops pockets' black lining, buttons, hair strands that share an island)
lum_img = img @ np.array([0.2126, 0.7152, 0.0722])
mask &= (lum_img < 0.34) & ((img.max(2) - img.min(2)) < 0.14)          # no lower bound: baked-in dark patches inside the jacket must follow the tint
soft = ndimage.gaussian_filter(mask.astype(np.float32), 1.2)
print("masked texels: %.1f%% of the atlas" % (100 * mask.mean()))


def to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


tgt = np.array([int(target_hex[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
lin = to_lin(img)
llum = lin @ np.array([0.2126, 0.7152, 0.0722])
med = np.median(llum[mask])
ratio = np.maximum((llum / med) ** 0.6, 0.66)                    # compress the contrast: baked dark blemishes in the AI texture show up much more against a lighter slate
new = to_lin(tgt)[None, None, :] * ratio[..., None]
new = np.clip(new, 0, 1)
w = (soft * strength)[..., None]
res = to_srgb(lin * (1 - w) + new * w)
Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out, quality=95)
prev = Image.fromarray(np.hstack([img, np.repeat(soft[..., None], 3, 2), np.clip(res, 0, 1)]).__mul__(255).astype(np.uint8)).resize((1800, 600))
prev.save(out.replace(".jpg", "_preview.jpg"), quality=85)
print("saved", out, "median jacket texel before sRGB %s after %s" % ((to_srgb(lin[mask].mean(0)) * 255).round(0), (np.clip(res[mask].mean(0), 0, 1) * 255).round(0)))
