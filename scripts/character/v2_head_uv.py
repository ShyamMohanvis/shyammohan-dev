"""v2 stage 3a (headless Blender): give the conformed head + upper neck a fresh single-tile UV layout and export both heads as arrays.

The Blender Studio body uses a 9-tile UDIM layout, which glTF cannot carry. The head/neck faces (centre above the collar line) are
unwrapped (smart project + pack) into one 0-1 tile, every other face collapses to a single UV point (the rest of the skin is a flat colour).
The FaceBuilder head and the new head are written to v2_head_arrays.npz so the texture transfer can run in numpy/scipy.
env: IN_BLEND, OUT_BLEND, OUT_NPZ
"""
import math
import os

import bpy
import bmesh
import numpy as np
from mathutils import Vector

E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
body, fb = bpy.data.objects["Body"], bpy.data.objects["FBHead"]
me = body.data
V = np.array([v.co[:] for v in me.vertices])

# chin height from the conformed mesh itself: lowest point of the front-centre strip of the head
head = V[V[:, 2] > 1.45]
mid = head[np.abs(head[:, 0]) < 0.012]
front = mid[mid[:, 1] < np.percentile(mid[:, 1], 35)]
chin_z = float(front[:, 2].min())
Z_SPLIT = chin_z - 0.075
print("V2H chin z %.4f  head/neck split z %.4f" % (chin_z, Z_SPLIT))

# fresh UV layer
while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
uvl = me.uv_layers.new(name="UVMap")
uvl.data.foreach_set("uv", np.full(len(me.loops) * 2, 0.001, np.float32))
me.update()

# select the head/neck faces, unwrap them
centres = np.array([V[p.vertices].mean(0) for p in me.polygons])
is_head = centres[:, 2] > Z_SPLIT
print("V2H head faces %d of %d" % (is_head.sum(), len(is_head)))

# the visible face is one frontal planar island (uniform texel density, no seams across the eyes, nose or mouth); everything else is smart-projected
from mathutils.bvhtree import BVHTree
bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
pn = np.array([p.normal[:] for p in me.polygons])
ear_y = float(np.percentile(V[(V[:, 2] > chin_z + 0.05) & (V[:, 2] < chin_z + 0.12), 1], 70))
cand = is_head & (-pn[:, 1] > 0.30) & (centres[:, 1] < ear_y) & (np.abs(centres[:, 0]) < 0.075)
is_front = np.zeros(len(cand), bool)
for i in np.flatnonzero(cand):
    c = centres[i]
    loc, nor, idx, dist = bvh.ray_cast(Vector((c[0], -1.0, c[2])), Vector((0, 1, 0)))
    is_front[i] = idx == i or (loc is not None and (Vector(c) - loc).length < 0.0006)
print("V2H frontal island faces %d (of %d candidates); ear plane y %.3f" % (is_front.sum(), cand.sum(), ear_y))
uvdata = me.uv_layers.active.data
for p in me.polygons:
    if is_front[p.index]:
        for li in p.loop_indices:
            co = V[me.loops[li].vertex_index]
            uvdata[li].uv = (co[0], co[2])
rest = is_head & ~is_front
bpy.context.view_layer.objects.active = body
body.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bm = bmesh.from_edit_mesh(me)
bm.faces.ensure_lookup_table()
bpy.context.scene.tool_settings.use_uv_select_sync = True
for f in bm.faces:
    f.select = bool(rest[f.index])
bm.select_flush(True)
bmesh.update_edit_mesh(me)
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
for f in bm.faces:
    f.select = bool(is_head[f.index])
bm.select_flush(True)
bmesh.update_edit_mesh(me)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=0.003)
bpy.ops.object.mode_set(mode="OBJECT")

# the unwrap touched only the selected faces; check
uv = np.array([l.uv[:] for l in me.uv_layers.active.data])
lv = np.array([l.vertex_index for l in me.loops])
lp = np.array([l.polygon_index if hasattr(l, "polygon_index") else 0 for l in me.loops])
poly_of_loop = np.zeros(len(me.loops), int)
for p in me.polygons:
    for li in p.loop_indices:
        poly_of_loop[li] = p.index
hl = is_head[poly_of_loop]
print("V2H head UV range u %.3f..%.3f v %.3f..%.3f; non-head loops spread %.4f" % (uv[hl, 0].min(), uv[hl, 0].max(), uv[hl, 1].min(), uv[hl, 1].max(), np.ptp(uv[~hl])))

# UV area share and texel density of the face
def poly_area_3d(p):
    pts = V[p.vertices]
    return 0.5 * np.linalg.norm(sum(np.cross(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))))
a3 = np.array([poly_area_3d(p) for p in me.polygons])
a2 = np.array([0.5 * abs(sum(uv[l][0] * uv[p.loop_indices[(k + 1) % len(p.loop_indices)]][1] - uv[l][1] * uv[p.loop_indices[(k + 1) % len(p.loop_indices)]][0] for k, l in enumerate(p.loop_indices))) for p in me.polygons])
print("V2H head surface %.4f m2, UV coverage %.1f%% of the tile -> %.3f mm per texel at 2048" % (a3[is_head].sum(), 100 * a2[is_head].sum(), 1000 * math.sqrt(a3[is_head].sum() / (a2[is_head].sum() * 2048 * 2048))))

# ---- arrays for the numpy stage
me.calc_loop_triangles()
tri_loops = np.array([t.loops[:] for t in me.loop_triangles])
tri_poly = np.array([t.polygon_index for t in me.loop_triangles])
vn = np.array([v.normal[:] for v in me.vertices])
FM = fb.matrix_world
fbme = fb.data
FV = np.array([(FM @ v.co)[:] for v in fbme.vertices])
fb_loops = np.array([l.vertex_index for l in fbme.loops])
fb_uv = np.array([l.uv[:] for l in fbme.uv_layers.active.data])
fb_poly_start = np.array([p.loop_start for p in fbme.polygons])
fb_poly_len = np.array([p.loop_total for p in fbme.polygons])
np.savez_compressed(E["OUT_NPZ"], V=V, vn=vn, loop_vert=lv, loop_uv=uv, tri_loops=tri_loops, tri_poly=tri_poly, is_head=is_head,
                    FV=FV, fb_loop_vert=fb_loops, fb_loop_uv=fb_uv, fb_poly_start=fb_poly_start, fb_poly_len=fb_poly_len, chin_z=chin_z, z_split=Z_SPLIT)
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
print("V2H saved", E["OUT_BLEND"], E["OUT_NPZ"])
