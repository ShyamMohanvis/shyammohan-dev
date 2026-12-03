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

# Viewer's left is character's Right arm: x in [-0.25, -0.15], z around 0.00
# Viewer's right is character's Left arm: x in [0.20, 0.30], z around 0.00

# Let's inspect vertices on Right arm around z=0.00
r_wrist_verts = [v for v in bm.verts if v.co.x < -0.16 and abs(v.co.z - 0.01) < 0.03 and v.co.y < 0.0]
print(f"Right wrist candidates around z=0.01: {len(r_wrist_verts)}")
if r_wrist_verts:
    coords = np.array([v.co for v in r_wrist_verts])
    print(f"  R center: {coords.mean(axis=0)}, z range: {coords[:,2].min():.3f}..{coords[:,2].max():.3f}")

# Left arm around z=0.00
l_wrist_verts = [v for v in bm.verts if v.co.x > 0.20 and abs(v.co.z - 0.00) < 0.03 and abs(v.co.y - 0.02) < 0.06]
print(f"Left wrist candidates around z=0.00: {len(l_wrist_verts)}")
if l_wrist_verts:
    coords = np.array([v.co for v in l_wrist_verts])
    print(f"  L center: {coords.mean(axis=0)}, z range: {coords[:,2].min():.3f}..{coords[:,2].max():.3f}")

bm.free()

