import bpy
import bmesh
import os
import numpy as np
from mathutils import Vector

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['MeshyBody']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# Let's inspect the faces in the left cuff region:
# cuff center is (0.254, 0.036, 0.008)
# forearm axis is approximately: from elbow (0.28, 0.125, 0.235) to wrist (0.254, 0.036, 0.008)
axis_l = Vector((0.254 - 0.28, 0.036 - 0.125, 0.008 - 0.235)).normalized()
print("Left forearm axis:", axis_l)

# Let's select all faces within 6cm of left cuff center:
c_l = Vector((0.254, 0.036, 0.008))
faces_near = [f for f in bm.faces if (f.calc_center_median() - c_l).length < 0.06]
print(f"Faces within 6cm of left cuff: {len(faces_near)}")

# Cut plane through c_l perpendicular to axis_l:
res = bmesh.ops.bisect_plane(
    bm,
    geom=faces_near,
    plane_co=c_l,
    plane_no=axis_l,
    clear_outer=False,
    clear_inner=False
)
print("Bisect result geom:", len(res['geom']))

bm.free()
