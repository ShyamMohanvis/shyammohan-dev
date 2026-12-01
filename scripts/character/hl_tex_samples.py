"""Headless Blender: pair texture UV coordinates with front-photo pixels for chosen facial landmarks.

Each landmark of the front photo is ray-cast through the FaceBuilder front camera onto the head; the hit face gives the UV (barycentric)
so a texture pixel can be compared with the photo pixel that produced it. Output JSON: [{name, lm, photo_px, uv}], uv in 0..1, v up.
env: IN_BLEND, OUT_JSON
"""
import json
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
sc = bpy.context.scene
head = bpy.data.objects["FBHead"]
cam = bpy.data.objects["fbCamera"]
W, H = 1536, 2048
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
lm = np.array(json.load(open(r"D:/shyammohan-dev/assets/character/blender_source/_work/photo_landmarks.json"))["20260105_153113.jpg"]["landmarks"])[:, :2]
bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
fr = [Vector(v) for v in cam.data.view_frame(scene=sc)]
fx0, fx1, fy0, fy1, fz = min(v.x for v in fr), max(v.x for v in fr), min(v.y for v in fr), max(v.y for v in fr), fr[0].z
origin = cam.matrix_world.translation.copy()
uv_layer = head.data.uv_layers.active.data

GROUPS = {
    "cheek_R": [50, 101, 118, 117, 119, 100, 205, 36, 142, 126, 209, 49],
    "cheek_L": [280, 330, 347, 346, 348, 329, 425, 266, 371, 355, 429, 279],
    "forehead": [108, 337, 10, 109, 338, 151],
    "nose_bridge": [6, 197, 195, 5],
    "chin": [152, 175, 199, 200],
}
out = []
for g, ids in GROUPS.items():
    for i in ids:
        px, py = lm[i]
        local = Vector((fx0 + px / W * (fx1 - fx0), fy1 - py / H * (fy1 - fy0), fz))
        d = (cam.matrix_world.to_3x3() @ local).normalized()
        loc, nor, idx, dist = bvh.ray_cast(origin, d)
        if loc is None:
            continue
        poly = head.data.polygons[idx]
        verts = [head.data.vertices[v].co for v in poly.vertices]
        w = poly_3d_calc(verts, loc)
        uv = sum((uv_layer[li].uv * wi for li, wi in zip(poly.loop_indices, w)), Vector((0, 0)))
        out.append(dict(name=g, lm=i, photo_px=[float(px), float(py)], uv=[uv.x, uv.y]))
json.dump(out, open(E["OUT_JSON"], "w"), indent=1)
print("RESULT_JSON samples", len(out))
