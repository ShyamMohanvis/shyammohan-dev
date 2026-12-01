import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='public/models/grab3d_businessman_rigged.glb')

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if arm.animation_data:
    print("Default action on import was:", arm.animation_data.action.name if arm.animation_data.action else "None")
    arm.animation_data.action = None

bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.transforms_clear()
bpy.context.view_layer.update()

for side in ['Left', 'Right']:
    b_shoulder = arm.pose.bones.get(f'{side}Shoulder')
    b_arm = arm.pose.bones.get(f'{side}Arm')
    b_fore = arm.pose.bones.get(f'{side}ForeArm')
    b_hand = arm.pose.bones.get(f'{side}Hand')
    
    pos_shoulder = (arm.matrix_world @ b_shoulder.matrix).translation
    pos_arm = (arm.matrix_world @ b_arm.matrix).translation
    pos_fore = (arm.matrix_world @ b_fore.matrix).translation
    pos_hand = (arm.matrix_world @ b_hand.matrix).translation
    
    print(f"\n{side} Arm True REST Positions:")
    print(f"  Shoulder: {tuple(round(c, 3) for c in pos_shoulder)}")
    print(f"  Arm:      {tuple(round(c, 3) for c in pos_arm)}")
    print(f"  ForeArm:  {tuple(round(c, 3) for c in pos_fore)}")
    print(f"  Hand:     {tuple(round(c, 3) for c in pos_hand)}")

