"""Turn a bake (colour sum + weight sum per texel) into an albedo PNG: normalise, fill unseen texels, feather the borders.

usage: finish_texture.py TAG OUT.png      env FIT_WORK
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

W, tag, out = os.environ["FIT_WORK"], sys.argv[1], sys.argv[2]
d = np.load(os.path.join(W, f"bake_{tag}.npz"))
T = int(d["T"])
acc, ws, isl = np.zeros((T * T, 3)), np.zeros(T * T), np.zeros(T * T, bool)
acc[d["tex"]], ws[d["tex"]], isl[d["tex"]] = d["acc"], d["wsum"], True
seen = (ws > 0.02).reshape(T, T)
col = (acc / np.maximum(ws, 1e-9)[:, None]).reshape(T, T, 3)
col[~seen] = 0
# nearest seen texel everywhere, smoothed, then feathered back under the real samples
idx = ndi.distance_transform_edt(~seen, return_distances=False, return_indices=True)
near = col[idx[0], idx[1]]
smooth = np.stack([ndi.gaussian_filter(near[..., c], 7) for c in range(3)], -1)
alpha = ndi.gaussian_filter(seen.astype(np.float32), 2.0)[..., None]
alpha = np.where(seen[..., None], np.maximum(alpha, 0.0) ** 0.5, 0)
final = alpha * col + (1 - alpha) * smooth
from PIL import ImageFilter  # noqa: E402
tex_img = Image.fromarray((np.clip(final, 0, 1) * 255 + 0.5).astype(np.uint8))
tex_img = tex_img.filter(ImageFilter.UnsharpMask(radius=3, percent=80, threshold=3))   # undo some of the multi-view blending blur
tex_img.save(out)
cov = np.zeros((T, T), np.uint8)
cov[isl.reshape(T, T)] = 90
cov[seen] = 255
Image.fromarray(cov).save(out.replace(".png", "_coverage.png"))
print(f"texture {T}x{T}: seen {seen.sum() / max(isl.sum(), 1) * 100:.1f}% of head texels -> {out}")
