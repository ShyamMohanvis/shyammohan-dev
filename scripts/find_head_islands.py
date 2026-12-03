import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
char1 = bpy.data.objects.get("char1")

head_vg = char1.vertex_groups.get("Head")
neck_vg = char1.vertex_groups.get("neck")

head_verts = set()
neck_verts = set()

for v in char1.data.vertices:
    hw = 0.0
    nw = 0.0
    for g in v.groups:
        if g.group == head_vg.index:
            hw = g.weight
        elif g.group == neck_vg.index:
            nw = g.weight
    if hw > 0.01:
        head_verts.add(v.index)
    if nw > 0.01:
        neck_verts.add(v.index)

import bmesh
bm = bmesh.new()
bm.from_mesh(char1.data)
bm.verts.ensure_lookup_table()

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
head_islands = []
for idx, island in enumerate(islands):
    head_count = sum(1 for i in island if i in head_verts)
    neck_count = sum(1 for i in island if i in neck_verts)
    if head_count > 0 or neck_count > 0:
        zs = [char1.data.vertices[i].co.z for i in island]
        head_islands.append((idx, len(island), head_count, neck_count, min(zs), max(zs)))

print(f"Islands with head or neck verts ({len(head_islands)}):")
for item in sorted(head_islands, key=lambda x: -x[1])[:20]:
    print(f"  Island {item[0]}: {item[1]} verts, head_verts={item[2]}, neck_verts={item[3]}, Z range=[{item[4]:.3f}, {item[5]:.3f}]")

bm.free()
