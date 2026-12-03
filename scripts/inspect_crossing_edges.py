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

# On the Left side (x > 0):
# The cuff is around z = 0.00, x = 0.24, y = 0.03.
# The sleeve goes up to shoulder (z ~ 0.55).
# The trousers go down to z = -0.95.
# Let's find edges where one vertex is clearly on the sleeve (say, z > 0.02, x > 0.20)
# and the other vertex is on the trouser/pocket (say, z < -0.01, x < 0.22):

connecting_edges_l = []
for e in bm.edges:
    v1, v2 = e.verts
    if v1.co.x > 0.16 and v2.co.x > 0.16:
        # Check if one vert is on sleeve and other is below
        z_high = max(v1.co.z, v2.co.z)
        z_low = min(v1.co.z, v2.co.z)
        if z_high > 0.01 and z_low < -0.01:
            connecting_edges_l.append(e)

print(f"Connecting edges crossing z=0 plane on Left: {len(connecting_edges_l)}")

connecting_edges_r = []
for e in bm.edges:
    v1, v2 = e.verts
    if v1.co.x < -0.14 and v2.co.x < -0.14:
        z_high = max(v1.co.z, v2.co.z)
        z_low = min(v1.co.z, v2.co.z)
        if z_high > 0.02 and z_low < 0.00:
            connecting_edges_r.append(e)

print(f"Connecting edges crossing z=0.01 plane on Right: {len(connecting_edges_r)}")

bm.free()
