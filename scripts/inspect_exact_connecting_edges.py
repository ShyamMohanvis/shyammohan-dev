import bpy
import bmesh
import os

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['MeshyBody']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)

print("=== LEFT CROSSING EDGES ===")
for e in bm.edges:
    v1, v2 = e.verts
    if v1.co.x > 0.16 and v2.co.x > 0.16:
        z_high = max(v1.co.z, v2.co.z)
        z_low = min(v1.co.z, v2.co.z)
        if z_high > 0.01 and z_low < -0.01:
            print(f"Edge {e.index}: v1={tuple(round(c, 3) for c in v1.co)} -> v2={tuple(round(c, 3) for c in v2.co)}, link_faces={len(e.link_faces)}")

print("=== RIGHT CROSSING EDGES ===")
for e in bm.edges:
    v1, v2 = e.verts
    if v1.co.x < -0.14 and v2.co.x < -0.14:
        z_high = max(v1.co.z, v2.co.z)
        z_low = min(v1.co.z, v2.co.z)
        if z_high > 0.02 and z_low < 0.00:
            print(f"Edge {e.index}: v1={tuple(round(c, 3) for c in v1.co)} -> v2={tuple(round(c, 3) for c in v2.co)}, link_faces={len(e.link_faces)}")

bm.free()
