import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
char1 = bpy.data.objects.get("char1")

# Let's inspect the vertex groups and bone names
vg_map = {g.index: g.name for g in char1.vertex_groups}

# Look at vertices between local Z 145 and 165
# (world Z 1.45 to 1.65)
z_bins = {}
for v in char1.data.vertices:
    z_local = v.co.z
    if 145 <= z_local <= 165:
        # Check primary bone weights
        groups = {vg_map[g.group]: g.weight for g in v.groups if g.group in vg_map}
        # find max group
        if groups:
            max_g = max(groups.items(), key=lambda x: x[1])
            bin_key = int(z_local)
            if bin_key not in z_bins:
                z_bins[bin_key] = {}
            z_bins[bin_key][max_g[0]] = z_bins[bin_key].get(max_g[0], 0) + 1

print("Dominant bone weight distribution by local Z slice (cm):")
for z in sorted(z_bins.keys()):
    print(f"  Z={z}..{z+1}: {z_bins[z]}")

# Let's check vertices with Head weight > 0
head_v_zs = []
for v in char1.data.vertices:
    hw = 0.0
    for g in v.groups:
        if vg_map.get(g.group) == "Head":
            hw = g.weight
    if hw > 0.05:
        head_v_zs.append(v.co.z)

print(f"\nVertices with Head weight > 0.05: {len(head_v_zs)}")
print(f"Min local Z: {min(head_v_zs):.3f}, Max local Z: {max(head_v_zs):.3f}")

# What other bones are influenced when Head weight > 0.05?
other_bones_with_head = {}
for v in char1.data.vertices:
    hw = 0.0
    for g in v.groups:
        if vg_map.get(g.group) == "Head":
            hw = g.weight
    if hw > 0.05:
        for g in v.groups:
            bname = vg_map.get(g.group)
            if bname != "Head" and g.weight > 0.05:
                other_bones_with_head[bname] = other_bones_with_head.get(bname, 0) + 1

print(f"Bones sharing influence with Head: {other_bones_with_head}")
