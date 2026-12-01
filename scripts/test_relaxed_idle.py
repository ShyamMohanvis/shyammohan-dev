import bpy
import math
import os
import numpy as np
from mathutils import Euler, Quaternion, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='assets-src/grab3d/original/businessman-rigged.glb')

for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    arm.animation_data.action = None

bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')

for pb in arm.pose.bones:
    pb.location = Vector((0, 0, 0))
    pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
    pb.rotation_euler = Euler((0, 0, 0), 'XYZ')
    pb.scale = Vector((1, 1, 1))

b_l_arm = arm.pose.bones['LeftArm']
b_r_arm = arm.pose.bones['RightArm']
b_l_fore = arm.pose.bones['LeftForeArm']
b_r_fore = arm.pose.bones['RightForeArm']
b_l_hand = arm.pose.bones['LeftHand']
b_r_hand = arm.pose.bones['RightHand']

b_l_arm.rotation_mode = 'XYZ'
b_r_arm.rotation_mode = 'XYZ'
b_l_fore.rotation_mode = 'XYZ'
b_r_fore.rotation_mode = 'XYZ'
b_l_hand.rotation_mode = 'XYZ'
b_r_hand.rotation_mode = 'XYZ'

# Lower arms naturally: Y = ~35 deg inwards
# Also slight X rotation to bring arms slightly back/forward to rest naturally alongside seam
# And rotate forearm/hand so fingers curve gently inward towards thigh
b_l_arm.rotation_euler = Euler((math.radians(5), math.radians(33), math.radians(-3)), 'XYZ')
b_r_arm.rotation_euler = Euler((math.radians(5), math.radians(-33), math.radians(3)), 'XYZ')

# Forearm slight flex (X or Z)
b_l_fore.rotation_euler = Euler((math.radians(12), math.radians(5), math.radians(8)), 'XYZ')
b_r_fore.rotation_euler = Euler((math.radians(12), math.radians(-5), math.radians(-8)), 'XYZ')

# Hand relaxed inward towards thigh
b_l_hand.rotation_euler = Euler((math.radians(0), math.radians(15), math.radians(5)), 'XYZ')
b_r_hand.rotation_euler = Euler((math.radians(0), math.radians(-15), math.radians(-5)), 'XYZ')

bpy.context.view_layer.update()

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

# Front
cam_obj.location = Vector((0.0, -dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(test_dir, 'relaxed_idle_front.png')
bpy.ops.render.render(write_still=True)
print("Rendered relaxed_idle_front")

# Three-Quarter
angle = math.radians(45)
cam_obj.location = Vector((dist * math.sin(angle), -dist * math.cos(angle), 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, angle)
sc.render.filepath = os.path.join(test_dir, 'relaxed_idle_three_q.png')
bpy.ops.render.render(write_still=True)
print("Rendered relaxed_idle_three_q")

