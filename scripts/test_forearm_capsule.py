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

# Forearm segments:
# L: elbow (0.28, 0.125, 0.235) -> wrist (0.253, 0.012, 0.002)
# R: elbow (-0.28, -0.01, 0.254) -> wrist (-0.179, -0.138, 0.019)

def seg_dist(p, a, b):
    ab = b - a
    t = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1)
    proj = a + t * ab
    return np.linalg.norm(p - proj), t

el_l, wr_l = np.array([0.28, 0.125, 0.235]), np.array([0.253, 0.012, 0.002])
el_r, wr_r = np.array([-0.28, -0.01, 0.254]), np.array([-0.179, -0.138, 0.019])

forearm_l = []
for v in bm.verts:
    d, t = seg_dist(np.array(v.co), el_l, wr_l)
    if d < 0.08 and 0.0 <= t <= 1.0:
        forearm_l.append((v, d, t))

forearm_r = []
for v in bm.verts:
    d, t = seg_dist(np.array(v.co), el_r, wr_r)
    if d < 0.08 and 0.0 <= t <= 1.0:
        forearm_r.append((v, d, t))

print(f"Left forearm vertices in capsule: {len(forearm_l)}")
print(f"Right forearm vertices in capsule: {len(forearm_r)}")

# At t ~ 1.0 (near wrist), what is the radius of the sleeve opening?
cuff_l_verts = [v for v, d, t in forearm_l if t > 0.9]
cuff_r_verts = [v for v, d, t in forearm_r if t > 0.9]
print(f"Left cuff rim (t > 0.9): {len(cuff_l_verts)} verts")
print(f"Right cuff rim (t > 0.9): {len(cuff_r_verts)} verts")

bm.free()

