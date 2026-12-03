import bpy
import math
import os
import numpy as np
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

glb_path = os.path.abspath('public/models/grab3d_businessman_rigged.glb')
bpy.ops.import_scene.gltf(filepath=glb_path)

for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())

cam_obj = bpy.data.objects.new('QC_Cam', bpy.data.cameras.new('QC_Cam'))
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj
cam_obj.data.lens = 50

sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 420
sc.render.resolution_y = 560

center = Vector((0.0, 0.0, 0.90))
studio_v2(cam_obj, center, floor_z=0.0, key_scale=0.6)

out_base = os.path.abspath('docs/visual-qa/recordings/frames')
dist = 3.2
rad = math.radians(45)
cam_obj.location = Vector((dist * math.sin(rad), -dist * math.cos(rad), 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, rad)

act = bpy.data.actions.get('Penthouse')
arm.animation_data.action = act

print("Rendering missing Penthouse frames 31..59...")
for f_idx in range(31, 60):
    bpy.context.scene.frame_set(f_idx)
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(out_base, f"penthouse_finale_{f_idx:03d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered frame {f_idx}")

print("All missing frames rendered!")

