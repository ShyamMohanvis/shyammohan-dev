import bpy

bpy.ops.wm.open_mainfile(filepath='assets/character/blender_source/_work/grab3d_inspect.blend')
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
walk_act = bpy.data.actions.get('walk')
arm.animation_data.action = walk_act

print("Walk action frame 0..24 rotations:")
for f in [0, 6, 12, 18, 24]:
    bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update()
    l_arm_rot = arm.pose.bones['LeftArm'].rotation_quaternion[:]
    r_arm_rot = arm.pose.bones['RightArm'].rotation_quaternion[:]
    l_fore_rot = arm.pose.bones['LeftForeArm'].rotation_quaternion[:]
    r_fore_rot = arm.pose.bones['RightForeArm'].rotation_quaternion[:]
    print(f"F{f:2d}: L_Arm={tuple(round(x,3) for x in l_arm_rot)}, R_Arm={tuple(round(x,3) for x in r_arm_rot)}")
    print(f"     L_Fore={tuple(round(x,3) for x in l_fore_rot)}, R_Fore={tuple(round(x,3) for x in r_fore_rot)}")

