import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Matrix, Vector

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['MeshyBody']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# Arm joint references (from meshy_rig.py):
sh_l = np.array([0.17, 0.015, 0.56])
el_l = np.array([0.28, 0.125, 0.235])
wr_l = np.array([0.253, 0.012, 0.002])

sh_r = np.array([-0.195, -0.06, 0.55])
el_r = np.array([-0.28, -0.01, 0.254])
wr_r = np.array([-0.179, -0.138, 0.019])

def seg_dist(p, a, b):
    ab = b - a
    t = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1)
    proj = a + t * ab
    return np.linalg.norm(p - proj), t

# 1. Find sleeve vertices strictly on the arm tube:
# For left arm:
sleeve_l = set()
for v in bm.verts:
    co = np.array(v.co)
    if co[0] > 0.18 and co[2] > -0.005:
        d_up, t_up = seg_dist(co, sh_l, el_l)
        d_low, t_low = seg_dist(co, el_l, wr_l)
        if (d_up < 0.09 and 0.0 <= t_up <= 1.0) or (d_low < 0.07 and 0.0 <= t_low <= 1.0):
            sleeve_l.add(v)

# For right arm:
sleeve_r = set()
for v in bm.verts:
    co = np.array(v.co)
    if co[0] < -0.16 and co[2] > 0.005:
        d_up, t_up = seg_dist(co, sh_r, el_r)
        d_low, t_low = seg_dist(co, el_r, wr_r)
        if (d_up < 0.09 and 0.0 <= t_up <= 1.0) or (d_low < 0.07 and 0.0 <= t_low <= 1.0):
            sleeve_r.add(v)

print(f"Sleeve Left verts: {len(sleeve_l)}, Sleeve Right verts: {len(sleeve_r)}")

# Find boundary edges connecting sleeve vertices to non-sleeve vertices:
boundary_edges_l = [e for e in bm.edges if (e.verts[0] in sleeve_l) != (e.verts[1] in sleeve_l)]
boundary_edges_r = [e for e in bm.edges if (e.verts[0] in sleeve_r) != (e.verts[1] in sleeve_r)]

# Filter to only cuff boundary edges (z < 0.08) - we do NOT cut the shoulder!
cuff_edges_l = [e for e in boundary_edges_l if max(e.verts[0].co.z, e.verts[1].co.z) < 0.08]
cuff_edges_r = [e for e in boundary_edges_r if max(e.verts[0].co.z, e.verts[1].co.z) < 0.08]

print(f"Cuff cut edges: Left {len(cuff_edges_l)}, Right {len(cuff_edges_r)}")

# Split the cuff edges so the sleeve cuff is completely disconnected from the pocket!
if cuff_edges_l:
    bmesh.ops.split_edges(bm, edges=cuff_edges_l)
if cuff_edges_r:
    bmesh.ops.split_edges(bm, edges=cuff_edges_r)

bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# Now re-identify sleeve vertices after edge split:
# Flood fill from elbow down to cuff
def flood_sleeve(start_v, z_min):
    visited = set([start_v])
    queue = [start_v]
    while queue:
        curr = queue.pop(0)
        for e in curr.link_edges:
            other = e.other_vert(curr)
            if other not in visited and other.co.z >= z_min:
                # keep on arm
                visited.add(other)
                queue.append(other)
    return visited

# Find vertex closest to left elbow
v_el_l = min(bm.verts, key=lambda v: (np.array(v.co) - el_l).dot(np.array(v.co) - el_l))
v_el_r = min(bm.verts, key=lambda v: (np.array(v.co) - el_r).dot(np.array(v.co) - el_r))

forearm_l_verts = flood_sleeve(v_el_l, z_min=-0.05)
forearm_r_verts = flood_sleeve(v_el_r, z_min=-0.05)

print(f"Isolated forearm L verts: {len(forearm_l_verts)}, R verts: {len(forearm_r_verts)}")

# Test rotating forearm_l outward by 15 degrees:
rot = Matrix.Rotation(math.radians(15), 4, 'Y')
pivot = Vector(el_l)
trans = Matrix.Translation(pivot)
mat = trans @ rot @ trans.inverted()

for v in forearm_l_verts:
    v.co = mat @ v.co

bm.to_mesh(me)
bm.free()
me.update()

# Render QC
sc = bpy.context.scene
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())
cam = bpy.data.objects.new('QC', bpy.data.cameras.new('QC'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 45
target = Vector((0.0, 0.0, 0.1))
cam.location = target + Vector((0.0, -2.5, 0.0))
cam.rotation_euler = (math.radians(90), 0, 0)
studio_v2(cam, target, floor_z=-0.952, key_scale=0.6)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 800
sc.render.resolution_y = 1000
out_img = os.path.abspath('docs/visual-qa/test_sleeve_split_rot.png')
sc.render.filepath = out_img
bpy.ops.render.render(write_still=True)
print("Rendered sleeve split test to", out_img)
