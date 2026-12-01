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

# On character's right side (x < 0):
# Jacket flap is near the center: x > -0.165
# Arm sleeve is further out: x < -0.17
# Let's check distribution of vertices with z in [0.05, 0.25], y in [-0.15, 0.05], x < -0.12
verts = [v for v in bm.verts if -0.26 < v.co.x < -0.12 and 0.05 < v.co.z < 0.25]
xs = [v.co.x for v in verts]
print(f"Right side mid-height vertices: {len(verts)}")
# Find gap in X:
hist, bin_edges = np.histogram(xs, bins=25)
for count, edge in zip(hist, bin_edges):
    print(f"  x={edge:.3f}: count={count}")

bm.free()
