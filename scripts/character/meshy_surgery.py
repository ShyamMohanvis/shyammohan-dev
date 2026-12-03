"""Mesh surgery for the Meshy character:
1. Sever sleeve cuffs from trouser pocket openings.
2. Adjust the arm sleeves into a natural relaxed A-pose (hanging alongside the body).
3. Graft anatomical hands (Hand_L, Hand_R) with relaxed fingers and skin tone #D4A373.
4. Attach wristwatch to the left wrist cuff.
5. Save assets/character/blender_source/meshy_surgery.blend and render inspection images.
"""
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Matrix, Quaternion, Vector

# Open meshy_lod14.blend
in_blend = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=in_blend)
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

# 1. Identify arm vertices by index (strictly outside torso):
arm_l_indices = set()
arm_r_indices = set()

for v in bm.verts:
    co = np.array(v.co)
    if co[0] > 0.16 and co[2] > -0.01:
        d_up, t_up = seg_dist(co, sh_l, el_l)
        d_low, t_low = seg_dist(co, el_l, wr_l)
        if (d_up < 0.10 and 0.0 <= t_up <= 1.0) or (d_low < 0.08 and 0.0 <= t_low <= 1.0):
            arm_l_indices.add(v.index)
    elif co[0] < -0.16 and co[2] > -0.01:
        d_up, t_up = seg_dist(co, sh_r, el_r)
        d_low, t_low = seg_dist(co, el_r, wr_r)
        if (d_up < 0.10 and 0.0 <= t_up <= 1.0) or (d_low < 0.08 and 0.0 <= t_low <= 1.0):
            arm_r_indices.add(v.index)

print(f"Surgery: Left arm verts: {len(arm_l_indices)}, Right arm verts: {len(arm_r_indices)}")

# 2. Delete faces entering pocket interior:
pockets_to_delete = []
for f in bm.faces:
    xs = [v.co.x for v in f.verts]
    ys = [v.co.y for v in f.verts]
    zs = [v.co.z for v in f.verts]
    # Right cuff pocket entrance:
    if all(x < -0.15 and y < -0.07 and z < 0.015 for x, y, z in zip(xs, ys, zs)):
        pockets_to_delete.append(f)
    # Left cuff pocket entrance:
    if all(x > 0.19 and -0.02 < y < 0.07 and z < 0.005 for x, y, z in zip(xs, ys, zs)):
        pockets_to_delete.append(f)

print(f"Surgery: Deleting {len(pockets_to_delete)} pocket entrance faces")
bmesh.ops.delete(bm, geom=pockets_to_delete, context='FACES')

bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()

# 3. Rotate arm sleeves slightly outward into natural relaxed A-pose
rot_l = Matrix.Rotation(math.radians(10), 4, 'Y') @ Matrix.Rotation(math.radians(-4), 4, 'Z')
trans_l = Matrix.Translation(Vector(sh_l))
mat_l = trans_l @ rot_l @ trans_l.inverted()

rot_r = Matrix.Rotation(math.radians(-10), 4, 'Y') @ Matrix.Rotation(math.radians(4), 4, 'Z')
trans_r = Matrix.Translation(Vector(sh_r))
mat_r = trans_r @ rot_r @ trans_r.inverted()

cuff_l_pts = []
cuff_r_pts = []

for v in bm.verts:
    if not v.is_valid:
        continue
    if v.index in arm_l_indices:
        w = np.clip((0.57 - v.co.z) / 0.08, 0.0, 1.0)
        v.co = v.co.lerp(mat_l @ v.co, w)
        if v.co.z < 0.04 and v.co.x > 0.22:
            cuff_l_pts.append(v.co.copy())
    elif v.index in arm_r_indices:
        w = np.clip((0.57 - v.co.z) / 0.08, 0.0, 1.0)
        v.co = v.co.lerp(mat_r @ v.co, w)
        if v.co.z < 0.04 and v.co.x < -0.16:
            cuff_r_pts.append(v.co.copy())

cuff_l_center = Vector(np.mean(cuff_l_pts, axis=0)) if cuff_l_pts else Vector((0.27, 0.02, 0.01))
cuff_r_center = Vector(np.mean(cuff_r_pts, axis=0)) if cuff_r_pts else Vector((-0.21, -0.08, 0.02))

print(f"Surgery: New Left cuff center: {cuff_l_center}")
print(f"Surgery: New Right cuff center: {cuff_r_center}")

bm.to_mesh(me)
bm.free()
me.update()

# 4. Append extracted hands and watch from extracted_hands.blend
hands_blend = os.path.abspath('assets/character/blender_source/_work/extracted_hands.blend')
with bpy.data.libraries.load(hands_blend) as (data_from, data_to):
    data_to.objects = ['Hand_L', 'Hand_R', 'Watch']

sc = bpy.context.scene
hand_l = data_to.objects[0]
hand_r = data_to.objects[1]
watch = data_to.objects[2]

sc.collection.objects.link(hand_l)
sc.collection.objects.link(hand_r)
sc.collection.objects.link(watch)

# Position and orient Hand_L:
hl_me = hand_l.data
hl_verts = np.array([v.co[:] for v in hl_me.vertices])
hl_wrist_top = hl_verts[hl_verts[:, 2] > 0.88]
hl_wrist_center = Vector(hl_wrist_top.mean(axis=0))

for v in hl_me.vertices:
    rel = (v.co - hl_wrist_center) * 0.95
    v.co = cuff_l_center + rel
hl_me.update()

# Position and orient Hand_R:
hr_me = hand_r.data
hr_verts = np.array([v.co[:] for v in hr_me.vertices])
hr_wrist_top = hr_verts[hr_verts[:, 2] > 0.88]
hr_wrist_center = Vector(hr_wrist_top.mean(axis=0))

for v in hr_me.vertices:
    rel = (v.co - hr_wrist_center) * 0.95
    v.co = cuff_r_center + rel
hr_me.update()

# Position Watch on Left wrist:
watch_me = watch.data
w_verts = np.array([v.co[:] for v in watch_me.vertices])
w_center = Vector(w_verts.mean(axis=0))
for v in watch_me.vertices:
    rel = (v.co - w_center) * 0.95
    v.co = (cuff_l_center + Vector((0, 0, 0.01))) + rel
watch_me.update()

# 5. Skin Material with Shyam's skin tone (#D4A373 -> 0.831, 0.639, 0.451)
skin_mat = bpy.data.materials.new("Skin_Hands")
skin_mat.use_nodes = True
bsdf = skin_mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.831, 0.639, 0.451, 1.0)
bsdf.inputs["Roughness"].default_value = 0.45

hand_l.data.materials.clear()
hand_l.data.materials.append(skin_mat)
hand_r.data.materials.clear()
hand_r.data.materials.append(skin_mat)

# 6. Join Hand_L, Hand_R, and Watch into MeshyBody
bpy.ops.object.select_all(action='DESELECT')
hand_l.select_set(True)
hand_r.select_set(True)
watch.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()

print(f"Surgery: Unified MeshyBody vertices: {len(body.data.vertices)}, materials: {[m.name for m in body.data.materials if m]}")

# 7. Save result to meshy_surgery.blend
out_blend = os.path.abspath('assets/character/blender_source/meshy_surgery.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("Surgery: Successfully saved to", out_blend)

# 8. Render QC front and waist closeup
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())
cam = bpy.data.objects.new('QCCam', bpy.data.cameras.new('QCCam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 45

# Front full body render
target = Vector((0.0, 0.0, 0.0))
cam.location = target + Vector((0.0, -2.6, 0.0))
cam.rotation_euler = (math.radians(90), 0, 0)
studio_v2(cam, target, floor_z=-0.952, key_scale=0.6)

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 800
sc.render.resolution_y = 1000
out_front = os.path.abspath('docs/visual-qa/meshy_surgery_front.png')
sc.render.filepath = out_front
bpy.ops.render.render(write_still=True)
print("Surgery: Rendered front QC to", out_front)

# Waist closeup render showing hands clearly
cam.location = Vector((0.0, -1.2, 0.0))
cam.data.lens = 50
out_hands = os.path.abspath('docs/visual-qa/meshy_surgery_hands_closeup.png')
sc.render.filepath = out_hands
bpy.ops.render.render(write_still=True)
print("Surgery: Rendered hands closeup QC to", out_hands)
