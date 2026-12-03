"""Probe the FaceBuilder head in the preserved neutral master: UV layers, polygon sizes, bounds (headless Blender, read-only)."""
import os

import bpy
import numpy as np

with bpy.data.libraries.load(os.environ["FB_BLEND"], link=False) as (src, dst):
    dst.objects = ["FBHead"]
    dst.images = list(src.images)
fb = dst.objects[0]
me = fb.data
print("V2P FBHead verts", len(me.vertices), "polys", len(me.polygons), "uv layers", [u.name for u in me.uv_layers], "active", me.uv_layers.active.name if me.uv_layers.active else None)
print("V2P poly sizes", {n: sum(1 for p in me.polygons if len(p.vertices) == n) for n in {len(p.vertices) for p in me.polygons}})
uv = np.array([l.uv[:] for l in me.uv_layers.active.data])
print("V2P uv range u %.3f..%.3f v %.3f..%.3f" % (uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].min(), uv[:, 1].max()))
print("V2P images in the master:", [(i.name, i.size[0], i.size[1], i.filepath) for i in dst.images])
print("V2P materials:", [m.name for m in me.materials])
