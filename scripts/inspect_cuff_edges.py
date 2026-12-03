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

# Let's inspect edges that cross a cutting plane at the cuff:
# For Right arm: cutting plane around z = 0.015, x < -0.15, y < -0.05
# For Left arm: cutting plane around z = 0.005, x > 0.18, y in [-0.02, 0.08]

r_cuff_verts = [v for v in bm.verts if v.co.x < -0.15 and v.co.y < -0.04 and -0.03 < v.co.z < 0.03]
l_cuff_verts = [v for v in bm.verts if v.co.x > 0.18 and -0.02 < v.co.y < 0.08 and -0.03 < v.co.z < 0.03]

print(f"R cuff verts in band: {len(r_cuff_verts)}")
print(f"L cuff verts in band: {len(l_cuff_verts)}")

# If we remove faces below the cuff on the arm side:
# What faces are below z = 0.01 on the Right arm that are inside the pocket?
r_below = [f for f in bm.faces if any(v.co.x < -0.14 and v.co.z < 0.01 for v in f.verts) and all(v.co.x < -0.12 for v in f.verts)]
print(f"R faces below z=0.01: {len(r_below)}")

bm.free()

