import bpy
import json

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")

char1 = bpy.data.objects.get("char1")
arm = bpy.data.objects.get("Armature")

# Analyze vertices around neck / head
vg_names = {g.index: g.name for g in char1.vertex_groups}

head_vg_idx = char1.vertex_groups.get("Head").index if "Head" in char1.vertex_groups else -1
neck_vg_idx = char1.vertex_groups.get("neck").index if "neck" in char1.vertex_groups else -1
spine02_vg_idx = char1.vertex_groups.get("Spine02").index if "Spine02" in char1.vertex_groups else -1

print(f"Head VG: {head_vg_idx}, Neck VG: {neck_vg_idx}, Spine02 VG: {spine02_vg_idx}")

# Inspect vertices weighted to Head
head_only_verts = []
neck_head_shared = []
neck_spine_shared = []

for idx, v in enumerate(char1.data.vertices):
    w_head = 0.0
    w_neck = 0.0
    w_spine02 = 0.0
    for g in v.groups:
        if g.group == head_vg_idx:
            w_head = g.weight
        elif g.group == neck_vg_idx:
            w_neck = g.weight
        elif g.group == spine02_vg_idx:
            w_spine02 = g.weight
            
    if w_head > 0.01:
        if w_neck > 0.01:
            neck_head_shared.append((idx, v.co.z, v.co.y, v.co.x, w_head, w_neck))
        else:
            head_only_verts.append((idx, v.co.z, v.co.y, v.co.x, w_head))
    elif w_neck > 0.01:
        neck_spine_shared.append((idx, v.co.z, v.co.y, v.co.x, w_neck, w_spine02))

print(f"Total head-only verts: {len(head_only_verts)}")
print(f"Total neck-head shared verts: {len(neck_head_shared)}")
print(f"Total neck-spine shared verts: {len(neck_spine_shared)}")

# Stats on neck-head boundary
shared_zs = [item[1] for item in neck_head_shared]
head_zs = [item[1] for item in head_only_verts]

print(f"Head only Z range: {min(head_zs):.4f} to {max(head_zs):.4f}")
if shared_zs:
    print(f"Neck-Head shared Z range: {min(shared_zs):.4f} to {max(shared_zs):.4f}")
    
# Let's check animations on the armature
print(f"\nArmature animations: {len(bpy.data.actions)}")
for act in bpy.data.actions:
    print(f"Action: {act.name}, frames: {act.frame_range[0]} to {act.frame_range[1]}")
