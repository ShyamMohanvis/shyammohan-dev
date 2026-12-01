import bpy
import bmesh
import os

p = os.path.abspath('assets/character/blender_source/meshy_lod14.blend')
bpy.ops.wm.open_mainfile(filepath=p)
body = bpy.data.objects['MeshyBody']
me = body.data

bm = bmesh.new()
bm.from_mesh(me)

# Check number of connected components in meshy_lod14
def get_components(bm):
    visited = set()
    comps = []
    for v in bm.verts:
        if v in visited:
            continue
        comp = []
        stack = [v]
        visited.add(v)
        while stack:
            curr = stack.pop()
            comp.append(curr)
            for e in curr.link_edges:
                other = e.other_vert(curr)
                if other not in visited:
                    visited.add(other)
                    stack.append(other)
        comps.append(comp)
    return comps

comps = get_components(bm)
print(f"Total connected components in original meshy_lod14: {len(comps)}")
for i, c in enumerate(comps):
    print(f"  Comp {i}: {len(c)} verts")

bm.free()
