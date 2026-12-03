import bpy
import math
from mathutils import Euler, Quaternion, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='public/models/grab3d_businessman_rigged.glb')

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

for side in ['Left', 'Right']:
    b_shoulder = arm.pose.bones.get(f'{side}Shoulder')
    b_arm = arm.pose.bones.get(f'{side}Arm')
    b_fore = arm.pose.bones.get(f'{side}ForeArm')
    b_hand = arm.pose.bones.get(f'{side}Hand')
    
    pos_shoulder = (arm.matrix_world @ b_shoulder.matrix).translation
    pos_arm = (arm.matrix_world @ b_arm.matrix).translation
    pos_fore = (arm.matrix_world @ b_fore.matrix).translation
    pos_hand = (arm.matrix_world @ b_hand.matrix).translation
    
    print(f"\n{side} Arm Rest Positions:")
    print(f"  Shoulder: {tuple(round(c, 3) for c in pos_shoulder)}")
    print(f"  Arm:      {tuple(round(c, 3) for c in pos_arm)}")
    print(f"  ForeArm:  {tuple(round(c, 3) for c in pos_fore)}")
    print(f"  Hand:     {tuple(round(c, 3) for c in pos_hand)}")
    
    arm_vec = pos_fore - pos_arm
    fore_vec = pos_hand - pos_fore
    print(f"  Upper Arm Vector: {tuple(round(c, 3) for c in arm_vec)}, length = {arm_vec.length:.3f}")
    print(f"  Forearm Vector:   {tuple(round(c, 3) for c in fore_vec)}, length = {fore_vec.length:.3f}")

