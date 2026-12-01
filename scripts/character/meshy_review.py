"""Import the Meshy GLB (read-only, nothing from it is executed), print its statistics and render it in the bright three-point studio.
env: IN_GLB, OUT_DIR, TAG, SAMPLES, SIZE, ONLY (comma list of views), SAVE_BLEND (optional path of a copy with the import, for later stages)
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
E = os.environ
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=E["IN_GLB"])
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("MZ objects:", [(o.name, o.type, tuple(round(v, 3) for v in o.rotation_euler), tuple(round(v, 3) for v in o.scale)) for o in bpy.data.objects])
for o in meshes:
    me = o.data
    print("MZ mesh %s: %d vertices, %d faces, %d uv layers, %d materials, vertex groups %d" % (o.name, len(me.vertices), len(me.polygons), len(me.uv_layers), len(me.materials), len(o.vertex_groups)))
    bpy.context.view_layer.update()
    V = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices])
    print("MZ world bbox min %s max %s -> size %s" % (V.min(0).round(3), V.max(0).round(3), (V.max(0) - V.min(0)).round(3)))
    # connected components by union-find over triangle edges
    parent = np.arange(len(V))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for p in me.polygons:
        vs = p.vertices
        r0 = find(vs[0])
        for v in vs[1:]:
            r = find(v)
            if r != r0:
                parent[r] = r0
    roots = np.array([find(i) for i in range(len(V))])
    uniq, counts = np.unique(roots, return_counts=True)
    order = np.argsort(-counts)
    print("MZ connected components: %d; largest sizes %s" % (len(uniq), counts[order][:12].tolist()))
    for k in order[:8]:
        sel = V[roots == uniq[k]]
        print("MZ   component %6d verts bbox %s .. %s" % (counts[k], sel.min(0).round(3), sel.max(0).round(3)))
    zmin, zmax = V[:, 2].min(), V[:, 2].max()
    H = zmax - zmin
    xc, yc = (V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2
print("MZ height %.3f m" % H)
for m in bpy.data.materials:
    print("MZ material", m.name, [(n.type, getattr(n, "image", None) and n.image.name) for n in m.node_tree.nodes if n.type in ("TEX_IMAGE", "BSDF_PRINCIPLED")])
if E.get("SAVE_BLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=E["SAVE_BLEND"])

setup_cycles(int(E.get("SAMPLES", 48)))
S_ = int(E.get("SIZE", 640))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
pivot = bpy.data.objects.new("turntable", None)
sc.collection.objects.link(pivot)
pivot.location = (xc, yc, 0)
for o in meshes:
    o.parent = pivot
    o.matrix_parent_inverse = pivot.matrix_world.inverted()
for o in meshes:                                                      # keep the original placement; the pivot only turns the character about its own vertical axis
    pass
mid = Vector((xc, yc, zmin + H * 0.5))
head_c = Vector((xc, yc, zmax - 0.105))
D_FULL = H * 2.95
VIEWS = [("front", 0, D_FULL, mid, (S_, int(S_ * 1.35))), ("three_q", 35, D_FULL, mid, (S_, int(S_ * 1.35))), ("side", 90, D_FULL, mid, (S_, int(S_ * 1.35))),
         ("back", 180, D_FULL, mid, (S_, int(S_ * 1.35))), ("face", 0, 1.1, head_c, (S_, S_)), ("face_q", 38, 1.1, head_c, (S_, S_)), ("face_side", 90, 1.1, head_c, (S_, S_)),
         ("torso", 25, 2.3, Vector((xc, yc, zmin + H * 0.66)), (S_, S_)), ("hands", 0, 1.8, Vector((xc, yc, zmin + H * 0.45)), (S_, S_)), ("shoes", 30, 1.6, Vector((xc, yc, zmin + 0.08)), (S_, S_))]
os.makedirs(E["OUT_DIR"], exist_ok=True)
for view, yaw, dist, ctr, res in VIEWS:
    if E.get("ONLY") and view not in E["ONLY"].split(","):
        continue
    pivot.rotation_euler = (0, 0, math.radians(yaw))
    cam.data.lens = 85
    cr = Matrix.Rotation(math.radians(yaw), 3, "Z") @ (ctr - Vector((xc, yc, 0))) + Vector((xc, yc, 0))
    cam.location = cr + Vector((0, -dist, 0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = res
    bpy.context.view_layer.update()
    studio_v2(cam, cr, floor_z=zmin, key_scale=0.38)
    sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "meshy"), view))
    bpy.ops.render.render(write_still=True)
print("MZ done")
