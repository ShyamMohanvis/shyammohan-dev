import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Matrix, Quaternion, Vector

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['MeshyBody']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.edges.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# Arm joint positions:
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

# 1. Identify arm vertices:
# Vertices belonging to left arm (shoulder down to cuff):
# - Near upperarm segment: sh_l to el_l (radius 0.11)
# - Near forearm segment: el_l to wr_l (radius 0.085)
# - With gate: x > 0.14, z > 0.00
arm_l_vset = set()
arm_r_vset = set()

for v in bm.verts:
    co = np.array(v.co)
    if co[0] > 0.14 and co[2] > -0.01:
        d_up, t_up = seg_dist(co, sh_l, el_l)
        d_low, t_low = seg_dist(co, el_l, wr_l)
        if (d_up < 0.11 and 0.0 <= t_up <= 1.0) or (d_low < 0.085 and 0.0 <= t_low <= 1.0):
            arm_l_vset.add(v)
    elif co[0] < -0.14 and co[2] > -0.01:
        d_up, t_up = seg_dist(co, sh_r, el_r)
        d_low, t_low = seg_dist(co, el_r, wr_r)
        if (d_up < 0.11 and 0.0 <= t_up <= 1.0) or (d_low < 0.085 and 0.0 <= t_low <= 1.0):
            arm_r_vset.add(v)

print(f"Identified Left arm vertices: {len(arm_l_vset)}")
print(f"Identified Right arm vertices: {len(arm_r_vset)}")

# 2. Check cuff cut plane:
# On the left: forearm direction is wr_l - el_l.
# Cut plane at wr_l with normal pointing down (towards pocket):
dir_l = (wr_l - el_l) / np.linalg.norm(wr_l - el_l)
dir_r = (wr_r - el_r) / np.linalg.norm(wr_r - el_r)

# Find faces at the bottom of the arm that enter the pocket:
# Faces where all vertices are below t_low > 0.98 or in pocket
pockets_to_delete = []
for f in bm.faces:
    # If face is in the cuff area and goes into pocket:
    zs = [v.co.z for v in f.verts]
    xs = [v.co.x for v in f.verts]
    # Right cuff pocket entry: x < -0.15, z < 0.005, y < -0.08
    if all(x < -0.15 and y < -0.06 and z < 0.005 for x, y, z in zip(xs, [v.co.y for v in f.verts], zs)):
        pockets_to_delete.append(f)
    # Left cuff pocket entry: x > 0.20, z < -0.005, y in [-0.02, 0.06]
    if all(x > 0.20 and -0.02 < y < 0.06 and z < -0.005 for x, y, z in zip(xs, [v.co.y for v in f.verts], zs)):
        pockets_to_delete.append(f)

print(f"Faces to delete inside pocket openings: {len(pockets_to_delete)}")
bmesh.ops.delete(bm, geom=pockets_to_delete, context='FACES')

bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# 3. Test rotating the left and right arms outward around the shoulder joint
# Outward rotation on Left: around Y axis by +12 degrees, and slightly around Z
rot_l = Matrix.Rotation(math.radians(14), 4, 'Y') @ Matrix.Rotation(math.radians(-5), 4, 'Z')
trans_l = Matrix.Translation(Vector(sh_l))
mat_l = trans_l @ rot_l @ trans_l.inverted()

rot_r = Matrix.Rotation(math.radians(-14), 4, 'Y') @ Matrix.Rotation(math.radians(5), 4, 'Z')
trans_r = Matrix.Translation(Vector(sh_r))
mat_r = trans_r @ rot_r @ trans_r.inverted()

# Apply rotation to arm vertices with a smooth falloff near the shoulder (z > 0.50):
for v in bm.verts:
    if v in arm_l_vset:
        w = np.clip((0.57 - v.co.z) / 0.08, 0.0, 1.0)
        new_co = mat_l @ v.co
        v.co = v.co.lerp(new_co, w)
    elif v in arm_r_vset:
        w = np.clip((0.57 - v.co.z) / 0.08, 0.0, 1.0)
        new_co = mat_r @ v.co
        v.co = v.co.lerp(new_co, w)

bm.to_mesh(me)
bm.free()
me.update()

# Save test blend
out_blend = os.path.abspath('assets/character/blender_source/_work/test_surgery_step1.blend')
os.makedirs(os.path.dirname(out_blend), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("Saved test surgery blend to", out_blend)

# Render front view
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
out_img = os.path.abspath('docs/visual-qa/test_surgery_step1_front.png')
sc.render.filepath = out_img
bpy.ops.render.render(write_still=True)
print("Rendered test surgery to", out_img)

