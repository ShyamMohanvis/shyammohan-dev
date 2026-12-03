import bpy
import math
import os
from mathutils import Euler, Quaternion, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='public/models/grab3d_businessman_rigged.glb')

# Helper Icosphere cleanup
for o in list(bpy.data.objects):
    if o.name == 'Icosphere':
        bpy.data.objects.remove(o, do_unlink=True)

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

# Check bone rotation modes
print("Armature pose bones:")
b_l_arm = arm.pose.bones.get('LeftArm')
b_r_arm = arm.pose.bones.get('RightArm')
b_l_fore = arm.pose.bones.get('LeftForeArm')
b_r_fore = arm.pose.bones.get('RightForeArm')

# Let's inspect their local axes
print("LeftArm matrix_basis:", b_l_arm.matrix_basis)

# Let's test rotating arms down
# In Blender, we can test euler rotations converted to quaternion
# Let's see which axis adducts the arm (brings it down to the side)
# We will test small rotations on each axis to find the correct local rotation axis
for axis in ['X', 'Y', 'Z']:
    rot = Euler((0, 0, 0), 'XYZ')
    if axis == 'X': rot.x = math.radians(30)
    elif axis == 'Y': rot.y = math.radians(30)
    elif axis == 'Z': rot.z = math.radians(30)
    b_l_arm.rotation_quaternion = rot.to_quaternion()
    bpy.context.view_layer.update()
    tail_world = (arm.matrix_world @ b_l_arm.matrix).to_translation()
    elbow_world = (arm.matrix_world @ b_l_fore.matrix).to_translation()
    print(f"Test rotation +30 deg on {axis}: elbow pos = {tuple(round(c, 3) for c in elbow_world)}")

# Reset
b_l_arm.rotation_quaternion = Quaternion((1, 0, 0, 0))

