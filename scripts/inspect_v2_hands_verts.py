import bpy
import bmesh
import os
import numpy as np

p = os.path.abspath('assets/character/blender_source/v2/v2_rigged.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['Body']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)

# Find all vertices weighted to wrist.L and wrist.R
vg_l = body.vertex_groups.get('wrist.L')
vg_r = body.vertex_groups.get('wrist.R')

verts_l = []
verts_r = []
for v in body.data.vertices:
    for g in v.groups:
        if vg_l and g.group == vg_l.index and g.weight > 0.05:
            verts_l.append(v.co[:])
        if vg_r and g.group == vg_r.index and g.weight > 0.05:
            verts_r.append(v.co[:])

print(f"v2 Hand L verts: {len(verts_l)}")
print(f"v2 Hand R verts: {len(verts_r)}")

if verts_l:
    vl = np.array(verts_l)
    print(f"L bounds X: {vl[:,0].min():.3f}..{vl[:,0].max():.3f}, Y: {vl[:,1].min():.3f}..{vl[:,1].max():.3f}, Z: {vl[:,2].min():.3f}..{vl[:,2].max():.3f}")

if verts_r:
    vr = np.array(verts_r)
    print(f"R bounds X: {vr[:,0].min():.3f}..{vr[:,0].max():.3f}, Y: {vr[:,1].min():.3f}..{vr[:,1].max():.3f}, Z: {vr[:,2].min():.3f}..{vr[:,2].max():.3f}")

bm.free()
