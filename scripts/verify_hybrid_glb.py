import bpy
import os

print("=== VERIFY HYBRID CANDIDATE GLB ===")
bpy.ops.wm.read_factory_settings(use_empty=True)

candidate_path = os.path.abspath("public/models/shyam_grab3d_hybrid_candidate.glb")
bpy.ops.import_scene.gltf(filepath=candidate_path)

arm = None
meshes = []
for obj in bpy.data.objects:
    if obj.type == 'ARMATURE':
        arm = obj
    elif obj.type == 'MESH':
        meshes.append(obj)

print(f"Armature found: {arm.name if arm else 'NONE'}")
print(f"Bones count: {len(arm.data.bones) if arm else 0}")
print(f"Meshes found ({len(meshes)}): {[m.name for m in meshes]}")
for m in meshes:
    print(f"  {m.name}: {len(m.data.vertices)} verts, {len(m.data.polygons)} polys, materials: {[mat.name for mat in m.data.materials if mat]}")
    vgs = [vg.name for vg in m.vertex_groups]
    print(f"    Vertex groups: {vgs[:10]} (total: {len(vgs)})")

print(f"\nAnimations / Actions found: {len(bpy.data.actions)}")
for act in bpy.data.actions:
    print(f"  Action: {act.name}, frames: {act.frame_range[0]} to {act.frame_range[1]}")

# Test deformation with an action
if arm and bpy.data.actions:
    # Try Idle action
    idle_act = bpy.data.actions.get("Idle") or bpy.data.actions[0]
    arm.animation_data_create()
    arm.animation_data.action = idle_act
    
    # Check head position at frame 0 and frame 30
    for frame in [0, 15, 30]:
        bpy.context.scene.frame_set(frame)
        head_bone = arm.pose.bones.get("Head")
        head_wpos = arm.matrix_world @ head_bone.matrix.translation
        print(f"Frame {frame} ({idle_act.name}): Head bone world pos = {head_wpos}")

print("=== VERIFICATION COMPLETE ===")
