import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
g_char = bpy.data.objects.get("char1")
vg_map = {g.index: g.name for g in g_char.vertex_groups}

# Find vertices weighted to suit/body bones (not head, not neck)
body_bones = {"Spine", "Spine01", "Spine02", "LeftShoulder", "RightShoulder", "LeftArm", "RightArm"}
suit_verts = []
for v in g_char.data.vertices:
    for g in v.groups:
        bname = vg_map.get(g.group)
        if bname in body_bones and g.weight > 0.3:
            suit_verts.append((v.index, v.co.z, bname, g.weight))

suit_zs = [item[1] for item in suit_verts]
print(f"Suit/Body max local Z: {max(suit_zs):.3f}")
top_suit = [item for item in suit_verts if item[1] > 150.0]
print(f"Top suit vertices (>150 cm): {len(top_suit)}")
for item in sorted(top_suit, key=lambda x: -x[1])[:15]:
    print(f"  v_id={item[0]}, local Z={item[1]:.3f}, bone={item[2]}, weight={item[3]:.3f}")
