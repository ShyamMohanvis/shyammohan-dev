import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
g_char = bpy.data.objects.get("char1")
vg_map = {g.index: g.name for g in g_char.vertex_groups}

import bmesh
bm = bmesh.new()
bm.from_mesh(g_char.data)
bm.verts.ensure_lookup_table()

# Group vertices into islands
islands = []
visited = set()
for v in bm.verts:
    if v.index in visited:
        continue
    island = []
    queue = [v]
    visited.add(v.index)
    while queue:
        curr = queue.pop()
        island.append(curr.index)
        for e in curr.link_edges:
            other = e.other_vert(curr)
            if other.index not in visited:
                visited.add(other.index)
                queue.append(other)
    islands.append(island)

print(f"Total islands: {len(islands)}")
# Find which island has the hips / legs / spine
hips_idx = g_char.vertex_groups.get("Hips").index if "Hips" in g_char.vertex_groups else -1
spine_idx = g_char.vertex_groups.get("Spine").index if "Spine" in g_char.vertex_groups else -1
head_idx = g_char.vertex_groups.get("Head").index if "Head" in g_char.vertex_groups else -1
neck_idx = g_char.vertex_groups.get("neck").index if "neck" in g_char.vertex_groups else -1

for idx, island in enumerate(islands):
    hips_count = 0
    spine_count = 0
    head_count = 0
    neck_count = 0
    for vi in island:
        v = g_char.data.vertices[vi]
        for g in v.groups:
            if g.group == hips_idx: hips_count += 1
            elif g.group == spine_idx: spine_count += 1
            elif g.group == head_idx: head_count += 1
            elif g.group == neck_idx: neck_count += 1
    if hips_count > 100 or spine_count > 100 or head_count > 1000:
        zs = [g_char.data.vertices[i].co.z for i in island]
        print(f"Island {idx}: {len(island)} verts, Hips: {hips_count}, Spine: {spine_count}, Head: {head_count}, Neck: {neck_count}, Z: [{min(zs):.2f}, {max(zs):.2f}]")

bm.free()
