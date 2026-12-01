import bpy
import numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='public/models/grab3d_businessman_rigged.glb')

arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')

print("=== 1. ARMATURE BONE INVENTORY ===")
bones = arm.data.bones
print(f"Total bone count: {len(bones)}")
finger_bones = [b.name for b in bones if any(k in b.name.lower() for k in ['thumb', 'index', 'middle', 'ring', 'pinky', 'finger', 'digit'])]
print(f"Finger bones found ({len(finger_bones)}): {finger_bones}")

hand_bones = [b.name for b in bones if 'hand' in b.name.lower()]
print(f"Hand bones found: {hand_bones}")

print("\n=== 2. ROOT MOTION / HIPS TRANSLATION AUDIT ===")
walk_act = bpy.data.actions.get('Walk') or bpy.data.actions.get('walk')
if walk_act:
    arm.animation_data.action = walk_act
    hips_pb = arm.pose.bones.get('Hips')
    hips_locs = []
    for f in range(int(walk_act.frame_range[0]), int(walk_act.frame_range[1]) + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        hips_locs.append((arm.matrix_world @ hips_pb.matrix).translation.copy())
    
    xs = [p.x for p in hips_locs]
    ys = [p.y for p in hips_locs]
    zs = [p.z for p in hips_locs]
    print(f"Hips world translation during Walk (24 frames):")
    print(f"  X displacement: {min(xs):.4f} .. {max(xs):.4f} (range: {max(xs)-min(xs):.4f}m)")
    print(f"  Y displacement: {min(ys):.4f} .. {max(ys):.4f} (range: {max(ys)-min(ys):.4f}m)")
    print(f"  Z displacement: {min(zs):.4f} .. {max(zs):.4f} (range: {max(zs)-min(zs):.4f}m)")
    net_fwd = hips_locs[-1].y - hips_locs[0].y
    print(f"  Net forward movement across cycle: {net_fwd:.4f}m -> {'IN-PLACE (No root motion)' if abs(net_fwd) < 0.05 else 'ROOT-MOTION'}")

print("\n=== 3. SOLE-TO-GROUND CONTACT & ANKLE PIVOT VS SHOE SOLE ===")
if walk_act:
    # Evaluate vertex positions on the shoe mesh during walk cycle
    print("Frame | LeftFoot Bone Z | Left Sole Min Z | RightFoot Bone Z | Right Sole Min Z")
    print("---------------------------------------------------------------------------------")
    l_foot_pb = arm.pose.bones['LeftFoot']
    r_foot_pb = arm.pose.bones['RightFoot']
    
    # Vertices belonging to left shoe vs right shoe based on vertex group weights
    l_foot_vg = mesh.vertex_groups.get('LeftFoot')
    r_foot_vg = mesh.vertex_groups.get('RightFoot')
    l_toe_vg = mesh.vertex_groups.get('LeftToeBase')
    r_toe_vg = mesh.vertex_groups.get('RightToeBase')
    
    # Pre-filter vertices with high weights to foot/toe groups
    l_verts = []
    r_verts = []
    for v in mesh.data.vertices:
        for g in v.groups:
            if l_foot_vg and g.group == l_foot_vg.index and g.weight > 0.3:
                l_verts.append(v.index)
            elif l_toe_vg and g.group == l_toe_vg.index and g.weight > 0.3:
                l_verts.append(v.index)
            elif r_foot_vg and g.group == r_foot_vg.index and g.weight > 0.3:
                r_verts.append(v.index)
            elif r_toe_vg and g.group == r_toe_vg.index and g.weight > 0.3:
                r_verts.append(v.index)
    
    l_verts = list(set(l_verts))
    r_verts = list(set(r_verts))
    print(f"Tracking {len(l_verts)} left shoe verts, {len(r_verts)} right shoe verts")
    
    for f in range(0, 25, 2):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        
        # Evaluate mesh with modifiers applied (armature deform)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        mesh_eval = mesh.evaluated_get(depsgraph)
        v_cos = np.array([mesh_eval.matrix_world @ v.co for v in mesh_eval.data.vertices])
        
        l_bone_z = (arm.matrix_world @ l_foot_pb.matrix).translation.z
        r_bone_z = (arm.matrix_world @ r_foot_pb.matrix).translation.z
        
        l_sole_min_z = v_cos[l_verts, 2].min() if l_verts else 0
        r_sole_min_z = v_cos[r_verts, 2].min() if r_verts else 0
        
        print(f" {f:2d}   |     {l_bone_z:.4f}m     |    {l_sole_min_z:.4f}m     |     {r_bone_z:.4f}m      |    {r_sole_min_z:.4f}m")

print("\nDone rig integrity check!")

