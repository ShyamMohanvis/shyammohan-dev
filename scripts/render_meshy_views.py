import bpy
import math
import os
import numpy as np
from mathutils import Vector

# -------------------------------------------------------------
# RENDER MESHY CANDIDATE IN IDENTICAL STUDIO
# -------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

glb_path = os.path.abspath('public/models/shyam_final_candidate.glb')
print("Importing Meshy:", glb_path)
bpy.ops.import_scene.gltf(filepath=glb_path)

# Remove helper Icosphere if present
for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

# Find root armature / mesh and scale to exact 1.80m height matching businessman
meshy_mesh = next((o for o in bpy.data.objects if o.type == 'MESH'), None)
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
root = arm if arm else meshy_mesh

if meshy_mesh:
    V = np.array([(meshy_mesh.matrix_world @ v.co)[:] for v in meshy_mesh.data.vertices])
    cur_height = V[:, 2].max() - V[:, 2].min()
    s = 1.800 / cur_height
    if root:
        root.scale = (s, s, s)
        bpy.context.view_layer.update()

# Studio lighting
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())

cam_obj = bpy.data.objects.new('QC_Cam', bpy.data.cameras.new('QC_Cam'))
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj
cam_obj.data.lens = 50

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900
sc.render.resolution_y = 1200

center = Vector((0.0, 0.0, 0.90))
studio_v2(cam_obj, center, floor_z=0.0, key_scale=0.6)

meshy_dir = os.path.abspath('docs/visual-qa/meshy_inspect')
os.makedirs(meshy_dir, exist_ok=True)

dist = 3.2

# Front
cam_obj.location = Vector((0.0, -dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(meshy_dir, 'meshy_front.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_front")

# Three-Quarter (45 deg)
angle = math.radians(45)
cam_obj.location = Vector((dist * math.sin(angle), -dist * math.cos(angle), 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, angle)
sc.render.filepath = os.path.join(meshy_dir, 'meshy_three_q.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_three_q")

# Side (90 deg)
cam_obj.location = Vector((dist, 0.0, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, math.radians(90))
sc.render.filepath = os.path.join(meshy_dir, 'meshy_side.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_side")

# Rear (180 deg)
cam_obj.location = Vector((0.0, dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, math.radians(180))
sc.render.filepath = os.path.join(meshy_dir, 'meshy_rear.png')
bpy.ops.render.render(write_still=True)
print("Rendered meshy_rear")

print("All Meshy renders complete!")

