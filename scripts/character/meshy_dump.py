"""Dump the imported Meshy mesh as numpy arrays (positions in Blender world coordinates, UVs, triangles, texture colour at each vertex) for analysis in plain Python.
env: IN_BLEND (meshy_import.blend), OUT_NPZ
"""
import os

import bpy
import numpy as np

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
ob = next(o for o in bpy.data.objects if o.type == "MESH")
me = ob.data
V = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", V)
V = V.reshape(-1, 3)
mw = np.array(ob.matrix_world)
V = V @ mw[:3, :3].T + mw[:3, 3]
me.calc_loop_triangles()
T = np.empty(len(me.loop_triangles) * 3, np.int32)
me.loop_triangles.foreach_get("vertices", T)
T = T.reshape(-1, 3)
UVl = np.empty(len(me.loops) * 2, np.float32)
me.uv_layers[0].data.foreach_get("uv", UVl)
UVl = UVl.reshape(-1, 2)
lv = np.empty(len(me.loops), np.int32)
me.loops.foreach_get("vertex_index", lv)
UV = np.zeros((len(V), 2), np.float32)
UV[lv] = UVl
img = next(n.image for n in ob.active_material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image.name == "Image_0")
w, h = img.size
px = np.empty(w * h * 4, np.float32)
img.pixels.foreach_get(px)
px = px.reshape(h, w, 4)
ix = np.clip((UV[:, 0] * w).astype(int), 0, w - 1)
iy = np.clip((UV[:, 1] * h).astype(int), 0, h - 1)
col = px[iy, ix, :3]
np.savez_compressed(E["OUT_NPZ"], V=V, T=T, UV=UV, col=col.astype(np.float16))
print("MD dumped", V.shape, T.shape, "image", w, h)
