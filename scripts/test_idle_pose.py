import bpy
import math
import os
import numpy as np
from mathutils import Euler, Quaternion, Vector

bpy.ops.wm.open_mainfile(filepath='assets/character/blender_source/_work/grab3d_inspect.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.transforms_clear()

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

# Test Idle pose:
# Bring arms naturally down to the sides from the A-pose
# LeftArm: Y rotation brings arm in towards body, slight X/Z adjustment for natural hanging
# In the walk cycle, the natural resting orientation had:
# LeftArm: (0.975, 0.0, 0.20, 0.0) -> roughly 23 deg rotation
# RightArm: (0.975, 0.0, -0.20, 0.0)

b_l_arm = arm.pose.bones['LeftArm']
b_r_arm = arm.pose.bones['RightArm']
b_l_fore = arm.pose.bones['LeftForeArm']
b_r_fore = arm.pose.bones['RightForeArm']
b_spine = arm.pose.bones['Spine01']
b_head = arm.pose.bones['Head']

# Idle pose values
b_l_arm.rotation_quaternion = Quaternion((0.972, -0.02, 0.23, -0.03))
b_r_arm.rotation_quaternion = Quaternion((0.972, -0.02, -0.23, 0.03))
b_l_fore.rotation_quaternion = Quaternion((0.995, 0.08, 0.01, -0.05))
b_r_fore.rotation_quaternion = Quaternion((0.995, -0.08, -0.01, -0.05))

bpy.context.view_layer.update()

# Front render of Idle
dist = 3.2
cam_obj.location = Vector((0.0, -dist, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = os.path.join(test_dir, 'idle_test_front.png')
bpy.ops.render.render(write_still=True)
print("Rendered idle_test_front")

# Three-Quarter render of Idle
angle = math.radians(45)
cam_obj.location = Vector((dist * math.sin(angle), -dist * math.cos(angle), 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, angle)
sc.render.filepath = os.path.join(test_dir, 'idle_test_three_q.png')
bpy.ops.render.render(write_still=True)
print("Rendered idle_test_three_q")

# Side render of Idle
cam_obj.location = Vector((dist, 0.0, 0.90))
cam_obj.rotation_euler = (math.radians(90), 0, math.radians(90))
sc.render.filepath = os.path.join(test_dir, 'idle_test_side.png')
bpy.ops.render.render(write_still=True)
print("Rendered idle_test_side")

print("Pose test renders complete!")

