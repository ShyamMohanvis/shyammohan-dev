"""Headless Blender: project the ORIGINAL photographs onto the fitted head's UV layout (multi-view bake).

For every head texel: 3D position/normal -> project into each photo with that photo's estimated camera -> keep it if the
texel faces the camera, is inside the frame and is not occluded (BVH ray test) -> blend by facing angle, after matching each
photo's colour to the frontal reference. Hair-dark pixels above the brow line are dropped (hair is modelled separately).

env: FIT_WORK, TAG (fit tag), TEX_RES (default 2048). Output: bake_<TAG>.npz (colour sum, weight sum, texel maps) and bake_<TAG>.json.
"""
import json
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

WORK, TAG = os.environ["FIT_WORK"], os.environ.get("TAG", "v04")
T = int(os.environ.get("TEX_RES", 2048))
B = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
EXCLUDE = {"20260105_152914", "20260105_153042", "20260105_153132", "20260105_153010", "20260105_153031",
           "20260105_152922", "20260105_152856", "20260105_152905", "20260105_152958"}     # earbud in the visible ear
FRONT = ("20260105_153113", "20260105_153107")
M = np.load(os.path.join(WORK, "model_v0.npz"), allow_pickle=True)
F = np.load(os.path.join(WORK, f"fit_{TAG}.npz"), allow_pickle=True)
V = F["V"].astype(np.float64)
cen = np.array(json.load(open(os.path.join(WORK, f"fit_{TAG}_cen.json")))["cen"])
f_px = float(F["f_px"])


def rodrigues(r):
    th = float(np.linalg.norm(r))
    if th < 1e-12:
        return np.eye(3)
    k = np.asarray(r, float) / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)


# ---- mesh: polygons -> triangles with UVs (body surface only)
visible = set(int(i) for i in M["visible"])
polys, loops, off = [], [], 0
for ln in M["poly_len"]:
    polys.append(M["poly_flat"][off:off + ln])
    loops.append(np.arange(off, off + ln))
    off += ln
loop_uv, loop_vert = M["loop_uv"].astype(np.float64), M["loop_vert"]
tris, tri_uv, all_tris = [], [], []
for p, lp in zip(polys, loops):
    if not all(int(v) in visible for v in p):
        continue
    for k in range(1, len(p) - 1):
        ids = [0, k, k + 1]
        all_tris.append(tuple(int(p[i]) for i in ids))
        tris.append([int(p[i]) for i in ids])
        tri_uv.append(loop_uv[lp[ids]])
tris, tri_uv = np.array(tris), np.array(tri_uv)
# vertex normals of the fitted mesh
fn = np.cross(V[tris[:, 1]] - V[tris[:, 0]], V[tris[:, 2]] - V[tris[:, 0]])
vn = np.zeros_like(V)
for c in range(3):
    np.add.at(vn, tris[:, c], fn)
vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
zcut = cen[2] - 0.14
head_tri = np.array([bool((V[t][:, 2] > zcut).all()) for t in tris])
bvh = BVHTree.FromPolygons([Vector(v) for v in V], all_tris, all_triangles=True)

# ---- rasterise head triangles into texture space
tid = np.full(T * T, -1, np.int32)
bary = np.zeros((T * T, 3), np.float32)
for ti in np.flatnonzero(head_tri):
    uv = tri_uv[ti] * T
    px = np.stack([uv[:, 0], T - uv[:, 1]], 1)               # image row 0 = top (v = 1)
    x0, x1 = int(np.floor(px[:, 0].min())), int(np.ceil(px[:, 0].max()))
    y0, y1 = int(np.floor(px[:, 1].min())), int(np.ceil(px[:, 1].max()))
    if x1 < 0 or y1 < 0 or x0 >= T or y0 >= T:
        continue
    xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, T - 1) + 1), np.arange(max(y0, 0), min(y1, T - 1) + 1))
    cx, cy = xs.ravel() + 0.5, ys.ravel() + 0.5
    a, b, c = px
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-9:
        continue
    l0 = ((b[1] - c[1]) * (cx - c[0]) + (c[0] - b[0]) * (cy - c[1])) / den
    l1 = ((c[1] - a[1]) * (cx - c[0]) + (a[0] - c[0]) * (cy - c[1])) / den
    l2 = 1 - l0 - l1
    m = (l0 >= -1e-3) & (l1 >= -1e-3) & (l2 >= -1e-3)
    idx = (cy[m].astype(int) * T + cx[m].astype(int))
    tid[idx] = ti
    bary[idx] = np.stack([l0[m], l1[m], l2[m]], 1)
tex = np.flatnonzero(tid >= 0)
ti = tid[tex]
bw = bary[tex].astype(np.float64)
P = np.einsum("nc,ncx->nx", bw, V[tris[ti]])
N = np.einsum("nc,ncx->nx", bw, vn[tris[ti]])
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
eye_z = float(np.median(V[M["g__helper-l-eye"], 2]))
above_brow = P[:, 2] > eye_z + 0.035

# ---- per-view sampling
names = [str(n) for n in F["view_names"]]
samples = {}
for i, nm in enumerate(names):
    pid = nm[:-4]
    if pid in EXCLUDE:
        continue
    R = rodrigues(F["rv"][i])
    t = F["tv"][i]
    C = cen - B.T @ R.T @ t
    Xc = ((P - cen) @ B.T) @ R.T + t
    u = f_px * Xc[:, 0] / Xc[:, 2] + 768
    v = f_px * Xc[:, 1] / Xc[:, 2] + 1024
    to_cam = C - P
    dist = np.linalg.norm(to_cam, axis=1)
    facing = (N * to_cam).sum(1) / dist
    ok = (facing > 0.2) & (u > 20) & (u < 1516) & (v > 20) & (v < 2028)
    cand = np.flatnonzero(ok)
    vis = np.zeros(len(P), bool)
    cv = Vector(C)
    for k in cand:
        d = to_cam[k] / dist[k]
        loc, nor, idx, dd = bvh.ray_cast(Vector(P[k] + N[k] * 0.0005), Vector(d), dist[k])
        vis[k] = loc is None
    ok &= vis
    img = bpy.data.images.load(os.path.join(WORK, "unmirrored", nm))
    img.colorspace_settings.name = "Non-Color"
    h_, w_ = img.size[1], img.size[0]
    px = np.empty(w_ * h_ * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h_, w_, 4)[::-1, :, :3]
    x0, y0 = np.floor(u[ok]).astype(int), np.floor(v[ok]).astype(int)
    fx, fy = (u[ok] - x0)[:, None], (v[ok] - y0)[:, None]
    col = (px[y0, x0] * (1 - fx) * (1 - fy) + px[y0, x0 + 1] * fx * (1 - fy)
           + px[y0 + 1, x0] * (1 - fx) * fy + px[y0 + 1, x0 + 1] * fx * fy)
    luma = col @ np.array([0.2126, 0.7152, 0.0722])
    keep = ~(above_brow[ok] & (luma < 0.20))                      # dark hair over the forehead / scalp
    edge = np.minimum.reduce([u[ok] - 20, 1516 - u[ok], v[ok] - 20, 2028 - v[ok]])
    wgt = (facing[ok] ** 3) * np.clip(edge / 60.0, 0, 1) * (2.0 if pid in FRONT else 1.0) * keep
    samples[pid] = (np.flatnonzero(ok), col.astype(np.float32), wgt.astype(np.float32))
    bpy.data.images.remove(img)

# ---- match every view's colour to the frontal reference on the texels they share, then blend
ref_c, ref_w = np.zeros((len(P), 3)), np.zeros(len(P))
for pid in FRONT:
    if pid in samples:
        idx, col, wgt = samples[pid]
        np.add.at(ref_c, idx, col * wgt[:, None])
        np.add.at(ref_w, idx, wgt)
have_ref = ref_w > 1e-4
ref = np.where(have_ref[:, None], ref_c / np.maximum(ref_w, 1e-9)[:, None], 0)
acc, wsum, gains = np.zeros((len(P), 3)), np.zeros(len(P)), {}
SAVE_VIEWS = os.environ.get("SAVE_VIEWS", "0") == "1"
store = []
for pid, (idx, col, wgt) in samples.items():
    both = have_ref[idx] & (wgt > 0.05) & ~above_brow[idx]
    gain = np.ones(3)
    if pid not in FRONT and both.sum() > 200:
        gain = np.clip(np.median(ref[idx[both]] / np.maximum(col[both], 1e-3), axis=0), 0.7, 1.4)
    gains[pid] = [round(float(g), 3) for g in gain]
    np.add.at(acc, idx, np.clip(col * gain, 0, 1) * wgt[:, None])
    np.add.at(wsum, idx, wgt)
    store.append((pid, idx, np.clip(col * gain, 0, 1).astype(np.float16), wgt.astype(np.float16)))
np.savez_compressed(os.path.join(WORK, f"bake_{TAG}.npz"), tex=tex.astype(np.int32), acc=acc.astype(np.float32),
                    wsum=wsum.astype(np.float32), T=T)
if SAVE_VIEWS:
    offs = np.cumsum([0] + [len(x[1]) for x in store])
    np.savez_compressed(os.path.join(WORK, f"bake_views_{TAG}.npz"), names=np.array([x[0] for x in store]), offsets=offs,
                        idx=np.concatenate([x[1] for x in store]).astype(np.int32), col=np.concatenate([x[2] for x in store]),
                        w=np.concatenate([x[3] for x in store]))
cov = float((wsum > 0.02).mean())
json.dump(dict(texels=int(len(P)), coverage=round(cov, 3), views=list(samples), gains=gains), open(os.path.join(WORK, f"bake_{TAG}.json"), "w"), indent=1)
print("RESULT_JSON " + json.dumps(dict(texels=int(len(P)), coverage=round(cov, 3), views=len(samples), gains=gains)))
