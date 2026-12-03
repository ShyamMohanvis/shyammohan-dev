import bpy
import math
import os
import numpy as np
from mathutils import Vector

# -------------------------------------------------------------
# 1. RENDER GRAB3D BUSINESSMAN
# -------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

glb_path = os.path.abspath('public/models/grab3d_businessman_rigged.glb')
bpy.ops.import_scene.gltf(filepath=glb_path)

# Remove any helper meshes like Icosphere
for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

# Studio lighting
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())

cam_obj = bpy.data.objects.new('QC_Cam', bpy.data.cameras.new('QC_Cam'))
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj
cam_obj.data.lens = 50

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900
sc.render.resolution_y = 1200

# Businessman center: z is 0..1.80m, so center is around z = 0.90m
center = Vector((0.0, 0.0, 0.90))
studio_v2(cam_obj, center, floor_z=0.0, key_scale=0.6)

qc_dir = os.path.abspath('docs/visual-qa/grab3d_inspect')
os.makedirs(qc_dir, exist_ok=True)

# Full body camera distance:
dist = 3.2

# Front
cam_obj.location = Vector((0.0, -dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(qc_dir, 'grab3d_front.png')
bpy.ops.render.render(write_still=True)
print("Rendered grab3d_front")

# Three-Quarter (45 deg)
angle = math.radians(45)
cam_obj.location = Vector((dist * math.sin(angle), -dist * math.cos(angle), 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, angle)
sc.render.filepath = os.path.join(qc_dir, 'grab3d_three_q.png')
bpy.ops.render.render(write_still=True)
print("Rendered grab3d_three_q")

# Side (90 deg)
cam_obj.location = Vector((dist, 0.0, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, math.radians(90))
sc.render.filepath = os.path.join(qc_dir, 'grab3d_side.png')
bpy.ops.render.render(write_still=True)
print("Rendered grab3d_side")

# Rear (180 deg)
cam_obj.location = Vector((0.0, dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, math.radians(180))
sc.render.filepath = os.path.join(qc_dir, 'grab3d_rear.png')
bpy.ops.render.render(write_still=True)
print("Rendered grab3d_rear")

# Face closeup
cam_obj.location = Vector((0.0, -0.9, 1.58))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
cam_obj.data.lens = 75
sc.render.filepath = os.path.join(qc_dir, 'grab3d_face.png')
bpy.ops.render.render(write_still=True)
print("Rendered grab3d_face")

# Hands closeup
cam_obj.location = Vector((0.0, -1.1, 0.88))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
cam_obj.data.lens = 55
sc.render.filepath = os.path.join(qc_dir, 'grab3d_hands.png')
bpy.ops.render.render(write_still=True)
print("Rendered grab3d_hands")

print("All Grab3D renders complete!")

