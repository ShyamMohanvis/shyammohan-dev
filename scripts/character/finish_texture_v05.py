"""Albedo with detail from the best-aligned photo: low frequencies from the weighted blend of all views, high frequencies
(per-view detail = view - its own low-pass) blended with a steep weight so each texel takes its detail mostly from ONE photo.
This avoids the averaging blur of plain multi-view blending.

usage: finish_texture_v05.py TAG OUT.png      env FIT_WORK;  needs bake_<TAG>.npz and bake_views_<TAG>.npz
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

W, tag, out = os.environ["FIT_WORK"], sys.argv[1], sys.argv[2]
d = np.load(os.path.join(W, f"bake_{tag}.npz"))
vd = np.load(os.path.join(W, f"bake_views_{tag}.npz"), allow_pickle=True)
T, tex = int(d["T"]), d["tex"]
SIG, DETAIL_GAIN = 5.0, 0.95


def nblur(img, m, s):
    """Normalised (mask-aware) Gaussian blur so unseen texels do not darken the result."""
    num = np.stack([ndi.gaussian_filter(img[..., c] * m, s) for c in range(3)], -1)
    return num / np.maximum(ndi.gaussian_filter(m, s), 1e-4)[..., None]


acc, ws, isl = np.zeros((T * T, 3), np.float32), np.zeros(T * T, np.float32), np.zeros(T * T, bool)
acc[tex], ws[tex], isl[tex] = d["acc"], d["wsum"], True
seen = (ws > 0.02).reshape(T, T)
base = (acc / np.maximum(ws, 1e-9)[:, None]).reshape(T, T, 3)
base[~seen] = 0
low_base = nblur(base, seen.astype(np.float32), SIG)
del acc

detail_acc, wacc = np.zeros((T, T, 3), np.float32), np.zeros((T, T), np.float32)
names, off = [str(n) for n in vd["names"]], vd["offsets"]
for vi, nm in enumerate(names):
    a, b = int(off[vi]), int(off[vi + 1])
    ti = tex[vd["idx"][a:b]]
    col, wg = vd["col"][a:b].astype(np.float32), vd["w"][a:b].astype(np.float32)
    img = np.zeros((T * T, 3), np.float32)
    m = np.zeros(T * T, np.float32)
    img[ti], m[ti] = col, (wg > 0.02)
    img, m = img.reshape(T, T, 3), m.reshape(T, T)
    detail = (img - nblur(img, m, SIG)) * m[..., None]
    wt = np.zeros(T * T, np.float32)
    wt[ti] = wg
    w4 = (wt.reshape(T, T) ** 3) * m
    detail_acc += detail * w4[..., None]
    wacc += w4
    print("view", nm, "texels", b - a)
    del img, m, detail, wt, w4
detail = detail_acc / np.maximum(wacc, 1e-6)[..., None]
final_seen = np.clip(low_base + DETAIL_GAIN * detail, 0, 1)
final_seen[~seen] = 0

idx = ndi.distance_transform_edt(~seen, return_distances=False, return_indices=True)
near = final_seen[idx[0], idx[1]]
smooth = np.stack([ndi.gaussian_filter(near[..., c], 7) for c in range(3)], -1)
alpha = np.where(seen[..., None], np.maximum(ndi.gaussian_filter(seen.astype(np.float32), 2.0)[..., None], 0) ** 0.5, 0)
final = alpha * final_seen + (1 - alpha) * smooth
img_out = Image.fromarray((np.clip(final, 0, 1) * 255 + 0.5).astype(np.uint8)).filter(ImageFilter.UnsharpMask(radius=2, percent=40, threshold=3))
img_out.save(out)
cov = np.zeros((T, T), np.uint8)
cov[isl.reshape(T, T)] = 90
cov[seen] = 255
Image.fromarray(cov).save(out.replace(".png", "_coverage.png"))
print(f"texture {T}x{T}: seen {seen.sum() / max(isl.sum(), 1) * 100:.1f}% of head texels -> {out}")
