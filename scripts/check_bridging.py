import bpy
import bmesh
import os
import numpy as np

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['MeshyBody']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# For z between 0.05 and 0.45:
# Is there any face that spans across the gap between the arm and torso?
# Arm is roughly |x| > 0.18, torso is roughly |x| < 0.15
bridging_faces = []
for f in bm.faces:
    # check if any face has some verts on torso (|x| < 0.14) and some verts on arm (|x| > 0.19) for z in [0.05, 0.45]
    zs = [v.co.z for v in f.verts]
    if all(0.05 < z < 0.45 for z in zs):
        xs = [abs(v.co.x) for v in f.verts]
        if min(xs) < 0.14 and max(xs) > 0.19:
            bridging_faces.append(f)

print(f"Bridging faces between arm and torso (z in 0.05..0.45): {len(bridging_faces)}")

bm.free()

