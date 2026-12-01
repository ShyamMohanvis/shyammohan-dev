import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/grab3d_businessman_rigged.glb")
char1 = bpy.data.objects.get("char1")
print("Materials on char1:", [m.name for m in char1.data.materials if m])
print("Total verts:", len(char1.data.vertices))
print("Total polys:", len(char1.data.polygons))

head_vg = char1.vertex_groups.get("Head")
neck_vg = char1.vertex_groups.get("neck")
spine02_vg = char1.vertex_groups.get("Spine02")

# Check polygons and their bounding coordinates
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

print(f"Head verts (w > 0.01): {len(head_verts)}")
print(f"Neck verts (w > 0.01): {len(neck_verts)}")

# Find connected components or boundary edges
# Let's see the geometry around neck:
# In Grab3D, does the neck connect directly to the shirt collar or is the head/neck a separate mesh island inside char1?
import bmesh
bm = bmesh.new()
bm.from_mesh(char1.data)
bm.verts.ensure_lookup_table()

# Check connected components (islands) in char1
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

print(f"Total disconnected mesh islands in char1: {len(islands)}")
for idx, island in enumerate(islands):
    zs = [char1.data.vertices[i].co.z for i in island]
    ys = [char1.data.vertices[i].co.y for i in island]
    xs = [char1.data.vertices[i].co.x for i in island]
    head_count = sum(1 for i in island if i in head_verts)
    neck_count = sum(1 for i in island if i in neck_verts)
    print(f"  Island {idx}: {len(island)} verts, Z: [{min(zs):.3f}, {max(zs):.3f}], Y: [{min(ys):.3f}, {max(ys):.3f}], Head verts: {head_count}, Neck verts: {neck_count}")

bm.free()
