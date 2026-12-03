"""Web LOD of the Meshy mesh (headless Blender): weld the seam duplicates introduced by the glTF import (UVs live on the face corners, so they survive), collapse-decimate,
keep the three textures. The original import blend and the original GLB are never modified. Optional review renders of face / torso / shoes.
env: IN_BLEND (meshy_import.blend), OUT_BLEND, RATIO (default 0.14), OUT_DIR (optional), TAG, SAMPLES, SIZE
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

exec(open(r"D:/shyammohan-dev/scripts/character/hl_common.py").read())
exec(open(r"D:/shyammohan-dev/scripts/character/v2_studio.py").read())
E = os.environ
bpy.ops.wm.open_mainfile(filepath=E["IN_BLEND"])
sc = bpy.context.scene
ob = next(o for o in bpy.data.objects if o.type == "MESH")
ob.name = "MeshyBody"
me = ob.data
print("MLOD source: %d vertices, %d triangles" % (len(me.vertices), len(me.polygons)))
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.00002)
bm.to_mesh(me)
bm.free()
print("MLOD after welding seam duplicates: %d vertices" % len(me.vertices))
mod = ob.modifiers.new("dec", "DECIMATE")
mod.decimate_type = "COLLAPSE"
mod.ratio = float(E.get("RATIO", 0.14))
mod.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=mod.name)
for p in me.polygons:
    p.use_smooth = True
print("MLOD decimated: %d vertices, %d triangles, uv layers %s" % (len(me.vertices), len(me.polygons), [u.name for u in me.uv_layers]))
bpy.ops.wm.save_as_mainfile(filepath=E["OUT_BLEND"])
if E.get("OUT_DIR"):
    V = np.array([v.co[:] for v in me.vertices])
    zmin, zmax = V[:, 2].min(), V[:, 2].max()
    H = zmax - zmin
    xc, yc = (V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2
    setup_cycles(int(E.get("SAMPLES", 40)))
    S_ = int(E.get("SIZE", 640))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    os.makedirs(E["OUT_DIR"], exist_ok=True)
    for view, ctr, dist, yaw in (("face", Vector((xc + 0.03, yc, zmax - 0.105)), 1.1, 0), ("face_q", Vector((xc + 0.03, yc, zmax - 0.105)), 1.1, 38), ("torso", Vector((xc, yc, zmin + H * 0.66)), 2.3, 25), ("shoes", Vector((xc, yc, zmin + 0.08)), 1.6, 30)):
        ob.rotation_euler = (0, 0, math.radians(yaw))
        cr = Matrix.Rotation(math.radians(yaw), 3, "Z") @ (ctr - Vector((xc, yc, 0))) + Vector((xc, yc, 0))
        cam.data.lens = 85
        cam.location = cr + Vector((0, -dist, 0))
        cam.rotation_euler = (math.radians(90), 0, 0)
        sc.render.resolution_x = sc.render.resolution_y = S_
        bpy.context.view_layer.update()
        studio_v2(cam, cr, floor_z=zmin, key_scale=0.38)
        sc.render.filepath = os.path.join(E["OUT_DIR"], "%s_%s.png" % (E.get("TAG", "lod"), view))
        bpy.ops.render.render(write_still=True)
print("MLOD done")
