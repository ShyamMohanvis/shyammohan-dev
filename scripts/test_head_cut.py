import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
g_char = bpy.data.objects.get("char1")
vg_map = {g.index: g.name for g in g_char.vertex_groups}

# Check our proposed head/neck removal condition:
head_vg_idx = g_char.vertex_groups.get("Head").index if "Head" in g_char.vertex_groups else -1
neck_vg_idx = g_char.vertex_groups.get("neck").index if "neck" in g_char.vertex_groups else -1

to_delete = set()
for v in g_char.data.vertices:
    w_head = 0.0
    w_neck = 0.0
    w_body = 0.0
    for g in v.groups:
        bname = vg_map.get(g.group)
        if bname == "Head":
            w_head = g.weight
        elif bname == "neck":
            w_neck = g.weight
        elif bname in ("Spine", "Spine01", "Spine02", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm"):
            w_body = max(w_body, g.weight)
            
    # Condition: pure head/neck above collar
    # 1. Any vertex with Head weight > 0.01 and body weight < 0.05
    # 2. Or any vertex above Z > 154.8 (where no suit exists)
    if v.co.z > 154.8:
        to_delete.add(v.index)
    elif v.co.z > 152.0 and w_head > 0.05 and w_body < 0.05:
        to_delete.add(v.index)

print(f"Total vertices to delete: {len(to_delete)}")
remaining = len(g_char.data.vertices) - len(to_delete)
print(f"Remaining vertices in body: {remaining}")

# Check remaining vertices max Z and bounds
rem_zs = [v.co.z for v in g_char.data.vertices if v.index not in to_delete]
print(f"Remaining body Z range: {min(rem_zs):.3f} to {max(rem_zs):.3f}")

# Check if any Head vertices remain in body
rem_head_w = [max([g.weight for g in v.groups if vg_map.get(g.group) == "Head"] or [0.0]) for v in g_char.data.vertices if v.index not in to_delete]
print(f"Max Head weight among remaining body vertices: {max(rem_head_w):.4f}")
