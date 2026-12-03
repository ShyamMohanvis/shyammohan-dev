import bpy
import math
import os
import numpy as np
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='assets-src/grab3d/original/businessman-rigged.glb')

# Clean Icosphere
for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
# Set to REST position!
arm.data.pose_position = 'REST'

# Studio lighting
exec(open(r'D:/shyammohan-dev/scripts/character/v2_studio.py').read())
sc = bpy.context.scene
cam_obj = bpy.data.objects.new('QC_Cam', bpy.data.cameras.new('QC_Cam'))
sc.collection.objects.link(cam_obj)
sc.camera = cam_obj
cam_obj.data.lens = 50
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900
sc.render.resolution_y = 1200
center = Vector((0.0, 0.0, 0.90))
studio_v2(cam_obj, center, floor_z=0.0, key_scale=0.6)

test_dir = os.path.abspath('docs/visual-qa/pose_tests')
dist = 3.2
cam_obj.location = Vector((0.0, -dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(test_dir, 'true_rest_front.png')
bpy.ops.render.render(write_still=True)
print("Rendered true_rest_front")

