"""Probe the UV layout of the v2 body: which UV area the head, torso, arms, legs occupy (headless Blender, read-only)."""
import os

import bpy
import numpy as np

bpy.ops.wm.open_mainfile(filepath=os.environ["V2_BLEND"])
body = bpy.data.objects["Body"]
me = body.data
V = np.array([v.co[:] for v in me.vertices])
uv = np.array([l.uv[:] for l in me.uv_layers.active.data])
lv = np.array([l.vertex_index for l in me.loops])
print("V2U uv range u %.3f..%.3f v %.3f..%.3f" % (uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].min(), uv[:, 1].max()))
tiles = {}
for u, v in uv:
    tiles[(int(np.floor(u)), int(np.floor(v)))] = tiles.get((int(np.floor(u)), int(np.floor(v))), 0) + 1
print("V2U loops per UDIM tile:", tiles)
zt = V[:, 2].max()
for name, sel in (("head z>1.52", V[:, 2] > 1.52), ("neck/shoulders 1.38-1.52", (V[:, 2] > 1.38) & (V[:, 2] <= 1.52)), ("torso 0.9-1.38 |x|<0.2", (V[:, 2] > 0.9) & (V[:, 2] <= 1.38) & (np.abs(V[:, 0]) < 0.2)), ("legs z<0.9", V[:, 2] < 0.9), ("hands |x|>0.45", np.abs(V[:, 0]) > 0.45)):
    m = sel[lv]
    u = uv[m]
    print("V2U %-28s loops %6d  u %.3f..%.3f  v %.3f..%.3f  (centre %.2f, %.2f)" % (name, m.sum(), u[:, 0].min(), u[:, 0].max(), u[:, 1].min(), u[:, 1].max(), u[:, 0].mean(), u[:, 1].mean()))
# UV area share of the head vs the whole map
def uv_area(mask):
    a = 0.0
    for p in me.polygons:
        if mask[p.vertices[0]]:
            pts = np.array([uv[l] for l in p.loop_indices])
            x, y = pts[:, 0], pts[:, 1]
            a += 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    return a
print("V2U UV area: head %.3f  total %.3f" % (uv_area(V[:, 2] > 1.52), uv_area(np.ones(len(V), bool))))
