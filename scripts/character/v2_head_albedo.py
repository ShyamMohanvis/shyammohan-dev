"""v2 stage 3b (numpy/scipy/PIL, no Blender): transfer the FaceBuilder photo texture onto the new head's UV layout.

For every texel of the new head: 3D position -> nearest point on the FaceBuilder surface (dense 6x6 sample of every quad, cKDTree) -> FaceBuilder UV -> bilinear
sample of facebuilder_shyam_albedo_4096_v02.png. The photo colour is kept where the surfaces agree (distance + normal gates), the texel is in front of the ears,
and it is above the collar line; elsewhere it fades to the skin tone measured from the photo itself (below the jaw) or a hair tone (back of the scalp).
Run: python -P v2_head_albedo.py <arrays.npz> <fb_albedo.png> <out_albedo.png> <out_debug_dir>
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

NPZ, FB_PNG, OUT_PNG, DBG = sys.argv[1:5]
RES = 2048
Z = np.load(NPZ)
V, vn, loop_vert, loop_uv, tri_loops, tri_poly, is_head = (Z[k] for k in ("V", "vn", "loop_vert", "loop_uv", "tri_loops", "tri_poly", "is_head"))
chin_z = float(Z["chin_z"])


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---- rasterise the head triangles into texel samples
tri_sel = tri_loops[is_head[tri_poly]]
tex_i, tex_P, tex_N = [], [], []
for tl in tri_sel:
    uv = loop_uv[tl] * RES                                  # texel space, v up
    p = V[loop_vert[tl]]
    n = vn[loop_vert[tl]]
    x0, x1 = int(np.floor(uv[:, 0].min() - 0.5)), int(np.ceil(uv[:, 0].max() + 0.5))
    y0, y1 = int(np.floor(uv[:, 1].min() - 0.5)), int(np.ceil(uv[:, 1].max() + 0.5))
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    c = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
    a, b, cc = uv
    d = (b[1] - cc[1]) * (a[0] - cc[0]) + (cc[0] - b[0]) * (a[1] - cc[1])
    if abs(d) < 1e-12:
        continue
    w0 = ((b[1] - cc[1]) * (c[:, 0] - cc[0]) + (cc[0] - b[0]) * (c[:, 1] - cc[1])) / d
    w1 = ((cc[1] - a[1]) * (c[:, 0] - cc[0]) + (a[0] - cc[0]) * (c[:, 1] - cc[1])) / d
    w2 = 1 - w0 - w1
    inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02) & (xs.ravel() >= 0) & (xs.ravel() < RES) & (ys.ravel() >= 0) & (ys.ravel() < RES)
    if not inside.any():
        continue
    w = np.stack([w0[inside], w1[inside], w2[inside]], 1)
    tex_i.append(ys.ravel()[inside] * RES + xs.ravel()[inside])
    tex_P.append(w @ p)
    tex_N.append(w @ n)
tex_i = np.concatenate(tex_i)
tex_P = np.concatenate(tex_P)
tex_N = np.concatenate(tex_N)
uniq, first = np.unique(tex_i, return_index=True)
tex_i, tex_P, tex_N = uniq, tex_P[first], tex_N[first]
tex_N /= np.linalg.norm(tex_N, axis=1, keepdims=True) + 1e-12
print("rasterised %d texels (%.1f%% of the tile)" % (len(tex_i), 100 * len(tex_i) / RES ** 2))

# ---- dense sample of the FaceBuilder surface (quads only; the 2 stray triangles are ignored)
FV, fl_v, fl_uv, ps, pl = Z["FV"], Z["fb_loop_vert"], Z["fb_loop_uv"], Z["fb_poly_start"], Z["fb_poly_len"]
quad = ps[pl == 4]
S = 6
g = (np.arange(S) + 0.5) / S
ss, tt = np.meshgrid(g, g)
ss, tt = ss.ravel(), tt.ravel()
bl = np.stack([(1 - ss) * (1 - tt), ss * (1 - tt), ss * tt, (1 - ss) * tt], 1)    # bilinear weights over the 4 corners
qv = fl_v[quad[:, None] + np.arange(4)]                    # (nq, 4) vertex ids
quv = fl_uv[quad[:, None] + np.arange(4)]                  # (nq, 4, 2)
sample_P = np.einsum("sk,qkd->qsd", bl, FV[qv]).reshape(-1, 3)
sample_UV = np.einsum("sk,qkd->qsd", bl, quv).reshape(-1, 2)
e1 = FV[qv[:, 1]] - FV[qv[:, 0]]
e2 = FV[qv[:, 3]] - FV[qv[:, 0]]
qn = np.cross(e1, e2)
qn /= np.linalg.norm(qn, axis=1, keepdims=True) + 1e-12
sample_N = np.repeat(qn, S * S, axis=0)
tree = cKDTree(sample_P)
dist, idx = tree.query(tex_P, workers=-1)
fbuv = sample_UV[idx]
nd = (tex_N * sample_N[idx]).sum(1)
print("distance to the FaceBuilder surface (texels): median %.2f mm, p90 %.2f mm; normal agreement median %.2f" % (np.median(dist) * 1000, np.percentile(dist, 90) * 1000, np.median(nd)))

# ---- sample the photo texture bilinearly
fb = np.asarray(Image.open(FB_PNG).convert("RGBA")).astype(np.float32) / 255
H, W = fb.shape[:2]
px = fbuv[:, 0] * W - 0.5
py = (1 - fbuv[:, 1]) * H - 0.5
col = np.stack([ndimage.map_coordinates(fb[..., c], [py, px], order=1, mode="nearest") for c in range(4)], 1)
rgb, cov = col[:, :3], col[:, 3]
lum = rgb @ np.array([0.2126, 0.7152, 0.0722])

# ---- measure the skin tone and the hair tone from the photo itself (face-front texels)
face_ref = (tex_P[:, 1] < tex_P[:, 1].min() + 0.07) & (np.abs(tex_P[:, 0]) > 0.03) & (np.abs(tex_P[:, 0]) < 0.065) & (tex_P[:, 2] > chin_z + 0.03) & (tex_P[:, 2] < chin_z + 0.075) & (cov > 0.99) & (dist < 0.004)
skin_like = (rgb[:, 0] > rgb[:, 2] + 0.06) & (lum > 0.28)
ref = face_ref & skin_like
base_skin = np.median(rgb[ref], axis=0)
lower = (tex_P[:, 1] < tex_P[:, 1].min() + 0.07) & (np.abs(tex_P[:, 0]) < 0.07) & (tex_P[:, 2] > chin_z - 0.03) & (tex_P[:, 2] < chin_z + 0.06) & (cov > 0.99) & (dist < 0.004) & skin_like
neck_skin = np.median(rgb[lower], axis=0) if lower.sum() > 500 else base_skin
print("skin reference texels %d, cheek median sRGB %s; lower-face/jaw median %s (%d texels)" % (ref.sum(), np.round(base_skin * 255).astype(int), np.round(neck_skin * 255).astype(int), lower.sum()))
base_skin = 0.5 * base_skin + 0.5 * neck_skin      # one tone for the neck and body that sits between the cheek and the jaw/stubble tone
hair_like = (tex_P[:, 2] > chin_z + 0.17) & (cov > 0.99) & (lum < 0.2)
hair_tone = np.median(rgb[hair_like], axis=0) if hair_like.sum() > 100 else np.array([0.12, 0.10, 0.09])
print("hair reference texels %d, median sRGB %s" % (hair_like.sum(), np.round(hair_tone * 255).astype(int)))

# ---- weights
band = V[(V[:, 2] > chin_z + 0.08) & (V[:, 2] < chin_z + 0.12)]
ear_y = float(np.median(band[np.argsort(-np.abs(band[:, 0]))[: max(20, len(band) // 50)], 1]))        # depth of the ears: median y of the widest 2% of the head
print("ear plane y %.3f" % ear_y)
z, y = tex_P[:, 2], tex_P[:, 1]
w_dist = 1 - smooth((dist - 0.004) / 0.008)
w_norm = smooth((nd - 0.25) / 0.35)
w_cov = smooth((cov - 0.5) / 0.5)
w_low = smooth((z - (chin_z - 0.045)) / 0.045)
w_ear = 1 - smooth((y - (ear_y - 0.032)) / 0.02)       # photo stops just in front of the ears (the earbud in the photos is baked into the ear texels)
w_down = smooth((tex_N[:, 2] + 0.55) / 0.35)                  # surfaces that face down (under the chin) are never photographed well
chroma = rgb[:, 0] - rgb[:, 2]
w_skin = smooth((chroma - 0.03) / 0.05) * smooth((lum - 0.15) / 0.10)
w_skin_needed = 1 - smooth((z - (chin_z + 0.085)) / 0.02)       # below the brows only skin-coloured photo pixels are trusted (no sweater, no shadow)
w_photo = w_dist * w_norm * w_cov * w_low * w_ear * w_down * (1 - w_skin_needed * (1 - w_skin))
w_hair = np.maximum(smooth((z - (chin_z + 0.14)) / 0.04), smooth((y - (ear_y + 0.015)) / 0.03) * smooth((z - (chin_z + 0.06)) / 0.04))
alt = base_skin * (1 - w_hair[:, None]) + hair_tone * w_hair[:, None]
out_rgb = np.clip(rgb * np.array([1.03, 1.0, 0.97]), 0, 1) * w_photo[:, None] + alt * (1 - w_photo[:, None])
print("photo weight: mean %.2f, share above 0.5: %.1f%%" % (w_photo.mean(), 100 * (w_photo > 0.5).mean()))

# ---- write the tile with padding
img = np.tile(base_skin.astype(np.float32), (RES * RES, 1))
filled = np.zeros(RES * RES, bool)
img[tex_i] = out_rgb
filled[tex_i] = True
img = img.reshape(RES, RES, 3)
filled = filled.reshape(RES, RES)
dt, (iy, ix) = ndimage.distance_transform_edt(~filled, return_indices=True)
pad = (dt > 0) & (dt <= 12)
img[pad] = img[iy[pad], ix[pad]]
Image.fromarray((np.flipud(np.clip(img, 0, 1)) * 255 + 0.5).astype(np.uint8)).save(OUT_PNG)
print("saved", OUT_PNG, "base skin sRGB", ",".join(str(int(round(v * 255))) for v in base_skin))

import os
os.makedirs(DBG, exist_ok=True)
wm = np.zeros(RES * RES, np.float32)
wm[tex_i] = w_photo
Image.fromarray((np.flipud(wm.reshape(RES, RES)) * 255).astype(np.uint8)).resize((1024, 1024)).save(os.path.join(DBG, "head_albedo_photo_weight.png"))
dm = np.zeros(RES * RES, np.float32)
dm[tex_i] = np.clip(dist / 0.012, 0, 1)
Image.fromarray((np.flipud(dm.reshape(RES, RES)) * 255).astype(np.uint8)).resize((1024, 1024)).save(os.path.join(DBG, "head_albedo_fb_distance.png"))
