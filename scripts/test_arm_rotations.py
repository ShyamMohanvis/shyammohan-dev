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

# Clear all pose bone transforms completely
for pb in arm.pose.bones:
    pb.location = Vector((0, 0, 0))
    pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
    pb.rotation_euler = Euler((0, 0, 0), 'XYZ')
    pb.scale = Vector((1, 1, 1))

bpy.context.view_layer.update()

# Let's inspect the effect of arm rotations
# In rest pose:
# LeftArm extends down and to the left (A-pose)
# Let's test rotating LeftArm inwards towards the ribcage:
# Let's find which Euler axis adducts LeftArm and RightArm
# Let's test rotating LeftArm along local Y and Z axes
b_l_arm = arm.pose.bones['LeftArm']
b_r_arm = arm.pose.bones['RightArm']
b_l_fore = arm.pose.bones['LeftForeArm']
b_r_fore = arm.pose.bones['RightForeArm']
b_l_hand = arm.pose.bones['LeftHand']
b_r_hand = arm.pose.bones['RightHand']

# For LeftArm, in rest pose:
# Let's test Euler rotations in degrees
b_l_arm.rotation_mode = 'XYZ'
b_r_arm.rotation_mode = 'XYZ'
b_l_fore.rotation_mode = 'XYZ'
b_r_fore.rotation_mode = 'XYZ'

# Let's try rotations:
# Upper arm inwards towards torso (lowering the arm from A-pose to vertical)
# For LeftArm:
# X rotation: swings forward/backward
# Y rotation: twists around bone axis
# Z rotation: raises/lowers arm or brings it closer to torso
print("Testing rotations...")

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
os.makedirs(test_dir, exist_ok=True)
dist = 3.2
cam_obj.location = Vector((0.0, -dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, 0)

# Test 1: Z = -25 deg for Left, +25 deg for Right
b_l_arm.rotation_euler = Euler((math.radians(0), math.radians(0), math.radians(-25)), 'XYZ')
b_r_arm.rotation_euler = Euler((math.radians(0), math.radians(0), math.radians(25)), 'XYZ')
bpy.context.view_layer.update()
sc.render.filepath = os.path.join(test_dir, 'arm_test_z.png')
bpy.ops.render.render(write_still=True)
print("Rendered arm_test_z")

# Test 2: Y = 25 deg for Left, -25 deg for Right
b_l_arm.rotation_euler = Euler((math.radians(0), math.radians(25), math.radians(0)), 'XYZ')
b_r_arm.rotation_euler = Euler((math.radians(0), math.radians(-25), math.radians(0)), 'XYZ')
bpy.context.view_layer.update()
sc.render.filepath = os.path.join(test_dir, 'arm_test_y.png')
bpy.ops.render.render(write_still=True)
print("Rendered arm_test_y")

# Test 3: X = 25 deg
b_l_arm.rotation_euler = Euler((math.radians(25), math.radians(0), math.radians(0)), 'XYZ')
b_r_arm.rotation_euler = Euler((math.radians(-25), math.radians(0), math.radians(0)), 'XYZ')
bpy.context.view_layer.update()
sc.render.filepath = os.path.join(test_dir, 'arm_test_x.png')
bpy.ops.render.render(write_still=True)
print("Rendered arm_test_x")

