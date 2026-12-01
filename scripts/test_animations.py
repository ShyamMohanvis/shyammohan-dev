import bpy
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='public/models/grab3d_businessman_rigged.glb')

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')

print("Actions in file:")
for act in bpy.data.actions:
    print(f"  {act.name}: {act.frame_range[0]}..{act.frame_range[1]}")

# Inspect walk action
walk_act = bpy.data.actions.get('walk')
if walk_act:
    arm.animation_data.action = walk_act
    print("\n--- Walk cycle foot heights ---")
    for f in range(int(walk_act.frame_range[0]), int(walk_act.frame_range[1]) + 1, 3):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        l_foot = arm.pose.bones['LeftFoot']
        r_foot = arm.pose.bones['RightFoot']
        l_pos = (arm.matrix_world @ l_foot.matrix).translation
        r_pos = (arm.matrix_world @ r_foot.matrix).translation
        print(f"Frame {f:2d}: LeftFoot Z = {l_pos.z:.3f}, RightFoot Z = {r_pos.z:.3f}")

# Inspect run action
run_act = bpy.data.actions.get('run')
if run_act:
    arm.animation_data.action = run_act
    print("\n--- Run cycle foot heights ---")
    for f in range(int(run_act.frame_range[0]), int(run_act.frame_range[1]) + 1, 3):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        l_foot = arm.pose.bones['LeftFoot']
        r_foot = arm.pose.bones['RightFoot']
        l_pos = (arm.matrix_world @ l_foot.matrix).translation
        r_pos = (arm.matrix_world @ r_foot.matrix).translation
        print(f"Frame {f:2d}: LeftFoot Z = {l_pos.z:.3f}, RightFoot Z = {r_pos.z:.3f}")

