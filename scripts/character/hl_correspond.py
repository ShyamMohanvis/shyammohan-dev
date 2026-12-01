"""Headless Blender: ray-cast MediaPipe landmarks detected on synthetic renders onto the MPFB2 mesh.

Each landmark becomes a barycentric point on a surface triangle, so it stays linear in the mesh vertices
(needed for fitting the face modifiers). env: FIT_WORK.  Output: landmark_map.npz
"""
import json
import os

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

WORK = os.environ["FIT_WORK"]
M = np.load(os.path.join(WORK, "model_v0.npz"), allow_pickle=True)
V0 = M["V0"].astype(np.float64)
keep = set(int(i) for i in M["visible"]) | set(int(i) for i in M["g__helper-l-eye"]) | set(int(i) for i in M["g__helper-r-eye"])
polys, off = [], 0
for ln in M["poly_len"]:
    polys.append(M["poly_flat"][off:off + ln]); off += ln
tris = []
for p in polys:
    if all(int(v) in keep for v in p):
        for k in range(1, len(p) - 1):
            tris.append((int(p[0]), int(p[k]), int(p[k + 1])))
tris = np.array(tris, dtype=np.int32)
bvh = BVHTree.FromPolygons([Vector(v) for v in V0], [tuple(t) for t in tris], all_triangles=True)

cams = json.load(open(os.path.join(WORK, "synth_cams.json")))
det = json.load(open(os.path.join(WORK, "synth_landmarks.json")))
W, H, F = cams["width"], cams["height"], cams["f_px"]
K = 478
hits = [[] for _ in range(K)]
for v in cams["views"]:
    d = det[v["file"]]
    if not d["landmarks"]:
        continue
    Mw = np.array(v["matrix_world"])
    origin = Vector(Mw[:3, 3])
    R = Mw[:3, :3]
    for k, (u, w_, _) in enumerate(d["landmarks"][:K]):
        dc = np.array([(u - W / 2) / F, -(w_ - H / 2) / F, -1.0])
        direction = Vector(R @ (dc / np.linalg.norm(dc)))
        loc, nor, idx, dist = bvh.ray_cast(origin, direction)
        if loc is None:
            continue
        facing = -direction.dot(nor)
        if facing > 0.45:
            hits[k].append((np.array(loc), np.array(nor), facing))


def bary(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
    den = d00 * d11 - d01 * d01
    y = (d11 * d20 - d01 * d21) / den
    z = (d00 * d21 - d01 * d20) / den
    return np.array([1 - y - z, y, z])


ok = np.zeros(K, bool); tri = np.zeros((K, 3), np.int32); bw = np.zeros((K, 3)); pos = np.zeros((K, 3))
nrm = np.zeros((K, 3)); spread = np.full(K, np.nan); nv = np.zeros(K, np.int32)
for k in range(K):
    if len(hits[k]) < 3:
        continue
    P = np.array([h[0] for h in hits[k]])
    med = np.median(P, axis=0)
    spread[k] = float(np.median(np.linalg.norm(P - med, axis=1)))
    loc, nor, idx, _ = bvh.find_nearest(Vector(med))
    t = tris[idx]
    ok[k], tri[k], pos[k], nrm[k], nv[k] = True, t, np.array(loc), np.array(nor), len(hits[k])
    bw[k] = bary(np.array(loc), V0[t[0]], V0[t[1]], V0[t[2]])
np.savez_compressed(os.path.join(WORK, "landmark_map.npz"), ok=ok, tri=tri, bary=bw, pos=pos, normal=nrm, spread=spread, nviews=nv)
s = spread[ok]
print("RESULT_JSON " + json.dumps(dict(landmarks_mapped=int(ok.sum()), of=K, spread_mm_median=round(float(np.median(s)) * 1000, 2),
      spread_mm_p90=round(float(np.percentile(s, 90)) * 1000, 2), views_median=int(np.median(nv[ok])), tris=len(tris))))
